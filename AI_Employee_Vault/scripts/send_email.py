#!/usr/bin/env python3
"""
Gmail Sender - Send emails via Gmail API

Usage:
    python scripts/send_email.py --to recipient@email.com --subject "Subject" --body "Message"
    python scripts/send_email.py --file email.md  # Read from file
"""

import os
import sys
import base64
import pickle
import logging
import argparse
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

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

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('GmailSender')

# Gmail scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.send']


class GmailSender:
    """Send emails via Gmail API."""

    def __init__(self, vault_path: str = None):
        """
        Initialize Gmail Sender.

        Args:
            vault_path: Path to vault (contains credentials)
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

        self.service = None
        self.creds = None

        logger.info(f"Initialized GmailSender with vault: {self.vault_path}")

    def authenticate(self) -> bool:
        """
        Authenticate with Gmail API.

        Returns:
            True if authenticated successfully
        """
        try:
            # Check if credentials file exists
            if not self.creds_path.exists():
                logger.error(f"Credentials file not found: {self.creds_path}")
                logger.info("Please run: python scripts\\authenticate_gmail.py")
                return False

            # Load existing credentials using pickle (same as authenticate_gmail.py)
            if self.token_path.exists():
                with open(str(self.token_path), 'rb') as f:
                    self.creds = pickle.load(f)
                logger.info("Loaded existing token from pickle file")

            # Refresh or get new credentials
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
                    logger.info("OAuth flow complete")

                # Save credentials using pickle
                with open(str(self.token_path), 'wb') as f:
                    pickle.dump(self.creds, f)
                logger.info(f"Credentials saved to: {self.token_path}")

            # Build service
            self.service = build('gmail', 'v1', credentials=self.creds)
            logger.info("Gmail service initialized")
            return True

        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            logger.info("Run: python scripts\\authenticate_gmail.py")
            return False

    def send_email(self, to: str, subject: str, body: str, from_email: str = None) -> bool:
        """
        Send an email.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text)
            from_email: Sender email (optional, uses authenticated account)

        Returns:
            True if sent successfully
        """
        try:
            if not self.service:
                if not self.authenticate():
                    return False

            # Create message
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            if from_email:
                message['from'] = from_email

            # Add body
            message.attach(MIMEText(body, 'plain'))

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            # Send
            sent_message = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()

            logger.info(f"Email sent successfully! Message ID: {sent_message['id']}")
            return True

        except HttpError as error:
            logger.error(f"Gmail API error: {error}")
            return False
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False

    def send_from_file(self, file_path: str) -> bool:
        """
        Send email from markdown file.

        File format:
        ```
        send_email: recipient@email.com
        subject: Optional Subject

        Email body content here...
        ```

        Args:
            file_path: Path to email file

        Returns:
            True if sent successfully
        """
        try:
            content = Path(file_path).read_text(encoding='utf-8')

            # Parse recipient
            to_email = None
            subject = "No Subject"
            body_lines = []

            for line in content.split('\n'):
                line_lower = line.lower().strip()
                if line_lower.startswith('send_email:') or line_lower.startswith('send_email :'):
                    to_email = line.split(':', 1)[1].strip()
                elif line_lower.startswith('subject:'):
                    subject = line.split(':', 1)[1].strip()
                elif line.strip() and not line.startswith('#'):
                    body_lines.append(line)

            if not to_email:
                logger.error("No recipient email found in file!")
                return False

            body = '\n'.join(body_lines).strip()

            logger.info(f"Sending email to: {to_email}")
            logger.info(f"Subject: {subject}")
            logger.info(f"Body: {body[:100]}...")

            return self.send_email(to_email, subject, body)

        except Exception as e:
            logger.error(f"Error reading file: {e}")
            return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Gmail Sender')
    parser.add_argument('--vault', default=None, help='Path to vault')
    parser.add_argument('--to', help='Recipient email')
    parser.add_argument('--subject', default='No Subject', help='Email subject')
    parser.add_argument('--body', help='Email body')
    parser.add_argument('--file', help='Read email from file')
    parser.add_argument('--auth', action='store_true', help='Authenticate only')

    args = parser.parse_args()

    sender = GmailSender(args.vault)

    if args.auth:
        if sender.authenticate():
            logger.info("✓ Authentication successful!")
        else:
            logger.error("✗ Authentication failed")
        return

    if args.file:
        if sender.send_from_file(args.file):
            logger.info("✓ Email sent successfully!")
        else:
            logger.error("✗ Failed to send email")
        return

    if args.to and args.body:
        if sender.send_email(args.to, args.subject, args.body):
            logger.info("✓ Email sent successfully!")
        else:
            logger.error("✗ Failed to send email")
        return

    parser.print_help()
    logger.info("\nExamples:")
    logger.info("  python send_email.py --auth")
    logger.info("  python send_email.py --to test@example.com --subject Hi --body Hello")
    logger.info("  python send_email.py --file email.md")


if __name__ == '__main__':
    main()
