"""
Data extraction utilities for Multi-Agent Architecture template.
"""

import re
from typing import Dict, Any, List, Optional


class DataExtractor:
    """Extract structured data from unstructured text."""
    
    def __init__(self):
        # Common extraction patterns
        self.patterns = {
            'name': [
                r"I'm\s+(\w+)",
                r"I am\s+(\w+)", 
                r"name\s+is\s+(\w+)",
                r"this\s+is\s+(\w+)",
                r"Hello,?\s+(?:I'm|I am|my name is)?\s*(\w+)"
            ],
            'company': [
                r"(?:at|from|with|for|work(?:ing)? (?:at|for))\s+([A-Z][A-Za-z\s&.-]+)",
                r"([A-Z][A-Za-z\s&.-]+)\s+(?:Company|Corporation|Inc|LLC|Corp|Ltd|Co\.)"
            ],
            'email': [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            ],
            'phone': [
                r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',
                r'\b\(\d{3}\)\s*\d{3}[-.\s]?\d{4}\b',
                r'\b\+?1?[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'
            ],
            'url': [
                r'https?://[^\s<>"\']+',
                r'www\.[^\s<>"\']+\.[a-z]{2,}'
            ],
            'currency': [
                r'\$[\d,]+(?:\.\d{2})?',
                r'[\d,]+\s*(?:dollars?|USD)',
                r'[\d,]+\s*(?:budget|cost|price)'
            ]
        }
    
    def extract_field(self, text: str, field_type: str) -> Optional[str]:
        """
        Extract a specific field from text.
        
        Args:
            text: Input text to search
            field_type: Type of field to extract (name, email, phone, etc.)
            
        Returns:
            Extracted value or None if not found
        """
        if field_type not in self.patterns:
            return None
        
        for pattern in self.patterns[field_type]:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1) if match.groups() else match.group(0)
        
        return None
    
    def extract_all_fields(self, text: str, field_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Extract multiple fields from text.
        
        Args:
            text: Input text to search
            field_types: Optional list of specific field types to extract
            
        Returns:
            Dictionary of extracted fields
        """
        if field_types is None:
            field_types = list(self.patterns.keys())
        
        extracted = {}
        for field_type in field_types:
            value = self.extract_field(text, field_type)
            if value:
                extracted[field_type] = value.strip()
        
        return extracted
    
    def extract_contact_info(self, text: str) -> Dict[str, str]:
        """
        Extract common contact information from text.
        
        Args:
            text: Input text to search
            
        Returns:
            Dictionary with contact information
        """
        contact_info = {
            'name': '',
            'email': '',
            'phone': '',
            'company': ''
        }
        
        # Extract each field
        for field in contact_info.keys():
            value = self.extract_field(text, field)
            if value:
                contact_info[field] = value
        
        return contact_info
    
    def extract_business_info(self, text: str) -> Dict[str, Any]:
        """
        Extract business-related information from text.
        
        Args:
            text: Input text to search
            
        Returns:
            Dictionary with business information
        """
        business_info = {}
        
        # Employee count patterns
        employee_patterns = [
            r'(\d+)\s*(?:employees?|staff|people|team members?)',
            r'team\s+of\s+(\d+)',
            r'(\d+)\s*person\s+(?:company|team|organization)'
        ]
        
        for pattern in employee_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                business_info['employee_count'] = int(match.group(1))
                break
        
        # Budget patterns
        budget_patterns = [
            r'\$?([\d,]+)(?:\.\d{2})?\s*(?:budget|annually|per year)',
            r'budget\s+(?:of\s+|is\s+)?\$?([\d,]+)',
            r'\$?([\d,]+)\s*(?:thousand|k|million|m)'
        ]
        
        for pattern in budget_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                budget_str = match.group(1).replace(',', '')
                try:
                    budget = int(budget_str)
                    # Handle k/thousand and m/million
                    if 'thousand' in text.lower() or 'k' in match.group(0).lower():
                        budget *= 1000
                    elif 'million' in text.lower() or 'm' in match.group(0).lower():
                        budget *= 1000000
                    business_info['budget'] = budget
                    break
                except ValueError:
                    continue
        
        # Industry/sector
        industry_keywords = [
            'marketing', 'software', 'technology', 'healthcare', 'finance',
            'manufacturing', 'retail', 'education', 'consulting', 'agency'
        ]
        
        for keyword in industry_keywords:
            if keyword in text.lower():
                business_info['industry'] = keyword.title()
                break
        
        return business_info
    
    def add_custom_pattern(self, field_type: str, pattern: str):
        """
        Add a custom extraction pattern.
        
        Args:
            field_type: Type of field for the pattern
            pattern: Regular expression pattern
        """
        if field_type not in self.patterns:
            self.patterns[field_type] = []
        self.patterns[field_type].append(pattern)
    
    def extract_custom_field(self, text: str, pattern: str, flags: int = re.IGNORECASE) -> Optional[str]:
        """
        Extract data using a custom pattern.
        
        Args:
            text: Input text to search
            pattern: Regular expression pattern
            flags: Regex flags
            
        Returns:
            Extracted value or None if not found
        """
        match = re.search(pattern, text, flags)
        if match:
            return match.group(1) if match.groups() else match.group(0)
        return None


class ConversationAnalyzer:
    """Analyze conversation content for insights and classification."""
    
    def __init__(self):
        self.intent_keywords = {
            'inquiry': ['question', 'ask', 'wondering', 'curious', 'want to know'],
            'request': ['need', 'want', 'require', 'looking for', 'help with'],
            'complaint': ['problem', 'issue', 'wrong', 'error', 'not working'],
            'compliment': ['great', 'excellent', 'amazing', 'wonderful', 'fantastic'],
            'urgent': ['urgent', 'asap', 'immediately', 'emergency', 'critical']
        }
    
    def analyze_intent(self, text: str) -> Dict[str, Any]:
        """
        Analyze the intent of a message.
        
        Args:
            text: Message text to analyze
            
        Returns:
            Dictionary with intent analysis
        """
        text_lower = text.lower()
        detected_intents = []
        
        for intent, keywords in self.intent_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    detected_intents.append(intent)
                    break
        
        return {
            'primary_intent': detected_intents[0] if detected_intents else 'general',
            'all_intents': detected_intents,
            'confidence': len(detected_intents) / len(self.intent_keywords)
        }
    
    def analyze_sentiment(self, text: str) -> str:
        """
        Simple sentiment analysis.
        
        Args:
            text: Text to analyze
            
        Returns:
            Sentiment classification (positive/negative/neutral)
        """
        positive_words = ['good', 'great', 'excellent', 'happy', 'pleased', 'satisfied']
        negative_words = ['bad', 'terrible', 'awful', 'unhappy', 'frustrated', 'disappointed']
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    def extract_topics(self, text: str) -> List[str]:
        """
        Extract main topics from text.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of detected topics
        """
        # Simple keyword-based topic extraction
        topic_keywords = {
            'software': ['software', 'application', 'app', 'system', 'platform'],
            'project_management': ['project', 'management', 'planning', 'workflow'],
            'customer_service': ['customer', 'service', 'support', 'help'],
            'sales': ['sales', 'selling', 'revenue', 'deals', 'leads'],
            'marketing': ['marketing', 'advertising', 'promotion', 'campaign'],
            'technology': ['technology', 'tech', 'AI', 'automation', 'digital']
        }
        
        text_lower = text.lower()
        detected_topics = []
        
        for topic, keywords in topic_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    detected_topics.append(topic)
                    break
        
        return detected_topics


# Global instances
data_extractor = DataExtractor()
conversation_analyzer = ConversationAnalyzer()
