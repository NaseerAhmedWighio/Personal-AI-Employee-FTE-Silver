#!/usr/bin/env python3
"""
LinkedIn Button Debugger - See EXACTLY what buttons are in the posting dialog

This script:
1. Opens LinkedIn
2. Clicks "Start a post"
3. Extracts ALL button information
4. Takes screenshots
5. Saves HTML for analysis

USAGE:
    python scripts\debug-linkedin-buttons.py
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
    sys.exit(1)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('linkedin_debug.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('LinkedInDebug')


def debug_linkedin_buttons():
    """Debug LinkedIn post dialog buttons."""
    
    logger.info("=" * 80)
    logger.info("LINKEDIN BUTTON DEBUGGER")
    logger.info("=" * 80)
    
    # Find vault
    vault_path = Path.cwd()
    if not (vault_path / 'Dashboard.md').exists():
        vault_path = Path(__file__).parent.parent
    
    logger.info(f"Using vault: {vault_path}")
    
    with sync_playwright() as p:
        # Launch browser
        logger.info("Launching browser...")
        browser = p.chromium.launch_persistent_context(
            str(vault_path / 'linkedin_session'),
            headless=False,  # Show browser so we can see what's happening
            channel='chrome',
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        # Navigate to LinkedIn
        logger.info("Navigating to LinkedIn...")
        page.goto('https://www.linkedin.com', wait_until='domcontentloaded', timeout=60000)
        time.sleep(5)
        
        # Check if logged in
        logger.info("Checking if logged in...")
        try:
            is_logged_in = page.url != 'https://www.linkedin.com/login'
            if is_logged_in:
                logger.info("✓ Logged in to LinkedIn")
            else:
                logger.error("✗ NOT logged in! Please login manually in the browser window.")
                logger.error("Waiting 60 seconds for manual login...")
                time.sleep(60)
        except:
            pass
        
        # Take screenshot of feed
        page.screenshot(path='debug_01_feed.png')
        logger.info("Screenshot saved: debug_01_feed.png")
        
        # Click "Start a post" button
        logger.info("Looking for 'Start a post' button...")
        
        post_selectors = [
            'button[aria-label="Start a post"]',
            'button:has-text("Start a post")',
            '.share-box-feed-entry',
        ]
        
        for i, selector in enumerate(post_selectors):
            try:
                logger.info(f"Trying selector {i+1}: {selector}")
                btn = page.locator(selector).first
                btn.wait_for(state='visible', timeout=5000)
                btn.scroll_into_view_if_needed(timeout=2000)
                btn.click()
                time.sleep(3)
                logger.info(f"✓ Clicked with selector {i+1}")
                break
            except Exception as e:
                logger.warning(f"Selector {i+1} failed: {e}")
        
        # Take screenshot of dialog
        page.screenshot(path='debug_02_dialog.png')
        logger.info("Screenshot saved: debug_02_dialog.png")
        
        # Extract dialog information
        logger.info("Extracting dialog information...")
        
        dialog_info = page.evaluate('''() => {
            const dialog = document.querySelector('[role="dialog"]');
            if (!dialog) {
                return { error: 'No dialog found' };
            }
            
            // Get all buttons in dialog
            const buttons = Array.from(dialog.querySelectorAll('button')).map((b, i) => ({
                index: i,
                text: b.innerText || '',
                ariaLabel: b.getAttribute('aria-label') || '',
                className: b.className || '',
                disabled: b.disabled || false,
                type: b.type || '',
                tagName: b.tagName,
                id: b.id || '',
                dataControlName: b.getAttribute('data-control-name') || '',
                html: b.outerHTML.substring(0, 500)
            }));
            
            // Get footer
            const footer = dialog.querySelector('footer');
            const footerHtml = footer ? footer.outerHTML.substring(0, 1000) : 'No footer';
            
            // Get full dialog HTML (truncated)
            const dialogHtml = dialog.innerHTML.substring(0, 3000);
            
            return {
                buttons: buttons,
                buttonCount: buttons.length,
                footerHtml: footerHtml,
                dialogHtml: dialogHtml,
                dialogClass: dialog.className,
                dialogId: dialog.id || ''
            };
        }''')
        
        # Log results
        logger.info("=" * 80)
        logger.info("DIALOG INFORMATION")
        logger.info("=" * 80)
        
        if 'error' in dialog_info:
            logger.error(f"ERROR: {dialog_info['error']}")
        else:
            logger.info(f"Dialog class: {dialog_info.get('dialogClass', 'N/A')}")
            logger.info(f"Dialog ID: {dialog_info.get('dialogId', 'N/A')}")
            logger.info(f"Total buttons found: {dialog_info.get('buttonCount', 0)}")
            
            logger.info("\n" + "=" * 80)
            logger.info("BUTTONS IN DIALOG:")
            logger.info("=" * 80)
            
            for btn in dialog_info.get('buttons', []):
                logger.info(f"\n--- Button {btn['index']} ---")
                logger.info(f"  Text: '{btn['text']}'")
                logger.info(f"  Aria-Label: '{btn['ariaLabel']}'")
                logger.info(f"  Class: '{btn['className']}'")
                logger.info(f"  Disabled: {btn['disabled']}")
                logger.info(f"  Type: '{btn['type']}'")
                logger.info(f"  Data-Control-Name: '{btn['dataControlName']}'")
                logger.info(f"  HTML: {btn['html'][:200]}")
            
            logger.info("\n" + "=" * 80)
            logger.info("FOOTER HTML:")
            logger.info("=" * 80)
            logger.info(dialog_info.get('footerHtml', 'N/A')[:1000])
            
            # Save to file for easier reading
            debug_file = vault_path / 'linkedin_dialog_debug.txt'
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write("LINKEDIN DIALOG DEBUG INFO\n")
                f.write("=" * 80 + "\n\n")
                f.write(f"Dialog Class: {dialog_info.get('dialogClass', 'N/A')}\n")
                f.write(f"Total Buttons: {dialog_info.get('buttonCount', 0)}\n\n")
                
                for btn in dialog_info.get('buttons', []):
                    f.write(f"\n--- Button {btn['index']} ---\n")
                    f.write(f"Text: '{btn['text']}'\n")
                    f.write(f"Aria-Label: '{btn['ariaLabel']}'\n")
                    f.write(f"Class: '{btn['className']}'\n")
                    f.write(f"Disabled: {btn['disabled']}\n")
                    f.write(f"Type: '{btn['type']}'\n")
                    f.write(f"Data-Control-Name: '{btn['dataControlName']}'\n")
                    f.write(f"HTML: {btn['html']}\n")
                
                f.write("\n" + "=" * 80 + "\n")
                f.write("FULL DIALOG HTML:\n")
                f.write("=" * 80 + "\n")
                f.write(dialog_info.get('dialogHtml', 'N/A'))
            
            logger.info(f"\nFull debug info saved to: {debug_file}")
        
        # Keep browser open for manual inspection
        logger.info("\n" + "=" * 80)
        logger.info("BROWSER WILL STAY OPEN FOR 30 SECONDS FOR MANUAL INSPECTION")
        logger.info("Look at the dialog and compare with the logged information")
        logger.info("=" * 80)
        time.sleep(30)
        
        browser.close()
        
    logger.info("\nDebug complete!")
    logger.info("Check these files:")
    logger.info("  - debug_01_feed.png")
    logger.info("  - debug_02_dialog.png")
    logger.info("  - linkedin_dialog_debug.txt")
    logger.info("  - linkedin_debug.log")


if __name__ == '__main__':
    debug_linkedin_buttons()
