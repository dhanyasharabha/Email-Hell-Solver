# src/email_analyzer.py
import google.generativeai as genai
import json
import re
from typing import List, Dict, Any
from datetime import datetime
import logging
from config.settings import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailAnalyzer:
    def __init__(self):
        genai.configure(api_key=config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-pro')

        # Define analysis prompts
        self.analysis_prompt_template = """
        Analyze the following email and provide a JSON response with these fields:
        - urgency_score: integer 1-10 (10 being most urgent)
          * 9-10: Critical/Emergency - immediate action required, deadlines today, urgent requests from bosses/clients
          * 7-8: High priority - important work emails, time-sensitive matters, action required soon
          * 5-6: Medium priority - normal work emails, informational with some action needed
          * 3-4: Low priority - newsletters, promotional emails, FYI messages
          * 1-2: Very low - spam, automated notifications, social media updates
        - category: one of [work, personal, promotional, newsletter, spam, financial, important]
        - action_needed: one of [reply_required, action_item, fyi, none, schedule_meeting]
        - sentiment: one of [positive, neutral, negative, urgent]
        - summary: one-line summary of the email
        - key_points: list of 2-3 key points
        - deadline_mentioned: boolean
        - deadline_date: date string if deadline mentioned, null otherwise
        - people_mentioned: list of names/emails mentioned
        - requires_attachment: boolean if reply might need attachment

        IMPORTANT: Be aggressive with urgency scoring. If an email:
        - Has words like "urgent", "ASAP", "immediate", "critical" → score 8-10
        - Comes from a boss, manager, or important client → score 7-9
        - Has a deadline within 24-48 hours → score 8-10
        - Requires a reply or action → minimum score 6
        - Is from a real person asking for help/info → minimum score 5

        Email to analyze:
        From: {from_email}
        Subject: {subject}
        Date: {date}
        Body: {body}

        Respond ONLY with valid JSON, no additional text.
        """

        self.reply_prompt_template = """
        Write a professional email reply based on this context:

        Original Email:
        From: {from_email}
        Subject: {subject}
        Body: {body}

        Reply Instructions:
        - Tone: {tone}
        - Key points to address: {key_points}
        - Additional context: {context}

        Generate a complete email reply that is:
        1. Professional and appropriate
        2. Concise but thorough
        3. Addresses all key points
        4. Maintains the requested tone

        Format the response as plain text email body only, no subject line.
        """

    def analyze_email(self, email: Dict) -> Dict:
        """Analyze a single email using Gemini"""
        try:
            prompt = self.analysis_prompt_template.format(
                from_email=email.get('from', 'Unknown'),
                subject=email.get('subject', 'No Subject'),
                date=email.get('date', ''),
                body=email.get('body', '')[:2000]  # Limit body length
            )

            response = self.model.generate_content(prompt)

            # Parse JSON response
            json_str = response.text
            # Clean up response if needed
            json_str = re.sub(r'^```json\n?', '', json_str)
            json_str = re.sub(r'\n?```$', '', json_str)

            analysis = json.loads(json_str)

            # Add email ID to analysis
            analysis['email_id'] = email['id']
            analysis['original_subject'] = email.get('subject', '')
            analysis['from'] = email.get('from', '')

            return analysis

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response: {e}")
            return self._default_analysis(email)
        except Exception as e:
            logger.error(f"Error analyzing email: {e}")
            return self._default_analysis(email)

    def _default_analysis(self, email: Dict) -> Dict:
        """Return default analysis if Gemini fails"""
        return {
            'email_id': email['id'],
            'urgency_score': 5,
            'category': 'uncategorized',
            'action_needed': 'fyi',
            'sentiment': 'neutral',
            'summary': email.get('snippet', 'No summary available'),
            'key_points': [],
            'deadline_mentioned': False,
            'deadline_date': None,
            'people_mentioned': [],
            'requires_attachment': False,
            'original_subject': email.get('subject', ''),
            'from': email.get('from', '')
        }

    def batch_analyze(self, emails: List[Dict]) -> List[Dict]:
        """Analyze multiple emails"""
        analyzed_emails = []

        for email in emails:
            logger.info(f"Analyzing email: {email.get('subject', 'No Subject')}")
            analysis = self.analyze_email(email)
            analyzed_emails.append(analysis)

        return analyzed_emails

    def generate_reply(self, email: Dict, tone: str = "professional",
                      key_points: List[str] = None, context: str = "") -> str:
        """Generate a reply for an email"""
        try:
            if key_points is None:
                key_points = ["Acknowledge receipt", "Address main question", "Provide next steps"]

            prompt = self.reply_prompt_template.format(
                from_email=email.get('from', 'Unknown'),
                subject=email.get('subject', 'No Subject'),
                body=email.get('body', '')[:2000],
                tone=tone,
                key_points=", ".join(key_points),
                context=context
            )

            response = self.model.generate_content(prompt)
            return response.text.strip()

        except Exception as e:
            logger.error(f"Error generating reply: {e}")
            return self._default_reply(email)

    def _default_reply(self, email: Dict) -> str:
        """Generate a default reply template"""
        return f"""Thank you for your email regarding "{email.get('subject', 'your inquiry')}".

I've received your message and will review it carefully. I'll get back to you with a detailed response as soon as possible.

If this is urgent, please let me know.

Best regards"""

    def suggest_quick_actions(self, analysis: Dict) -> List[str]:
        """Suggest quick actions based on email analysis"""
        actions = []

        if analysis['urgency_score'] >= 8:
            actions.append("⚡ Reply immediately")
        elif analysis['urgency_score'] >= 6:
            actions.append("📅 Reply within 24 hours")

        if analysis['deadline_mentioned']:
            actions.append(f"📆 Add to calendar: {analysis['deadline_date']}")

        if analysis['action_needed'] == 'schedule_meeting':
            actions.append("🗓️ Schedule a meeting")

        if analysis['category'] == 'financial':
            actions.append("💰 Review financial details")

        if analysis['requires_attachment']:
            actions.append("📎 Prepare attachment for reply")

        return actions
