# src/gmail_client.py
import pickle
import os
import base64
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from config.settings import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GmailClient:
    def __init__(self):
        self.service = None
        self.authenticate()

    def authenticate(self):
        """Authenticate and create Gmail service instance"""
        creds = None

        # Token file stores the user's access and refresh tokens
        if os.path.exists(config.TOKEN_PATH):
            with open(config.TOKEN_PATH, 'rb') as token:
                creds = pickle.load(token)

        # If there are no (valid) credentials available, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                logger.info("Refreshing expired credentials...")
                creds.refresh(Request())
            else:
                logger.info("Getting new credentials...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    config.CREDENTIALS_PATH, config.GMAIL_SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials for next run
            with open(config.TOKEN_PATH, 'wb') as token:
                pickle.dump(creds, token)

        self.service = build('gmail', 'v1', credentials=creds)
        logger.info("Gmail authentication successful!")

    def fetch_emails(self, query: str = 'in:inbox', max_results: int = 50) -> List[Dict]:
        """Fetch emails based on query"""
        try:
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()

            messages = results.get('messages', [])
            emails = []

            for msg in messages:
                email_data = self.get_email_details(msg['id'])
                if email_data:
                    emails.append(email_data)

            logger.info(f"Fetched {len(emails)} emails")
            return emails

        except HttpError as error:
            logger.error(f'An error occurred: {error}')
            return []

    def get_email_details(self, msg_id: str) -> Optional[Dict]:
        """Get detailed information about a specific email"""
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=msg_id,
                format='full'
            ).execute()

            payload = message['payload']
            headers = payload.get('headers', [])

            # Extract email metadata
            email_data = {
                'id': msg_id,
                'thread_id': message['threadId'],
                'labels': message.get('labelIds', []),
                'snippet': message['snippet']
            }

            # Parse headers
            for header in headers:
                name = header['name']
                value = header['value']

                if name == 'From':
                    email_data['from'] = value
                    email_data['sender_email'] = self.extract_email_address(value)
                elif name == 'To':
                    email_data['to'] = value
                elif name == 'Subject':
                    email_data['subject'] = value
                elif name == 'Date':
                    email_data['date'] = value
                    email_data['datetime'] = self.parse_date(value)

            # Extract body
            email_data['body'] = self.extract_body(payload)

            # Check if email has attachments
            email_data['has_attachments'] = self.has_attachments(payload)

            return email_data

        except HttpError as error:
            logger.error(f'Error fetching email {msg_id}: {error}')
            return None

    def extract_body(self, payload: Dict) -> str:
        """Extract email body from payload"""
        body = ''

        def get_text_from_part(part):
            if part['mimeType'] == 'text/plain':
                data = part['body'].get('data', '')
                return base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
            elif part['mimeType'] == 'text/html':
                data = part['body'].get('data', '')
                html = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                # Basic HTML to text conversion
                import re
                text = re.sub('<[^<]+?>', '', html)
                return text
            return ''

        if 'parts' in payload:
            for part in payload['parts']:
                if 'parts' in part:  # Nested parts
                    for subpart in part['parts']:
                        body += get_text_from_part(subpart)
                else:
                    body += get_text_from_part(part)
        else:
            body = get_text_from_part(payload)

        return body.strip()

    def has_attachments(self, payload: Dict) -> bool:
        """Check if email has attachments"""
        def check_part(part):
            if part.get('filename'):
                return True
            if 'parts' in part:
                return any(check_part(p) for p in part['parts'])
            return False

        if 'parts' in payload:
            return any(check_part(part) for part in payload['parts'])
        return False

    def extract_email_address(self, from_header: str) -> str:
        """Extract email address from 'From' header"""
        import re
        match = re.search(r'<(.+?)>', from_header)
        if match:
            return match.group(1)
        return from_header

    def parse_date(self, date_str: str) -> datetime:
        """Parse email date string to datetime object"""
        from email.utils import parsedate_to_datetime
        try:
            return parsedate_to_datetime(date_str)
        except:
            return datetime.now()

    def create_draft(self, to: str, subject: str, body: str, reply_to_id: str = None) -> Dict:
        """Create a draft email"""
        try:
            message = MIMEText(body)
            message['to'] = to
            message['subject'] = subject

            if reply_to_id:
                message['In-Reply-To'] = reply_to_id
                message['References'] = reply_to_id

            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

            draft = self.service.users().drafts().create(
                userId='me',
                body={'message': {'raw': raw}}
            ).execute()

            logger.info(f"Draft created with ID: {draft['id']}")
            return draft

        except HttpError as error:
            logger.error(f'Error creating draft: {error}')
            return None

    def send_email(self, to: str, subject: str, body: str) -> Dict:
        """Send an email directly"""
        try:
            message = MIMEText(body)
            message['to'] = to
            message['subject'] = subject

            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

            sent = self.service.users().messages().send(
                userId='me',
                body={'raw': raw}
            ).execute()

            logger.info(f"Email sent with ID: {sent['id']}")
            return sent

        except HttpError as error:
            logger.error(f'Error sending email: {error}')
            return None

    def mark_as_read(self, msg_id: str):
        """Mark an email as read"""
        try:
            self.service.users().messages().modify(
                userId='me',
                id=msg_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            logger.info(f"Marked email {msg_id} as read")
        except HttpError as error:
            logger.error(f'Error marking as read: {error}')

    def add_label(self, msg_id: str, label: str):
        """Add a label to an email"""
        try:
            self.service.users().messages().modify(
                userId='me',
                id=msg_id,
                body={'addLabelIds': [label]}
            ).execute()
            logger.info(f"Added label {label} to email {msg_id}")
        except HttpError as error:
            logger.error(f'Error adding label: {error}')
