import requests
import json
from config import Config

class SplitwiseAPI:
    def __init__(self):
        self.api_key = Config.SPLITWISE_API_KEY
        self.base_url = Config.SPLITWISE_BASE_URL
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def test_connection(self):
        """Test if API connection works"""
        try:
            response = requests.get(f'{self.base_url}/get_current_user', headers=self.headers)
            return response.status_code == 200
        except Exception as e:
            print(f"Splitwise connection error: {e}")
            return False
    
    def get_current_user(self):
        """Get current user info"""
        try:
            response = requests.get(f'{self.base_url}/get_current_user', headers=self.headers)
            if response.status_code == 200:
                return response.json()['user']
            return None
        except Exception as e:
            print(f"Error getting current user: {e}")
            return None
    
    def get_friends(self):
        """Get list of friends"""
        try:
            response = requests.get(f'{self.base_url}/get_friends', headers=self.headers)
            if response.status_code == 200:
                return response.json()['friends']
            return []
        except Exception as e:
            print(f"Error getting friends: {e}")
            return []
    
    def find_friend_by_name(self, name):
        """Find friend by name (case insensitive)"""
        friends = self.get_friends()
        name_lower = name.lower()
        
        for friend in friends:
            if not friend or not isinstance(friend, dict):
                continue
                
            first_name = friend.get('first_name') or ''
            last_name = friend.get('last_name') or ''
            
            # Safely convert to lowercase
            first_name_lower = first_name.lower() if first_name else ''
            last_name_lower = last_name.lower() if last_name else ''
            full_name_lower = f"{first_name_lower} {last_name_lower}".strip()
            
            if (first_name_lower == name_lower or 
                last_name_lower == name_lower or
                full_name_lower == name_lower):
                return friend
        return None
    
    def create_expense(self, amount, description, payer_id, participants, split_type='equal', split_details=None):
        """Create expense in Splitwise"""
        try:
            # Prepare users array
            users = []
            
            if split_type == 'equal':
                # Equal split
                share_amount = round(amount / len(participants), 2)
                for participant in participants:
                    user_data = {
                        'user_id': participant['id'],
                        'paid_share': str(amount) if participant['id'] == payer_id else '0.00',
                        'owed_share': str(share_amount)
                    }
                    users.append(user_data)
            else:
                # Custom split
                for participant in participants:
                    owed_amount = split_details.get(participant['name'], 0) if split_details else 0
                    user_data = {
                        'user_id': participant['id'],
                        'paid_share': str(amount) if participant['id'] == payer_id else '0.00',
                        'owed_share': str(owed_amount)
                    }
                    users.append(user_data)
            
            expense_data = {
                'cost': str(amount),
                'description': description,
                'currency_code': Config.DEFAULT_CURRENCY,
                'split_equally': True if split_type == 'equal' else False,
                'users__0__user_id': participants[0]['id'],
                'users__0__paid_share': str(amount) if participants[0]['id'] == payer_id else '0.00',
                'users__0__owed_share': str(round(amount / len(participants), 2)),
                'users__1__user_id': participants[1]['id'] if len(participants) > 1 else None,
                'users__1__paid_share': '0.00' if len(participants) > 1 and participants[1]['id'] != payer_id else ('0.00' if len(participants) <= 1 else str(amount)),
                'users__1__owed_share': str(round(amount / len(participants), 2)) if len(participants) > 1 else None
            }
            
            # Remove None values
            expense_data = {k: v for k, v in expense_data.items() if v is not None}
            
            # Use form data instead of JSON for Splitwise API
            headers_form = {
                'Authorization': f'Bearer {self.api_key}'
            }
            
            response = requests.post(
                f'{self.base_url}/create_expense',
                headers=headers_form,
                data=expense_data
            )
            
            if response.status_code == 200:
                response_data = response.json()
                print(f"Splitwise API response: {response_data}")
                
                # Check if response has expenses array
                if 'expenses' in response_data and isinstance(response_data['expenses'], list) and len(response_data['expenses']) > 0:
                    return response_data['expenses'][0]
                elif 'expense' in response_data:
                    # Some API versions return single expense object
                    return response_data['expense']
                else:
                    print(f"Unexpected response structure: {response_data}")
                    # Return a minimal expense object to prevent further errors
                    return {
                        'id': None,
                        'description': description,
                        'cost': str(amount),
                        'created_at': None
                    }
            else:
                print(f"Error creating expense: Status {response.status_code}")
                print(f"Response: {response.text}")
                return None
                
        except Exception as e:
            print(f"Error creating expense: {e}")
            return None
    
    def get_balances(self):
        """Get current balances"""
        try:
            response = requests.get(f'{self.base_url}/get_friends', headers=self.headers)
            if response.status_code == 200:
                friends = response.json()['friends']
                balances = {}
                
                for friend in friends:
                    if friend['balance']:
                        for balance in friend['balance']:
                            if balance['currency_code'] == Config.DEFAULT_CURRENCY:
                                amount = float(balance['amount'])
                                if amount != 0:
                                    balances[friend['first_name']] = amount
                
                return balances
            return {}
        except Exception as e:
            print(f"Error getting balances: {e}")
            return {}
    
    def get_expenses(self, limit=10):
        """Get recent expenses"""
        try:
            response = requests.get(
                f'{self.base_url}/get_expenses',
                headers=self.headers,
                params={'limit': limit}
            )
            if response.status_code == 200:
                return response.json()['expenses']
            return []
        except Exception as e:
            print(f"Error getting expenses: {e}")
            return []