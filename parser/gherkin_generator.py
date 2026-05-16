"""
Gherkin Acceptance Criteria Generator
Converts requirements into Given/When/Then format
"""

import re
from typing import Dict, List, Optional


class GherkinGenerator:
    """Generates Gherkin-formatted acceptance criteria from requirements"""
    
    def __init__(self):
        self.templates = {
            'user_action': {
                'given': 'the user is on the {page}',
                'when': 'the user {action}',
                'then': 'the system should {result}'
            },
            'data_entry': {
                'given': 'the user is on the {page}',
                'when': 'the user enters {data} in the {field}',
                'then': 'the system should {result}'
            },
            'navigation': {
                'given': 'the user is on the {page}',
                'when': 'the user clicks on the {element}',
                'then': 'the system should navigate to {destination}'
            },
            'validation': {
                'given': 'the user has {condition}',
                'when': 'the user attempts to {action}',
                'then': 'the system should {result}'
            }
        }
    
    def generate_from_requirement(self, requirement: Dict) -> List[str]:
        """
        Generate Gherkin acceptance criteria from a requirement
        
        Args:
            requirement: Requirement dictionary
            
        Returns:
            List of Gherkin-formatted acceptance criteria
        """
        criteria = []
        
        # If criteria already exist and are in Gherkin format, return them
        existing_criteria = requirement.get('acceptance_criteria', [])
        if existing_criteria and self._is_gherkin(existing_criteria[0]):
            return existing_criteria
        
        # Generate from description and notes
        description = requirement.get('description', '') or ''
        notes = requirement.get('notes', '') or ''
        
        # Extract key information
        actions = self._extract_actions(description + ' ' + notes)
        
        # Generate criteria for each action
        for action in actions:
            gherkin = self._generate_gherkin(action, requirement)
            if gherkin:
                criteria.append(gherkin)
        
        # If no criteria generated, create a generic one
        if not criteria and description:
            criteria.append(self._generate_generic(description))
        
        return criteria
    
    def _is_gherkin(self, text: str) -> bool:
        """
        Check if text is already in Gherkin format
        
        Args:
            text: Text to check
            
        Returns:
            True if Gherkin format detected
        """
        gherkin_keywords = ['given', 'when', 'then', 'and', 'but']
        return any(keyword in text.lower() for keyword in gherkin_keywords)
    
    def _extract_actions(self, text: str) -> List[str]:
        """
        Extract action phrases from text
        
        Args:
            text: Text to extract from
            
        Returns:
            List of action phrases
        """
        actions = []
        
        # Common action patterns
        action_patterns = [
            r'(?:should|must|will|shall)\s+(.+?)(?:\.|$)',
            r'(?:user|system)\s+(?:should|must|will|shall)\s+(.+?)(?:\.|$)',
            r'(?:when|if)\s+(.+?)(?:,|then|\.|$)'
        ]
        
        for pattern in action_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            actions.extend(matches)
        
        return actions
    
    def _generate_gherkin(self, action: str, requirement: Dict) -> Optional[str]:
        """
        Generate a single Gherkin criterion from an action
        
        Args:
            action: Action phrase
            requirement: Requirement context
            
        Returns:
            Gherkin-formatted criterion or None
        """
        # Determine template type based on action keywords
        template_type = self._determine_template_type(action)
        
        if template_type and template_type in self.templates:
            template = self.templates[template_type]
            
            # Fill in template with context
            given = template['given'].format(
                page=self._guess_page(requirement)
            )
            when = template['when'].format(
                action=action,
                data=self._guess_data(action),
                field=self._guess_field(action),
                element=self._guess_element(action)
            )
            then = template['then'].format(
                result=self._guess_result(action),
                destination=self._guess_destination(action)
            )
            
            return f"Given {given}\nWhen {when}\nThen {then}"
        
        return None
    
    def _determine_template_type(self, action: str) -> Optional[str]:
        """
        Determine which template to use based on action content
        
        Args:
            action: Action phrase
            
        Returns:
            Template type key or None
        """
        action_lower = action.lower()
        
        if 'enter' in action_lower or 'input' in action_lower or 'type' in action_lower:
            return 'data_entry'
        elif 'click' in action_lower or 'select' in action_lower or 'navigate' in action_lower:
            return 'navigation'
        elif 'validate' in action_lower or 'check' in action_lower or 'verify' in action_lower:
            return 'validation'
        else:
            return 'user_action'
    
    def _guess_page(self, requirement: Dict) -> str:
        """Guess the page name from requirement"""
        title = requirement.get('title', '').lower()
        
        if 'login' in title:
            return 'login page'
        elif 'dashboard' in title:
            return 'dashboard'
        elif 'settings' in title:
            return 'settings page'
        else:
            return 'relevant page'
    
    def _guess_data(self, action: str) -> str:
        """Guess data value from action"""
        return 'valid data'
    
    def _guess_field(self, action: str) -> str:
        """Guess field name from action"""
        action_lower = action.lower()
        
        if 'email' in action_lower:
            return 'email field'
        elif 'password' in action_lower:
            return 'password field'
        elif 'name' in action_lower:
            return 'name field'
        else:
            return 'relevant field'
    
    def _guess_element(self, action: str) -> str:
        """Guess element name from action"""
        return 'relevant button'
    
    def _guess_result(self, action: str) -> str:
        """Guess expected result from action"""
        return action.strip()
    
    def _guess_destination(self, action: str) -> str:
        """Guess destination from action"""
        return 'the expected page'
    
    def _generate_generic(self, description: str) -> str:
        """
        Generate a generic Gherkin criterion when specific one cannot be created
        
        Args:
            description: Description text
            
        Returns:
            Generic Gherkin criterion
        """
        return f"""Given the user is on the relevant page
When the user performs the required action
Then {description}"""
    
    def enhance_requirement(self, requirement: Dict) -> Dict:
        """
        Enhance a requirement with Gherkin acceptance criteria
        
        Args:
            requirement: Original requirement dictionary
            
        Returns:
            Enhanced requirement with Gherkin criteria
        """
        gherkin_criteria = self.generate_from_requirement(requirement)
        
        enhanced = requirement.copy()
        enhanced['acceptance_criteria'] = gherkin_criteria
        
        return enhanced
