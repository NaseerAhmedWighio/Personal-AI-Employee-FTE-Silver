#!/usr/bin/env python3
"""
Gmail OAuth2 Authentication

Simple script to authenticate with Gmail API using OAuth2.
Creates token.pickle file for future automatic authentication.

Usage:
    python authenticate_gmail.py              # Authenticate
    python authenticate_gmail.py --test       # Test authentication
    python authenticate_gmail.py --reauth     # Force re-authentication
"""

import os
import sys
import json
import pickle
import argparse
import logging
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

# Google API imports
try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
except ImportError:
    print("ERROR: Google API client not installed.")
    print("Install with: pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=getattr(logging, os.getenv('LOG_LEVEL', 'INFO')),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('gmail-auth')

# Gmail API scopes
SCOPES = os.getenv(
    'GMAIL_SCOPES',
    'https://www.googleapis.com/auth/gmail.readonly '
    'https://www.googleapis.com/auth/gmail.send '
    'https://www.googleapis.com/auth/gmail.modify'
).split()


class GmailAuthenticator:
    """Handle Gmail OAuth2 authentication."""
    
    def __init__(self, credentials_path: str = None, token_path: str = None, vault_path: str = None):
        """
        Initialize Gmail authenticator.
        
        Args:
            credentials_path: Path to credentials.json
            token_path: Path to store token.pickle
            vault_path: Path to Obsidian vault
        """
        # Get paths from environment or parameters
        self.vault_path = Path(vault_path) if vault_path else self._find_vault_path()
        
        creds_path = credentials_path or os.getenv('GMAIL_CREDENTIALS_PATH', './scripts/credentials/credentials.json')
        self.credentials_path = self.vault_path / creds_path if not Path(creds_path).is_absolute() else Path(creds_path)
        
        token_path_env = token_path or os.getenv('GMAIL_TOKEN_PATH', './scripts/credentials/token.pickle')
        self.token_path = self.vault_path / token_path_env if not Path(token_path_env).is_absolute() else Path(token_path_env)
        
        # Ensure credentials directory exists
        self.token_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.creds = None
        self.service = None
        
        logger.info(f"Gmail Authenticator initialized")
        logger.info(f"Credentials path: {self.credentials_path}")
        logger.info(f"Token path: {self.token_path}")
    
    def _find_vault_path(self) -> Path:
        """Find vault path by looking for Dashboard.md"""
        possible_paths = [
            Path(__file__).parent.parent,
            Path.cwd(),
        ]
        
        for path in possible_paths:
            if (path / 'Dashboard.md').exists():
                return path
        
        return Path(__file__).parent.parent
    
    def load_token(self) -> bool:
        """Load existing token if available."""
        if not self.token_path.exists():
            logger.info("No existing token found")
            return False
        
        try:
            with open(self.token_path, 'rb') as f:
                self.creds = pickle.load(f)
            
            logger.info("Loaded existing token")
            
            # Check if token is valid
            if self.creds and self.creds.valid:
                logger.info("Token is valid")
                return True
            
            # Try to refresh if expired
            if self.creds.expired and self.creds.refresh_token:
                logger.info("Token expired, attempting refresh...")
                try:
                    self.creds.refresh(Request())
                    logger.info("Token refreshed successfully")
                    self.save_token()
                    return True
                except Exception as e:
                    logger.warning(f"Token refresh failed: {e}")
                    return False
            
            return False
            
        except Exception as e:
            logger.error(f"Error loading token: {e}")
            return False
    
    def save_token(self):
        """Save token to file."""
        try:
            with open(self.token_path, 'wb') as f:
                pickle.dump(self.creds, f)
            
            # Set restrictive permissions (Windows may not support this)
            try:
                os.chmod(self.token_path, 0o600)
            except:
                pass
            
            logger.info(f"Token saved to: {self.token_path}")
            
            # Save status file
            status_file = self.token_path.parent / 'gmail_auth_status.json'
            status = {
                'authenticated': True,
                'email': self.creds.id_token.get('email', 'unknown') if self.creds.id_token else 'unknown',
                'expires_at': self.creds.expiry.isoformat() if self.creds.expiry else 'unknown',
                'scopes': self.creds.scopes,
                'last_auth': datetime.now().isoformat()
            }
            
            with open(status_file, 'w') as f:
                json.dump(status, f, indent=2)
            
            logger.info(f"Auth status saved to: {status_file}")
            
        except Exception as e:
            logger.error(f"Error saving token: {e}")
    
    def authenticate(self) -> bool:
        """Run OAuth2 authentication flow."""
        logger.info("=" * 60)
        logger.info("Gmail OAuth2 Authentication")
        logger.info("=" * 60)
        
        # Check if credentials file exists
        if not self.credentials_path.exists():
            logger.error(f"Credentials file not found: {self.credentials_path}")
            logger.error("\nSteps to get credentials:")
            logger.error("1. Go to: https://console.cloud.google.com/")
            logger.error("2. Create new project or select existing")
            logger.error("3. Enable Gmail API")
            logger.error("4. Create OAuth 2.0 credentials (Desktop app)")
            logger.error("5. Download credentials.json")
            logger.error(f"6. Place in: {self.credentials_path}")
            return False
        
        try:
            # Run OAuth2 flow
            logger.info("Starting OAuth2 flow...")
            logger.info("Opening browser for authentication...")
            
            flow = InstalledAppFlow.from_client_secrets_file(
                self.credentials_path,
                SCOPES
            )
            
            # Run local server for OAuth2 callback
            self.creds = flow.run_local_server(
                port=0,
                bind_addr='localhost',
                authorization_prompt_message='Please visit this URL to authorize: {url}',
                success_message='Authentication successful! You can close this window.',
                redirect_uri_trailing_slash=False
            )
            
            logger.info("✓ Authentication successful!")
            
            # Save token
            self.save_token()
            
            logger.info("=" * 60)
            logger.info("🎉 Gmail authentication complete!")
            logger.info("Token saved for future use.")
            logger.info("=" * 60)
            
            return True
            
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return False
    
    def get_service(self) -> bool:
        """Get authenticated Gmail service."""
        # Try to load existing token
        if not self.load_token():
            logger.info("Need to authenticate")
            if not self.authenticate():
                return False
        
        # Build Gmail service
        try:
            self.service = build('gmail', 'v1', credentials=self.creds)
            logger.info("Gmail service created successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to create Gmail service: {e}")
            return False
    
    def test_authentication(self) -> bool:
        """Test if authentication is working."""
        logger.info("Testing Gmail authentication...")
        
        if not self.get_service():
            return False
        
        try:
            # Get profile info
            profile = self.service.users().getProfile(userId='me').execute()
            
            email = profile.get('emailAddress', 'unknown')
            logger.info(f"✓ Authentication test successful!")
            logger.info(f"Logged in as: {email}")
            
            # Get unread count
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=1
            ).execute()
            
            unread_count = len(results.get('messages', []))
            logger.info(f"Unread emails: {unread_count}")
            
            return True
            
        except Exception as e:
            logger.error(f"Test failed: {e}")
            return False
    
    def reauthenticate(self) -> bool:
        """Force re-authentication."""
        logger.info("Forcing re-authentication...")
        
        # Delete old token
        if self.token_path.exists():
            try:
                self.token_path.unlink()
                logger.info("Deleted old token")
            except Exception as e:
                logger.warning(f"Could not delete old token: {e}")
        
        # Authenticate fresh
        return self.authenticate()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Gmail OAuth2 Authentication')
    parser.add_argument('--test', action='store_true', help='Test authentication')
    parser.add_argument('--reauth', action='store_true', help='Force re-authentication')
    
    args = parser.parse_args()
    
    try:
        auth = GmailAuthenticator()
        
        if args.test:
            # Test authentication
            success = auth.test_authentication()
            sys.exit(0 if success else 1)
        
        elif args.reauth:
            # Force re-authentication
            success = auth.reauthenticate()
            sys.exit(0 if success else 1)
        
        else:
            # Full authentication
            # First check if we already have valid token
            if auth.load_token():
                logger.info("Already authenticated!")
                
                # Test the connection
                if auth.test_authentication():
                    sys.exit(0)
            
            # Need to authenticate
            success = auth.authenticate()
            sys.exit(0 if success else 1)
    
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
