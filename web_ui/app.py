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

app = Flask(__name__)

# Configuration
REQUIREMENTS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sample-requirements.md')
JIRA_URL = os.getenv('JIRA_URL', 'https://test2026wejai.atlassian.net')
JIRA_EMAIL = os.getenv('JIRA_EMAIL', 'paulthomas77me@gmail.com')
JIRA_API_TOKEN = os.getenv('JIRA_API_TOKEN')
DEFAULT_PROJECT = os.getenv('JIRA_PROJECT', 'KAN')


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
        
        if not JIRA_API_TOKEN:
            return jsonify({
                'success': False,
                'error': 'JIRA_API_TOKEN not configured'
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
        
        # Create stories
        story_creator = StoryCreator(jira_client)
        results = story_creator.create_stories_batch(
            project_key=project_key,
            requirements=enhanced_requirements,
            issue_type=issue_type,
            priority=priority
        )
        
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


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
