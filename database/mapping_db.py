"""
Mapping Database
SQLite database for storing Confluence Page ID to JIRA ticket mappings
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional


class MappingDatabase:
    """Manages SQLite database for Confluence-JIRA mappings"""
    
    def __init__(self, db_path: str = None):
        """
        Initialize mapping database
        
        Args:
            db_path: Path to SQLite database file (default: jira_confluence_mapping.db in project root)
        """
        if db_path is None:
            # Default to project root
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(project_root, 'jira_confluence_mapping.db')
        
        self.db_path = db_path
        self.initialize()
    
    def initialize(self) -> bool:
        """
        Create database with schema if it doesn't exist
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS mappings (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        page_id TEXT UNIQUE NOT NULL,
                        jira_key TEXT UNIQUE NOT NULL,
                        confluence_url TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.commit()
            return True
        except Exception as e:
            print(f"Error initializing database: {e}")
            return False
    
    def save_mapping(self, page_id: str, jira_key: str, confluence_url: str) -> bool:
        """
        Store new mapping
        
        Args:
            page_id: Confluence page ID
            jira_key: JIRA ticket key
            confluence_url: Full Confluence page URL
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO mappings (page_id, jira_key, confluence_url, created_at, updated_at)
                    VALUES (?, ?, ?, COALESCE((SELECT created_at FROM mappings WHERE page_id = ?), CURRENT_TIMESTAMP), CURRENT_TIMESTAMP)
                ''', (page_id, jira_key, confluence_url, page_id))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error saving mapping: {e}")
            return False
    
    def get_jira_key(self, page_id: str) -> Optional[str]:
        """
        Retrieve JIRA ticket for a Confluence page
        
        Args:
            page_id: Confluence page ID
            
        Returns:
            JIRA ticket key or None if not found
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT jira_key FROM mappings WHERE page_id = ?', (page_id,))
                result = cursor.fetchone()
                return result[0] if result else None
        except Exception as e:
            print(f"Error getting JIRA key: {e}")
            return None
    
    def get_page_id(self, jira_key: str) -> Optional[str]:
        """
        Retrieve Confluence page for a JIRA ticket
        
        Args:
            jira_key: JIRA ticket key
            
        Returns:
            Confluence page ID or None if not found
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT page_id FROM mappings WHERE jira_key = ?', (jira_key,))
                result = cursor.fetchone()
                return result[0] if result else None
        except Exception as e:
            print(f"Error getting page ID: {e}")
            return None
    
    def get_confluence_url(self, jira_key: str) -> Optional[str]:
        """
        Retrieve Confluence URL for a JIRA ticket
        
        Args:
            jira_key: JIRA ticket key
            
        Returns:
            Confluence URL or None if not found
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT confluence_url FROM mappings WHERE jira_key = ?', (jira_key,))
                result = cursor.fetchone()
                return result[0] if result else None
        except Exception as e:
            print(f"Error getting Confluence URL: {e}")
            return None
    
    def update_mapping_timestamp(self, page_id: str) -> bool:
        """
        Update last modified timestamp for a mapping
        
        Args:
            page_id: Confluence page ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('UPDATE mappings SET updated_at = CURRENT_TIMESTAMP WHERE page_id = ?', (page_id,))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error updating mapping timestamp: {e}")
            return False
    
    def get_all_mappings(self) -> list:
        """
        Retrieve all mappings
        
        Returns:
            List of mapping dictionaries
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT page_id, jira_key, confluence_url, created_at, updated_at FROM mappings')
                results = cursor.fetchall()
                return [
                    {
                        'page_id': row[0],
                        'jira_key': row[1],
                        'confluence_url': row[2],
                        'created_at': row[3],
                        'updated_at': row[4]
                    }
                    for row in results
                ]
        except Exception as e:
            print(f"Error getting all mappings: {e}")
            return []
    
    def delete_mapping(self, page_id: str) -> bool:
        """
        Delete a mapping by page ID
        
        Args:
            page_id: Confluence page ID
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM mappings WHERE page_id = ?', (page_id,))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting mapping: {e}")
            return False
