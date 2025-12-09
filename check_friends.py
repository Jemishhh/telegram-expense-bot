#!/usr/bin/env python3
"""
Check Splitwise friends list
"""

from splitwise_api import SplitwiseAPI

def check_splitwise_friends():
    print("👥 Checking Splitwise Friends\n")
    
    api = SplitwiseAPI()
    
    # Test connection
    if not api.test_connection():
        print("❌ Cannot connect to Splitwise")
        return
    
    print("✅ Connected to Splitwise")
    
    # Get current user
    user = api.get_current_user()
    if user:
        print(f"✅ Logged in as: {user.get('first_name', '')} {user.get('last_name', '')}")
    
    # Get friends
    friends = api.get_friends()
    print(f"\n👥 You have {len(friends)} friends:")
    
    if not friends:
        print("❌ No friends found in Splitwise!")
        print("\nTo add expenses with others, you need to:")
        print("1. Go to Splitwise.com")
        print("2. Add friends by email")
        print("3. They need to accept the invitation")
        return
    
    print("\nFriends list:")
    for i, friend in enumerate(friends, 1):
        first_name = friend.get('first_name', '')
        last_name = friend.get('last_name', '')
        email = friend.get('email', 'No email')
        
        print(f"{i:2d}. {first_name} {last_name} ({email})")
    
    # Test specific name lookup
    print(f"\n🔍 Testing name lookup for 'Vardhan':")
    vardhan = api.find_friend_by_name('Vardhan')
    if vardhan:
        print(f"✅ Found: {vardhan.get('first_name', '')} {vardhan.get('last_name', '')}")
    else:
        print("❌ 'Vardhan' not found in friends list")
        
        # Try variations
        variations = ['vardhan', 'Vardhan', 'VARDHAN']
        for var in variations:
            friend = api.find_friend_by_name(var)
            if friend:
                print(f"✅ Found with variation '{var}': {friend.get('first_name', '')} {friend.get('last_name', '')}")
                break
        else:
            print("❌ No variations of 'Vardhan' found")
            print("\nSuggestions:")
            print("1. Check the exact spelling in Splitwise")
            print("2. Make sure Vardhan accepted your friend request")
            print("3. Try using their full name or email")

if __name__ == "__main__":
    check_splitwise_friends()