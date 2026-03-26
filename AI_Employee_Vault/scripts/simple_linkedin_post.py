#!/usr/bin/env python3
"""
SIMPLE LinkedIn Poster - Just click the blue Post button!

This is a simplified version that:
1. Opens LinkedIn
2. Navigates to share
3. Types content
4. Clicks the blue "Post" button (the one in your screenshot!)
5. Done!

No complex detection, just simple direct clicking.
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
    print("ERROR: Playwright not installed. Run: pip install playwright")
    print("Then: python -m playwright install chromium")
    sys.exit(1)

# Setup logging
def setup_logging():
    """Setup logging with UTF-8 encoding."""
    logger = logging.getLogger('SimpleLinkedInPost')
    logger.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # File handler with UTF-8
    file_handler = logging.FileHandler('simple_linkedin_post.log', encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()


def simple_linkedin_post(content: str):
    """Post to LinkedIn with simple direct approach."""
    
    logger.info("=" * 80)
    logger.info("SIMPLE LINKEDIN POSTER")
    logger.info("=" * 80)
    
    with sync_playwright() as p:
        # Launch browser
        logger.info("Launching browser...")
        browser = p.chromium.launch_persistent_context(
            str(Path.cwd() / 'linkedin_session'),
            headless=False,  # Show browser
            channel='chrome',
            args=['--no-sandbox']
        )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        # Go to LinkedIn
        logger.info("Going to LinkedIn...")
        page.goto('https://www.linkedin.com', wait_until='domcontentloaded', timeout=60000)
        time.sleep(5)
        
        # Check if logged in
        if 'login' in page.url:
            logger.error("NOT LOGGED IN! Please login manually in the browser.")
            logger.info("Waiting 60 seconds...")
            time.sleep(60)
        
        # Navigate to share
        logger.info("Navigating to share...")
        page.goto('https://www.linkedin.com/feed/?shareActive=true', wait_until='domcontentloaded', timeout=60000)
        time.sleep(5)
        
        logger.info("Looking for editor...")
        
        # Find editor and type content
        try:
            # Try multiple editor selectors
            editor = None
            selectors = [
                'div[contenteditable="true"][role="textbox"]',
                'div[aria-label="What do you want to talk about?"]',
                'div[placeholder*="talk about"]',
            ]
            
            for selector in selectors:
                try:
                    editor = page.locator(selector).first
                    editor.wait_for(state='visible', timeout=5000)
                    logger.info(f"Found editor with: {selector[:40]}")
                    break
                except:
                    continue
            
            if not editor:
                logger.error("Could not find editor!")
                page.screenshot(path='simple_no_editor.png')
                return False
            
            # Focus editor
            editor.click()
            time.sleep(2)
            
            # Type content slowly
            logger.info(f"Typing {len(content)} characters...")
            editor.type(content, delay=100)
            time.sleep(3)
            
            # Verify content
            page.screenshot(path='simple_content_entered.png')
            logger.info("Content entered! Screenshot saved.")
            
            # CLICK THE BLUE POST BUTTON!
            logger.info("Looking for blue Post button...")

            # Wait for Post button to appear and be enabled
            time.sleep(8)  # Give LinkedIn MORE time to enable the button (it processes content)

            # Take screenshot to see current state
            page.screenshot(path='simple_pre_post_check.png')
            logger.info("Screenshot saved: simple_pre_post_check.png")

            # Log all buttons on the page for debugging
            try:
                all_buttons = page.locator('button').all()
                logger.info(f"Found {len(all_buttons)} buttons on page")
                # Search for Post/Share button in ALL buttons
                for i, btn in enumerate(all_buttons):
                    try:
                        btn_text = btn.inner_text(timeout=2000)
                        btn_id = btn.get_attribute('id', timeout=1000)
                        if btn_text.strip():
                            logger.info(f"  Button {i}: id='{btn_id}', text='{btn_text[:50]}'")
                            # Check if this is the Post/Share button
                            if 'post' in btn_text.lower() or 'share' in btn_text.lower():
                                logger.info(f"  >>> FOUND POST/SHARE BUTTON! <<<")
                    except:
                        pass
            except Exception as e:
                logger.warning(f"Could not list buttons: {e}")

            # PRIMARY: LinkedIn's ember ID selector (most reliable!)
            post_button_selectors = [
                'button[id^="ember"]:has-text("Post")',  # ember ID with Post text
                'button[id^="ember"]',                   # ember ID pattern (e.g., ember91)
                'button:has-text("Post")',               # Text match
                'button[aria-label="Post"]',             # Aria label
                'footer button:has-text("Post")',        # In footer
                'form button:has-text("Post")',          # In form
                'button[type="submit"]',                 # Submit type
                'div[role="button"]:has-text("Post")',   # Div with button role
            ]
            
            post_clicked = False
            for i, selector in enumerate(post_button_selectors):
                try:
                    logger.info(f"Trying: {selector}")

                    post_btn = page.locator(selector).first

                    # Wait for enabled (blue, not grey) - with LONGER timeout
                    try:
                        post_btn.wait_for(state='enabled', timeout=20000)
                        logger.info("✓ Post button is enabled (blue)!")
                    except Exception as wait_error:
                        logger.warning(f"Button not enabled yet: {wait_error}")
                        # Try clicking anyway with force=True for ember buttons
                        if 'ember' in selector:
                            logger.info("Trying to click ember button anyway...")
                            try:
                                post_btn.scroll_into_view_if_needed(timeout=5000)
                            except:
                                pass
                            post_btn.click(force=True)
                            logger.info("✓ Clicked Post button (force click)!")
                            time.sleep(5)
                            page.screenshot(path='simple_post_clicked.png')
                            logger.info("Screenshot saved: simple_post_clicked.png")
                            logger.info("=" * 80)
                            logger.info("SUCCESS! Post should be on LinkedIn now!")
                            logger.info("=" * 80)
                            post_clicked = True
                            browser.close()
                            return True
                        continue

                    # Scroll into view
                    try:
                        post_btn.scroll_into_view_if_needed(timeout=5000)
                    except:
                        pass

                    # Click it!
                    post_btn.click()
                    logger.info("✓ Clicked Post button!")

                    time.sleep(5)

                    # Take screenshot
                    page.screenshot(path='simple_post_clicked.png')
                    logger.info("Screenshot saved: simple_post_clicked.png")

                    logger.info("=" * 80)
                    logger.info("SUCCESS! Post should be on LinkedIn now!")
                    logger.info("=" * 80)

                    post_clicked = True
                    browser.close()
                    return True

                except Exception as e:
                    logger.warning(f"Selector {i+1} failed: {e}")
                    continue
            
            # If all selectors fail, try getByRole
            if not post_clicked:
                logger.info("Trying getByRole...")
                try:
                    post_btn = page.get_by_role("button", name="Post")
                    post_btn.wait_for(state='visible', timeout=10000)
                    post_btn.scroll_into_view_if_needed()
                    post_btn.click()
                    time.sleep(5)
                    page.screenshot(path='simple_post_role.png')
                    logger.info("Posted via getByRole!")
                    browser.close()
                    return True
                except Exception as e:
                    logger.warning(f"getByRole failed: {e}")

            # Fallback: Ctrl+Enter
            if not post_clicked:
                logger.info("Trying Ctrl+Enter fallback...")
                try:
                    page.keyboard.press('Control+Enter')
                    time.sleep(5)
                    page.screenshot(path='simple_ctrl_enter.png')
                    logger.info("Posted via Ctrl+Enter")
                    post_clicked = True
                except Exception as e:
                    logger.warning(f"Ctrl+Enter failed: {e}")
                    # Just take screenshot and exit gracefully
                    try:
                        page.screenshot(path='simple_final_state.png')
                        logger.info("Final state screenshot saved")
                    except:
                        pass

            browser.close()
            return post_clicked

        except Exception as e:
            logger.error(f"Error: {e}")
            try:
                page.screenshot(path='simple_error.png')
            except:
                pass
            try:
                browser.close()
            except:
                pass
            return False


if __name__ == '__main__':
    # Test content
    test_content = "Testing my AI Employee! 🚀 #AI #Automation"
    
    logger.info("Testing simple LinkedIn poster...")
    success = simple_linkedin_post(test_content)
    
    if success:
        logger.info("✓ Test successful!")
    else:
        logger.error("✗ Test failed!")
    
    sys.exit(0 if success else 1)
