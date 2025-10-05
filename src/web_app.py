# src/web_app.py
from flask import Flask, render_template, jsonify, request, session
from flask_cors import CORS
import json
from datetime import datetime
from src.email_processor import EmailProcessor
from config.settings import config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__,
           template_folder='../templates',
           static_folder='../static')
app.secret_key = config.SECRET_KEY
CORS(app)

# Initialize processor
processor = EmailProcessor()

@app.route('/')
def index():
    """Main dashboard"""
    return render_template('dashboard.html')

@app.route('/api/process', methods=['POST'])
def process_emails():
    """Process inbox emails"""
    try:
        days_back = request.json.get('days_back', 7)
        result = processor.process_inbox(days_back)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error processing emails: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get processing statistics"""
    return jsonify(processor.processing_stats)

@app.route('/api/email/<email_id>', methods=['GET'])
def get_email(email_id):
    """Get specific email details"""
    try:
        email = processor.get_email_details_with_analysis(email_id)
        return jsonify(email)
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/generate-reply', methods=['POST'])
def generate_reply():
    """Generate a reply for an email"""
    try:
        email_data = request.json
        reply = processor.analyzer.generate_reply(
            email_data,
            tone=request.json.get('tone', 'professional'),
            context=request.json.get('context', '')
        )
        return jsonify({
            'status': 'success',
            'reply': reply
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/create-draft', methods=['POST'])
def create_draft():
    """Create a draft email"""
    try:
        draft = processor.gmail.create_draft(
            to=request.json['to'],
            subject=request.json['subject'],
            body=request.json['body']
        )
        return jsonify({
            'status': 'success',
            'draft_id': draft['id']
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/send-email', methods=['POST'])
def send_email():
    """Send an email directly"""
    try:
        sent = processor.gmail.send_email(
            to=request.json['to'],
            subject=request.json['subject'],
            body=request.json['body']
        )
        return jsonify({
            'status': 'success',
            'message': 'Email sent successfully!',
            'email_id': sent['id'] if sent else None
        })
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/account-info', methods=['GET'])
def get_account_info():
    """Get current Gmail account information"""
    try:
        # Get user profile from Gmail API
        profile = processor.gmail.service.users().getProfile(userId='me').execute()
        return jsonify({
            'status': 'success',
            'email': profile.get('emailAddress', 'Unknown')
        })
    except Exception as e:
        logger.error(f"Error getting account info: {e}")
        return jsonify({
            'status': 'error',
            'email': 'Not connected',
            'message': str(e)
        })

@app.route('/api/change-account', methods=['POST'])
def change_account():
    """Change Gmail account by removing stored token"""
    try:
        import os
        # Remove the token file to force re-authentication
        if os.path.exists(config.TOKEN_PATH):
            os.remove(config.TOKEN_PATH)
            logger.info("Token file removed. User needs to restart app for re-authentication.")
            return jsonify({
                'status': 'success',
                'message': 'Token removed. Please restart the application to login with a different account.'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'No token file found'
            })
    except Exception as e:
        logger.error(f"Error changing account: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

def run_app():
    app.run(debug=True, port=config.PORT)
