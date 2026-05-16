"""
Story Creator
Combines parsed requirements with Gherkin acceptance criteria to create JIRA stories
"""

from typing import Dict, List, Optional
from .jira_api import JIRAClient


class StoryCreator:
    """Creates JIRA stories from parsed requirements with acceptance criteria"""
    
    def __init__(self, jira_client: JIRAClient):
        """
        Initialize story creator
        
        Args:
            jira_client: Authenticated JIRA API client
        """
        self.jira_client = jira_client
    
    def create_story(
        self,
        project_key: str,
        requirement: Dict,
        issue_type: str = "Story",
        priority: str = "Medium",
        labels: Optional[List[str]] = None
    ) -> Optional[str]:
        """
        Create a JIRA story from a requirement
        
        Args:
            project_key: JIRA project key
            requirement: Parsed requirement dictionary
            issue_type: Type of issue to create
            priority: Priority level
            labels: Optional labels
            
        Returns:
            Issue key if successful, None otherwise
        """
        summary = requirement.get('title', 'Untitled Story')
        description = self._format_description(requirement)
        
        if labels is None:
            labels = []
        
        # Add auto-generated label
        labels.append('auto-generated')
        
        issue_key = self.jira_client.create_issue(
            project_key=project_key,
            summary=summary,
            description=description,
            issue_type=issue_type,
            priority=priority,
            labels=labels
        )
        
        return issue_key
    
    def _format_description(self, requirement: Dict) -> str:
        """
        Format requirement into JIRA description with acceptance criteria
        
        Args:
            requirement: Parsed requirement dictionary
            
        Returns:
            Formatted description string
        """
        description_parts = []
        
        # Add description if available
        if requirement.get('description'):
            description_parts.append(f"*Description:*\n{requirement['description']}\n")
        
        # Add acceptance criteria if available
        if requirement.get('acceptance_criteria'):
            description_parts.append("*Acceptance Criteria:*\n")
            for i, criterion in enumerate(requirement['acceptance_criteria'], 1):
                description_parts.append(f"{i}. {criterion}\n")
        
        # Add notes if available
        if requirement.get('notes'):
            description_parts.append(f"\n*Notes:*\n{requirement['notes']}\n")
        
        return ''.join(description_parts) if description_parts else "No description provided"
    
    def create_stories_batch(
        self,
        project_key: str,
        requirements: List[Dict],
        issue_type: str = "Story",
        priority: str = "Medium",
        labels: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Create multiple JIRA stories from a list of requirements
        
        Args:
            project_key: JIRA project key
            requirements: List of parsed requirement dictionaries
            issue_type: Type of issue to create
            priority: Priority level
            labels: Optional labels
            
        Returns:
            List of dictionaries with requirement and issue key
        """
        results = []
        
        for requirement in requirements:
            issue_key = self.create_story(
                project_key=project_key,
                requirement=requirement,
                issue_type=issue_type,
                priority=priority,
                labels=labels
            )
            
            results.append({
                'requirement': requirement.get('title', 'Untitled'),
                'issue_key': issue_key,
                'success': issue_key is not None
            })
        
        return results
