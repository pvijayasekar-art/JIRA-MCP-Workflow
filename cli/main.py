"""
CLI Interface for JIRA Story Creation
Main entry point for creating JIRA stories from Markdown requirements
"""

import argparse
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from parser.markdown_parser import MarkdownParser
from parser.gherkin_generator import GherkinGenerator
from jira_client.jira_api import JIRAClient
from jira_client.story_creator import StoryCreator


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Create JIRA stories from Markdown requirements with Gherkin acceptance criteria'
    )
    
    parser.add_argument(
        'requirements_file',
        help='Path to Markdown requirements file'
    )
    
    parser.add_argument(
        '--project',
        default='test',
        help='JIRA project key (default: test)'
    )
    
    parser.add_argument(
        '--issue-type',
        default='Story',
        help='Issue type to create (default: Story)'
    )
    
    parser.add_argument(
        '--priority',
        default='Medium',
        help='Priority level (default: Medium)'
    )
    
    parser.add_argument(
        '--labels',
        nargs='*',
        help='Additional labels to add to stories'
    )
    
    parser.add_argument(
        '--no-gherkin',
        action='store_true',
        help='Skip Gherkin acceptance criteria generation'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Parse and display stories without creating them in JIRA'
    )
    
    args = parser.parse_args()
    
    # Get credentials from environment
    jira_url = os.getenv('JIRA_URL', 'https://test2026wejai.atlassian.net/jira/')
    jira_email = os.getenv('JIRA_EMAIL', 'paulthomas77me@gmail.com')
    jira_token = os.getenv('JIRA_API_TOKEN')
    
    if not jira_token:
        print("Error: JIRA_API_TOKEN environment variable not set")
        print("Please set it with: export JIRA_API_TOKEN=your_token")
        sys.exit(1)
    
    # Check if requirements file exists
    if not os.path.exists(args.requirements_file):
        print(f"Error: Requirements file not found: {args.requirements_file}")
        sys.exit(1)
    
    print(f"Reading requirements from: {args.requirements_file}")
    
    # Parse requirements
    markdown_parser = MarkdownParser()
    requirements = markdown_parser.parse_file(args.requirements_file)
    
    if not requirements:
        print("No requirements found in the file")
        sys.exit(0)
    
    print(f"\nFound {len(requirements)} requirement(s)\n")
    
    # Generate Gherkin acceptance criteria if not disabled
    if not args.no_gherkin:
        print("Generating Gherkin acceptance criteria...")
        gherkin_generator = GherkinGenerator()
        enhanced_requirements = [
            gherkin_generator.enhance_requirement(req)
            for req in requirements
        ]
    else:
        enhanced_requirements = requirements
    
    # Dry run - just display what would be created
    if args.dry_run:
        print("\n=== DRY RUN - Stories that would be created ===\n")
        for i, req in enumerate(enhanced_requirements, 1):
            print(f"Story {i}: {req.get('title', 'Untitled')}")
            print(f"Description: {req.get('description', 'No description')}")
            if req.get('acceptance_criteria'):
                print("Acceptance Criteria:")
                for criterion in req['acceptance_criteria']:
                    print(f"  - {criterion}")
            print()
        sys.exit(0)
    
    # Connect to JIRA
    print(f"Connecting to JIRA at {jira_url}...")
    jira_client = JIRAClient(jira_url, jira_email, jira_token)
    
    if not jira_client.connect():
        print("Failed to connect to JIRA")
        sys.exit(1)
    
    print("Connected successfully\n")
    
    # Verify project exists
    project = jira_client.get_project(args.project)
    if not project:
        print(f"Error: Project '{args.project}' not found or not accessible")
        print("Available projects:")
        for p in jira_client.list_projects():
            print(f"  - {p['key']}: {p['name']}")
        sys.exit(1)
    
    print(f"Using project: {project['name']} ({project['key']})\n")
    
    # Create stories
    print("Creating stories in JIRA...\n")
    story_creator = StoryCreator(jira_client)
    
    results = story_creator.create_stories_batch(
        project_key=args.project,
        requirements=enhanced_requirements,
        issue_type=args.issue_type,
        priority=args.priority,
        labels=args.labels
    )
    
    # Display results
    print("\n=== Results ===\n")
    success_count = 0
    fail_count = 0
    
    for result in results:
        if result['success']:
            print(f"✓ {result['requirement']} -> {result['issue_key']}")
            success_count += 1
        else:
            print(f"✗ {result['requirement']} -> Failed")
            fail_count += 1
    
    print(f"\nSummary: {success_count} created, {fail_count} failed")
    
    if fail_count > 0:
        sys.exit(1)


if __name__ == '__main__':
    main()
