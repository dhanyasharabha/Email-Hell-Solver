# test_setup.py
"""
Test script to verify all components are working
"""

import os
import sys
from dotenv import load_dotenv

def test_imports():
    """Test all required imports"""
    print("Testing imports...")
    try:
        import google.auth
        print("[OK] Google Auth")

        import googleapiclient
        print("[OK] Google API Client")

        import google.generativeai
        print("[OK] Google Generative AI")

        import flask
        print("[OK] Flask")

        print("\n[OK] All imports successful!")
        return True
    except ImportError as e:
        print(f"[ERROR] Import error: {e}")
        return False

def test_env():
    """Test environment variables"""
    print("\nTesting environment variables...")
    load_dotenv()

    gemini_key = os.getenv('GEMINI_API_KEY')
    if gemini_key:
        print(f"[OK] GEMINI_API_KEY found (length: {len(gemini_key)})")
    else:
        print("[ERROR] GEMINI_API_KEY not found")
        return False

    return True

def test_credentials():
    """Test Gmail credentials file"""
    print("\nTesting credentials...")

    if os.path.exists('config/credentials.json'):
        print("[OK] credentials.json found")
        return True
    else:
        print("[ERROR] credentials.json not found in config/ directory")
        print("   You need to download this from Google Cloud Console")
        return False

def test_structure():
    """Test project structure"""
    print("\nTesting project structure...")

    required_dirs = ['src', 'config', 'templates', 'static', 'data']
    required_files = [
        'requirements.txt',
        'main.py',
        'src/__init__.py',
        'src/gmail_client.py',
        'src/email_analyzer.py',
        'src/email_processor.py',
        'src/web_app.py',
        'config/__init__.py',
        'config/settings.py',
        'templates/dashboard.html'
    ]

    all_exist = True

    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"[OK] Directory: {directory}")
        else:
            print(f"[ERROR] Missing directory: {directory}")
            all_exist = False

    for file in required_files:
        if os.path.exists(file):
            print(f"[OK] File: {file}")
        else:
            print(f"[ERROR] Missing file: {file}")
            all_exist = False

    return all_exist

def main():
    print("=" * 50)
    print("EMAIL HELL SOLVER - SETUP TEST")
    print("=" * 50)

    all_good = True

    if not test_structure():
        all_good = False

    if not test_imports():
        all_good = False
        print("\nTo install dependencies, run:")
        print("  pip install -r requirements.txt")

    if not test_env():
        all_good = False
        print("\nMake sure to create a .env file with your API keys")

    if not test_credentials():
        all_good = False
        print("\nFollow Phase 2 instructions to get Gmail credentials")

    print("\n" + "=" * 50)
    if all_good:
        print("[OK] All tests passed! Ready to run the application.")
        print("\nRun: python main.py")
    else:
        print("[ERROR] Some tests failed. Please fix the issues above.")

    return all_good

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
