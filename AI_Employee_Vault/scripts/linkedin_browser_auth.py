#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Browser Authentication - Improved Version

Simple browser-based authentication using email/password.
No OAuth2 or LinkedIn Developer credentials needed!

Usage:
    python linkedin_browser_auth.py              # Authenticate
    python linkedin_browser_auth.py --test       # Test session
    python linkedin_browser_auth.py --reauth     # Force re-authentication
"""

import os
import sys
import json
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv

# Playwright imports
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError, expect
except ImportError:
    print("ERROR: Playwright not installed.")
    print("Install with: pip install playwright")
    print("Then run: python -m playwright install chromium")
    sys.exit(1)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=getattr(logging, os.getenv('LOG_LEVEL', 'INFO')),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('linkedin-browser-auth')


class LinkedInBrowserAuth:
    """
    LinkedIn Browser Authentication using email/password.
    
    Uses Playwright to automate browser login and save session cookies.
    """
    
    LINKEDIN_URL = 'https://www.linkedin.com'
    LOGIN_URL = 'https://www.linkedin.com/login'
    
    def __init__(self, email: str = None, password: str = None, 
                 session_path: str = None, vault_path: str = None):
        """
        Initialize LinkedIn browser auth.
        
        Args:
            email: LinkedIn email
            password: LinkedIn password
            session_path: Path to store browser session
            vault_path: Path to Obsidian vault
        """
        # Get credentials from environment
        self.email = email or os.getenv('LINKEDIN_EMAIL')
        self.password = password or os.getenv('LINKEDIN_PASSWORD')
        
        # Validate credentials
        if not self.email:
            raise ValueError('LINKEDIN_EMAIL not found in .env')
        if not self.password:
            raise ValueError('LINKEDIN_PASSWORD not found in .env')
        
        # Set paths
        self.vault_path = Path(vault_path) if vault_path else self._find_vault_path()
        self.session_path = Path(session_path or os.getenv('LINKEDIN_SESSION_PATH', './linkedin_session'))
        self.session_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Browser state
        self.browser = None
        self.context = None
        self.page = None
        
        logger.info(f'LinkedIn Browser Auth initialized')
        logger.info(f'Email: {self.email[:5]}...{self.email[-3:]}')
        logger.info(f'Session path: {self.session_path}')
    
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
    
    def setup_browser(self, headless: bool = False) -> bool:
        """Setup Playwright browser with persistent context using system Chrome."""
        try:
            playwright = sync_playwright().start()
            self.context = playwright.chromium.launch_persistent_context(
                str(self.session_path),
                headless=headless,
                channel='chrome',  # Use system Chrome
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-web-security'
                ]
            )
            self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
            logger.info("Browser launched successfully")
            return True
        except Exception as e:
            logger.error(f"Browser setup failed: {e}")
            return False
    
    def is_logged_in(self) -> bool:
        """Check if already logged in to LinkedIn."""
        try:
            if not self.page:
                return False
            
            # Navigate to LinkedIn with shorter timeout
            self.page.goto(self.LINKEDIN_URL, wait_until='domcontentloaded', timeout=15000)
            time.sleep(3)
            
            # Check for multiple indicators of being logged in
            indicators = [
                '[data-test-id="feed"]',
                '.mn-logout-button',
                'nav[aria-label="Main navigation"]',
                '.global-nav'
            ]
            
            for indicator in indicators:
                try:
                    self.page.wait_for_selector(indicator, timeout=3000)
                    logger.info("Already logged in to LinkedIn")
                    return True
                except:
                    continue
            
            # Check URL - if we're on feed page, we're logged in
            current_url = self.page.url
            if '/feed/' in current_url or '/mynetwork/' in current_url:
                logger.info("Already logged in (URL check)")
                return True
                
            return False
                
        except Exception as e:
            logger.warning(f"Error checking login status: {e}")
            return False
    
    def login(self) -> bool:
        """Login to LinkedIn using email/password."""
        try:
            logger.info("Navigating to LinkedIn login...")
            
            # Navigate to login page
            self.page.goto(self.LOGIN_URL, wait_until='domcontentloaded', timeout=30000)
            time.sleep(3)  # Wait for page to fully load
            
            # Take screenshot for debugging
            try:
                self.page.screenshot(path='linkedin_login_debug.png')
                logger.info("Debug screenshot saved to linkedin_login_debug.png")
            except:
                pass
            
            # Wait for email field with better selector
            logger.info("Looking for email field...")
            
            # Try multiple selectors for email field
            email_selectors = [
                'input[name="session_key"]',
                'input[id="username"]',
                'input[type="email"]',
                '#username'
            ]
            
            email_field = None
            for selector in email_selectors:
                try:
                    email_field = self.page.locator(selector).first
                    email_field.wait_for(state='visible', timeout=5000)
                    logger.info(f"Found email field with selector: {selector}")
                    break
                except:
                    continue
            
            if not email_field or not email_field.is_visible():
                # Check if we're already on a login page with different structure
                logger.warning("Standard email field not found, trying alternative approach...")
                
                # Try to find any input field and type into it
                try:
                    email_field = self.page.locator('input').first
                    email_field.wait_for(state='visible', timeout=5000)
                except Exception as e:
                    logger.error(f"Could not find any input field: {e}")
                    # Save debug info
                    try:
                        html = self.page.content()
                        with open('linkedin_page_debug.html', 'w', encoding='utf-8') as f:
                            f.write(html)
                        logger.info("Page HTML saved to linkedin_page_debug.html")
                    except:
                        pass
                    return False
            
            # Fill email
            logger.info("Entering email...")
            email_field.fill(self.email)
            time.sleep(1)
            
            # Find password field
            logger.info("Looking for password field...")
            password_selectors = [
                'input[name="session_password"]',
                'input[type="password"]',
                '#password'
            ]
            
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = self.page.locator(selector).first
                    password_field.wait_for(state='visible', timeout=5000)
                    logger.info(f"Found password field with selector: {selector}")
                    break
                except:
                    continue
            
            if not password_field:
                logger.error("Could not find password field")
                return False
            
            password_field.fill(self.password)
            time.sleep(1)
            
            # Find and click login button
            logger.info("Looking for login button...")
            button_selectors = [
                'button[type="submit"]',
                'input[type="submit"]',
                'button:has-text("Sign in")',
                'button:has-text("Log in")'
            ]
            
            login_button = None
            for selector in button_selectors:
                try:
                    login_button = self.page.locator(selector).first
                    login_button.wait_for(state='visible', timeout=5000)
                    logger.info(f"Found login button with selector: {selector}")
                    break
                except:
                    continue
            
            if not login_button:
                logger.error("Could not find login button")
                return False
            
            logger.info("Clicking login button...")
            login_button.click()
            time.sleep(5)  # Wait for login to process
            
            # Wait for login to complete
            logger.info("Waiting for login to complete...")
            
            # Check for successful login
            try:
                self.page.wait_for_url('**/feed/**', timeout=30000)
                logger.info("✓ Successfully logged in to LinkedIn (URL changed to feed)")
                self._save_session_status()
                return True
            except PlaywrightTimeoutError:
                pass
            
            # Alternative: check for feed element
            try:
                self.page.wait_for_selector('[data-test-id="feed"]', timeout=10000)
                logger.info("✓ Successfully logged in to LinkedIn (feed detected)")
                self._save_session_status()
                return True
            except:
                pass
            
            # Check current URL
            current_url = self.page.url
            logger.info(f"Current URL: {current_url}")
            
            # If we're not on login page anymore, consider it success
            if '/login' not in current_url and '/checkpoint' not in current_url:
                logger.info("✓ Login appears successful (not on login page)")
                self._save_session_status()
                return True
            
            logger.error("Login may have failed - still on login page")
            return False
                    
        except Exception as e:
            logger.error(f"Login error: {e}")
            return False
    
    def _save_session_status(self):
        """Save session status to file."""
        status_file = self.session_path.parent / 'linkedin_session_status.json'
        
        status = {
            'authenticated': True,
            'email': self.email,
            'last_login': datetime.now().isoformat(),
            'session_path': str(self.session_path)
        }
        
        with open(status_file, 'w') as f:
            json.dump(status, f, indent=2)
        
        logger.info(f"Session status saved to {status_file}")
    
    def load_session_status(self) -> Optional[Dict]:
        """Load session status from file."""
        status_file = self.session_path.parent / 'linkedin_session_status.json'
        
        if not status_file.exists():
            return None
        
        try:
            with open(status_file, 'r') as f:
                return json.load(f)
        except:
            return None
    
    def authenticate(self, headless: bool = False) -> bool:
        """
        Run complete authentication flow.
        
        Args:
            headless: Run browser without UI (default: False for first auth)
        
        Returns:
            True if authentication successful
        """
        logger.info("=" * 60)
        logger.info("LinkedIn Browser Authentication")
        logger.info("=" * 60)
        
        # Setup browser
        if not self.setup_browser(headless=headless):
            return False
        
        try:
            # Wait for browser to fully load
            time.sleep(3)
            
            # Check if already logged in
            logger.info("Checking login status...")
            if self.is_logged_in():
                logger.info("✓ Already authenticated!")
                return True
            
            # Login
            logger.info("Logging in to LinkedIn...")
            if self.login():
                logger.info("=" * 60)
                logger.info("🎉 Authentication successful!")
                logger.info("Session saved for future use.")
                logger.info("=" * 60)
                return True
            else:
                logger.error("❌ Authentication failed")
                logger.info("\nTROUBLESHOOTING:")
                logger.info("1. Check if you're already logged in Chrome")
                logger.info("2. Try logging in manually in the browser window")
                logger.info("3. Check for security verification prompts")
                logger.info("4. Wait 10 seconds, then close browser and try again")
                return False
                
        finally:
            # Keep browser open if headless=False for manual verification
            if not headless:
                logger.info("\nBrowser will remain open for 15 seconds...")
                logger.info("If login failed, you can try logging in manually.")
                time.sleep(15)
            self.close()
    
    def test_authentication(self) -> bool:
        """Test if authentication is working."""
        logger.info("Testing LinkedIn authentication...")
        
        if not self.setup_browser(headless=True):
            return False
        
        try:
            if self.is_logged_in():
                logger.info("✓ Authentication test successful!")
                
                # Get profile name
                try:
                    self.page.goto(self.LINKEDIN_URL, wait_until='domcontentloaded', timeout=15000)
                    time.sleep(2)
                    
                    # Try to get user name from nav
                    name_element = self.page.locator('span[dir="ltr"]').first
                    if name_element and name_element.is_visible():
                        name = name_element.text_content()
                        logger.info(f"Logged in as: {name}")
                except:
                    pass
                
                return True
            else:
                logger.error("❌ Not logged in")
                return False
                
        finally:
            self.close()
    
    def close(self):
        """Close browser."""
        try:
            if self.page:
                self.page.close()
            if self.context:
                self.context.close()
            logger.info("Browser closed")
        except:
            pass


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='LinkedIn Browser Authentication')
    parser.add_argument('--test', action='store_true', help='Test authentication')
    parser.add_argument('--reauth', action='store_true', help='Force re-authentication')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    
    args = parser.parse_args()
    
    try:
        auth = LinkedInBrowserAuth()
        
        if args.test:
            # Test authentication
            success = auth.test_authentication()
            sys.exit(0 if success else 1)
        
        elif args.reauth:
            # Force re-authentication
            logger.info("Forcing re-authentication...")
            # Clear session
            import shutil
            if auth.session_path.exists():
                shutil.rmtree(auth.session_path)
                logger.info("Cleared old session")
            
            success = auth.authenticate(headless=args.headless)
            sys.exit(0 if success else 1)
        
        else:
            # Full authentication
            success = auth.authenticate(headless=args.headless)
            sys.exit(0 if success else 1)
    
    except ValueError as e:
        logger.error(f"❌ Configuration error: {e}")
        logger.error("\nMake sure LINKEDIN_EMAIL and LINKEDIN_PASSWORD are set in .env")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
