# src/email_processor.py
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import logging
from src.gmail_client import GmailClient
from src.email_analyzer import EmailAnalyzer
from config.settings import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailProcessor:
    def __init__(self):
        self.gmail = GmailClient()
        self.analyzer = EmailAnalyzer()
        self.processing_stats = {
            'last_run': None,
            'emails_processed': 0,
            'urgent_count': 0,
            'replies_drafted': 0
        }

    def process_inbox(self, days_back: int = 7) -> Dict:
        """Main processing pipeline"""
        logger.info("Starting inbox processing...")

        # Build query for recent emails (both read and unread)
        date_filter = (datetime.now() - timedelta(days=days_back)).strftime('%Y/%m/%d')
        query = f'after:{date_filter} in:inbox'

        # Fetch emails
        emails = self.gmail.fetch_emails(query, config.MAX_EMAILS_TO_FETCH)
        logger.info(f"Fetched {len(emails)} emails")

        if not emails:
            return {
                'status': 'success',
                'message': 'No new emails to process',
                'stats': self.processing_stats
            }

        # Analyze emails and merge with original email data
        analyzed_emails = []
        for i, email in enumerate(emails):
            analysis = self.analyzer.analyze_email(email)
            # Merge original email data with analysis
            merged_email = {**email, **analysis}
            # Add suggested actions
            merged_email['suggested_actions'] = self.analyzer.suggest_quick_actions(analysis)
            analyzed_emails.append(merged_email)
            logger.info(f"Analyzed email {i+1}/{len(emails)}: {email.get('subject', 'No Subject')}")

        # Categorize by urgency
        categorized = self.categorize_by_urgency(analyzed_emails)

        # Generate replies for urgent emails
        drafts_created = self.create_drafts_for_urgent(categorized['urgent'])

        # Update stats
        self.update_stats(len(emails), categorized, drafts_created)

        # Prepare summary
        summary = self.generate_summary(categorized)

        return {
            'status': 'success',
            'summary': summary,
            'categorized': categorized,
            'stats': self.processing_stats
        }

    def categorize_by_urgency(self, emails: List[Dict]) -> Dict:
        """Categorize emails by urgency level"""
        categorized = {
            'urgent': [],
            'normal': [],
            'low': []
        }

        for email in emails:
            urgency = email.get('urgency_score', 5)

            if urgency >= config.URGENCY_THRESHOLDS['urgent']:
                categorized['urgent'].append(email)
            elif urgency >= config.URGENCY_THRESHOLDS['normal']:
                categorized['normal'].append(email)
            else:
                categorized['low'].append(email)

        # Sort each category by urgency score (descending)
        for category in categorized:
            categorized[category].sort(
                key=lambda x: x.get('urgency_score', 0),
                reverse=True
            )

        return categorized

    def create_drafts_for_urgent(self, urgent_emails: List[Dict]) -> int:
        """Create draft replies for urgent emails requiring response"""
        drafts_created = 0

        for email in urgent_emails:
            if email.get('action_needed') in ['reply_required', 'action_item']:
                # Generate reply
                reply_text = self.analyzer.generate_reply(
                    email,
                    tone="professional",
                    context="This is an urgent email requiring immediate attention"
                )

                # Extract email address for reply
                to_email = email.get('from', '')
                if '<' in to_email:
                    import re
                    match = re.search(r'<(.+?)>', to_email)
                    if match:
                        to_email = match.group(1)

                # Create draft
                subject = f"Re: {email.get('original_subject', 'Your email')}"
                draft = self.gmail.create_draft(
                    to=to_email,
                    subject=subject,
                    body=reply_text,
                    reply_to_id=email.get('email_id')
                )

                if draft:
                    drafts_created += 1
                    email['draft_created'] = True  # Mark email as having draft created
                    logger.info(f"Draft created for: {subject}")

        return drafts_created

    def generate_summary(self, categorized: Dict) -> Dict:
        """Generate a summary of processed emails"""
        summary = {
            'timestamp': datetime.now().isoformat(),
            'total_processed': sum(len(emails) for emails in categorized.values()),
            'breakdown': {
                'urgent': len(categorized['urgent']),
                'normal': len(categorized['normal']),
                'low': len(categorized['low'])
            },
            'top_urgent': [],
            'categories': {},
            'action_items': []
        }

        # Add top 3 urgent emails
        for email in categorized['urgent'][:3]:
            summary['top_urgent'].append({
                'from': email.get('from', 'Unknown'),
                'subject': email.get('original_subject', 'No Subject'),
                'summary': email.get('summary', ''),
                'urgency': email.get('urgency_score', 0),
                'action': email.get('action_needed', 'none')
            })

        # Count by category
        for emails in categorized.values():
            for email in emails:
                category = email.get('category', 'uncategorized')
                summary['categories'][category] = summary['categories'].get(category, 0) + 1

        # Collect action items
        for email in categorized['urgent'] + categorized['normal']:
            if email.get('action_needed') != 'none':
                actions = self.analyzer.suggest_quick_actions(email)
                if actions:
                    summary['action_items'].append({
                        'email_subject': email.get('original_subject', ''),
                        'actions': actions
                    })

        return summary

    def update_stats(self, total_emails: int, categorized: Dict, drafts: int):
        """Update processing statistics"""
        self.processing_stats['last_run'] = datetime.now().isoformat()
        self.processing_stats['emails_processed'] = total_emails
        self.processing_stats['urgent_count'] = len(categorized['urgent'])
        self.processing_stats['normal_count'] = len(categorized['normal'])
        self.processing_stats['low_count'] = len(categorized['low'])
        self.processing_stats['replies_drafted'] = drafts

    def get_email_details_with_analysis(self, email_id: str) -> Dict:
        """Get detailed email information with analysis"""
        email = self.gmail.get_email_details(email_id)
        if email:
            analysis = self.analyzer.analyze_email(email)
            email['analysis'] = analysis
            email['suggested_actions'] = self.analyzer.suggest_quick_actions(analysis)
        return email

    def mark_processed_as_read(self, emails: List[Dict]):
        """Mark all processed emails as read"""
        for email in emails:
            self.gmail.mark_as_read(email['email_id'])
