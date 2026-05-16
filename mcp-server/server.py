"""
JIRA MCP Server
Model Context Protocol server for JIRA integration
"""

import asyncio
import json
import os
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jira_client.jira_api import JIRAClient


# Create MCP server
server = Server("jira-mcp-server")

# Global JIRA client
jira_client: Optional[JIRAClient] = None


def initialize_jira_client():
    """Initialize JIRA client from environment variables"""
    global jira_client
    
    jira_url = os.getenv('JIRA_URL', 'https://test2026wejai.atlassian.net/jira/')
    jira_email = os.getenv('JIRA_EMAIL', 'paulthomas77me@gmail.com')
    jira_token = os.getenv('JIRA_API_TOKEN')
    
    if not jira_token:
        raise ValueError("JIRA_API_TOKEN environment variable not set")
    
    jira_client = JIRAClient(jira_url, jira_email, jira_token)
    
    if not jira_client.connect():
        raise ConnectionError("Failed to connect to JIRA")


@server.list_tools()
async def list_tools() -> List[Tool]:
    """List available MCP tools"""
    return [
        Tool(
            name="create_jira_issue",
            description="Create a new JIRA issue/story with acceptance criteria",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_key": {
                        "type": "string",
                        "description": "JIRA project key (e.g., 'TEST')"
                    },
                    "summary": {
                        "type": "string",
                        "description": "Issue summary/title"
                    },
                    "description": {
                        "type": "string",
                        "description": "Issue description"
                    },
                    "acceptance_criteria": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of acceptance criteria in Gherkin format"
                    },
                    "issue_type": {
                        "type": "string",
                        "description": "Issue type (Story, Bug, Task, etc.)",
                        "default": "Story"
                    },
                    "priority": {
                        "type": "string",
                        "description": "Priority level",
                        "default": "Medium"
                    },
                    "labels": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Labels to add to the issue"
                    }
                },
                "required": ["project_key", "summary", "description"]
            }
        ),
        Tool(
            name="get_jira_project",
            description="Get information about a JIRA project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_key": {
                        "type": "string",
                        "description": "JIRA project key (e.g., 'TEST')"
                    }
                },
                "required": ["project_key"]
            }
        ),
        Tool(
            name="list_jira_projects",
            description="List all accessible JIRA projects",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_jira_issue",
            description="Get details of a specific JIRA issue",
            inputSchema={
                "type": "object",
                "properties": {
                    "issue_key": {
                        "type": "string",
                        "description": "JIRA issue key (e.g., 'TEST-123')"
                    }
                },
                "required": ["issue_key"]
            }
        ),
        Tool(
            name="add_jira_comment",
            description="Add a comment to a JIRA issue",
            inputSchema={
                "type": "object",
                "properties": {
                    "issue_key": {
                        "type": "string",
                        "description": "JIRA issue key (e.g., 'TEST-123')"
                    },
                    "comment": {
                        "type": "string",
                        "description": "Comment text to add"
                    }
                },
                "required": ["issue_key", "comment"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    """Handle tool calls"""
    
    # Initialize client if needed
    global jira_client
    if jira_client is None:
        try:
            initialize_jira_client()
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error initializing JIRA client: {str(e)}"
            )]
    
    try:
        if name == "create_jira_issue":
            return await create_jira_issue(arguments)
        elif name == "get_jira_project":
            return await get_jira_project(arguments)
        elif name == "list_jira_projects":
            return await list_jira_projects(arguments)
        elif name == "get_jira_issue":
            return await get_jira_issue(arguments)
        elif name == "add_jira_comment":
            return await add_jira_comment(arguments)
        else:
            return [TextContent(
                type="text",
                text=f"Unknown tool: {name}"
            )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Error executing tool {name}: {str(e)}"
        )]


async def create_jira_issue(arguments: Dict[str, Any]) -> List[TextContent]:
    """Create a new JIRA issue"""
    project_key = arguments["project_key"]
    summary = arguments["summary"]
    description = arguments["description"]
    acceptance_criteria = arguments.get("acceptance_criteria", [])
    issue_type = arguments.get("issue_type", "Story")
    priority = arguments.get("priority", "Medium")
    labels = arguments.get("labels", [])
    
    # Format description with acceptance criteria
    if acceptance_criteria:
        description += "\n\n*Acceptance Criteria:*\n"
        for i, criterion in enumerate(acceptance_criteria, 1):
            description += f"{i}. {criterion}\n"
    
    issue_key = jira_client.create_issue(
        project_key=project_key,
        summary=summary,
        description=description,
        issue_type=issue_type,
        priority=priority,
        labels=labels
    )
    
    if issue_key:
        return [TextContent(
            type="text",
            text=f"Successfully created issue: {issue_key}"
        )]
    else:
        return [TextContent(
            type="text",
            text="Failed to create issue"
        )]


async def get_jira_project(arguments: Dict[str, Any]) -> List[TextContent]:
    """Get JIRA project information"""
    project_key = arguments["project_key"]
    project = jira_client.get_project(project_key)
    
    if project:
        return [TextContent(
            type="text",
            text=json.dumps(project, indent=2)
        )]
    else:
        return [TextContent(
            type="text",
            text=f"Project {project_key} not found"
        )]


async def list_jira_projects(arguments: Dict[str, Any]) -> List[TextContent]:
    """List all JIRA projects"""
    projects = jira_client.list_projects()
    
    return [TextContent(
        type="text",
        text=json.dumps(projects, indent=2)
    )]


async def get_jira_issue(arguments: Dict[str, Any]) -> List[TextContent]:
    """Get JIRA issue details"""
    issue_key = arguments["issue_key"]
    issue = jira_client.get_issue(issue_key)
    
    if issue:
        return [TextContent(
            type="text",
            text=json.dumps(issue, indent=2)
        )]
    else:
        return [TextContent(
            type="text",
            text=f"Issue {issue_key} not found"
        )]


async def add_jira_comment(arguments: Dict[str, Any]) -> List[TextContent]:
    """Add comment to JIRA issue"""
    issue_key = arguments["issue_key"]
    comment = arguments["comment"]
    
    success = jira_client.add_comment(issue_key, comment)
    
    if success:
        return [TextContent(
            type="text",
            text=f"Successfully added comment to {issue_key}"
        )]
    else:
        return [TextContent(
            type="text",
            text=f"Failed to add comment to {issue_key}"
        )]


async def main():
    """Main entry point for MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
