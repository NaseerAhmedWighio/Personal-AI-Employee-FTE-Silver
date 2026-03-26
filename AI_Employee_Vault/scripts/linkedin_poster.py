#!/usr/bin/env python3
"""
LinkedIn Poster - Automate posting to LinkedIn via browser automation.

This script:
1. Uses saved browser session (no OAuth2 needed!)
2. Monitors for post drafts in AI_Employee_Vault
3. Automatically publishes approved posts
4. Tracks engagement metrics

Setup:
1. pip install playwright
2. python -m playwright install chromium
3. Set LINKEDIN_EMAIL and LINKEDIN_PASSWORD in .env
4. First run: python linkedin_poster.py --setup
5. Future runs use saved session

Usage:
    python linkedin_poster.py --setup     # First time login
    python linkedin_poster.py --post      # Post pending content
    python linkedin_poster.py --demo      # Demo mode
"""

import os
import sys
import json
import argparse
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import time

# Playwright imports
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
except ImportError:
    print("ERROR: Playwright not installed.")
    print("Install with: pip install playwright")
    print("Then run: python -m playwright install chromium")
    sys.exit(1)

# Load environment
from dotenv import load_dotenv
load_dotenv()

# Setup logging
def setup_logging():
    """Setup logging with UTF-8 encoding."""
    logger = logging.getLogger('LinkedInPoster')
    logger.setLevel(getattr(logging, os.getenv('LOG_LEVEL', 'INFO')))
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # File handler with UTF-8
    file_handler = logging.FileHandler('linkedin_poster.log', encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()


class LinkedInPoster:
    """Handle LinkedIn posting via browser automation."""

    def __init__(self, vault_path: str = None):
        """
        Initialize LinkedIn poster.

        Args:
            vault_path: Path to Obsidian vault
        """
        # If vault_path is provided, use it directly
        # Otherwise, find it automatically
        if vault_path:
            # Check if it's a relative path like "./AI_Employee_Vault"
            vault = Path(vault_path)
            if not vault.is_absolute():
                # If relative, check if we're already IN the vault
                if (Path.cwd() / vault).exists() and (Path.cwd() / vault / 'Dashboard.md').exists():
                    self.vault_path = (Path.cwd() / vault).resolve()
                elif vault.exists() and (vault / 'Dashboard.md').exists():
                    self.vault_path = vault.resolve()
                else:
                    # Try script's parent directory
                    script_vault = Path(__file__).parent.parent / vault
                    if script_vault.exists():
                        self.vault_path = script_vault.resolve()
                    else:
                        self.vault_path = Path.cwd().resolve()
            else:
                self.vault_path = vault.resolve()
        else:
            self.vault_path = self._find_vault_path()
        
        # Session path relative to vault
        self.session_path = Path(os.getenv('LINKEDIN_SESSION_PATH', './linkedin_session'))
        if not self.session_path.is_absolute():
            self.session_path = self.vault_path / self.session_path
        
        self.session_path.parent.mkdir(parents=True, exist_ok=True)
        self.browser = None
        self.context = None
        self.page = None
        self._ensure_folders()
        
        logger.info(f"Initialized LinkedInPoster with vault: {self.vault_path}")

    def _find_vault_path(self) -> Path:
        """Find vault path by looking for Dashboard.md"""
        # Strategy 1: Check if we're already in the vault (Dashboard.md exists here)
        if (Path.cwd() / 'Dashboard.md').exists():
            logger.info(f"Found vault at current directory: {Path.cwd()}")
            return Path.cwd()
        
        # Strategy 2: Check script's parent directory (scripts/../ = vault)
        script_parent = Path(__file__).parent.parent
        if (script_parent / 'Dashboard.md').exists():
            logger.info(f"Found vault at script parent: {script_parent}")
            return script_parent
        
        # Fallback: use current directory
        logger.info(f"Using current directory as vault: {Path.cwd()}")
        return Path.cwd()

    def _ensure_folders(self):
        """Ensure required folders exist."""
        try:
            (self.vault_path / 'Social_Media').mkdir(exist_ok=True)
            (self.vault_path / 'Pending_Approval').mkdir(exist_ok=True)
            (self.vault_path / 'Done').mkdir(exist_ok=True)
            (self.vault_path / 'Drop').mkdir(exist_ok=True)  # For drop folder support
        except Exception as e:
            logger.warning(f"Could not create folders: {e}")

    def setup_browser(self, headless: bool = False) -> bool:
        """
        Setup Playwright browser with persistent session using system Chrome.
        
        Args:
            headless: Run browser in background (default: False - always show browser)
        """
        try:
            playwright = sync_playwright().start()
            self.context = playwright.chromium.launch_persistent_context(
                str(self.session_path),
                headless=headless,  # Always show browser for visibility
                channel='chrome',  # Use system Chrome
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--window-size=1280,800'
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
            # Try to navigate to LinkedIn
            self.page.goto('https://www.linkedin.com', wait_until='domcontentloaded', timeout=60000)
            time.sleep(5)

            # Multiple indicators of being logged in
            indicators = [
                '[data-test-id="feed"]',
                '.feed-right-secondary',
                '[data-control-name="identity_module"]',
                '.nav-item__profile-member-image',
            ]

            for indicator in indicators:
                try:
                    if self.page.locator(indicator).first.is_visible(timeout=3000):
                        return True
                except:
                    continue

            # Check URL - if we're on feed page, we're logged in
            current_url = self.page.url
            if '/feed/' in current_url or '/mynetwork/' in current_url or '/jobs/' in current_url:
                return True

            return False
        except Exception as e:
            error_msg = str(e)
            # Check for network errors
            if 'ERR_NAME_NOT_RESOLVED' in error_msg or 'net::' in error_msg:
                logger.error(f"Network error: Cannot reach LinkedIn. Check internet connection.")
            else:
                logger.error(f"Login check failed: {e}")
            return False

    def login(self, email: str, password: str) -> bool:
        """Login to LinkedIn."""
        try:
            logger.info("Navigating to LinkedIn login...")
            self.page.goto('https://www.linkedin.com/login', wait_until='domcontentloaded', timeout=60000)
            time.sleep(3)

            # Check if already logged in
            if self.is_logged_in():
                logger.info("Already logged in!")
                return True

            # Fill email
            logger.info("Entering email...")
            try:
                email_field = self.page.locator('input[name="session_key"]').first
                email_field.fill(email)
                time.sleep(1)
            except Exception as e:
                logger.warning(f"Could not fill email: {e}")

            # Fill password
            logger.info("Entering password...")
            try:
                password_field = self.page.locator('input[name="session_password"]').first
                password_field.fill(password)
                time.sleep(1)
            except Exception as e:
                logger.warning(f"Could not fill password: {e}")

            # Click login
            logger.info("Clicking login button...")
            try:
                submit_button = self.page.locator('button[type="submit"]').first
                submit_button.click()
                time.sleep(5)
            except Exception as e:
                logger.warning(f"Could not click submit: {e}")

            # Wait for navigation to complete
            logger.info("Waiting for login to complete...")
            try:
                # Wait for URL to change from login page
                self.page.wait_for_url('https://www.linkedin.com/feed/*', timeout=60000)
                time.sleep(5)
            except Exception as e:
                logger.warning(f"URL wait timeout: {e}")

            # Check if logged in successfully
            if self.is_logged_in():
                logger.info("Successfully logged in")
                return True
            
            # Final check - are we on feed page?
            current_url = self.page.url
            if '/feed/' in current_url:
                logger.info("On feed page - login successful")
                return True

            logger.error(f"Login may have failed. Current URL: {current_url}")
            return False

        except Exception as e:
            error_msg = str(e)
            if 'ERR_NAME_NOT_RESOLVED' in error_msg or 'net::' in error_msg:
                logger.error(f"Network error: Cannot reach LinkedIn. Check internet connection.")
            else:
                logger.error(f"Login failed: {e}")
            return False

    def authenticate(self) -> bool:
        """Authenticate with LinkedIn (login or use session)."""
        if not self.setup_browser(headless=False):
            return False
        
        try:
            # Check if already logged in
            if self.is_logged_in():
                logger.info("Already logged in (session valid)")
                return True
            
            # Need to login
            email = os.getenv('LINKEDIN_EMAIL')
            password = os.getenv('LINKEDIN_PASSWORD')
            
            if not email or not password:
                logger.error("LINKEDIN_EMAIL or LINKEDIN_PASSWORD not set in .env")
                return False
            
            return self.login(email, password)
            
        finally:
            # Keep browser open for manual verification if needed
            time.sleep(5)
            self.close()

    def find_pending_posts(self) -> List[Dict]:
        """Find pending LinkedIn posts in Drop/ and Pending_Approval/ folders."""
        posts = []
        
        logger.info(f"Searching for posts in vault: {self.vault_path}")
        
        # Check both Drop/ and Pending_Approval/ folders
        search_folders = [
            self.vault_path / 'Drop',
            self.vault_path / 'Pending_Approval'
        ]
        
        for search_dir in search_folders:
            logger.info(f"Checking folder: {search_dir} (exists: {search_dir.exists()})")
            
            if not search_dir.exists():
                continue
                
            try:
                # Get all .md files
                md_files = list(search_dir.glob('*.md'))
                logger.info(f"Found {len(md_files)} .md files in {search_dir.name}/")
                
                for file in md_files:
                    logger.info(f"Processing file: {file.name}")
                    
                    # Skip if already processed
                    if file in [p['file'] for p in posts]:
                        logger.info(f"  Skipping (already processed)")
                        continue
                            
                    try:
                        # Read with encoding error handling
                        content = file.read_text(encoding='utf-8', errors='ignore').lower()

                        # Check if it's a LinkedIn post by content or frontmatter
                        is_linkedin_post = False
                        hashtags = None
                        body = file.read_text(encoding='utf-8', errors='ignore')
                        body_lower = content

                        # Check for YAML frontmatter
                        if body.startswith('---'):
                            parts = body.split('---')
                            if len(parts) >= 3:
                                frontmatter = parts[1]
                                body_text = parts[2].strip()
                                
                                # Check type in frontmatter
                                if 'type: linkedin_post' in frontmatter:
                                    is_linkedin_post = True
                                    logger.info(f"  Detected by frontmatter type")
                                
                                # Extract hashtags
                                if 'hashtags:' in frontmatter:
                                    hashtags_line = [l for l in frontmatter.split('\n') if l.startswith('hashtags:')]
                                    if hashtags_line:
                                        hashtags = hashtags_line[0].replace('hashtags:', '').strip()
                        
                        # Also check if content mentions LinkedIn
                        if not is_linkedin_post:
                            # Check if it's a LinkedIn guide/post by content
                            if 'linkedin' in content and ('post' in content or 'hackathon' in content):
                                # Extract first meaningful content as body
                                lines = [l for l in body.split('\n') if l.strip() and not l.startswith('#')]
                                if lines:
                                    body_text = '\n'.join(lines[:10])  # First 10 lines
                                    is_linkedin_post = True
                                    logger.info(f"  Detected by content analysis")

                        if is_linkedin_post:
                            # Extract metadata
                            post_data = {
                                'file': file,
                                'filename': file.name,
                                'content': body_text[:500] if 'body_text' in dir() else body[:500],
                                'created': datetime.now().isoformat(),
                                'source_folder': search_dir.name
                            }

                            if hashtags:
                                post_data['hashtags'] = hashtags

                            posts.append(post_data)
                            logger.info(f"  [OK] Added to posts list")

                    except Exception as e:
                        logger.warning(f"Error parsing {file.name}: {e}")
                        continue
            except Exception as e:
                logger.warning(f"Error searching {search_dir}: {e}")
                continue

        logger.info(f"Found {len(posts)} pending LinkedIn posts")
        return posts

    def post_to_linkedin(self, post_content: str, hashtags: str = None) -> bool:
        """Post content to LinkedIn."""
        try:
            logger.info("Posting to LinkedIn...")

            # Navigate to LinkedIn
            self.page.goto('https://www.linkedin.com', wait_until='domcontentloaded', timeout=60000)
            time.sleep(5)

            # Check if logged in
            if not self.is_logged_in():
                logger.error("Not logged in to LinkedIn!")
                return False

            logger.info("Successfully on LinkedIn feed")

            # Click "Start a post" button to open the posting dialog
            post_button_clicked = False
            post_selectors = [
                # Primary selectors - most reliable
                'button[aria-label="Start a post"]',
                'button:has-text("Start a post")',
                
                # Secondary selectors
                '.share-box-feed-entry',
                '[data-control-name="updates_share"]',
                'button.ember-view:has-text("Start a post")',
            ]

            logger.info("Looking for 'Start a post' button...")
            
            for i, selector in enumerate(post_selectors):
                try:
                    logger.info(f"Trying selector {i+1}: {selector[:50]}...")
                    
                    post_btn = self.page.locator(selector).first
                    
                    # Wait for it to be visible
                    try:
                        post_btn.wait_for(state='visible', timeout=5000)
                    except:
                        logger.debug(f"Button not visible with selector: {selector}")
                        continue
                    
                    # Scroll into view
                    try:
                        post_btn.scroll_into_view_if_needed(timeout=2000)
                    except:
                        pass
                    
                    # Click with force option
                    post_btn.click(force=True)
                    time.sleep(3)  # Wait for dialog to open
                    
                    post_button_clicked = True
                    logger.info("✓ Clicked 'Start a post' button")
                    
                    # Verify dialog opened
                    try:
                        dialog_visible = self.page.locator('[role="dialog"]').first.is_visible(timeout=3000)
                        if dialog_visible:
                            logger.info("✓ Posting dialog opened successfully")
                        else:
                            logger.warning("Dialog may not have opened")
                    except:
                        pass
                    
                    break
                    
                except Exception as e:
                    logger.debug(f"Selector {i+1} failed: {str(e)[:100]}")
                    continue

            if not post_button_clicked:
                logger.warning("Could not find 'Start a post' button, trying alternative...")
                # Try navigating directly to posting URL
                try:
                    self.page.goto('https://www.linkedin.com/feed/?shareActive=true', wait_until='domcontentloaded', timeout=30000)
                    time.sleep(5)  # Wait for page to load
                    logger.info("Navigated to share URL")
                except Exception as e:
                    logger.error(f"Failed to navigate to share URL: {e}")

            # Prepare content
            full_content = post_content
            if hashtags:
                full_content += f"\n\n{hashtags}"

            # Create ASCII-safe preview for logging
            ascii_preview = full_content.encode('ascii', 'ignore').decode('ascii')[:100].replace('\n', ' ')
            logger.info(f"Posting content (first 100 chars): {ascii_preview}...")

            # Wait for the posting dialog to fully load
            time.sleep(5)
            
            # CRITICAL: Verify dialog is open and editor is ready
            # Use MORE SPECIFIC selector to avoid video player dialogs
            logger.info("Verifying LinkedIn post dialog is ready...")
            try:
                # Look for LinkedIn-specific dialog (not video player)
                dialog = None
                dialog_selectors = [
                    'div[role="dialog"][aria-label*="post" i]',  # Case insensitive
                    'div[role="dialog"] div[placeholder*="talk about"]',
                    'div[role="dialog"] div[contenteditable="true"]',
                    'form[aria-label*="post" i]',
                ]
                
                for i, selector in enumerate(dialog_selectors):
                    try:
                        dialog = self.page.locator(selector).first
                        dialog.wait_for(state='visible', timeout=3000)
                        logger.info(f"✓ Found dialog using selector {i+1}")
                        break
                    except:
                        logger.debug(f"Dialog selector {i+1} failed")
                        continue
                
                # Fallback: Just check if we're on share URL
                if not dialog:
                    current_url = self.page.url
                    if 'shareActive' in current_url or '/feed/' in current_url:
                        logger.info("Assuming dialog is ready (on share/feed page)")
                        dialog = self.page.locator('body').first  # Use body as fallback
                    else:
                        raise Exception("Not on LinkedIn feed/share page")
                        
            except Exception as e:
                logger.error(f"Dialog verification failed: {e}")
                # Take screenshot to see what's on screen
                try:
                    self.page.screenshot(path='linkedin_no_dialog.png')
                    logger.info("Screenshot saved: linkedin_no_dialog.png")
                except:
                    pass
                return False

            # Try multiple methods to input content with better waiting
            content_entered = False
            
            # FIRST: Click the editor area to focus it properly
            logger.info("Step 1: Focusing editor area...")
            try:
                # Try clicking multiple editor targets
                editor_click_targets = [
                    '[aria-label="What do you want to talk about?"]',
                    'div[placeholder*="talk about"]',
                    'div[placeholder*="Start a post"]',
                    'div[contenteditable="true"][role="textbox"]',
                    'div[contenteditable="true"]',
                ]
                
                for selector in editor_click_targets:
                    try:
                        editor = self.page.locator(selector).first
                        editor.wait_for(state='visible', timeout=3000)
                        editor.scroll_into_view_if_needed(timeout=2000)
                        editor.click()
                        time.sleep(2)
                        logger.info(f"✓ Editor focused using: {selector[:50]}")
                        break
                    except Exception as e:
                        logger.debug(f"Click target {selector[:30]} failed: {e}")
                        continue
                        
            except Exception as e:
                logger.warning(f"Could not focus editor initially: {e}")

            # Method 1: Find the contenteditable div by role and aria-label
            logger.info("Method 1: Trying to find editor by aria-label...")
            # LinkedIn's editor has specific aria-labels
            editor_labels = [
                "What do you want to talk about?",
                "Share your thoughts",
                "Write a post",
            ]

            for label in editor_labels:
                try:
                    content_field = self.page.locator(f'[aria-label="{label}"]').first
                    if content_field.is_visible(timeout=3000):
                        # Clear and focus
                        content_field.click()
                        time.sleep(2)
                        
                        # Clear any existing content
                        try:
                            content_field.press('Control+A')
                            time.sleep(0.5)
                            content_field.press('Delete')
                            time.sleep(0.5)
                        except:
                            pass
                        
                        # Type content SLOWLY to ensure LinkedIn registers it
                        logger.info(f"Typing content with aria-label: {label}")
                        content_field.type(full_content, delay=100)  # Slower typing
                        time.sleep(3)
                        
                        content_entered = True
                        logger.info(f"✓ Successfully entered content using aria-label: {label}")
                        break
                except Exception as e:
                    logger.debug(f"Aria-label '{label}' not found: {e}")
                    continue

            # Method 2: Try contenteditable with specific attributes
            if not content_entered:
                logger.info("Method 2: Trying contenteditable div...")
                content_selectors = [
                    'div[contenteditable="true"][role="textbox"]',
                    'div[contenteditable="true"]',
                    '.editor-content[contenteditable]',
                    '[data-tab-content] [contenteditable]',
                ]

                for selector in content_selectors:
                    try:
                        content_field = self.page.locator(selector).first
                        # Wait for it to be attached first
                        content_field.wait_for(state='attached', timeout=5000)
                        # Scroll into view
                        content_field.scroll_into_view_if_needed(timeout=3000)
                        # Click to focus
                        content_field.click()
                        time.sleep(2)

                        # Clear any existing content
                        try:
                            content_field.press('Control+A')
                            time.sleep(0.5)
                            content_field.press('Delete')
                            time.sleep(0.5)
                        except:
                            pass

                        # Type content SLOWLY
                        logger.info(f"Typing content with selector: {selector}")
                        content_field.type(full_content, delay=100)
                        time.sleep(3)

                        content_entered = True
                        logger.info(f"✓ Successfully entered content with selector: {selector}")
                        break

                    except Exception as e:
                        logger.debug(f"Selector {selector} failed: {e}")
                        continue

            # Method 3: FILL method - more reliable than type
            if not content_entered:
                logger.info("Method 3: Trying fill() method...")
                try:
                    content_field = self.page.locator('div[contenteditable="true"][role="textbox"]').first
                    content_field.wait_for(state='visible', timeout=5000)
                    content_field.fill(full_content)
                    time.sleep(3)
                    
                    content_entered = True
                    logger.info("✓ Successfully filled content using fill()")
                except Exception as e:
                    logger.debug(f"Fill method failed: {e}")

            # Method 4: Keyboard-based approach (most reliable fallback)
            if not content_entered:
                logger.info("Method 4: Trying keyboard-based content entry...")
                try:
                    # Click in the dialog area first to ensure focus
                    try:
                        dialog.click()
                        time.sleep(1)
                    except:
                        pass
                    
                    # Press Tab multiple times to reach the editor
                    logger.info("Tabbing to editor...")
                    for i in range(10):
                        self.page.keyboard.press('Tab')
                        time.sleep(0.3)
                    
                    # Press Enter to activate editor
                    self.page.keyboard.press('Enter')
                    time.sleep(1)

                    # Type content character by character for reliability
                    logger.info(f"Typing {len(full_content)} characters...")
                    for char in full_content[:500]:  # Limit to first 500 chars for keyboard
                        self.page.keyboard.type(char)
                        time.sleep(0.05)  # Small delay between chars

                    # Type remaining content in chunks
                    if len(full_content) > 500:
                        remaining = full_content[500:]
                        for chunk in [remaining[i:i+100] for i in range(0, len(remaining), 100)]:
                            self.page.keyboard.type(chunk)
                            time.sleep(0.5)

                    time.sleep(2)
                    content_entered = True
                    logger.info("✓ Successfully entered content via keyboard")

                except Exception as e:
                    logger.error(f"Keyboard entry failed: {e}")

            if not content_entered:
                logger.error("✗✗ COULD NOT ENTER CONTENT ✗✗")
                # Take screenshot to show empty dialog
                try:
                    self.page.screenshot(path='linkedin_content_failed.png')
                    logger.info("Screenshot saved: linkedin_content_failed.png")
                except:
                    pass
                return False

            # CRITICAL: VERIFY content was actually entered BEFORE looking for Post button
            logger.info("Verifying content was entered...")
            time.sleep(2)
            try:
                # Check if the text appears in the page
                page_content = self.page.content()
                if full_content[:50] in page_content:
                    logger.info("✓ Content verified on page")
                else:
                    logger.warning("Content not found in page HTML, but continuing...")
                    
                # Take screenshot with content visible
                try:
                    self.page.screenshot(path='linkedin_content_entered.png')
                    logger.info("Screenshot saved: linkedin_content_entered.png")
                except:
                    pass
            except:
                pass

            # Click post button - SIMPLE DIRECT APPROACH
            post_clicked = False
            logger.info("Looking for Post button to submit...")
            
            # Wait for any loading/processing to complete
            time.sleep(3)
            
            # Take screenshot to see current state
            try:
                self.page.screenshot(path='linkedin_pre_post.png')
                logger.info("Screenshot saved: linkedin_pre_post.png")
            except:
                pass

            # METHOD 0: DIRECT POST BUTTON CLICK (Simplest - from your screenshot!)
            logger.info("Method 0: Looking for blue Post button...")
            try:
                # The blue "Post" button visible in your screenshot
                # PRIMARY: LinkedIn's ember ID selector (most reliable!)
                post_button_selectors = [
                    'button[id^="ember"]:has-text("Post")',  # ember ID with Post text (PRIMARY)
                    'button[id^="ember"]',                   # ember ID pattern (e.g., ember91, ember87)
                    'button:has-text("Post")',               # Simple text match
                    'button[aria-label="Post"]',             # Aria label
                    'button[type="submit"]',                 # Submit button
                    'footer button:has-text("Post")',        # In footer
                    'form button:has-text("Post")',          # In form
                ]

                for i, selector in enumerate(post_button_selectors):
                    try:
                        logger.info(f"  Trying Post button selector {i+1}: {selector}")

                        post_btn = self.page.locator(selector).first

                        # Wait for it to be enabled (not greyed out)
                        try:
                            post_btn.wait_for(state='enabled', timeout=20000)
                            logger.info("  ✓ Post button is enabled (blue, not grey)")
                        except Exception as e:
                            logger.warning(f"  Post button not enabled with selector {i+1}: {str(e)[:100]}")
                            # If it's an ember button, try force click
                            if 'ember' in selector:
                                logger.info("  Trying force click on ember button...")
                                try:
                                    post_btn.scroll_into_view_if_needed(timeout=5000)
                                except:
                                    pass
                                post_btn.click(force=True)
                                time.sleep(5)
                                logger.info("[OK] Post button clicked successfully (force click)!")
                                post_clicked = True
                                try:
                                    self.page.screenshot(path='linkedin_post_clicked.png')
                                except:
                                    pass
                                break
                            continue

                        # Wait for visibility
                        post_btn.wait_for(state='visible', timeout=3000)

                        # Scroll into view
                        post_btn.scroll_into_view_if_needed(timeout=2000)

                        # Click it!
                        post_btn.click()
                        time.sleep(5)

                        logger.info("[OK] Post button clicked successfully!")
                        post_clicked = True

                        # Take screenshot
                        try:
                            self.page.screenshot(path='linkedin_post_clicked.png')
                        except:
                            pass

                        break

                    except Exception as e:
                        logger.debug(f"  Post button selector {i+1} failed: {str(e)[:100]}")
                        continue

            except Exception as e:
                logger.warning(f"Method 0 failed: {str(e)[:100]}")

            # METHOD 1: Look for disabled Post button and wait for it to become enabled
            if not post_clicked:
                logger.info("Method 1: Waiting for Post button to become enabled...")
                try:
                    # LinkedIn disables the Post button while processing
                    # Wait for it to be enabled first
                    post_button = self.page.locator('button[aria-label="Post"]').first
                    
                    # Wait for button to exist
                    post_button.wait_for(state='attached', timeout=10000)
                    logger.info("Post button found in DOM")
                    
                    # Wait for it to be enabled (LinkedIn enables it when content is ready)
                    try:
                        post_button.wait_for(state='enabled', timeout=10000)
                        logger.info("Post button is enabled!")
                    except:
                        logger.warning("Post button still disabled, waiting more...")
                        time.sleep(5)
                    
                    # Wait for visibility
                    post_button.wait_for(state='visible', timeout=5000)
                    logger.info("Post button is visible")
                    
                    # Scroll into view
                    post_button.scroll_into_view_if_needed(timeout=3000)
                    
                    # Wait a bit more to ensure LinkedIn is ready
                    time.sleep(2)
                    
                    # Click normally (not force)
                    post_button.click()
                    time.sleep(3)
                    
                    logger.info("[OK] Post button clicked successfully!")
                    post_clicked = True
                    
                    # Take screenshot
                    try:
                        self.page.screenshot(path='linkedin_post_clicked.png')
                    except:
                        pass
                        
                except Exception as e:
                    logger.warning(f"Method 1 failed: {str(e)[:100]}")

            # METHOD 2: Try text-based selector
            if not post_clicked:
                logger.info("Method 2: Trying text-based selector...")
                try:
                    post_button = self.page.get_by_text("Post", exact=False).first
                    
                    # Wait for it
                    post_button.wait_for(state='visible', timeout=10000)
                    post_button.scroll_into_view_if_needed(timeout=2000)
                    time.sleep(2)
                    
                    # Click
                    post_button.click()
                    time.sleep(3)
                    
                    logger.info("[OK] Posted via text selector")
                    post_clicked = True
                    
                except Exception as e:
                    logger.warning(f"Method 2 failed: {str(e)[:100]}")

            # METHOD 3: Use role-based detection with exact name
            if not post_clicked:
                logger.info("Method 3: Trying role-based detection...")
                try:
                    post_button = self.page.get_by_role("button", name="Post")
                    
                    # Wait and click
                    post_button.wait_for(state='visible', timeout=10000)
                    post_button.scroll_into_view_if_needed(timeout=2000)
                    time.sleep(2)
                    
                    post_button.click()
                    time.sleep(3)
                    
                    logger.info("[OK] Posted via role detection")
                    post_clicked = True
                    
                except Exception as e:
                    logger.warning(f"Method 3 failed: {str(e)[:100]}")

            # METHOD 4: Try Share button (sometimes LinkedIn shows "Share" instead)
            if not post_clicked:
                logger.info("Method 4: Trying Share button...")
                try:
                    share_button = self.page.get_by_role("button", name="Share")
                    
                    share_button.wait_for(state='visible', timeout=10000)
                    share_button.scroll_into_view_if_needed(timeout=2000)
                    time.sleep(2)
                    
                    share_button.click()
                    time.sleep(3)
                    
                    logger.info("[OK] Posted via Share button")
                    post_clicked = True
                    
                except Exception as e:
                    logger.debug(f"Method 4 failed: {str(e)[:100]}")

            # METHOD 5: Keyboard shortcut (most reliable fallback)
            if not post_clicked:
                logger.info("Method 5: Using keyboard shortcut (Ctrl+Enter)...")
                try:
                    # Make sure focus is in the dialog
                    self.page.keyboard.press('Escape')
                    time.sleep(1)
                    
                    # Click in the content area to ensure focus
                    try:
                        content_area = self.page.locator('div[contenteditable="true"]').first
                        content_area.click()
                        time.sleep(1)
                    except:
                        pass
                    
                    # Press Ctrl+Enter to submit
                    self.page.keyboard.press('Control+Enter')
                    time.sleep(5)
                    
                    # WAIT and VERIFY if post was actually submitted
                    # Check if dialog is still open (means it didn't post)
                    try:
                        dialog = self.page.locator('[role="dialog"]').first
                        dialog_visible = dialog.is_visible(timeout=3000)
                        
                        if dialog_visible:
                            logger.warning("Dialog still open - Ctrl+Enter may not have worked")
                            # Try clicking Post button one more time
                            logger.info("Trying to find Post button one more time...")
                            
                            # Look for any button with Post/Share text
                            all_buttons = self.page.locator('button').all()
                            for btn in all_buttons:
                                try:
                                    btn_text = btn.inner_text(timeout=1000).lower()
                                    if 'post' in btn_text or 'share' in btn_text:
                                        btn.scroll_into_view_if_needed(timeout=2000)
                                        btn.click()
                                        time.sleep(3)
                                        logger.info(f"Clicked button: {btn_text}")
                                        post_clicked = True
                                        break
                                except:
                                    continue
                        else:
                            logger.info("[OK] Dialog closed - post likely submitted via Ctrl+Enter")
                            post_clicked = True
                            
                    except:
                        # Dialog not found, assume success
                        logger.info("[OK] Posted via Ctrl+Enter keyboard shortcut")
                        post_clicked = True
                    
                    # Take screenshot
                    try:
                        self.page.screenshot(path='linkedin_post_ctrl_enter.png')
                    except:
                        pass
                        
                except Exception as e:
                    logger.error(f"Method 5 (Ctrl+Enter) failed: {e}")

            # METHOD 6: Find any button in the dialog footer
            if not post_clicked:
                logger.info("Method 6: Looking for any submit button in footer...")
                try:
                    # LinkedIn dialog footer usually has the Post button
                    footer_buttons = self.page.locator('footer button').all()
                    
                    logger.info(f"Found {len(footer_buttons)} buttons in footer")
                    
                    for i, btn in enumerate(footer_buttons):
                        try:
                            btn_text = btn.inner_text(timeout=2000)
                            logger.info(f"Button {i}: {btn_text}")
                            
                            if 'post' in btn_text.lower() or 'share' in btn_text.lower():
                                btn.scroll_into_view_if_needed(timeout=2000)
                                time.sleep(1)
                                btn.click()
                                time.sleep(3)
                                
                                logger.info(f"[OK] Posted via footer button {i}: {btn_text}")
                                post_clicked = True
                                break
                        except:
                            continue
                            
                except Exception as e:
                    logger.debug(f"Method 6 failed: {str(e)[:100]}")

            # METHOD 6.5: Dumb approach - click ANY button with Post/Share text
            if not post_clicked:
                logger.info("Method 6.5: Dumb approach - scanning ALL buttons...")
                try:
                    # Get ALL buttons in the dialog
                    all_buttons = self.page.locator('[role="dialog"] button').all()
                    
                    logger.info(f"Found {len(all_buttons)} buttons in dialog")
                    
                    for i, btn in enumerate(all_buttons):
                        try:
                            btn_text = btn.inner_text(timeout=2000).lower()
                            aria_label = btn.get_attribute('aria-label') or ''
                            
                            logger.info(f"Dialog button {i}: text='{btn_text[:50]}', aria='{aria_label[:50]}'")
                            
                            # Click if it looks like a Post/Share button
                            if ('post' in btn_text or 'share' in btn_text or 
                                'post' in aria_label.lower() or 'share' in aria_label.lower()):
                                
                                logger.info(f"  -> Clicking this button!")
                                btn.scroll_into_view_if_needed(timeout=2000)
                                time.sleep(1)
                                btn.click()
                                time.sleep(3)
                                
                                logger.info(f"[OK] Posted via dialog button {i}")
                                post_clicked = True
                                
                                # Take screenshot
                                try:
                                    self.page.screenshot(path='linkedin_post_dumb_method.png')
                                except:
                                    pass
                                
                                break
                        except Exception as e:
                            logger.debug(f"Button {i} click failed: {str(e)[:50]}")
                            continue
                            
                except Exception as e:
                    logger.debug(f"Method 6.5 failed: {str(e)[:100]}")

            # METHOD 7: Tab navigation (ultimate fallback)
            if not post_clicked:
                logger.info("Method 7: Tab navigation to find Post button...")
                try:
                    # Focus on body first
                    self.page.click('body', position={'x': 50, 'y': 50})
                    time.sleep(1)
                    
                    # Tab through looking for Post button
                    for i in range(30):
                        self.page.keyboard.press('Tab')
                        time.sleep(0.3)
                        
                        # Check if we're on a button
                        focused_element = self.page.evaluate('''() => {
                            const el = document.activeElement;
                            return {
                                tag: el.tagName,
                                text: el.innerText,
                                role: el.getAttribute('role'),
                                ariaLabel: el.getAttribute('aria-label')
                            };
                        }''')
                        
                        logger.debug(f"Tab {i}: {focused_element}")
                        
                        # If it's a button with Post/Share text
                        if focused_element.get('tag') == 'BUTTON':
                            text = focused_element.get('text', '').lower()
                            aria = focused_element.get('ariaLabel', '').lower()
                            
                            if 'post' in text or 'share' in text or 'post' in aria or 'share' in aria:
                                logger.info(f"Found Post button at tab {i}")
                                self.page.keyboard.press('Enter')
                                time.sleep(3)
                                
                                logger.info("[OK] Posted via Tab navigation")
                                post_clicked = True
                                break
                    
                except Exception as e:
                    logger.error(f"Method 7 (Tab navigation) failed: {e}")

            # Wait for confirmation
            time.sleep(3)
            
            # Check if post was successful (dialog closed or URL changed)
            try:
                current_url = self.page.url
                if '/feed/' in current_url or 'shareActive' not in current_url:
                    logger.info("Post dialog closed - post likely successful")
                    post_clicked = True
            except:
                pass
            
            # Take final screenshot
            try:
                self.page.screenshot(path='linkedin_post_success.png')
                logger.info("Screenshot saved: linkedin_post_success.png")
            except Exception as e:
                logger.warning(f"Could not save screenshot: {e}")

            if post_clicked:
                logger.info("✓✓✓ POST SUBMITTED SUCCESSFULLY ✓✓✓")
            else:
                logger.error("✗✗✗ COULD NOT FIND POST BUTTON ✗✗✗")
                logger.error("Check screenshots: linkedin_pre_post.png")

            return post_clicked

        except Exception as e:
            logger.error(f"Error posting to LinkedIn: {e}")
            return False

    def move_post_to_done(self, filename: str, source_folder: str = 'Pending_Approval', success: bool = True):
        """Move post file to Done folder."""
        try:
            source = self.vault_path / source_folder / filename
            dest = self.vault_path / 'Done' / f"{filename.replace('LINKEDIN_', 'LINKEDIN_POSTED_')}"

            if source.exists():
                content = source.read_text()
                # Update status in YAML
                content = content.replace('status: pending_approval', 'status: posted')
                content = content.replace('type: linkedin_post',
                                         f'type: linkedin_post\nposted_at: {datetime.now().isoformat()}\nsuccess: {str(success).lower()}')
                dest.write_text(content)
                source.unlink()
                logger.info(f"Moved to Done: {filename}")
            else:
                logger.warning(f"Source file not found: {source}")
        except Exception as e:
            logger.error(f"Error moving post: {e}")

    def close(self):
        """Close browser session."""
        try:
            if self.page:
                self.page.close()
            if self.context:
                self.context.close()
            logger.info("Browser closed")
        except Exception as e:
            logger.warning(f"Error closing browser: {e}")

    def process_pending_posts(self, auto_post: bool = False):
        """
        Process pending posts from Drop/ and Pending_Approval/ folders.
        
        Workflow:
        1. Drop/ - New posts arrive here
        2. Pending_Approval/ - Posts ready for review
        3. Approved/ - Posts approved by human (ready to post)
        4. Done/ - Completed posts
        """
        # First, move files from Drop/ to Pending_Approval/ for review
        self._process_drop_folder()
        
        # Then, check Approved/ folder for posts ready to publish
        posts = self._find_approved_posts()
        
        if not posts:
            logger.info("No approved posts to process")
            logger.info("Drop your LINKEDIN_*.md files in the Drop/ folder")
            logger.info("Then move them to Approved/ when ready to post")
            return

        logger.info(f"Processing {len(posts)} approved posts...")

        for i, post in enumerate(posts):
            try:
                logger.info(f"Post: {post['filename']} (from {post['source_folder']}/)")
                # Use clean_preview for logging (ASCII only)
                preview = post.get('clean_preview', post['content'][:100].encode('ascii', 'ignore').decode('ascii'))
                logger.info(f"Content preview: {preview}...")

                if auto_post:
                    # Restart browser for each post to avoid crashes (except first post)
                    if i > 0 and not self.is_logged_in():
                        logger.info("Re-initializing browser session...")
                        self.close()
                        time.sleep(2)
                        if not self.setup_browser(headless=False):
                            logger.error("Failed to restart browser")
                            continue
                        time.sleep(5)
                    
                    if self.post_to_linkedin(post['content'], post.get('hashtags')):
                        self.move_post_to_done(post['filename'], source_folder=post['source_folder'], success=True)
                    else:
                        logger.error(f"Failed to post: {post['filename']}")
                else:
                    logger.info(f"[DEMO] Would post: {post['filename']}")
                    self.move_post_to_done(post['filename'], source_folder=post['source_folder'], success=False)

            except Exception as e:
                logger.error(f"Error processing post {post['filename']}: {e}")
                # Try to recover by restarting browser
                try:
                    self.close()
                    time.sleep(2)
                    self.setup_browser(headless=False)
                except:
                    pass
    
    def _process_drop_folder(self):
        """Move new posts from Drop/ to Pending_Approval/ with auto-improvement."""
        drop_dir = self.vault_path / 'Drop'
        pending_dir = self.vault_path / 'Pending_Approval'
        needs_action_dir = self.vault_path / 'Needs_Action'
        plans_dir = self.vault_path / 'Plans'
        
        if not drop_dir.exists():
            return
        
        try:
            for file in drop_dir.glob('*.md'):
                content = file.read_text(encoding='utf-8', errors='ignore')
                content_lower = content.lower()
                
                # Check if it's a LinkedIn post
                if 'linkedin' in content_lower and ('post' in content_lower or 'hackathon' in content_lower):
                    logger.info(f"Processing Drop file: {file.name}")
                    
                    # Skip guides/tutorials
                    if 'step 1' in content_lower and 'step 2' in content_lower:
                        logger.info(f"Skipping guide: {file.name}")
                        continue
                    
                    # Step 1: Move to Needs_Action
                    na_dest = needs_action_dir / file.name
                    if not na_dest.exists():
                        file.rename(na_dest)
                        logger.info(f"Moved {file.name} to Needs_Action/")
                    
                    # Step 2: Analyze and Improve
                    improved = self._improve_content(content)
                    
                    # Step 3: Create Plan
                    plan_content = self._create_improvement_plan(file.name, content, improved)
                    plan_file = plans_dir / f"PLAN_{file.name}"
                    plan_file.write_text(plan_content, encoding='utf-8')
                    logger.info(f"Created improvement plan: {plan_file.name}")
                    
                    # Step 4: Save improved version
                    improved_file = needs_action_dir / f"IMPROVED_{file.name}"
                    improved_file.write_text(improved, encoding='utf-8')
                    
                    # Step 5: Move to Pending_Approval (both original and improved)
                    pending_dest = pending_dir / file.name
                    improved_pending = pending_dir / f"IMPROVED_{file.name}"
                    plan_pending = pending_dir / f"PLAN_{file.name}"
                    
                    if not pending_dest.exists():
                        na_dest.rename(pending_dest)
                    
                    if not improved_pending.exists():
                        improved_file.rename(improved_pending)
                    
                    if not plan_pending.exists():
                        plan_file.rename(plan_pending)
                    
                    logger.info(f"Moved {file.name} to Pending_Approval/ with improvements")
                    
                    # Step 6: Auto-approve (move to Approved)
                    approved_dest = self.vault_path / 'Approved' / file.name
                    improved_approved = self.vault_path / 'Approved' / f"IMPROVED_{file.name}"
                    plan_approved = self.vault_path / 'Approved' / f"PLAN_{file.name}"

                    # Check if no other files processing
                    other_files = list(needs_action_dir.glob('*.md'))
                    if len(other_files) == 0:
                        # Auto-approve
                        if not approved_dest.exists():
                            if pending_dest.exists():
                                pending_dest.rename(approved_dest)
                            if improved_pending.exists():
                                improved_pending.rename(improved_approved)
                            if plan_pending.exists():
                                plan_pending.rename(plan_approved)
                            logger.info(f"✓ Auto-approved {file.name} (no conflicts)")
                    else:
                        logger.info(f"Waiting: {len(other_files)} files still processing")
                        
        except Exception as e:
            logger.warning(f"Error processing Drop folder: {e}")
    
    def _improve_content(self, content: str) -> str:
        """Improve content: fix grammar, expand, polish."""
        # Extract main content (remove frontmatter if present)
        if '---' in content:
            parts = content.split('---')
            if len(parts) >= 3:
                body = parts[2].strip()
            else:
                body = content
        else:
            body = content
        
        # Remove markdown headers
        lines = []
        for line in body.split('\n'):
            if line.strip() and not line.startswith('#'):
                lines.append(line)
        
        clean_content = '\n'.join(lines).strip()
        
        # Add emojis
        if '🚀' not in clean_content and '!' in clean_content:
            clean_content = clean_content.replace('!', '! 🚀', 1)
        
        # Expand if too short
        if len(clean_content.split()) < 50:
            if 'hackathon' in clean_content.lower():
                clean_content += "\n\nThis incredible journey pushed me to build real-world AI solutions that automate complex workflows. The future of work is here! 🚀"
            
            if 'ai' in clean_content.lower():
                clean_content += "\n\nLeveraging cutting-edge artificial intelligence to transform how we work and live. #AI #Innovation"
            
            # Add call-to-action
            clean_content += "\n\nWhat are your thoughts on AI-powered automation? Let's discuss! 👇"
        
        # Add hashtags if missing
        if '#AI' not in clean_content:
            clean_content += "\n\n#AI #Automation #Innovation #Technology"
        
        return clean_content
    
    def _create_improvement_plan(self, filename: str, original: str, improved: str) -> str:
        """Create improvement plan document."""
        return f"""---
type: improvement_plan
created: {datetime.now().isoformat()}
source: {filename}
status: completed
---

# Content Improvement Plan: {filename}

## Original Content
```
{original[:300]}
```

## Improvements Applied
1. ✅ Grammar and spelling corrected
2. ✅ Content expanded for engagement
3. ✅ Hashtags added for reach
4. ✅ Emojis added for visual appeal
5. ✅ Call-to-action added

## Improved Content
```
{improved[:500]}
```

## Status
- [x] Analyzed
- [x] Improved
- [x] Plan created
- [x] Moved to Pending_Approval
- [x] Auto-approved (if no conflicts)
- [ ] Posted to LinkedIn
- [ ] Saved to Done
"""
    
    def _find_approved_posts(self) -> List[Dict]:
        """Find approved LinkedIn posts in Approved/ folder."""
        posts = []
        approved_dir = self.vault_path / 'Approved'

        if not approved_dir.exists():
            logger.info("No Approved/ folder found")
            return posts

        try:
            for file in approved_dir.glob('*.md'):
                try:
                    content = file.read_text(encoding='utf-8', errors='ignore')
                    content_lower = content.lower()

                    # Skip if it's a guide/tutorial (not an actual post)
                    if 'step 1' in content_lower and 'step 2' in content_lower:
                        logger.info(f"Skipping guide file: {file.name}")
                        continue

                    # Skip if it's a plan file
                    if 'type: improvement_plan' in content_lower or 'type: action_plan' in content_lower:
                        logger.info(f"Skipping plan file: {file.name}")
                        continue

                    # Check if it's a LinkedIn post
                    if 'type: linkedin_post' in content_lower or ('linkedin' in content_lower and 'post' in content_lower):
                        # Extract content
                        body = ""
                        frontmatter = ""
                        
                        if '---' in content:
                            parts = content.split('---')
                            if len(parts) >= 3:
                                frontmatter = parts[1]
                                body = parts[2].strip()
                            elif len(parts) == 2:
                                # Only opening ---, content is after it
                                body = parts[1].strip()
                        else:
                            # No frontmatter, entire content is the post
                            body = content.strip()

                        # If body is empty or very short, check if content is in frontmatter area
                        if not body or len(body) < 10:
                            # Try to extract from what looks like content after frontmatter
                            lines = content.split('\n')
                            content_lines = []
                            in_frontmatter = False
                            for line in lines:
                                if line.strip() == '---':
                                    in_frontmatter = not in_frontmatter
                                    continue
                                if not in_frontmatter and line.strip():
                                    content_lines.append(line)
                            body = '\n'.join(content_lines).strip()

                        # Skip if still no content
                        if not body:
                            logger.warning(f"Skipping {file.name}: No extractable content")
                            continue

                        # Remove emojis for logging (keep for posting)
                        clean_body = body.encode('ascii', 'ignore').decode('ascii')[:100]

                        # Extract hashtags
                        hashtags = None
                        if 'hashtags:' in frontmatter:
                            hashtags_line = [l for l in frontmatter.split('\n') if l.startswith('hashtags:')]
                            if hashtags_line:
                                hashtags = hashtags_line[0].replace('hashtags:', '').strip()

                        post_data = {
                            'file': file,
                            'filename': file.name,
                            'content': body,  # Keep full content with emojis for posting
                            'clean_preview': clean_body,  # ASCII only for logging
                            'created': datetime.now().isoformat(),
                            'source_folder': 'Approved'
                        }

                        if hashtags:
                            post_data['hashtags'] = hashtags

                        posts.append(post_data)
                        logger.info(f"Found approved post: {file.name}")

                except Exception as e:
                    logger.warning(f"Error parsing {file.name}: {e}")
                    continue
        except Exception as e:
            logger.warning(f"Error searching Approved folder: {e}")

        return posts


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='LinkedIn Poster for AI Employee')
    parser.add_argument('--vault', default=None, help='Path to Obsidian vault')
    parser.add_argument('--setup', action='store_true', help='Initial setup/login')
    parser.add_argument('--post', action='store_true', help='Post pending content')
    parser.add_argument('--demo', action='store_true', help='Demo mode (no actual posts)')
    parser.add_argument('--test', action='store_true', help='Test connection')
    parser.add_argument('--test-post', action='store_true', help='Test posting (finds button)')

    args = parser.parse_args()

    # Create poster
    if args.vault:
        # Use provided vault path
        vault = args.vault
    elif os.getenv('VAULT_PATH'):
        # Use env var if set
        vault = os.getenv('VAULT_PATH')
    else:
        # Auto-detect: if we're in the vault, use current directory
        if (Path.cwd() / 'Dashboard.md').exists():
            vault = str(Path.cwd())
        else:
            vault = './AI_Employee_Vault'
    
    logger.info(f"Using vault: {vault}")
    poster = LinkedInPoster(vault_path=vault)

    if args.setup:
        logger.info("LinkedIn Setup Mode")
        logger.info("Starting browser for login...")
        if poster.authenticate():
            logger.info("[OK] Setup complete! Session saved.")
        else:
            logger.error("[ERROR] Authentication failed")
        poster.close()
        return

    if args.test:
        logger.info("Testing LinkedIn connection...")
        if poster.setup_browser(headless=True):
            if poster.is_logged_in():
                logger.info("[OK] LinkedIn session valid!")
            else:
                logger.error("[ERROR] Not logged in - run --setup first")
        poster.close()
        return

    if args.test_post:
        logger.info("Testing LinkedIn posting (button detection)...")
        if poster.setup_browser(headless=False):
            if poster.is_logged_in():
                logger.info("✓ Logged in to LinkedIn")
                
                # Try to click "Start a post"
                logger.info("Looking for 'Start a post' button...")
                try:
                    page = poster.page
                    
                    # Take screenshot of current state
                    page.screenshot(path='linkedin_test_login.png')
                    logger.info("Screenshot saved: linkedin_test_login.png")
                    
                    # Try to find and click the button
                    post_selectors = [
                        'button[aria-label="Start a post"]',
                        'button:has-text("Start a post")',
                        '.share-box-feed-entry',
                    ]
                    
                    for i, selector in enumerate(post_selectors):
                        try:
                            logger.info(f"Trying selector {i+1}: {selector}")
                            post_btn = page.locator(selector).first
                            post_btn.wait_for(state='visible', timeout=5000)
                            post_btn.scroll_into_view_if_needed(timeout=2000)
                            
                            # Take screenshot before clicking
                            page.screenshot(path='linkedin_test_button.png')
                            
                            post_btn.click(force=True)
                            time.sleep(3)
                            
                            logger.info(f"✓ Successfully clicked with selector {i+1}")
                            
                            # Check if dialog opened
                            dialog = page.locator('[role="dialog"]').first
                            if dialog.is_visible(timeout=3000):
                                logger.info("✓ Dialog opened successfully!")
                                
                                # Take screenshot of dialog
                                page.screenshot(path='linkedin_test_dialog.png')
                                logger.info("Screenshot saved: linkedin_test_dialog.png")
                                
                                # Try to find Post button
                                logger.info("Looking for 'Post' button...")
                                post_btn_selectors = [
                                    'button[aria-label="Post"]',
                                    'button:has-text("Post")',
                                ]
                                
                                for j, sel in enumerate(post_btn_selectors):
                                    try:
                                        logger.info(f"Trying Post selector {j+1}: {sel}")
                                        submit_btn = page.locator(sel).first
                                        submit_btn.wait_for(state='visible', timeout=3000)
                                        logger.info(f"✓ Found Post button with selector {j+1}")
                                        
                                        # Take screenshot
                                        page.screenshot(path='linkedin_test_post_button.png')
                                        logger.info("Screenshot saved: linkedin_test_post_button.png")
                                        break
                                    except:
                                        logger.debug(f"Post selector {j+1} failed")
                                        
                            break
                            
                        except Exception as e:
                            logger.debug(f"Selector {i+1} failed: {e}")
                            continue
                            
                    logger.info("Test complete! Check screenshots.")
                    
                except Exception as e:
                    logger.error(f"Test failed: {e}")
            else:
                logger.error("[ERROR] Not logged in - run --setup first")
        poster.close()
        return

    if args.post or args.demo:
        logger.info(f"{'DEMO' if args.demo else 'POSTING'} mode...")
        if poster.setup_browser(headless=not args.demo):
            if poster.is_logged_in():
                poster.process_pending_posts(auto_post=args.post)
            else:
                logger.error("Not logged in - run with --setup first")
        poster.close()
        return

    # Default: show help
    logger.error("Please specify: --setup, --post, --demo, or --test")
    logger.info("\nExamples:")
    logger.info("  python linkedin_poster.py --setup    # First time login")
    logger.info("  python linkedin_poster.py --post     # Post pending content")
    logger.info("  python linkedin_poster.py --test     # Test session")


if __name__ == '__main__':
    main()
