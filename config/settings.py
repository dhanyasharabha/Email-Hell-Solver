# config/settings.py
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)

class Config:
    # API Keys
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

    # Flask Config
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-key-change-in-production')
    PORT = int(os.getenv('FLASK_PORT', 5000))

    # Email Settings
    EMAIL_CHECK_INTERVAL = int(os.getenv('EMAIL_CHECK_INTERVAL', 3600))
    MAX_EMAILS_TO_FETCH = int(os.getenv('MAX_EMAILS_TO_FETCH', 50))

    # Gmail Scopes
    GMAIL_SCOPES = [
        'https://www.googleapis.com/auth/gmail.readonly',
        'https://www.googleapis.com/auth/gmail.modify',
        'https://www.googleapis.com/auth/gmail.compose',
        'https://www.googleapis.com/auth/gmail.send'
    ]

    # Paths
    CREDENTIALS_PATH = 'config/credentials.json'
    TOKEN_PATH = 'config/token.pickle'

    # Email Categories
    URGENCY_THRESHOLDS = {
        'urgent': 7,
        'normal': 4,
        'low': 0
    }

config = Config()
