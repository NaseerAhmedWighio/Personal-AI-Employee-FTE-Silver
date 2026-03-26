#!/usr/bin/env python3
"""
WhatsApp Watcher - Monitor WhatsApp Web for urgent messages.

This script:
1. Connects to WhatsApp Web via Playwright browser automation
2. Monitors for new unread messages
3. Filters by keywords (urgent, asap, invoice, payment, help)
4. Creates markdown files in Needs_Action/ for each message
5. Maintains browser session for continuous monitoring

Setup:
1. pip install playwright
2. python -m playwright install chromium
3. First run will show QR code for scanning
4. Session saved for future automated runs

Usage:
    python whatsapp_watcher.py --vault ./AI_Employee_Vault --setup   # First time
    python whatsapp_watcher.py --vault ./AI_Employee_Vault --test    # Test
    python whatsapp_watcher.py --vault ./AI_Employee_Vault           # Run watcher
"""

import os
import sys
import json
import argparse
import logging
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from base_watcher import BaseWatcher

# Playwright imports
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError, expect
except ImportError:
    print("ERROR: Playwright not installed.")
    print("Install with: pip install playwright")
    print("Then run: python -m playwright install chromium")
    sys.exit(1)

# Load environment
from dotenv import load_dotenv
load_dotenv()

# Setup logging
logging.basicConfig(
    level=getattr(logging, os.getenv('LOG_LEVEL', 'INFO')),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('whatsapp_watcher.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('WhatsAppWatcher')


class WhatsAppWatcher(BaseWatcher):
    """Monitor WhatsApp Web for urgent messages."""

    # Keywords that trigger action items
    URGENT_KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'help', 'emergency', 'critical']

    def __init__(self, vault_path: str, session_path: str = None, check_interval: int = 30):
        """
        Initialize WhatsApp watcher.

        Args:
            vault_path: Path to Obsidian vault
            session_path: Path to store browser session
            check_interval: Seconds between checks (default 30)
        """
        super().__init__(vault_path, check_interval, watcher_name='WhatsApp')
        self.session_path = Path(session_path or os.getenv('WHATSAPP_SESSION_PATH', './whatsapp_session'))
        self.session_path.parent.mkdir(parents=True, exist_ok=True)
        self.browser = None
        self.context = None
        self.page = None
        self.processed_messages = set()
        self._load_processed_messages()

    def _load_processed_messages(self):
        """Load previously processed message IDs."""
        processed_file = Path(self.vault_path) / '.processed_whatsapp'
        if processed_file.exists():
            try:
                with open(processed_file, 'r') as f:
                    self.processed_messages = set(json.load(f))
                logger.info(f"Loaded {len(self.processed_messages)} previously processed messages")
            except Exception as e:
                logger.warning(f"Could not load processed messages: {e}")

    def _save_processed_messages(self):
        """Save processed message IDs."""
        processed_file = Path(self.vault_path) / '.processed_whatsapp'
        try:
            with open(processed_file, 'w') as f:
                json.dump(list(self.processed_messages), f)
        except Exception as e:
            logger.warning(f"Could not save processed messages: {e}")

    def setup_browser(self) -> bool:
        """Setup Playwright browser with WhatsApp Web using system Chrome."""
        try:
            playwright = sync_playwright().start()
            self.browser = playwright.chromium.launch_persistent_context(
                str(self.session_path),
                headless=False,  # Always show browser for QR code
                channel='chrome',  # Use system Chrome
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

    def authenticate_whatsapp(self, max_wait_seconds: int = 300) -> bool:
        """
        Open WhatsApp Web for QR code scan.
        
        Args:
            max_wait_seconds: Maximum time to wait for QR scan (default 5 minutes)
        """
        try:
            logger.info("Opening WhatsApp Web...")

            # Navigate to WhatsApp Web
            self.page.goto('https://web.whatsapp.com', wait_until='domcontentloaded', timeout=60000)

            # Wait for page to load
            logger.info("Waiting for WhatsApp Web to load...")
            time.sleep(5)

            # Take screenshot to verify page loaded
            try:
                self.page.screenshot(path='whatsapp_debug.png')
                logger.info("Screenshot saved to whatsapp_debug.png")
            except:
                pass

            # Check if already logged in
            if self.is_logged_in():
                logger.info("Already logged in to WhatsApp!")
                self._save_session_status()
                return True

            # Wait for QR code to appear
            logger.info("=" * 60)
            logger.info("📱 WhatsApp Web QR Code Setup")
            logger.info("=" * 60)
            logger.info("Please scan the QR code with your WhatsApp mobile device:")
            logger.info("")
            logger.info("1. Open WhatsApp on your phone")
            logger.info("2. Go to Settings → Linked Devices")
            logger.info("3. Tap 'Link a Device'")
            logger.info("4. Point your camera at the QR code on screen")
            logger.info("")
            logger.info(f"Waiting for QR code scan... ({max_wait_seconds//60} minutes timeout)")
            logger.info("=" * 60)

            # Wait for QR code to be scanned
            check_interval = 2  # check every 2 seconds
            elapsed = 0
            qr_refresh_count = 0

            while elapsed < max_wait_seconds:
                time.sleep(check_interval)
                elapsed += check_interval

                # Check if logged in
                if self.is_logged_in():
                    logger.info("✓ QR code scanned successfully!")
                    logger.info("✓ WhatsApp authenticated!")
                    self._save_session_status()
                    return True

                # Check if QR code needs refresh (sometimes it expires)
                if elapsed % 60 == 0:
                    qr_refresh_count += 1
                    logger.info(f"QR code displayed for {elapsed//60} minute(s)...")
                    # Try to detect if QR refresh button appears
                    try:
                        refresh_btn = self.page.locator('[data-icon="refresh"]').first
                        if refresh_btn.is_visible(timeout=1000):
                            logger.info("QR code expired, clicking refresh...")
                            refresh_btn.click()
                            time.sleep(2)
                    except:
                        pass  # No refresh needed yet

                # Show progress every 15 seconds
                if elapsed % 15 == 0:
                    logger.info(f"Still waiting... ({elapsed}/{max_wait_seconds}s)")

            logger.error("⏱️  Timeout waiting for QR code scan")
            logger.info(" TIP: Run with --setup flag for longer timeout")
            logger.info("      python whatsapp_watcher.py --vault ./AI_Employee_Vault --setup")
            return False

        except Exception as e:
            logger.error(f"WhatsApp authentication failed: {e}")
            return False

    def is_logged_in(self) -> bool:
        """Check if logged in to WhatsApp Web."""
        try:
            # Look for indicators of being logged in
            indicators = [
                '[data-testid="chat-list"]',
                '[data-testid="default-user"]',
                'span[title="Status"]',
                '[data-icon="search"]'
            ]
            
            for indicator in indicators:
                try:
                    element = self.page.locator(indicator).first
                    if element.is_visible(timeout=2000):
                        return True
                except:
                    continue
            
            # Check URL - if not on login page, we're logged in
            current_url = self.page.url
            if 'web.whatsapp.com' in current_url and '/qr' not in current_url:
                return True
            
            return False
            
        except Exception as e:
            logger.debug(f"Login check failed: {e}")
            return False

    def check_for_updates(self) -> List[Dict]:
        """Check for new unread messages."""
        if not self.page:
            return []

        try:
            # Find unread chat badges
            try:
                unread_chats = self.page.query_selector_all('[data-testid="unread-badge"]')
                logger.info(f"Found {len(unread_chats)} unread chats")
            except:
                unread_chats = []

            messages = []

            for chat_element in unread_chats:
                try:
                    # Get chat container
                    chat_item = chat_element.evaluate_handle('el => el.closest("[data-testid=chat-list-item-container"]')
                    
                    if not chat_item:
                        continue

                    # Get chat name
                    try:
                        chat_name_element = chat_item.query_selector('[data-testid="chat-name"]')
                        chat_name = chat_name_element.text_content().strip() if chat_name_element else "Unknown"
                    except:
                        chat_name = "Unknown"

                    message_id = f"whatsapp_{chat_name}_{int(time.time())}"

                    # Skip if already processed
                    if message_id in self.processed_messages:
                        continue

                    # Get last message preview
                    try:
                        message_element = chat_item.query_selector('[data-testid="conversation-message-preview"]')
                        message_text = message_element.text_content().strip() if message_element else "(message preview unavailable)"
                    except:
                        message_text = "(could not read message)"

                    # Check if message contains urgent keywords
                    is_urgent = any(kw in message_text.lower() for kw in self.URGENT_KEYWORDS)

                    if is_urgent or len(self.processed_messages) < 5:  # Always get first few
                        messages.append({
                            'id': message_id,
                            'from': chat_name,
                            'preview': message_text[:200],
                            'is_urgent': is_urgent,
                            'timestamp': datetime.now().isoformat()
                        })
                        self.processed_messages.add(message_id)

                except Exception as e:
                    logger.debug(f"Error processing chat: {e}")
                    continue

            if messages:
                logger.info(f"Found {len(messages)} new unread messages")
                self._save_processed_messages()

            return messages

        except Exception as e:
            logger.error(f"Error checking for messages: {e}")
            return []

    def _save_session_status(self):
        """Save session status to file."""
        status_file = self.session_path.parent / 'whatsapp_session_status.json'
        
        status = {
            'authenticated': True,
            'last_login': datetime.now().isoformat(),
            'session_path': str(self.session_path)
        }
        
        with open(status_file, 'w') as f:
            json.dump(status, f, indent=2)
        
        logger.info(f"Session status saved to {status_file}")

    def create_action_file(self, message: Dict) -> Path:
        """Create markdown file for message in Needs_Action folder."""
        try:
            from_name = message['from'].replace(' ', '_').replace('/', '_')
            filename = f"WHATSAPP_{from_name}_{message['id'].split('_')[-1]}.md"

            priority = 'high' if message['is_urgent'] else 'normal'

            content = f"""---
type: whatsapp_message
status: pending
priority: {priority}
from: {message['from']}
received: {message['timestamp']}
urgent: {message['is_urgent']}
message_id: {message['id']}
---

# WhatsApp from {message['from']}

## Message Preview
{message['preview']}

## Urgent: {"YES ⚠️" if message['is_urgent'] else "No"}

## Suggested Actions
- [ ] Read full message
- [ ] Analyze request
- [ ] Draft response
- [ ] Request approval
- [ ] Send reply
- [ ] Mark as done

## Response
Write your response here before moving to approval.

## Notes
Add context or follow-up items here.
"""

            filepath = self.needs_action / filename
            filepath.write_text(content)

            # Log action
            self.log_action({
                'action_type': 'whatsapp_message_detected',
                'message_id': message['id'],
                'from': message['from'],
                'urgent': message['is_urgent'],
                'status': 'created_action_file',
                'file': str(filepath)
            })

            logger.info(f"Created action file: {filename}")
            return filepath

        except Exception as e:
            logger.error(f"Error creating action file: {e}")
            return None

    def close(self):
        """Close browser session."""
        try:
            if self.page:
                self.page.close()
            if self.browser:
                self.browser.close()
            logger.info("Browser closed")
        except Exception as e:
            logger.warning(f"Error closing browser: {e}")

    def run_interactive(self):
        """Run in interactive mode for session setup."""
        logger.info("Starting WhatsApp Web in interactive mode...")
        logger.info("QR code will appear in the browser window")
        logger.info("Session will be saved for future automated runs")
        logger.info("")

        if not self.setup_browser():
            logger.error("Failed to setup browser")
            return

        # Navigate to WhatsApp Web
        logger.info("Opening WhatsApp Web...")
        try:
            self.page.goto('https://web.whatsapp.com', wait_until='domcontentloaded', timeout=60000)
            time.sleep(5)
        except Exception as e:
            logger.error(f"Failed to load WhatsApp Web: {e}")
            self.close()
            return

        # Check if already logged in
        if self.is_logged_in():
            logger.info("Already logged in to WhatsApp!")
            logger.info("Waiting for chats to load...")
            time.sleep(10)
            self._save_session_status()
            logger.info("Session saved successfully!")
            logger.info("Browser will close in 5 seconds...")
            time.sleep(5)
            self.close()
            return

        # Show QR code instructions
        logger.info("")
        logger.info("=" * 60)
        logger.info("📱 SCAN QR CODE NOW")
        logger.info("=" * 60)
        logger.info("")
        logger.info("1. Open WhatsApp on your phone")
        logger.info("2. Go to Settings → Linked Devices")
        logger.info("3. Tap 'Link a Device'")
        logger.info("4. Point camera at the QR code on your computer screen")
        logger.info("")
        logger.info("⏱️  Browser will stay open for 5 minutes. Take your time!")
        logger.info("")
        logger.info("💡 TIP: If QR code expires, it will auto-refresh")
        logger.info("=" * 60)
        logger.info("")

        # Wait for user to scan QR code (up to 5 minutes)
        logger.info("Waiting for QR code scan...")
        max_wait = 300  # 5 minutes
        check_interval = 2  # check every 2 seconds
        elapsed = 0
        logged_in = False

        while elapsed < max_wait:
            time.sleep(check_interval)
            elapsed += check_interval

            # Check if logged in
            if self.is_logged_in():
                logged_in = True
                logger.info("")
                logger.info("✅ QR code scanned successfully!")
                logger.info("✅ WhatsApp authenticated!")
                break

            # Show progress every 15 seconds
            if elapsed % 15 == 0:
                logger.info(f"Still waiting for QR scan... ({elapsed}/{max_wait} seconds)")

        if not logged_in:
            logger.info("")
            logger.info("⏱️  Timeout: QR code was not scanned in 5 minutes")
            logger.info("")
            logger.info("The browser will stay open. You can still scan manually.")
            logger.info("Press Ctrl+C in this terminal when you're done or want to close.")
            logger.info("")

            # Keep browser open indefinitely for manual scanning
            try:
                logger.info("Waiting for manual scan... (press Ctrl+C to close)")
                while True:
                    time.sleep(1)
                    elapsed += 1
                    if elapsed % 60 == 0:
                        logger.info(f"Still waiting... ({elapsed//60} minutes)")
            except KeyboardInterrupt:
                logger.info("Closing browser...")
            self.close()
            return

        # Successfully logged in - wait for chats to load
        logger.info("")
        logger.info("Waiting for chat list to load...")

        # Wait for chat list to appear
        chat_loaded = False
        for i in range(30):  # Wait up to 30 seconds
            time.sleep(1)
            try:
                # Check for chat list
                chat_list = self.page.locator('[data-testid="chat-list"]').first
                if chat_list.is_visible():
                    chat_loaded = True
                    logger.info("Chat list loaded successfully!")
                    break
            except:
                continue

        if not chat_loaded:
            logger.info("Chat list may not be fully loaded, but continuing...")

        # Save session
        self._save_session_status()
        logger.info("Session saved to: whatsapp_session/")

        # Take screenshot for confirmation
        try:
            self.page.screenshot(path='whatsapp_authenticated.png')
            logger.info("Screenshot saved: whatsapp_authenticated.png")
        except:
            pass

        logger.info("")
        logger.info("=" * 60)
        logger.info("✅ SUCCESS!")
        logger.info("=" * 60)
        logger.info("WhatsApp is now authenticated and ready!")
        logger.info("Your session has been saved.")
        logger.info("Future runs will be automatic (no QR code needed).")
        logger.info("=" * 60)
        logger.info("")
        logger.info("Browser will close in 5 seconds...")
        time.sleep(5)
        self.close()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='WhatsApp Watcher for AI Employee',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python whatsapp_watcher.py --vault ./AI_Employee_Vault --setup   # First time setup (QR scan)
  python whatsapp_watcher.py --vault ./AI_Employee_Vault --test    # Test connection
  python whatsapp_watcher.py --vault ./AI_Employee_Vault --demo    # Demo mode
  python whatsapp_watcher.py --vault ./AI_Employee_Vault           # Run continuously
        '''
    )
    parser.add_argument('--vault', required=True, help='Path to Obsidian vault')
    parser.add_argument('--session', default=None, help='Path to WhatsApp session')
    parser.add_argument('--demo', action='store_true', help='Demo mode (read-only)')
    parser.add_argument('--test', action='store_true', help='Test connection')
    parser.add_argument('--setup', action='store_true', help='Interactive setup mode (QR scan)')
    parser.add_argument('--interval', type=int, default=30, help='Check interval in seconds')

    args = parser.parse_args()

    # Create watcher
    watcher = WhatsAppWatcher(args.vault, args.session, args.interval)

    if args.setup:
        watcher.run_interactive()
        return

    if args.test:
        logger.info("Testing WhatsApp connection...")
        if watcher.setup_browser():
            # Use 5 minute timeout for test
            if watcher.authenticate_whatsapp(max_wait_seconds=300):
                logger.info("✓ WhatsApp Web accessible and authenticated!")

                # Check for messages
                messages = watcher.check_for_updates()
                if messages:
                    logger.info(f"Found {len(messages)} unread messages:")
                    for msg in messages[:5]:
                        logger.info(f"  - {msg['from']}: {msg['preview'][:50]}...")
                else:
                    logger.info("No unread messages")
            else:
                logger.error("✗ Not authenticated - run with --setup first")
        else:
            logger.error("✗ Failed to setup browser")
        watcher.close()
        return

    if args.demo:
        logger.info("Demo mode: Starting browser...")
        if watcher.setup_browser() and watcher.authenticate_whatsapp(max_wait_seconds=300):
            logger.info("Checking for messages...")
            messages = watcher.check_for_updates()
            logger.info(f"Would create {len(messages)} action files:")
            for msg in messages:
                logger.info(f"  - {msg['from']}: {msg['preview'][:50]}...")
        watcher.close()
        return

    # Run continuous watcher
    logger.info(f"Starting WhatsApp watcher (checking every {args.interval}s)")
    logger.info(f"Vault: {args.vault}")
    logger.info("Press Ctrl+C to stop")

    if not watcher.setup_browser():
        logger.error("Failed to setup browser")
        sys.exit(1)

    # Use 5 minute timeout for first run authentication
    if not watcher.authenticate_whatsapp(max_wait_seconds=300):
        logger.error("Failed to authenticate with WhatsApp")
        logger.info("Run with --setup flag for interactive setup:")
        logger.info("  python whatsapp_watcher.py --vault ./AI_Employee_Vault --setup")
        sys.exit(1)

    # Wait for chat list to load
    logger.info("Waiting for chat list to load...")
    for i in range(10):
        time.sleep(1)
        try:
            chat_list = watcher.page.locator('[data-testid="chat-list"]').first
            if chat_list.is_visible():
                logger.info("Chat list loaded!")
                break
        except:
            continue

    try:
        watcher.run()
    except KeyboardInterrupt:
        logger.info("WhatsApp watcher stopped by user")
    finally:
        watcher.close()
        sys.exit(0)


if __name__ == '__main__':
    main()
