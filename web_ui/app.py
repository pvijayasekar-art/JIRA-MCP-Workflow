"""
Flask Web UI for editing requirements markdown
"""

import os
from flask import Flask, render_template, request, jsonify
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from parser.markdown_parser import MarkdownParser
from parser.gherkin_generator import GherkinGenerator
from jira_client.jira_api import JIRAClient
from jira_client.story_creator import StoryCreator
from confluence_client.confluence_api import ConfluenceClient
from database.mapping_db import MappingDatabase

app = Flask(__name__)

# Configuration
REQUIREMENTS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sample-requirements.md')
JIRA_URL = os.getenv('JIRA_URL', 'https://test2026wejai.atlassian.net')
JIRA_EMAIL = os.getenv('JIRA_EMAIL', 'paulthomas77me@gmail.com')
JIRA_API_TOKEN = os.getenv('JIRA_API_TOKEN')
DEFAULT_PROJECT = os.getenv('JIRA_PROJECT', 'KAN')
CONFLUENCE_URL = os.getenv('CONFLUENCE_URL', JIRA_URL.replace('/jira', '/wiki') if '/jira' in JIRA_URL else f"{JIRA_URL}/wiki")
CONFLUENCE_SPACE = os.getenv('CONFLUENCE_SPACE', 'JIRA')

# Initialize database
db = MappingDatabase()


@app.route('/')
def index():
    """Render the main editor page"""
    return render_template('index.html')


@app.route('/api/load')
def load_file():
    """Load the requirements markdown file"""
    try:
        with open(REQUIREMENTS_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
        return jsonify({'success': True, 'content': content})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/save', methods=['POST'])
def save_file():
    """Save the requirements markdown file"""
    try:
        content = request.json.get('content', '')
        with open(REQUIREMENTS_FILE, 'w', encoding='utf-8') as f:
            f.write(content)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/preview', methods=['POST'])
def preview():
    """Preview parsed requirements"""
    try:
        content = request.json.get('content', '')
        parser = MarkdownParser()
        requirements = parser.parse_content(content)
        
        gherkin_generator = GherkinGenerator()
        enhanced_requirements = [
            gherkin_generator.enhance_requirement(req)
            for req in requirements
        ]
        
        return jsonify({
            'success': True,
            'requirements': enhanced_requirements,
            'count': len(enhanced_requirements)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/create-stories', methods=['POST'])
def create_stories():
    """Create JIRA stories from the content"""
    try:
        content = request.json.get('content', '')
        project_key = request.json.get('project', DEFAULT_PROJECT)
        issue_type = request.json.get('issue_type', 'Story')
        priority = request.json.get('priority', 'Medium')
        confluence_page_id = request.json.get('confluence_page_id')
        confluence_url = request.json.get('confluence_url')
        
        print(f"Creating stories - Project: {project_key}, Type: {issue_type}, Priority: {priority}")
        print(f"Confluence Page ID: {confluence_page_id}, URL: {confluence_url}")
        print(f"Content length: {len(content)}")
        
        if not JIRA_API_TOKEN:
            print("ERROR: JIRA_API_TOKEN not configured")
            return jsonify({
                'success': False,
                'error': 'JIRA_API_TOKEN not configured'
            })
        
        # Parse requirements
        parser = MarkdownParser()
        print(f"Content to parse: {content[:500]}...")  # Log first 500 chars
        requirements = parser.parse_content(content)
        print(f"Parsed {len(requirements)} requirements")
        
        # Generate Gherkin criteria
        gherkin_generator = GherkinGenerator()
        enhanced_requirements = [
            gherkin_generator.enhance_requirement(req)
            for req in requirements
        ]
        
        # Connect to JIRA
        print(f"Connecting to JIRA at {JIRA_URL}")
        jira_client = JIRAClient(JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN)
        if not jira_client.connect():
            print("ERROR: Failed to connect to JIRA")
            return jsonify({
                'success': False,
                'error': 'Failed to connect to JIRA'
            })
        print("Successfully connected to JIRA")
        
        # Create stories
        story_creator = StoryCreator(jira_client)
        results = story_creator.create_stories_batch(
            project_key=project_key,
            requirements=enhanced_requirements,
            issue_type=issue_type,
            priority=priority,
            confluence_page_id=confluence_page_id,
            confluence_url=confluence_url
        )
        
        print(f"Story creation results: {results}")
        
        # Save mapping to database if Confluence page provided
        if confluence_page_id and confluence_url:
            for result in results:
                if result['success']:
                    db.save_mapping(confluence_page_id, result['issue_key'], confluence_url)
                    
                    # Update Confluence page with JIRA ticket link
                    try:
                        confluence_client = ConfluenceClient(CONFLUENCE_URL, JIRA_EMAIL, JIRA_API_TOKEN)
                        if confluence_client.connect():
                            # Fetch current content
                            current_content = confluence_client.get_page_content(confluence_page_id)
                            if current_content:
                                # Add JIRA ticket link to the page
                                jira_ticket_url = f"{JIRA_URL.rstrip('/jira') if '/jira' in JIRA_URL else JIRA_URL}/browse/{result['issue_key']}"
                                updated_content = current_content + f"\n\n---\n**Linked JIRA Ticket:** [{result['issue_key']}]({jira_ticket_url})"
                                confluence_client.update_page(confluence_page_id, updated_content)
                    except Exception as e:
                        print(f"Error updating Confluence page with JIRA link: {e}")
        
        success_count = sum(1 for r in results if r['success'])
        fail_count = len(results) - success_count
        
        return jsonify({
            'success': True,
            'results': results,
            'summary': {
                'total': len(results),
                'created': success_count,
                'failed': fail_count
            }
        })
    except Exception as e:
        print(f"ERROR in create_stories: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/projects')
def list_projects():
    """List available JIRA projects"""
    try:
        if not JIRA_API_TOKEN:
            return jsonify({
                'success': False,
                'error': 'JIRA_API_TOKEN not configured'
            })
        
        jira_client = JIRAClient(JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN)
        if not jira_client.connect():
            return jsonify({
                'success': False,
                'error': 'Failed to connect to JIRA'
            })
        
        projects = jira_client.list_projects()
        return jsonify({'success': True, 'projects': projects})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/confluence/fetch', methods=['POST'])
def fetch_from_confluence():
    """Fetch content from Confluence page"""
    try:
        url = request.json.get('url', '')
        
        if not JIRA_API_TOKEN:
            return jsonify({
                'success': False,
                'error': 'JIRA_API_TOKEN not configured'
            })
        
        # Connect to Confluence
        confluence_client = ConfluenceClient(CONFLUENCE_URL, JIRA_EMAIL, JIRA_API_TOKEN)
        if not confluence_client.connect():
            return jsonify({
                'success': False,
                'error': 'Failed to connect to Confluence'
            })
        
        # Extract page ID from URL
        page_id = confluence_client.get_page_id_from_url(url)
        if not page_id:
            return jsonify({
                'success': False,
                'error': 'Could not extract page ID from URL'
            })
        
        # Fetch page content
        content = confluence_client.get_page_content(page_id)
        if content is None:
            return jsonify({
                'success': False,
                'error': 'Failed to fetch page content'
            })
        
        return jsonify({
            'success': True,
            'content': content,
            'page_id': page_id
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/confluence/create', methods=['POST'])
def create_in_confluence():
    """Create new Confluence page"""
    try:
        title = request.json.get('title', '')
        content = request.json.get('content', '')
        
        if not JIRA_API_TOKEN:
            return jsonify({
                'success': False,
                'error': 'JIRA_API_TOKEN not configured'
            })
        
        # Connect to Confluence
        confluence_client = ConfluenceClient(CONFLUENCE_URL, JIRA_EMAIL, JIRA_API_TOKEN)
        if not confluence_client.connect():
            return jsonify({
                'success': False,
                'error': 'Failed to connect to Confluence'
            })
        
        # Create page
        page_id = confluence_client.create_page(CONFLUENCE_SPACE, title, content)
        if not page_id:
            return jsonify({
                'success': False,
                'error': 'Failed to create Confluence page'
            })
        
        # Construct page URL
        page_url = f"{CONFLUENCE_URL}/spaces/{CONFLUENCE_SPACE}/pages/{page_id}/{title.replace(' ', '+')}"
        
        return jsonify({
            'success': True,
            'page_id': page_id,
            'page_url': page_url
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/update-stories', methods=['POST'])
def update_stories():
    """Update existing JIRA tickets from changed requirements"""
    try:
        content = request.json.get('content', '')
        page_id = request.json.get('page_id', '')
        
        if not JIRA_API_TOKEN:
            return jsonify({
                'success': False,
                'error': 'JIRA_API_TOKEN not configured'
            })
        
        # Get JIRA key from database
        jira_key = db.get_jira_key(page_id)
        if not jira_key:
            return jsonify({
                'success': False,
                'error': 'No JIRA ticket found for this Confluence page'
            })
        
        # Parse requirements
        parser = MarkdownParser()
        requirements = parser.parse_content(content)
        
        # Generate Gherkin criteria
        gherkin_generator = GherkinGenerator()
        enhanced_requirements = [
            gherkin_generator.enhance_requirement(req)
            for req in requirements
        ]
        
        # Connect to JIRA
        jira_client = JIRAClient(JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN)
        if not jira_client.connect():
            return jsonify({
                'success': False,
                'error': 'Failed to connect to JIRA'
            })
        
        # Update story (assuming first requirement maps to the ticket)
        story_creator = StoryCreator(jira_client)
        if enhanced_requirements:
            success = story_creator.update_story(jira_key, enhanced_requirements[0])
        else:
            success = False
        
        # Update timestamp
        db.update_mapping_timestamp(page_id)
        
        return jsonify({
            'success': True,
            'results': [{
                'requirement': jira_key,
                'success': success
            }],
            'summary': {
                'total': 1,
                'updated': 1 if success else 0,
                'failed': 0 if success else 1
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
