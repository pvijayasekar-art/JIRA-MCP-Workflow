# JIRA MCP Workflow

A standalone Python/Docker workflow that automatically generates JIRA stories from Markdown requirements documents with Gherkin-formatted acceptance criteria.

## Features

- **Markdown Requirements Parser**: Extracts user stories and requirements from Markdown documents
- **Gherkin Acceptance Criteria Generator**: Automatically converts requirements into Given/When/Then format
- **JIRA API Integration**: Creates stories directly in your JIRA project
- **Confluence Integration**: Fetch requirements from Confluence pages or create new Confluence pages, with bidirectional linking to JIRA tickets
- **MCP Server**: Model Context Protocol server for JIRA integration
- **Docker Support**: Fully containerized for easy deployment
- **CLI Interface**: Simple command-line tool for story creation
- **Web UI**: Browser-based editor for editing requirements and creating stories

## Project Structure

```
jira-mcp-workflow/
├── mcp-server/
│   ├── server.py          # MCP server implementation
│   └── __init__.py
├── parser/
│   ├── markdown_parser.py # Markdown requirements parser
│   ├── gherkin_generator.py # Acceptance criteria generator
│   └── __init__.py
├── jira_client/
│   ├── jira_api.py        # JIRA API wrapper
│   ├── story_creator.py   # Story creation logic
│   └── __init__.py
├── confluence_client/
│   ├── confluence_api.py  # Confluence API wrapper
│   └── __init__.py
├── database/
│   ├── mapping_db.py      # SQLite database for Confluence-JIRA mappings
│   └── __init__.py
├── cli/
│   ├── main.py           # CLI interface
│   └── __init__.py
├── web_ui/
│   ├── app.py            # Flask web application
│   ├── templates/
│   │   └── index.html    # Web UI template
│   └── __init__.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── sample-requirements.md
├── .env.example
└── README.md
```

## Prerequisites

- Python 3.11 or higher
- JIRA API token
- Docker (optional, for containerized deployment)

## Installation

### Local Installation

1. Clone the repository:
```bash
cd jira-mcp-workflow
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your JIRA credentials
```

### Docker Installation

1. Build the Docker image:
```bash
docker-compose build
```

2. Set environment variables in docker-compose.yml or export them:
```bash
export JIRA_API_TOKEN=your_token_here
```

## Configuration

Set the following environment variables:

- `JIRA_URL`: Your JIRA instance URL (default: https://test2026wejai.atlassian.net/jira/)
- `JIRA_EMAIL`: Your JIRA email address
- `JIRA_API_TOKEN`: Your JIRA API token (also used for Confluence authentication)
- `CONFLUENCE_URL`: Your Confluence instance URL (default: JIRA_URL with /wiki suffix)
- `CONFLUENCE_SPACE`: Default Confluence space for creating pages (default: JIRA)

To generate a JIRA API token:
1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Create a new API token
3. Copy the token and set it as `JIRA_API_TOKEN`

Note: The same JIRA API token is used for both JIRA and Confluence authentication.

## Usage

### CLI Usage

Create JIRA stories from a Markdown requirements file:

```bash
python cli/main.py sample-requirements.md --project test
```

#### CLI Options

- `requirements_file`: Path to Markdown requirements file (required)
- `--project`: JIRA project key (default: test)
- `--issue-type`: Issue type to create (default: Story)
- `--priority`: Priority level (default: Medium)
- `--labels`: Additional labels to add to stories
- `--no-gherkin`: Skip Gherkin acceptance criteria generation
- `--dry-run`: Parse and display stories without creating them in JIRA

#### Examples

```bash
# Create stories with default settings
python cli/main.py requirements.md --project TEST

# Create stories with custom issue type and priority
python cli/main.py requirements.md --project TEST --issue-type Task --priority High

# Add custom labels
python cli/main.py requirements.md --project TEST --labels backend feature

# Dry run to preview what will be created
python cli/main.py requirements.md --project TEST --dry-run

# Skip Gherkin generation
python cli/main.py requirements.md --project TEST --no-gherkin
```

### Docker Usage

#### Run CLI in Docker

```bash
docker-compose run jira-mcp-cli
```

#### Run MCP Server in Docker

```bash
docker-compose run jira-mcp-server
```

#### Run Web UI in Docker

```bash
docker-compose up -d jira-mcp-web
```

Access the web UI at http://localhost:5001

### MCP Server Usage

The MCP server provides the following tools:

- `create_jira_issue`: Create a new JIRA issue with acceptance criteria
- `get_jira_project`: Get information about a JIRA project
- `list_jira_projects`: List all accessible JIRA projects
- `get_jira_issue`: Get details of a specific JIRA issue
- `add_jira_comment`: Add a comment to a JIRA issue

To use the MCP server, configure it in your MCP client settings.

### Web UI Usage

The web UI provides a browser-based interface for editing requirements and creating JIRA stories.

#### Features

- **Split-screen editor**: Edit markdown on the left, see live preview on the right
- **Load/Save**: Load and save the requirements file
- **Preview parsed requirements**: See how requirements will be parsed with Gherkin criteria
- **Create stories**: One-click story creation with configurable project, issue type, and priority
- **Project selection**: Dynamically loads available JIRA projects
- **Confluence Integration**: 
  - Fetch requirements from existing Confluence pages
  - Create new Confluence pages from editor content
  - Update existing JIRA tickets when requirements change
  - Automatic linking between Confluence pages and JIRA tickets

#### Using the Web UI

1. Start the web UI:
```bash
docker-compose up -d jira-mcp-web
```

2. Open http://localhost:5001 in your browser

3. Edit your requirements in the editor pane

4. Click "Preview" to see parsed requirements with Gherkin criteria

5. Configure project, issue type, and priority in the header

6. **Confluence Modes** (optional):
   - **None**: Create JIRA stories directly from editor content
   - **Fetch**: Enter a Confluence page URL to fetch existing requirements
   - **Create**: Enter a page title to create a new Confluence page from editor content

7. Click "Create JIRA Stories" to create stories in your JIRA project

8. If using Fetch mode, an "Update JIRA Tickets" button will appear to update existing tickets when requirements change

9. View results in the modal dialog

## Requirements Document Format

The Markdown parser expects requirements in the following format:

```markdown
# Feature Title

Description of the feature or requirement.

- Acceptance criterion 1
- Acceptance criterion 2
- Acceptance criterion 3
```

See `sample-requirements.md` for a complete example.

## Gherkin Acceptance Criteria

The system automatically generates acceptance criteria in Gherkin format (Given/When/Then). If your requirements already contain Gherkin-formatted criteria, they will be preserved.

Example generated criteria:
```
Given the user is on the login page
When the user enters valid credentials
Then the system should redirect to the dashboard
```

## Troubleshooting

### Connection Issues

If you encounter connection errors:
1. Verify your JIRA URL is correct
2. Check that your API token is valid
3. Ensure you have access to the specified project

### Confluence Connection Issues

If you encounter Confluence-specific errors:
1. Verify your CONFLUENCE_URL is correct (should end with /wiki)
2. Ensure your JIRA API token has Confluence access permissions
3. Check that the specified CONFLUENCE_SPACE exists
4. Verify you have permission to create/edit pages in the Confluence space
5. If fetching from a page, ensure the page ID is correct and you have read access

### Authentication Failures

If authentication fails:
1. Verify your email and API token are correct
2. Generate a new API token if needed
3. Check that your JIRA account is active
4. Ensure the API token has both JIRA and Confluence permissions

### Docker Issues

If Docker build fails:
1. Ensure Docker is running
2. Check that you have sufficient disk space
3. Verify your Docker daemon is accessible

## Development

### Running Tests

To test the parser without creating JIRA issues:

```bash
python cli/main.py sample-requirements.md --dry-run
```

### Adding New Features

The modular structure makes it easy to extend:

- **Parser**: Add new parsing logic in `parser/markdown_parser.py`
- **Gherkin Generator**: Customize templates in `parser/gherkin_generator.py`
- **JIRA Client**: Extend API methods in `jira_client/jira_api.py`
- **CLI**: Add new commands in `cli/main.py`

## License

This project is provided as-is for educational and development purposes.

## Support

For issues or questions, please refer to the project documentation or contact your system administrator.
