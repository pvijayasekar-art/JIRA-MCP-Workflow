"""
JIRA API Client
Handles authentication and communication with JIRA API
"""

import os
from typing import Dict, List, Optional
from jira import JIRA
from jira.exceptions import JIRAError


class JIRAClient:
    """JIRA API wrapper for managing issues and projects"""
    
    def __init__(self, jira_url: str, email: str, api_token: str):
        """
        Initialize JIRA client with credentials
        
        Args:
            jira_url: JIRA instance URL
            email: User email for authentication
            api_token: JIRA API token
        """
        self.jira_url = jira_url
        self.email = email
        self.api_token = api_token
        self.client = None
        
    def connect(self) -> bool:
        """
        Establish connection to JIRA
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            self.client = JIRA(
                server=self.jira_url,
                basic_auth=(self.email, self.api_token)
            )
            # Test connection
            self.client.current_user()
            return True
        except JIRAError as e:
            print(f"Error connecting to JIRA: {e}")
            return False
    
    def get_project(self, project_key: str) -> Optional[Dict]:
        """
        Get project information
        
        Args:
            project_key: Project key (e.g., 'TEST')
            
        Returns:
            Project information dict or None if not found
        """
        try:
            project = self.client.project(project_key)
            return {
                'key': project.key,
                'name': project.name,
                'id': project.id
            }
        except JIRAError as e:
            print(f"Error getting project {project_key}: {e}")
            return None
    
    def create_issue(
        self,
        project_key: str,
        summary: str,
        description: str,
        issue_type: str = "Story",
        priority: str = "Medium",
        labels: Optional[List[str]] = None
    ) -> Optional[str]:
        """
        Create a new JIRA issue
        
        Args:
            project_key: Project key
            summary: Issue summary/title
            description: Issue description
            issue_type: Type of issue (Story, Bug, Task, etc.)
            priority: Priority level
            labels: List of labels to add
            
        Returns:
            Issue key if successful, None otherwise
        """
        try:
            issue_dict = {
                'project': {'key': project_key},
                'summary': summary,
                'description': description,
                'issuetype': {'name': issue_type},
                'priority': {'name': priority}
            }
            
            if labels:
                issue_dict['labels'] = labels
            
            issue = self.client.create_issue(fields=issue_dict)
            return issue.key
        except JIRAError as e:
            print(f"Error creating issue: {e}")
            return None
    
    def add_comment(self, issue_key: str, comment: str) -> bool:
        """
        Add a comment to an issue
        
        Args:
            issue_key: Issue key
            comment: Comment text
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.client.add_comment(issue_key, comment)
            return True
        except JIRAError as e:
            print(f"Error adding comment: {e}")
            return False
    
    def get_issue(self, issue_key: str) -> Optional[Dict]:
        """
        Get issue details
        
        Args:
            issue_key: Issue key
            
        Returns:
            Issue details dict or None if not found
        """
        try:
            issue = self.client.issue(issue_key)
            return {
                'key': issue.key,
                'summary': issue.fields.summary,
                'description': issue.fields.description,
                'status': issue.fields.status.name,
                'priority': issue.fields.priority.name
            }
        except JIRAError as e:
            print(f"Error getting issue {issue_key}: {e}")
            return None
    
    def list_projects(self) -> List[Dict]:
        """
        List all accessible projects
        
        Returns:
            List of project dictionaries
        """
        try:
            projects = self.client.projects()
            return [
                {
                    'key': p.key,
                    'name': p.name,
                    'id': p.id
                }
                for p in projects
            ]
        except JIRAError as e:
            print(f"Error listing projects: {e}")
            return []
    
    def update_issue_description(
        self,
        issue_key: str,
        new_description: str,
        strikethrough_previous: bool = True
    ) -> bool:
        """
        Update issue description with optional strikethrough of previous content
        
        Args:
            issue_key: Issue key
            new_description: New description content
            strikethrough_previous: If True, wrap old description in strikethrough
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            issue = self.client.issue(issue_key)
            current_description = issue.fields.description or ""
            
            if strikethrough_previous and current_description:
                # Wrap old description in strikethrough
                updated_description = f"~~{current_description}~~\n\n{new_description}"
            else:
                updated_description = new_description
            
            issue.update(description=updated_description)
            return True
        except JIRAError as e:
            print(f"Error updating issue description: {e}")
            return False
    
    def add_confluence_link_comment(self, issue_key: str, confluence_url: str) -> bool:
        """
        Add a comment with Confluence page link to an issue
        
        Args:
            issue_key: Issue key
            confluence_url: Confluence page URL
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            comment = f"Linked Confluence page: {confluence_url}"
            self.client.add_comment(issue_key, comment)
            return True
        except JIRAError as e:
            print(f"Error adding Confluence link comment: {e}")
            return False
