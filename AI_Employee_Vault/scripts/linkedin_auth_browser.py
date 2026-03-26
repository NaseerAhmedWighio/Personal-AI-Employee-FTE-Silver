#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn OAuth2 Browser Authentication

This script handles OAuth2 authentication with LinkedIn using a browser-based flow:
1. Starts a local HTTP server to capture the OAuth2 callback
2. Opens browser with LinkedIn authorization URL
3. User logs in and approves permissions
4. Captures authorization code from redirect
5. Exchanges code for access/refresh tokens
6. Stores tokens securely for future use

Usage:
    python linkedin_auth_browser.py              # Authenticate
    python linkedin_auth_browser.py --test       # Test authentication
    python linkedin_auth_browser.py --refresh    # Force token refresh
    python linkedin_auth_browser.py --no-browser # Show URL instead of opening browser
"""

import sys
import os
import json
import time
import socket
import logging
import threading
import webbrowser
import hashlib
import secrets
from pathlib import Path
from datetime import datetime, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from typing import Optional, Dict, Any, Tuple

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
import requests

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('linkedin-auth')

# Load environment variables
load_dotenv()


class LinkedInAuthBrowser:
    """
    LinkedIn OAuth2 Browser Authentication Handler.
    
    Implements the OAuth2 authorization code flow with PKCE for enhanced security.
    """
    
    # LinkedIn OAuth2 endpoints
    AUTHORIZATION_URL = 'https://www.linkedin.com/oauth/v2/authorization'
    TOKEN_URL = 'https://www.linkedin.com/oauth/v2/accessToken'
    
    # OAuth2 scopes - what permissions we're requesting
    # Note: Only request scopes your app is approved for
    # For new LinkedIn apps, only w_member_social is auto-approved
    SCOPES = [
        'w_member_social',      # Required: Post as member (AUTO-APPROVED)
        # 'r_basicprofile',     # Removed: Requires app review for new apps
        # 'r_emailaddress',     # Removed: Requires app review
    ]
    
    def __init__(self, client_id: str = None, client_secret: str = None,
                 redirect_uri: str = None, vault_path: str = None):
        """
        Initialize LinkedIn OAuth2 handler.
        
        Args:
            client_id: LinkedIn app Client ID
            client_secret: LinkedIn app Client Secret
            redirect_uri: OAuth2 redirect URI (must match LinkedIn app settings)
            vault_path: Path to Obsidian vault for credential storage
        """
        # Get credentials from environment
        self.client_id = client_id or os.getenv('LINKEDIN_CLIENT_ID')
        self.client_secret = client_secret or os.getenv('LINKEDIN_CLIENT_SECRET')
        self.redirect_uri = redirect_uri or os.getenv('LINKEDIN_REDIRECT_URI', 'http://localhost:8085/callback')
        
        # Validate required credentials
        if not self.client_id:
            raise ValueError('LINKEDIN_CLIENT_ID not found in .env')
        if not self.client_secret:
            raise ValueError('LINKEDIN_CLIENT_SECRET not found in .env')
        
        # Set vault path and credentials directory
        self.vault_path = Path(vault_path) if vault_path else self._find_vault_path()
        self.credentials_dir = self.vault_path / 'scripts' / 'credentials'
        self.credentials_dir.mkdir(parents=True, exist_ok=True)
        
        # Token storage file
        self.token_file = self.credentials_dir / 'linkedin_tokens.json'
        
        # Session storage directory (for browser cookies)
        self.session_dir = self.credentials_dir / 'linkedin_session'
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        # PKCE parameters (for enhanced security)
        self.code_verifier = secrets.token_urlsafe(32)
        self.code_challenge = self._generate_code_challenge(self.code_verifier)
        self.state = secrets.token_urlsafe(16)  # CSRF protection
        
        logger.info(f'LinkedIn OAuth2 initialized for client: {self.client_id[:20]}...')
        logger.info(f'Redirect URI: {self.redirect_uri}')
    
    def _find_vault_path(self) -> Path:
        """Find the Obsidian vault path by looking for Dashboard.md."""
        possible_paths = [
            Path(__file__).parent.parent,
            Path.cwd(),
            Path.home() / 'AI_Employee_Vault',
        ]
        
        for path in possible_paths:
            if (path / 'Dashboard.md').exists():
                return path
        
        return Path(__file__).parent.parent
    
    def _generate_code_challenge(self, code_verifier: str) -> str:
        """Generate PKCE code challenge from verifier."""
        sha256_hash = hashlib.sha256(code_verifier.encode()).digest()
        import base64
        return base64.urlsafe_b64encode(sha256_hash).rstrip(b'=').decode()
    
    def get_authorization_url(self) -> str:
        """
        Generate the LinkedIn authorization URL.
        
        Returns:
            Authorization URL to open in browser
        """
        params = {
            'response_type': 'code',
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': ' '.join(self.SCOPES),
            'state': self.state,
            'code_challenge': self.code_challenge,
            'code_challenge_method': 'S256',
        }
        
        query = '&'.join(f'{k}={v}' for k, v in params.items())
        return f'{self.AUTHORIZATION_URL}?{query}'
    
    def start_callback_server(self, port: int = 8085) -> Tuple[Optional[str], Optional[str]]:
        """
        Start local HTTP server to capture OAuth2 callback.
        
        Args:
            port: Port to listen on (default: 8085)
            
        Returns:
            Tuple of (authorization_code, received_state) or (None, None) on error
        """
        auth_code = None
        received_state = None
        error_msg = None
        
        class CallbackHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                nonlocal auth_code, received_state, error_msg
                
                parsed = urlparse(self.path)
                if parsed.path == '/callback':
                    params = parse_qs(parsed.query)
                    
                    # Check for error
                    if 'error' in params:
                        error_msg = params.get('error', ['Unknown error'])[0]
                        self.send_response(200)
                        self.send_header('Content-type', 'text/html')
                        self.end_headers()
                        response = f'''
                        <html>
                        <head><title>Authentication Failed</title></head>
                        <body>
                            <h1>❌ Authentication Failed</h1>
                            <p>Error: {error_msg}</p>
                            <p>{params.get('error_description', [''])[0]}</p>
                            <p>You can close this window.</p>
                        </body>
                        </html>
                        '''
                        self.wfile.write(response.encode())
                        return
                    
                    # Extract authorization code and state
                    auth_code = params.get('code', [None])[0]
                    received_state = params.get('state', [None])[0]
                    
                    # Send success page
                    self.send_response(200)
                    self.send_header('Content-type', 'text/html')
                    self.end_headers()
                    response = '''
                    <html>
                    <head><title>Authentication Successful</title></head>
                    <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                        <h1 style="color: #0077b5;">✅ Authentication Successful!</h1>
                        <p>Your LinkedIn account has been connected successfully.</p>
                        <p>You can close this window and return to the terminal.</p>
                        <style>
                            body { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
                            .container { background: white; border-radius: 10px; padding: 40px; display: inline-block; }
                        </style>
                    </body>
                    </html>
                    '''
                    self.wfile.write(response.encode())
                else:
                    self.send_response(404)
                    self.end_headers()
            
            def log_message(self, format, *args):
                # Suppress default logging
                pass
        
        # Start server
        server = HTTPServer(('localhost', port), CallbackHandler)
        server.timeout = 120  # 2 minute timeout
        
        logger.info(f'📡 Listening for OAuth2 callback on http://localhost:{port}/callback')
        logger.info(f'⏳ Waiting up to 2 minutes for authorization...')
        
        try:
            server.handle_request()  # Handle single request
        except socket.timeout:
            logger.error('⏱️  Timeout waiting for authorization callback')
            return None, None
        finally:
            server.server_close()
        
        if error_msg:
            logger.error(f'❌ OAuth2 error: {error_msg}')
            return None, None
        
        return auth_code, received_state
    
    def exchange_code_for_tokens(self, authorization_code: str) -> Dict[str, Any]:
        """
        Exchange authorization code for access and refresh tokens.
        
        Args:
            authorization_code: Code received from OAuth2 callback
            
        Returns:
            Dictionary with access_token, refresh_token, and expiration
        """
        payload = {
            'grant_type': 'authorization_code',
            'code': authorization_code,
            'redirect_uri': self.redirect_uri,
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'code_verifier': self.code_verifier,
        }
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        
        try:
            response = requests.post(self.TOKEN_URL, data=payload, headers=headers)
            response.raise_for_status()
            
            token_data = response.json()
            
            # Extract tokens
            tokens = {
                'access_token': token_data.get('access_token'),
                'refresh_token': token_data.get('refresh_token', ''),
                'expires_in': token_data.get('expires_in', 604800),  # Default 7 days
                'scope': token_data.get('scope', ''),
                'token_type': token_data.get('token_type', 'Bearer'),
            }
            
            # Calculate expiration timestamp
            expires_at = datetime.now() + timedelta(seconds=tokens['expires_in'])
            tokens['expires_at'] = expires_at.isoformat()
            tokens['created_at'] = datetime.now().isoformat()
            
            return tokens
            
        except requests.exceptions.RequestException as e:
            error_msg = f'Failed to exchange code for tokens: {str(e)}'
            if hasattr(e, 'response') and e.response is not None:
                error_msg += f'\nResponse: {e.response.text}'
            
            logger.error(error_msg)
            raise ValueError(error_msg)
    
    def save_tokens(self, tokens: Dict[str, Any]) -> Path:
        """
        Save tokens to secure storage.
        
        Args:
            tokens: Token dictionary to save
            
        Returns:
            Path to token file
        """
        # Add metadata
        token_data = {
            'version': 1,
            'client_id': self.client_id,
            'tokens': tokens,
            'last_refresh': datetime.now().isoformat(),
        }
        
        # Save to file
        with open(self.token_file, 'w') as f:
            json.dump(token_data, f, indent=2)
        
        # Set restrictive permissions (Windows: remove read for others)
        try:
            os.chmod(self.token_file, 0o600)
        except:
            pass  # May not work on Windows
        
        logger.info(f'✅ Tokens saved to: {self.token_file}')
        return self.token_file
    
    def load_tokens(self) -> Optional[Dict[str, Any]]:
        """
        Load tokens from storage.
        
        Returns:
            Token dictionary or None if not found/invalid
        """
        if not self.token_file.exists():
            return None
        
        try:
            with open(self.token_file, 'r') as f:
                token_data = json.load(f)
            
            # Validate client ID matches
            if token_data.get('client_id') != self.client_id:
                logger.warning('Client ID mismatch - tokens may be for different app')
                return None
            
            return token_data.get('tokens')
            
        except Exception as e:
            logger.error(f'Failed to load tokens: {e}')
            return None
    
    def is_token_valid(self, tokens: Dict[str, Any]) -> bool:
        """
        Check if access token is still valid.
        
        Args:
            tokens: Token dictionary to check
            
        Returns:
            True if valid, False if expired or invalid
        """
        if not tokens or 'access_token' not in tokens:
            return False
        
        # Check expiration
        expires_at_str = tokens.get('expires_at')
        if not expires_at_str:
            return False
        
        try:
            expires_at = datetime.fromisoformat(expires_at_str)
            # Consider token expired if less than 5 minutes remaining
            buffer = timedelta(minutes=5)
            return datetime.now() + buffer < expires_at
        except:
            return False
    
    def refresh_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Refresh an expired access token using the refresh token.
        
        Args:
            refresh_token: Refresh token from previous authentication
            
        Returns:
            New token dictionary
        """
        payload = {
            'grant_type': 'refresh_token',
            'refresh_token': refresh_token,
            'client_id': self.client_id,
            'client_secret': self.client_secret,
        }
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        
        try:
            response = requests.post(self.TOKEN_URL, data=payload, headers=headers)
            response.raise_for_status()
            
            token_data = response.json()
            
            # Extract new tokens
            tokens = {
                'access_token': token_data.get('access_token'),
                'refresh_token': token_data.get('refresh_token', refresh_token),
                'expires_in': token_data.get('expires_in', 604800),
                'scope': token_data.get('scope', ''),
                'token_type': token_data.get('token_type', 'Bearer'),
            }
            
            # Calculate expiration timestamp
            expires_at = datetime.now() + timedelta(seconds=tokens['expires_in'])
            tokens['expires_at'] = expires_at.isoformat()
            tokens['last_refresh'] = datetime.now().isoformat()
            
            return tokens
            
        except requests.exceptions.RequestException as e:
            error_msg = f'Failed to refresh token: {str(e)}'
            if hasattr(e, 'response') and e.response is not None:
                error_msg += f'\nResponse: {e.response.text}'
            
            logger.error(error_msg)
            raise ValueError(error_msg)
    
    def authenticate(self, open_browser: bool = True) -> Dict[str, Any]:
        """
        Run the complete OAuth2 authentication flow.
        
        Args:
            open_browser: Whether to automatically open browser
            
        Returns:
            Token dictionary with access_token, refresh_token, etc.
        """
        logger.info('🔐 Starting LinkedIn OAuth2 Authentication')
        logger.info('=' * 60)
        
        # Step 1: Generate authorization URL
        auth_url = self.get_authorization_url()
        logger.info('📋 Step 1: Authorization URL generated')
        logger.info(f'URL: {auth_url[:100]}...')
        
        # Step 2: Open browser
        if open_browser:
            logger.info('🌐 Step 2: Opening browser...')
            webbrowser.open(auth_url)
        else:
            logger.info('🌐 Step 2: Open this URL in your browser:')
            logger.info(auth_url)
        
        # Step 3: Start callback server and wait for redirect
        logger.info('📡 Step 3: Waiting for LinkedIn callback...')
        auth_code, received_state = self.start_callback_server()
        
        if not auth_code:
            raise ValueError('Failed to receive authorization code')
        
        # Validate state parameter (CSRF protection)
        if received_state != self.state:
            raise ValueError('State mismatch - possible CSRF attack')
        
        logger.info('✅ Authorization code received')
        
        # Step 4: Exchange code for tokens
        logger.info('🔄 Step 4: Exchanging code for tokens...')
        tokens = self.exchange_code_for_tokens(auth_code)
        
        # Step 5: Save tokens
        logger.info('💾 Step 5: Saving tokens...')
        self.save_tokens(tokens)
        
        logger.info('=' * 60)
        logger.info('🎉 Authentication successful!')
        logger.info(f'✅ Access token expires: {tokens["expires_at"]}')
        logger.info(f'✅ Refresh token available: {"Yes" if tokens.get("refresh_token") else "No"}')
        
        return tokens
    
    def get_valid_token(self) -> str:
        """
        Get a valid access token, refreshing if necessary.
        
        Returns:
            Valid access token string
        """
        # Load existing tokens
        tokens = self.load_tokens()
        
        if not tokens:
            logger.info('No existing tokens - authentication required')
            return self.authenticate()['access_token']
        
        # Check if token is still valid
        if self.is_token_valid(tokens):
            logger.info('Using existing valid access token')
            return tokens['access_token']
        
        # Try to refresh
        logger.info('Access token expired - attempting refresh...')
        refresh_token = tokens.get('refresh_token')
        
        if not refresh_token:
            logger.info('No refresh token available - re-authentication required')
            return self.authenticate()['access_token']
        
        try:
            new_tokens = self.refresh_access_token(refresh_token)
            self.save_tokens(new_tokens)
            logger.info('✅ Token refreshed successfully')
            return new_tokens['access_token']
        except Exception as e:
            logger.warning(f'Token refresh failed: {e}')
            logger.info('Re-authentication required')
            return self.authenticate()['access_token']
    
    def test_authentication(self) -> bool:
        """
        Test if authentication is working by making a test API call.
        
        Returns:
            True if authentication is valid
        """
        try:
            access_token = self.get_valid_token()
            
            # Test by getting basic profile info
            headers = {
                'Authorization': f'Bearer {access_token}',
                'X-Restli-Protocol-Version': '2.0.0',
            }
            
            response = requests.get(
                'https://api.linkedin.com/v2/me',
                headers=headers
            )
            
            if response.status_code == 200:
                profile = response.json()
                logger.info('✅ Authentication test successful!')
                logger.info(f'   Profile: {profile.get("localized", {}).get("firstName", "Unknown")} '
                           f'{profile.get("localized", {}).get("lastName", "Unknown")}')
                return True
            else:
                logger.error(f'❌ Test failed: {response.status_code}')
                logger.error(f'   Response: {response.text}')
                return False
                
        except Exception as e:
            logger.error(f'❌ Test failed: {e}')
            return False


def main():
    """Main entry point with CLI interface."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='LinkedIn OAuth2 Browser Authentication',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python linkedin_auth_browser.py              # Authenticate with browser
  python linkedin_auth_browser.py --test       # Test authentication
  python linkedin_auth_browser.py --refresh    # Force token refresh
  python linkedin_auth_browser.py --no-browser # Show URL instead of opening browser
        '''
    )
    
    parser.add_argument('--test', action='store_true',
                       help='Test if authentication is valid')
    parser.add_argument('--refresh', action='store_true',
                       help='Force token refresh')
    parser.add_argument('--no-browser', action='store_true',
                       help='Show URL instead of opening browser')
    parser.add_argument('--debug', action='store_true',
                       help='Enable debug logging')
    
    args = parser.parse_args()
    
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        auth = LinkedInAuthBrowser()
        
        if args.test:
            # Test authentication
            success = auth.test_authentication()
            sys.exit(0 if success else 1)
        
        elif args.refresh:
            # Force refresh
            tokens = auth.load_tokens()
            if tokens and tokens.get('refresh_token'):
                logger.info('Forcing token refresh...')
                new_tokens = auth.refresh_access_token(tokens['refresh_token'])
                auth.save_tokens(new_tokens)
                logger.info('✅ Token refreshed successfully')
            else:
                logger.info('No refresh token available - starting full authentication')
                auth.authenticate(open_browser=not args.no_browser)
            sys.exit(0)
        
        else:
            # Full authentication
            auth.authenticate(open_browser=not args.no_browser)
            sys.exit(0)
            
    except ValueError as e:
        logger.error(f'❌ Error: {e}')
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info('\n⚠️  Authentication cancelled by user')
        sys.exit(1)
    except Exception as e:
        logger.error(f'❌ Unexpected error: {e}', exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
