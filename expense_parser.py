import re
import json
from config import Config

class ExpenseParser:
    def __init__(self):
        # Using free regex parsing only - no AI needed
        print("💰 Expense parser initialized (FREE regex-based parsing)")
        self.currency_patterns = [
            r'₹(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'(\d+(?:,\d{3})*(?:\.\d{2})?) ?rupees?',
            r'rs\.? ?(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'inr ?(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'(\d+(?:,\d{3})*(?:\.\d{2})?)'  # Plain numbers
        ]
        
        self.categories = {
            'food': ['dinner', 'lunch', 'breakfast', 'restaurant', 'food', 'meal', 'snack', 'coffee', 'tea'],
            'transport': ['cab', 'taxi', 'uber', 'ola', 'auto', 'bus', 'train', 'metro', 'fuel', 'petrol'],
            'groceries': ['grocery', 'groceries', 'vegetables', 'fruits', 'shopping', 'market'],
            'entertainment': ['movie', 'cinema', 'game', 'party', 'club', 'bar', 'concert'],
            'utilities': ['electricity', 'water', 'gas', 'internet', 'phone', 'mobile'],
            'medical': ['doctor', 'medicine', 'hospital', 'pharmacy', 'medical'],
            'other': []
        }
    
    def extract_amount(self, text):
        """Extract amount from text"""
        text = text.lower()
        
        for pattern in self.currency_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount_str = match.group(1)
                # Remove commas and convert to float
                amount = float(amount_str.replace(',', ''))
                return amount
        
        return None
    
    def detect_category(self, text):
        """Detect expense category from text"""
        text = text.lower()
        
        for category, keywords in self.categories.items():
            for keyword in keywords:
                if keyword in text:
                    return category
        
        return 'other'
    
    def extract_people(self, text, known_contacts=None):
        """Extract people names from text using FREE regex parsing"""
        if not known_contacts:
            known_contacts = []
        
        people = []
        text_lower = text.lower()
        
        # Look for known contacts first (exact matches)
        for contact in known_contacts:
            if contact.lower() in text_lower:
                people.append(contact)
        
        # Enhanced patterns for finding names
        patterns = [
            r'with\s+([a-zA-Z][a-zA-Z\s,and]+)',
            r'split\s+(?:with|between)\s+([a-zA-Z][a-zA-Z\s,and]+)',
            r'(?:and|,)\s+([A-Z][a-zA-Z]+)',
            r'([A-Z][a-zA-Z]+)\s+(?:paid|owes|owe)',
            r'(?:me|i)\s+and\s+([a-zA-Z][a-zA-Z\s,and]+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                # Clean and split the match
                match = match.strip()
                # Split by common separators
                names = re.split(r'[,\s]+(?:and\s+)?|(?:\s+and\s+)', match)
                for name in names:
                    name = name.strip().title()
                    # Filter out common words and ensure it's a proper name
                    if (name and name not in people and len(name) > 1 and 
                        name.lower() not in ['me', 'i', 'my', 'myself', 'with', 'and', 'split', 'between']):
                        people.append(name)
        
        # If no people found, try simple word extraction after "with"
        if not people:
            simple_match = re.search(r'with\s+(\w+)', text_lower)
            if simple_match:
                name = simple_match.group(1).title()
                if len(name) > 1:
                    people.append(name)
        
        return people
    
    def detect_payer(self, text, people):
        """Detect who paid from the text"""
        text = text.lower()
        
        # Check for explicit payer mentions
        for person in people:
            if f"{person.lower()} paid" in text:
                return person
        
        # Default patterns for "I paid" or "I spent"
        if any(word in text for word in ['i paid', 'i spent', 'paid by me', 'i bought']):
            return 'You'
        
        # If no explicit payer found, assume first person mentioned or "You"
        return people[0] if people and len(people) > 0 else 'You'
    
    def parse_expense(self, text, known_contacts=None):
        """Parse expense text and extract all information"""
        result = {
            'amount': None,
            'description': text,
            'payer': 'You',
            'people': ['You'],
            'category': 'other',
            'split_type': 'equal',
            'split_details': None
        }
        
        # Extract amount
        result['amount'] = self.extract_amount(text)
        
        # Extract people
        people = self.extract_people(text, known_contacts)
        if people:
            result['people'] = people
            # Add "You" if not already included and if "I" or "me" is mentioned
            if 'You' not in people and any(word in text.lower() for word in ['i ', 'me ', 'my ', 'i paid', 'i spent']):
                result['people'].append('You')
        
        # Detect payer
        result['payer'] = self.detect_payer(text, result['people'])
        
        # Detect category
        result['category'] = self.detect_category(text)
        
        # Check for custom split (advanced feature)
        if self._has_custom_split(text):
            result['split_type'] = 'custom'
            result['split_details'] = self._parse_custom_split(text, result['people'])
        
        return result
    
    def _has_custom_split(self, text):
        """Check if text contains custom split information"""
        patterns = [
            r'\d+\s*(?:rupees?|₹)',  # Multiple amounts
            r'[a-zA-Z]+\s+\d+',     # Name followed by amount
            r'\d+\s*each',          # Specific amounts
        ]
        
        count = 0
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                count += 1
        
        return count > 1  # Multiple amount patterns suggest custom split
    
    def _parse_custom_split(self, text, people):
        """Parse custom split details"""
        # This is a simplified version - can be enhanced
        split_details = {}
        
        # Look for patterns like "Jamish 500, Warden 700"
        pattern = r'([a-zA-Z]+)\s+(\d+)'
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        for name, amount in matches:
            name = name.title()
            if name in people:
                split_details[name] = float(amount)
        
        return split_details if split_details else None