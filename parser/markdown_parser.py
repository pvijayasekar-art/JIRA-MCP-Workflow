"""
Markdown Requirements Parser
Parses Markdown documents to extract user stories and requirements
"""

import re
from typing import Dict, List, Optional


class MarkdownParser:
    """Parses Markdown documents to extract requirements"""
    
    def __init__(self):
        self.patterns = {
            'header': re.compile(r'^(#{1,6})\s+(.+)$', re.MULTILINE),
            'bullet': re.compile(r'^[\s]*[-*+]\s+(.+)$', re.MULTILINE),
            'numbered': re.compile(r'^[\s]*\d+\.\s+(.+)$', re.MULTILINE),
            'code_block': re.compile(r'```[\s\S]*?```'),
            'horizontal_rule': re.compile(r'^[-*_]{3,}$', re.MULTILINE)
        }
    
    def parse_file(self, file_path: str) -> List[Dict]:
        """
        Parse a Markdown file and extract requirements
        
        Args:
            file_path: Path to Markdown file
            
        Returns:
            List of requirement dictionaries
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return self.parse_content(content)
    
    def parse_content(self, content: str) -> List[Dict]:
        """
        Parse Markdown content and extract requirements
        
        Args:
            content: Markdown content string
            
        Returns:
            List of requirement dictionaries
        """
        requirements = []
        
        # Remove code blocks to avoid parsing them
        content = self.patterns['code_block'].sub('', content)
        
        # Split by horizontal rules or major headers
        sections = self._split_sections(content)
        
        for section in sections:
            requirement = self._parse_section(section)
            if requirement:
                requirements.append(requirement)
        
        return requirements
    
    def _split_sections(self, content: str) -> List[str]:
        """
        Split content into sections based on headers or horizontal rules
        
        Args:
            content: Markdown content
            
        Returns:
            List of section strings
        """
        # Split by horizontal rules
        sections = self.patterns['horizontal_rule'].split(content)
        
        # Further split by major headers (h1, h2)
        final_sections = []
        for section in sections:
            # Split by ## headers
            subsections = re.split(r'\n##\s+', section)
            final_sections.extend(subsections)
        
        return [s.strip() for s in final_sections if s.strip()]
    
    def _parse_section(self, section: str) -> Optional[Dict]:
        """
        Parse a single section into a requirement dictionary
        
        Args:
            section: Section content
            
        Returns:
            Requirement dictionary or None if invalid
        """
        lines = section.split('\n')
        
        # Extract title from first header or first line
        title = self._extract_title(lines)
        if not title:
            return None
        
        # Extract description
        description = self._extract_description(lines)
        
        # Extract bullet points as acceptance criteria or notes
        bullet_points = self._extract_bullet_points(lines)
        
        # Separate acceptance criteria from notes
        acceptance_criteria = []
        notes = []
        
        for point in bullet_points:
            if any(keyword in point.lower() for keyword in ['given', 'when', 'then', 'should', 'must']):
                acceptance_criteria.append(point)
            else:
                notes.append(point)
        
        return {
            'title': title,
            'description': description,
            'acceptance_criteria': acceptance_criteria,
            'notes': '\n'.join(notes) if notes else None
        }
    
    def _extract_title(self, lines: List[str]) -> Optional[str]:
        """
        Extract title from section lines
        
        Args:
            lines: Section lines
            
        Returns:
            Title string or None
        """
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check for header
            header_match = self.patterns['header'].match(line)
            if header_match:
                return header_match.group(2).strip()
            
            # Use first non-empty line as title
            return line
        
        return None
    
    def _extract_description(self, lines: List[str]) -> Optional[str]:
        """
        Extract description from section lines
        
        Args:
            lines: Section lines
            
        Returns:
            Description string or None
        """
        description_lines = []
        in_description = False
        
        for line in lines:
            line = line.strip()
            
            # Skip headers and empty lines
            if self.patterns['header'].match(line) or not line:
                continue
            
            # Skip bullet points (they're criteria/notes)
            if self.patterns['bullet'].match(line) or self.patterns['numbered'].match(line):
                if in_description:
                    break
                continue
            
            in_description = True
            description_lines.append(line)
        
        return '\n'.join(description_lines) if description_lines else None
    
    def _extract_bullet_points(self, lines: List[str]) -> List[str]:
        """
        Extract bullet points from section lines
        
        Args:
            lines: Section lines
            
        Returns:
            List of bullet point strings
        """
        bullet_points = []
        
        for line in lines:
            bullet_match = self.patterns['bullet'].match(line)
            numbered_match = self.patterns['numbered'].match(line)
            
            if bullet_match:
                bullet_points.append(bullet_match.group(1).strip())
            elif numbered_match:
                bullet_points.append(numbered_match.group(1).strip())
        
        return bullet_points
