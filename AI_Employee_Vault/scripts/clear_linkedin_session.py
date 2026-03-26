#!/usr/bin/env python3
"""
Clear LinkedIn Session and Re-authenticate

This script:
1. Deletes the saved LinkedIn session folder
2. Opens LinkedIn login page for new account authentication
3. Saves the new session

Usage:
    python scripts\clear_linkedin_session.py --reauth    # Clear and re-authenticate
    python scripts\clear_linkedin_session.py --clear     # Clear only
"""

import os
import sys
import shutil
import argparse
import time
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Setup logging
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('ClearLinkedInSession')


def clear_linkedin_session(vault_path: str = None) -> bool:
    """
    Clear LinkedIn session folder.
    
    Args:
        vault_path: Path to vault
        
    Returns:
        True if cleared successfully
    """
    # Find vault path
    if vault_path:
        vault = Path(vault_path)
    elif (Path.cwd() / 'Dashboard.md').exists():
        vault = Path.cwd()
    else:
        vault = Path(__file__).parent.parent
    
    # Session folder path
    session_path = vault / 'linkedin_session'
    
    if not session_path.exists():
        logger.info("ℹ No LinkedIn session found (already clean)")
        return True
    
    try:
        # Delete session folder
        shutil.rmtree(str(session_path))
        logger.info(f"✓ LinkedIn session deleted: {session_path}")
        
        # Also clear any temp browser data
        temp_session = vault / '.linkedin_temp'
        if temp_session.exists():
            shutil.rmtree(str(temp_session))
            logger.info(f"✓ Temp data cleared: {temp_session}")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ Error clearing session: {e}")
        return False


def reauthenticate(vault_path: str = None):
    """
    Re-authenticate with LinkedIn using new credentials.
    
    Args:
        vault_path: Path to vault
    """
    try:
        from playwright.sync_api import sync_playwright
        
        # Find vault path
        if vault_path:
            vault = Path(vault_path)
        elif (Path.cwd() / 'Dashboard.md').exists():
            vault = Path.cwd()
        else:
            vault = Path(__file__).parent.parent
        
        session_path = vault / 'linkedin_session'
        
        logger.info("=" * 60)
        logger.info("LINKEDIN RE-AUTHENTICATION")
        logger.info("=" * 60)
        logger.info("")
        logger.info("A browser window will open.")
        logger.info("Login to LinkedIn with your NEW account.")
        logger.info("The session will be saved for future automated posts.")
        logger.info("")
        logger.info("TIP: Make sure to update .env with new credentials:")
        logger.info("  LINKEDIN_EMAIL=your-new-email@example.com")
        logger.info("  LINKEDIN_PASSWORD=your-new-password")
        logger.info("")
        logger.info("Press Enter to continue...")
        input()
        
        # Launch browser
        logger.info("Launching browser...")
        playwright = sync_playwright().start()
        
        browser = playwright.chromium.launch_persistent_context(
            str(session_path),
            headless=False,
            channel='chrome',
            args=[
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--window-size=1280,800'
            ]
        )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        # Navigate to LinkedIn login
        logger.info("Opening LinkedIn login page...")
        page.goto('https://www.linkedin.com/login', wait_until='domcontentloaded', timeout=60000)
        
        logger.info("")
        logger.info("=" * 60)
        logger.info("LOGIN INSTRUCTIONS")
        logger.info("=" * 60)
        logger.info("")
        logger.info("1. Enter your NEW LinkedIn email and password")
        logger.info("2. Complete any verification steps")
        logger.info("3. Wait until you see your LinkedIn feed")
        logger.info("4. Browser will close automatically after 10 seconds")
        logger.info("")
        logger.info("The session will be saved for future automated use.")
        logger.info("=" * 60)
        logger.info("")
        
        # Wait for user to login (monitor URL changes)
        max_wait = 300  # 5 minutes
        check_interval = 2
        elapsed = 0
        logged_in = False
        
        while elapsed < max_wait:
            time.sleep(check_interval)
            elapsed += check_interval
            
            # Check if on feed page (logged in)
            current_url = page.url
            if '/feed/' in current_url or '/mynetwork/' in current_url:
                logged_in = True
                logger.info("✓ Login detected! Waiting for page to fully load...")
                time.sleep(10)  # Wait for page to stabilize
                break
            
            # Show progress
            if elapsed % 30 == 0:
                logger.info(f"Still waiting... ({elapsed}/{max_wait}s)")
        
        if logged_in:
            logger.info("")
            logger.info("=" * 60)
            logger.info("SUCCESS!")
            logger.info("=" * 60)
            logger.info("")
            logger.info("✓ LinkedIn authenticated with new account!")
            logger.info(f"✓ Session saved to: {session_path}")
            logger.info("")
            logger.info("You can now post to LinkedIn with:")
            logger.info("  python scripts\\linkedin_poster.py --post")
            logger.info("  mcp-post-linkedin.bat")
            logger.info("")
        else:
            logger.info("")
            logger.info("=" * 60)
            logger.info("TIMEOUT / MANUAL MODE")
            logger.info("=" * 60)
            logger.info("")
            logger.info("Browser will stay open for manual login.")
            logger.info("Press Ctrl+C in this terminal when done.")
            logger.info("")
            
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                logger.info("Closing browser...")
        
        # Close browser
        browser.close()
        playwright.stop()
        
    except ImportError:
        logger.error("Playwright not installed!")
        logger.info("Install with: pip install playwright")
        logger.info("Then: python -m playwright install chromium")
    except Exception as e:
        logger.error(f"Error during re-authentication: {e}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Clear LinkedIn session and re-authenticate',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python scripts\\clear_linkedin_session.py --clear     # Clear session only
  python scripts\\clear_linkedin_session.py --reauth    # Clear and re-authenticate
  python scripts\\clear_linkedin_session.py             # Interactive mode
        '''
    )
    parser.add_argument('--vault', default=None, help='Path to vault')
    parser.add_argument('--clear', action='store_true', help='Clear session only')
    parser.add_argument('--reauth', action='store_true', help='Clear and re-authenticate')
    
    args = parser.parse_args()
    
    if args.clear or args.reauth:
        # Clear session
        if clear_linkedin_session(args.vault):
            logger.info("✓ Session cleared successfully!")
        else:
            logger.error("✗ Failed to clear session")
            sys.exit(1)
        
        # Re-authenticate if requested
        if args.reauth:
            reauthenticate(args.vault)
    else:
        # Interactive mode
        print("=" * 60)
        print("LINKEDIN SESSION MANAGER")
        print("=" * 60)
        print()
        print("What would you like to do?")
        print()
        print("1. Clear session only (login later)")
        print("2. Clear and re-authenticate now (recommended)")
        print("3. Cancel")
        print()
        
        choice = input("Enter choice (1-3): ").strip()
        
        if choice == '1':
            if clear_linkedin_session(args.vault):
                print("✓ Session cleared!")
                print()
                print("To login later, run:")
                print("  python scripts\\linkedin_poster.py --setup")
        elif choice == '2':
            clear_linkedin_session(args.vault)
            reauthenticate(args.vault)
        else:
            print("Cancelled.")


if __name__ == '__main__':
    main()
