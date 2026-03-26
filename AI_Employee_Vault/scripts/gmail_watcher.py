#!/usr/bin/env python3
"""
Gmail Watcher - Continuous Email Monitoring with Auto-Reply

This script:
1. Monitors Gmail inbox for new emails
2. Downloads unread emails to Inbox/ folder
3. Auto-replies with polite, human-like responses using AI reasoning
4. Marks emails as read after processing

Usage:
    python scripts/gmail_watcher.py --continuous  # Run continuously
    python scripts/gmail_watcher.py --once        # Run once
"""

import os
import sys
import time
import logging
import base64
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

try:
    import google.auth
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    print("ERROR: Google API libraries not installed!")
    print("Install with: pip install --upgrade google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
    sys.exit(1)

# Load environment
from dotenv import load_dotenv
load_dotenv()

# Setup logging
def setup_logging():
    """Setup logging with UTF-8 encoding."""
    logger = logging.getLogger('GmailWatcher')
    logger.setLevel(getattr(logging, os.getenv('LOG_LEVEL', 'INFO')))
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # File handler with UTF-8
    file_handler = logging.FileHandler('gmail_watcher.log', encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()

# Gmail scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.modify'
]


class GmailWatcher:
    """Monitor Gmail and auto-reply to emails."""

    def __init__(self, vault_path: str = None):
        """
        Initialize Gmail Watcher.

        Args:
            vault_path: Path to vault
        """
        if vault_path:
            self.vault_path = Path(vault_path)
        elif (Path.cwd() / 'Dashboard.md').exists():
            self.vault_path = Path.cwd()
        else:
            self.vault_path = Path(__file__).parent.parent

        # Credentials paths
        self.creds_path = self.vault_path / 'scripts' / 'credentials' / 'credentials.json'
        self.token_path = self.vault_path / 'scripts' / 'credentials' / 'token.pickle'

        # Folders
        self.inbox = self.vault_path / 'Inbox'
        self.inbox.mkdir(parents=True, exist_ok=True)

        self.service = None
        self.creds = None

        # Track processed emails
        self.processed_file = self.vault_path / '.processed_emails'
        self.processed_ids = set()
        if self.processed_file.exists():
            try:
                self.processed_ids = set(self.processed_file.read_text().splitlines())
            except:
                pass

        logger.info(f"Initialized GmailWatcher with vault: {self.vault_path}")

    def authenticate(self) -> bool:
        """Authenticate with Gmail API."""
        try:
            import pickle

            if not self.creds_path.exists():
                logger.error(f"Credentials file not found: {self.creds_path}")
                return False

            if self.token_path.exists():
                with open(str(self.token_path), 'rb') as f:
                    self.creds = pickle.load(f)
                logger.info("Loaded existing token")

            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    logger.info("Refreshing expired token...")
                    self.creds.refresh(Request())
                else:
                    logger.info("Starting OAuth flow...")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.creds_path), SCOPES
                    )
                    self.creds = flow.run_local_server(port=8080, open_browser=False)

                with open(str(self.token_path), 'wb') as f:
                    pickle.dump(self.creds, f)
                logger.info("Token saved")

            self.service = build('gmail', 'v1', credentials=self.creds)
            logger.info("Gmail service initialized")
            return True

        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return False

    def check_emails(self) -> List[Dict]:
        """Check for new unread emails."""
        if not self.service:
            if not self.authenticate():
                return []

        try:
            # List unread messages
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=10
            ).execute()

            messages = results.get('messages', [])
            logger.info(f"Found {len(messages)} unread email(s)")

            emails = []
            for msg in messages:
                msg_id = msg['id']

                # Skip if already processed
                if msg_id in self.processed_ids:
                    continue

                # Get full message
                message = self.service.users().messages().get(
                    userId='me',
                    id=msg_id,
                    format='full'
                ).execute()

                # Extract headers
                headers = message['payload']['headers']
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                from_email = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
                to_email = next((h['value'] for h in headers if h['name'] == 'To'), '')

                # Extract body
                body = self._extract_body(message)

                emails.append({
                    'id': msg_id,
                    'subject': subject,
                    'from': from_email,
                    'to': to_email,
                    'body': body,
                    'date': datetime.now().isoformat()
                })

            return emails

        except Exception as e:
            logger.error(f"Error checking emails: {e}")
            return []

    def _extract_body(self, message: Dict) -> str:
        """Extract email body from message."""
        try:
            if 'parts' in message['payload']:
                for part in message['payload']['parts']:
                    if part['mimeType'] == 'text/plain':
                        body_data = part['body'].get('data', '')
                        if body_data:
                            return base64.urlsafe_b64decode(body_data).decode('utf-8', errors='ignore')
            
            # Fallback to snippet
            return message.get('snippet', '')
        except:
            return message.get('snippet', '')

    def save_email_to_inbox(self, email: Dict) -> Path:
        """Save email to Inbox folder."""
        try:
            # Create filename from subject
            safe_subject = "".join(c for c in email['subject'] if c.isalnum() or c in ' -_')[:50]
            filename = f"email_{safe_subject.replace(' ', '_')}.md"
            
            filepath = self.inbox / filename
            
            content = f"""---
type: email
from: {email['from']}
to: {email['to']}
subject: {email['subject']}
date: {email['date']}
gmail_id: {email['id']}
---

## Email Content

{email['body']}

---
## AI Analysis
Status: New email received
Action: Awaiting response
"""
            
            filepath.write_text(content, encoding='utf-8')
            logger.info(f"Saved email to: {filepath.name}")
            
            return filepath

        except Exception as e:
            logger.error(f"Error saving email: {e}")
            return None

    def generate_reply(self, email: Dict) -> str:
        """Generate a polite, human-like reply using AI reasoning."""
        try:
            # Simple AI reasoning for reply generation
            body_lower = email['body'].lower()
            subject_lower = email['subject'].lower()

            # Analyze email intent
            intent = self._analyze_intent(email['body'])

            # Generate reply based on intent
            if 'hackathon' in body_lower or 'project' in body_lower:
                reply = f"""Dear Sender,

Thank you for your email regarding "{email['subject']}".

I appreciate you reaching out! I'm currently working on exciting AI automation projects, including my Personal AI Employee hackathon project.

{self._get_intent_response(intent)}

I'll get back to you with more details soon.

Best regards,
Naseer Ahmed Wighio
AI Automation Engineer"""

            elif 'job' in body_lower or 'career' in body_lower or 'opportunity' in body_lower:
                reply = f"""Dear Sender,

Thank you for considering me for this opportunity regarding "{email['subject']}".

I'm very interested in learning more about this position/opportunity. Could you please share additional details?

{self._get_intent_response(intent)}

Looking forward to hearing from you.

Best regards,
Naseer Ahmed Wighio"""

            elif 'question' in body_lower or 'help' in body_lower or 'support' in body_lower:
                reply = f"""Dear Sender,

Thank you for reaching out with your question about "{email['subject']}".

I'd be happy to help! Let me look into this for you.

{self._get_intent_response(intent)}

I'll follow up with a detailed response shortly.

Best regards,
Naseer Ahmed Wighio"""

            else:
                reply = f"""Dear Sender,

Thank you for your email regarding "{email['subject']}".

I've received your message and will review it carefully.

{self._get_intent_response(intent)}

I'll respond with more details soon.

Best regards,
Naseer Ahmed Wighio
AI Automation Engineer"""

            return reply

        except Exception as e:
            logger.error(f"Error generating reply: {e}")
            return None

    def _analyze_intent(self, body: str) -> str:
        """Analyze email intent."""
        body_lower = body.lower()

        if 'congratulations' in body_lower or 'well done' in body_lower:
            return "congratulatory"
        elif 'question' in body_lower or 'ask' in body_lower:
            return "inquiry"
        elif 'meeting' in body_lower or 'call' in body_lower or 'schedule' in body_lower:
            return "meeting_request"
        elif 'collaboration' in body_lower or 'partnership' in body_lower:
            return "collaboration"
        elif 'feedback' in body_lower or 'review' in body_lower:
            return "feedback"
        else:
            return "general"

    def _get_intent_response(self, intent: str) -> str:
        """Get response based on intent."""
        responses = {
            "congratulatory": "Your support means a lot to me! I'm excited about my recent achievements and look forward to sharing more updates.",
            "inquiry": "I understand you have questions, and I want to provide you with accurate information. Let me gather the details you need.",
            "meeting_request": "I'd be happy to schedule a meeting. Please let me know your availability, and we can find a time that works for both of us.",
            "collaboration": "I'm always open to exploring collaboration opportunities. Let's discuss how we can work together.",
            "feedback": "Thank you for your feedback! I value your input and will take it into consideration.",
            "general": "I appreciate your message and will respond with the information you need."
        }
        return responses.get(intent, responses["general"])

    def send_reply(self, email: Dict, reply: str) -> bool:
        """Send reply to email."""
        try:
            if not self.service:
                if not self.authenticate():
                    return False

            # Create message
            from_email = email['to'] or 'naseerahmadwighio@gmail.com'
            
            message = f"""From: {from_email}
To: {email['from']}
Subject: Re: {email['subject']}

{reply}"""

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.encode('utf-8')).decode('utf-8')

            # Send
            sent_message = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()

            logger.info(f"Reply sent! Message ID: {sent_message['id']}")
            return True

        except Exception as e:
            logger.error(f"Error sending reply: {e}")
            return False

    def mark_as_read(self, email_id: str) -> bool:
        """Mark email as read."""
        try:
            if not self.service:
                return False

            self.service.users().messages().modify(
                userId='me',
                id=email_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()

            logger.info(f"Marked email {email_id} as read")
            return True

        except Exception as e:
            logger.error(f"Error marking as read: {e}")
            return False

    def save_processed_id(self, email_id: str):
        """Save processed email ID."""
        self.processed_ids.add(email_id)
        try:
            self.processed_file.write_text('\n'.join(self.processed_ids))
        except:
            pass

    def run_continuous(self, interval: int = 60):
        """Run continuous monitoring."""
        logger.info("=" * 60)
        logger.info("GMAIL WATCHER - Starting Continuous Monitoring")
        logger.info("=" * 60)
        logger.info(f"Checking every {interval} seconds...")
        logger.info("Press Ctrl+C to stop")

        try:
            while True:
                # Check for new emails
                emails = self.check_emails()

                if emails:
                    logger.info(f"Processing {len(emails)} new email(s)...")

                    for email in emails:
                        logger.info(f"\nProcessing: {email['subject']}")

                        # Save to Inbox
                        filepath = self.save_email_to_inbox(email)

                        # Generate reply
                        reply = self.generate_reply(email)
                        if reply:
                            logger.info(f"Generated reply ({len(reply)} chars)")

                            # Send reply
                            if self.send_reply(email, reply):
                                logger.info("✓ Reply sent successfully")

                                # Mark as read
                                self.mark_as_read(email['id'])

                                # Save processed ID
                                self.save_processed_id(email['id'])

                                logger.info("✓ Email processed completely")
                            else:
                                logger.error("✗ Failed to send reply")
                        else:
                            logger.error("✗ Failed to generate reply")

                else:
                    logger.debug("No new emails")

                time.sleep(interval)

        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Error in continuous mode: {e}")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Gmail Watcher')
    parser.add_argument('--continuous', action='store_true', help='Run continuously')
    parser.add_argument('--interval', type=int, default=60, help='Check interval in seconds')
    parser.add_argument('--once', action='store_true', help='Run once')

    args = parser.parse_args()

    watcher = GmailWatcher()

    if not watcher.authenticate():
        logger.error("Authentication failed")
        return

    if args.continuous or not args.once:
        watcher.run_continuous(interval=args.interval)
    else:
        emails = watcher.check_emails()
        if emails:
            logger.info(f"Found {len(emails)} new email(s)")
            for email in emails:
                watcher.save_email_to_inbox(email)


if __name__ == '__main__':
    main()
