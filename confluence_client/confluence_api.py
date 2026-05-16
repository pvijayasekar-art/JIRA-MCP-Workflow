"""
Confluence API Client
Handles authentication and communication with Confluence REST API
"""

import re
import requests
from typing import Optional, Dict


class ConfluenceClient:
    """Confluence API wrapper for managing pages and content"""
    
    def __init__(self, confluence_url: str, email: str, api_token: str):
        """
        Initialize Confluence client with credentials
        
        Args:
            confluence_url: Confluence instance URL (e.g., https://domain.atlassian.net/wiki)
            email: User email for authentication
            api_token: JIRA API token (reused for Confluence)
        """
        self.confluence_url = confluence_url.rstrip('/')
        self.email = email
        self.api_token = api_token
        self.session = None
        
    def connect(self) -> bool:
        """
        Establish connection to Confluence
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            self.session = requests.Session()
            self.session.auth = (self.email, self.api_token)
            self.session.headers.update({
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            })
            
            # Test connection by getting user info
            response = self.session.get(f"{self.confluence_url}/rest/api/user/current")
            return response.status_code == 200
        except Exception as e:
            print(f"Error connecting to Confluence: {e}")
            return False
    
    def get_page_id_from_url(self, url: str) -> Optional[str]:
        """
        Extract page ID from Confluence URL
        
        Args:
            url: Confluence page URL (e.g., https://domain.atlassian.net/wiki/spaces/JIRA/pages/8585222/Requirement)
            
        Returns:
            Page ID string or None if not found
        """
        # Pattern: /pages/{page_id}/{title}
        match = re.search(r'/pages/(\d+)', url)
        if match:
            return match.group(1)
        return None
    
    def get_page_content(self, page_id: str) -> Optional[str]:
        """
        Fetch markdown content from Confluence page
        
        Args:
            page_id: Confluence page ID
            
        Returns:
            Markdown content string or None if not found
        """
        try:
            # Get page with content in storage format
            response = self.session.get(
                f"{self.confluence_url}/rest/api/content/{page_id}",
                params={'expand': 'body.storage,version,body.view'}
            )
            
            if response.status_code != 200:
                print(f"Error fetching page {page_id}: {response.status_code}")
                return None
            
            data = response.json()
            
            # Try to get view format first (more readable)
            if 'body' in data and 'view' in data['body']:
                view_content = data['body']['view']['value']
                print(f"View content length: {len(view_content)}")
                # Convert view format to markdown
                markdown = self._storage_to_markdown(view_content)
                return markdown
            
            # Fallback to storage format
            if 'body' in data and 'storage' in data['body']:
                storage_content = data['body']['storage']['value']
                print(f"Storage content length: {len(storage_content)}")
                # Convert Confluence storage format to markdown
                markdown = self._storage_to_markdown(storage_content)
                return markdown
            
            return None
            
        except Exception as e:
            print(f"Error getting page content: {e}")
            return None
    
    def create_page(self, space_key: str, title: str, content: str) -> Optional[str]:
        """
        Create new page in specified space
        
        Args:
            space_key: Confluence space key (e.g., 'JIRA')
            title: Page title
            content: Markdown content
            
        Returns:
            Page ID if successful, None otherwise
        """
        try:
            # Convert markdown to Confluence storage format
            storage_content = self._markdown_to_storage(content)
            
            page_data = {
                'type': 'page',
                'title': title,
                'space': {'key': space_key},
                'body': {
                    'storage': {
                        'value': storage_content,
                        'representation': 'storage'
                    }
                }
            }
            
            response = self.session.post(
                f"{self.confluence_url}/rest/api/content",
                json=page_data
            )
            
            if response.status_code != 200:
                print(f"Error creating page: {response.status_code} - {response.text}")
                return None
            
            data = response.json()
            return data['id']
            
        except Exception as e:
            print(f"Error creating page: {e}")
            return None
    
    def update_page(self, page_id: str, content: str) -> bool:
        """
        Update existing page content
        
        Args:
            page_id: Confluence page ID
            content: New markdown content
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Get current page to retrieve version
            response = self.session.get(
                f"{self.confluence_url}/rest/api/content/{page_id}",
                params={'expand': 'version'}
            )
            
            if response.status_code != 200:
                print(f"Error fetching page for update: {response.status_code}")
                return False
            
            data = response.json()
            current_version = data['version']['number']
            
            # Convert markdown to Confluence storage format
            storage_content = self._markdown_to_storage(content)
            
            update_data = {
                'id': page_id,
                'type': 'page',
                'title': data['title'],
                'version': {
                    'number': current_version + 1
                },
                'body': {
                    'storage': {
                        'value': storage_content,
                        'representation': 'storage'
                    }
                }
            }
            
            response = self.session.put(
                f"{self.confluence_url}/rest/api/content/{page_id}",
                json=update_data
            )
            
            return response.status_code == 200
            
        except Exception as e:
            print(f"Error updating page: {e}")
            return False
    
    def _storage_to_markdown(self, storage_content: str) -> str:
        """
        Convert Confluence storage format to markdown
        
        Args:
            storage_content: Confluence storage format HTML
            
        Returns:
            Markdown string
        """
        # Basic conversion - can be enhanced for more complex formatting
        markdown = storage_content
        
        # Convert headings
        markdown = re.sub(r'<h1[^>]*>(.*?)</h1>', r'# \1\n\n', markdown, flags=re.DOTALL)
        markdown = re.sub(r'<h2[^>]*>(.*?)</h2>', r'## \1\n\n', markdown, flags=re.DOTALL)
        markdown = re.sub(r'<h3[^>]*>(.*?)</h3>', r'### \1\n\n', markdown, flags=re.DOTALL)
        markdown = re.sub(r'<h4[^>]*>(.*?)</h4>', r'#### \1\n\n', markdown, flags=re.DOTALL)
        
        # Convert bold and italic
        markdown = re.sub(r'<strong[^>]*>(.*?)</strong>', r'**\1**', markdown, flags=re.DOTALL)
        markdown = re.sub(r'<b[^>]*>(.*?)</b>', r'**\1**', markdown, flags=re.DOTALL)
        markdown = re.sub(r'<em[^>]*>(.*?)</em>', r'*\1*', markdown, flags=re.DOTALL)
        markdown = re.sub(r'<i[^>]*>(.*?)</i>', r'*\1*', markdown, flags=re.DOTALL)
        
        # Convert links
        markdown = re.sub(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', r'[\2](\1)', markdown, flags=re.DOTALL)
        
        # Convert paragraphs - preserve text content
        markdown = re.sub(r'<p[^>]*>(.*?)</p>', r'\1\n\n', markdown, flags=re.DOTALL)
        
        # Handle line breaks
        markdown = re.sub(r'<br\s*/?>', '\n', markdown)
        markdown = re.sub(r'<br\s*/?>', '\n', markdown)
        
        # Convert divs to paragraphs
        markdown = re.sub(r'<div[^>]*>(.*?)</div>', r'\1\n\n', markdown, flags=re.DOTALL)
        
        # Convert lists
        markdown = re.sub(r'<ul[^>]*>', '\n', markdown)
        markdown = re.sub(r'</ul>', '\n', markdown)
        markdown = re.sub(r'<ol[^>]*>', '\n', markdown)
        markdown = re.sub(r'</ol>', '\n', markdown)
        markdown = re.sub(r'<li[^>]*>(.*?)</li>', r'- \1\n', markdown, flags=re.DOTALL)
        
        # Convert code blocks - only convert inline code, not block code
        markdown = re.sub(r'<code[^>]*>(.*?)</code>', r'`\1`', markdown, flags=re.DOTALL)
        # Don't convert pre blocks to markdown code blocks - they might be the main content
        markdown = re.sub(r'<pre[^>]*>(.*?)</pre>', r'\1\n\n', markdown, flags=re.DOTALL)
        markdown = re.sub(r'<pre[^>]*><code[^>]*>(.*?)</code></pre>', r'\1\n\n', markdown, flags=re.DOTALL)
        
        # Handle tables - convert to simple markdown tables
        markdown = re.sub(r'<table[^>]*>', '', markdown)
        markdown = re.sub(r'</table>', '', markdown)
        markdown = re.sub(r'<tr[^>]*>', '', markdown)
        markdown = re.sub(r'</tr>', '\n', markdown)
        markdown = re.sub(r'<td[^>]*>(.*?)</td>', r'| \1 ', markdown, flags=re.DOTALL)
        markdown = re.sub(r'<th[^>]*>(.*?)</th>', r'| \1 ', markdown, flags=re.DOTALL)
        
        # Remove remaining HTML tags but preserve content
        markdown = re.sub(r'<[^>]+>', '', markdown)
        
        # Clean up whitespace
        markdown = re.sub(r'\n\s*\n\s*\n', '\n\n', markdown)
        markdown = re.sub(r'[ \t]+', ' ', markdown)  # Collapse multiple spaces
        markdown = markdown.strip()
        
        return markdown
    
    def _markdown_to_storage(self, markdown: str) -> str:
        """
        Convert markdown to Confluence storage format
        
        Args:
            markdown: Markdown string
            
        Returns:
            Confluence storage format HTML
        """
        # Basic conversion - can be enhanced for more complex formatting
        storage = markdown
        
        # Convert headings
        storage = re.sub(r'^# (.+)$', r'<h1>\1</h1>', storage, flags=re.MULTILINE)
        storage = re.sub(r'^## (.+)$', r'<h2>\1</h2>', storage, flags=re.MULTILINE)
        storage = re.sub(r'^### (.+)$', r'<h3>\1</h3>', storage, flags=re.MULTILINE)
        
        # Convert bold and italic
        storage = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', storage)
        storage = re.sub(r'\*(.+?)\*', r'<em>\1</em>', storage)
        
        # Convert links
        storage = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', storage)
        
        # Convert code
        storage = re.sub(r'`([^`]+)`', r'<code>\1</code>', storage)
        storage = re.sub(r'```([^`]+)```', r'<pre><code>\1</code></pre>', storage, flags=re.DOTALL)
        
        # Convert lists
        storage = re.sub(r'^- (.+)$', r'<li>\1</li>', storage, flags=re.MULTILINE)
        
        # Wrap lists
        storage = re.sub(r'(<li>.*</li>\n?)+', r'<ul>\g<0></ul>', storage)
        
        # Convert paragraphs (lines not starting with special chars)
        lines = storage.split('\n')
        html_lines = []
        for line in lines:
            line = line.strip()
            if line and not line.startswith('<'):
                html_lines.append(f'<p>{line}</p>')
            else:
                html_lines.append(line)
        
        storage = '\n'.join(html_lines)
        
        return storage
