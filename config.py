import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram Bot
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    
    # Splitwise API
    SPLITWISE_API_KEY = os.getenv('SPLITWISE_API_KEY')
    SPLITWISE_BASE_URL = os.getenv('SPLITWISE_BASE_URL', 'https://secure.splitwise.com/api/v3.0')
    
    # Google Gemini API
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # Database
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'expenses.db')
    
    # Currency
    DEFAULT_CURRENCY = 'INR'
    CURRENCY_SYMBOL = '₹'
    
    # Budget alerts
    BUDGET_ALERT_THRESHOLDS = [50, 80, 100]  # Percentage thresholds