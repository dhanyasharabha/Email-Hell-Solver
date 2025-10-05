#!/usr/bin/env python3
"""
Email Hell Solver - Main Application Entry Point
"""

import sys
import os
import logging
import schedule
import time
import threading
from datetime import datetime
from src.email_processor import EmailProcessor
from src.web_app import run_app
from config.settings import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('email_hell_solver.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EmailHellSolver:
    def __init__(self):
        self.processor = EmailProcessor()
        self.running = True

    def process_emails_job(self):
        """Scheduled job to process emails"""
        logger.info("Running scheduled email processing...")
        try:
            result = self.processor.process_inbox()
            logger.info(f"Processed {result['stats']['emails_processed']} emails")
            logger.info(f"Found {result['stats']['urgent_count']} urgent emails")
            logger.info(f"Created {result['stats']['replies_drafted']} draft replies")
        except Exception as e:
            logger.error(f"Error in scheduled processing: {e}")

    def run_scheduler(self):
        """Run the email processing scheduler in a separate thread"""
        # Schedule email processing
        schedule.every(config.EMAIL_CHECK_INTERVAL).seconds.do(self.process_emails_job)

        logger.info(f"Scheduler started - checking every {config.EMAIL_CHECK_INTERVAL} seconds")

        while self.running:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

    def start(self):
        """Start the application"""
        print("""
================================================
       EMAIL HELL SOLVER
   AI-Powered Email Management System
================================================
        """)

        print("Starting services...")

        # Run initial processing
        print("\n[*] Running initial email scan...")
        self.process_emails_job()

        # Start scheduler in background thread
        scheduler_thread = threading.Thread(target=self.run_scheduler)
        scheduler_thread.daemon = True
        scheduler_thread.start()
        print(f"[OK] Scheduler started (checking every {config.EMAIL_CHECK_INTERVAL} seconds)")

        # Start web interface
        print(f"\n[*] Starting web interface on port {config.PORT}...")
        print(f"[*] Open http://localhost:{config.PORT} in your browser\n")

        try:
            run_app()
        except KeyboardInterrupt:
            print("\n\nShutting down...")
            self.running = False
            sys.exit(0)

def main():
    """Main entry point"""
    # Check for required files
    if not os.path.exists('config/credentials.json'):
        print("[ERROR] credentials.json not found in config/ directory")
        print("Please follow the setup instructions to get Gmail API credentials")
        print("Visit: https://console.cloud.google.com/")
        sys.exit(1)

    if not config.GEMINI_API_KEY:
        print("[ERROR] GEMINI_API_KEY not found in .env file")
        print("Please add your Gemini API key to the .env file")
        sys.exit(1)

    # Start the application
    app = EmailHellSolver()
    app.start()

if __name__ == "__main__":
    main()
