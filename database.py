import sqlite3
import json
from datetime import datetime
from config import Config

class Database:
    def __init__(self):
        self.db_path = Config.DATABASE_PATH
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Expenses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                description TEXT NOT NULL,
                payer TEXT NOT NULL,
                participants TEXT NOT NULL,  -- JSON array
                split_type TEXT DEFAULT 'equal',
                split_details TEXT,  -- JSON for custom splits
                category TEXT,
                date_created DATETIME DEFAULT CURRENT_TIMESTAMP,
                splitwise_id INTEGER,
                user_id INTEGER NOT NULL
            )
        ''')
        
        # Budget table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                month INTEGER NOT NULL,
                year INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, month, year)
            )
        ''')
        
        # User settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id INTEGER PRIMARY KEY,
                splitwise_connected BOOLEAN DEFAULT FALSE,
                known_contacts TEXT,  -- JSON array of known names
                default_currency TEXT DEFAULT 'INR'
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_expense(self, user_id, amount, description, payer, participants, 
                   split_type='equal', split_details=None, category=None, splitwise_id=None):
        """Add expense to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO expenses (user_id, amount, description, payer, participants, 
                                split_type, split_details, category, splitwise_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, amount, description, payer, json.dumps(participants),
              split_type, json.dumps(split_details) if split_details else None,
              category, splitwise_id))
        
        expense_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return expense_id
    
    def get_recent_expenses(self, user_id, limit=10):
        """Get recent expenses for user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM expenses 
            WHERE user_id = ? 
            ORDER BY date_created DESC 
            LIMIT ?
        ''', (user_id, limit))
        
        expenses = cursor.fetchall()
        conn.close()
        return expenses
    
    def set_budget(self, user_id, amount, month=None, year=None):
        """Set monthly budget for user"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
            
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO budgets (user_id, amount, month, year)
            VALUES (?, ?, ?, ?)
        ''', (user_id, amount, month, year))
        
        conn.commit()
        conn.close()
    
    def get_budget(self, user_id, month=None, year=None):
        """Get budget for user and month"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
            
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT amount FROM budgets 
            WHERE user_id = ? AND month = ? AND year = ?
        ''', (user_id, month, year))
        
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    
    def get_monthly_spending(self, user_id, month=None, year=None):
        """Get total spending for user in a month"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
            
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT SUM(amount) FROM expenses 
            WHERE user_id = ? 
            AND strftime('%m', date_created) = ? 
            AND strftime('%Y', date_created) = ?
        ''', (user_id, f"{month:02d}", str(year)))
        
        result = cursor.fetchone()
        conn.close()
        return result[0] if result and result[0] else 0
    
    def update_user_contacts(self, user_id, contacts):
        """Update known contacts for user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_settings (user_id, known_contacts)
            VALUES (?, ?)
        ''', (user_id, json.dumps(contacts)))
        
        conn.commit()
        conn.close()
    
    def get_user_contacts(self, user_id):
        """Get known contacts for user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT known_contacts FROM user_settings WHERE user_id = ?
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result and result[0]:
            return json.loads(result[0])
        return []