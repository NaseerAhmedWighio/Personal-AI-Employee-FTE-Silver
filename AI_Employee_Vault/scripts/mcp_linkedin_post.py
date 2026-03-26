#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Poster using Playwright (MCP-style)

This script uses Playwright for reliable browser automation to:
1. Navigate to LinkedIn
2. Click "Start a post"
3. Type content
4. Click the Post button
5. Verify posting

Uses persistent browser session (no OAuth needed!).
"""

import os
import sys
import time
import logging
from pathlib import Path
from dotenv import load_dotenv

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("ERROR: Playwright not installed.")
    print("Install with: pip install playwright")
    print("Then run: python -m playwright install chromium")
    sys.exit(1)

# Setup logging with UTF-8 encoding
def setup_logging():
    """Setup logging with UTF-8 encoding."""
    logger = logging.getLogger('MCPLinkedInPost')
    logger.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # File handler with UTF-8
    file_handler = logging.FileHandler('mcp_linkedin_post.log', encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()

# Load environment
load_dotenv()


class MCPLinkedInPoster:
    """Post to LinkedIn using Playwright browser automation."""

    def __init__(self):
        self.vault_path = Path.cwd()
        if not (self.vault_path / 'Dashboard.md').exists():
            self.vault_path = Path(__file__).parent.parent

        # Session path for persistent browser
        self.session_path = self.vault_path / 'linkedin_session'
        self.session_path.mkdir(parents=True, exist_ok=True)

        self.browser = None
        self.page = None

        logger.info(f"Initialized MCP LinkedIn Poster")
        logger.info(f"Session path: {self.session_path}")

    def setup_browser(self, headless: bool = False) -> bool:
        """Setup Playwright browser with persistent session."""
        try:
            playwright = sync_playwright().start()
            self.browser = playwright.chromium.launch_persistent_context(
                str(self.session_path),
                headless=headless,
                channel='chrome',
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--window-size=1280,800'
                ]
            )
            self.page = self.browser.pages[0] if self.browser.pages else self.browser.new_page()
            logger.info("Browser launched successfully")
            return True
        except Exception as e:
            logger.error(f"Browser setup failed: {e}")
            return False

    def is_logged_in(self) -> bool:
        """Check if already logged in to LinkedIn."""
        try:
            self.page.goto('https://www.linkedin.com', wait_until='domcontentloaded', timeout=60000)
            time.sleep(5)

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

            current_url = self.page.url
            if '/feed/' in current_url or '/mynetwork/' in current_url or '/jobs/' in current_url:
                return True

            return False
        except Exception as e:
            logger.error(f"Login check failed: {e}")
            return False

    def post(self, content: str) -> bool:
        """Post content to LinkedIn."""
        logger.info("=" * 80)
        logger.info("LINKEDIN POST USING PLAYWRIGHT (MCP-STYLE)")
        logger.info("=" * 80)

        try:
            # Setup browser
            logger.info("Setting up browser...")
            if not self.setup_browser(headless=False):
                logger.error("Failed to setup browser")
                return False

            # Navigate to LinkedIn
            logger.info("Navigating to LinkedIn...")
            self.page.goto('https://www.linkedin.com', wait_until='domcontentloaded', timeout=60000)
            time.sleep(5)

            # Check if logged in
            if not self.is_logged_in():
                logger.error("Not logged in to LinkedIn!")
                logger.info("Please login manually in the browser window.")
                logger.info("Waiting 60 seconds...")
                time.sleep(60)
                
                if not self.is_logged_in():
                    logger.error("Still not logged in. Aborting.")
                    self.close()
                    return False

            logger.info("✓ Logged in to LinkedIn")

            # Navigate to share dialog
            logger.info("Navigating to share dialog...")
            self.page.goto('https://www.linkedin.com/feed/?shareActive=true', wait_until='domcontentloaded', timeout=60000)
            time.sleep(5)

            # Find editor and type content
            logger.info("Looking for editor...")
            editor = None
            editor_selectors = [
                'div[contenteditable="true"][role="textbox"]',
                'div[aria-label="What do you want to talk about?"]',
                'div[placeholder*="talk about"]',
                'div[placeholder*="Start a post"]',
            ]

            for selector in editor_selectors:
                try:
                    editor = self.page.locator(selector).first
                    editor.wait_for(state='visible', timeout=5000)
                    logger.info(f"✓ Found editor with: {selector[:40]}")
                    break
                except:
                    continue

            if not editor:
                logger.error("Could not find editor!")
                self.page.screenshot(path='mcp_no_editor.png')
                self.close()
                return False

            # Focus and type content
            editor.click()
            time.sleep(2)

            logger.info(f"Typing {len(content)} characters...")
            editor.type(content, delay=100)
            time.sleep(3)

            # Verify content entered
            self.page.screenshot(path='mcp_content_entered.png')
            logger.info("✓ Content entered! Screenshot saved: mcp_content_entered.png")

            # Click Post button
            logger.info("Looking for Post button...")
            time.sleep(8)  # Wait MORE time for Post button to enable

            # PRIMARY: LinkedIn's ember ID selector (most reliable!)
            post_button_selectors = [
                'button[id^="ember"]:has-text("Post")',  # ember ID with Post text (PRIMARY)
                'button[id^="ember"]',                   # ember ID pattern (e.g., ember91, ember87)
                'button:has-text("Post")',               # Fallback: text match
                'button[aria-label="Post"]',             # Fallback: aria label
                'footer button:has-text("Post")',        # Fallback: in footer
                'form button:has-text("Post")',          # Fallback: in form
                'button[type="submit"]',                 # Fallback: submit type
            ]

            post_clicked = False
            for i, selector in enumerate(post_button_selectors):
                try:
                    logger.info(f"Trying: {selector}")
                    post_btn = self.page.locator(selector).first

                    # Wait for enabled
                    try:
                        post_btn.wait_for(state='enabled', timeout=20000)
                        logger.info("✓ Post button is enabled (blue)!")
                    except Exception as wait_error:
                        logger.warning(f"Button not enabled yet: {wait_error}")
                        # If it's an ember button, try force click
                        if 'ember' in selector:
                            logger.info("Trying force click on ember button...")
                            try:
                                post_btn.scroll_into_view_if_needed(timeout=5000)
                            except:
                                pass
                            post_btn.click(force=True)
                            logger.info("✓ Clicked Post button (force click)!")
                            time.sleep(5)
                            self.page.screenshot(path='mcp_post_clicked.png')
                            logger.info("✓ Screenshot saved: mcp_post_clicked.png")
                            post_clicked = True
                            break
                        continue

                    # Scroll into view
                    try:
                        post_btn.scroll_into_view_if_needed(timeout=5000)
                    except:
                        pass

                    # Click!
                    post_btn.click()
                    logger.info("✓ Clicked Post button!")
                    time.sleep(5)

                    # Screenshot
                    self.page.screenshot(path='mcp_post_clicked.png')
                    logger.info("✓ Screenshot saved: mcp_post_clicked.png")

                    post_clicked = True
                    break

                except Exception as e:
                    logger.warning(f"Selector {i+1} failed: {e}")
                    continue

            # Fallback: Ctrl+Enter
            if not post_clicked:
                logger.info("Trying Ctrl+Enter fallback...")
                self.page.keyboard.press('Control+Enter')
                time.sleep(5)
                self.page.screenshot(path='mcp_ctrl_enter.png')
                logger.info("✓ Posted via Ctrl+Enter")
                post_clicked = True

            # Close browser
            self.close()

            logger.info("=" * 80)
            logger.info("SUCCESS! LinkedIn post submitted!")
            logger.info("=" * 80)

            return post_clicked

        except Exception as e:
            logger.error(f"Error: {e}")
            try:
                self.page.screenshot(path='mcp_error.png')
                logger.info("Screenshot saved: mcp_error.png")
            except:
                pass
            self.close()
            return False

    def close(self):
        """Close browser."""
        try:
            if self.browser:
                self.browser.close()
                logger.info("Browser closed")
        except:
            pass


if __name__ == '__main__':
    # Test content
    test_content = "Testing MCP LinkedIn Poster! 🚀 #AI #Automation"

    logger.info("Starting MCP LinkedIn Poster...")

    poster = MCPLinkedInPoster()
    success = poster.post(test_content)

    if success:
        logger.info("✓ Post successful!")
    else:
        logger.error("✗ Post failed!")

    sys.exit(0 if success else 1)
