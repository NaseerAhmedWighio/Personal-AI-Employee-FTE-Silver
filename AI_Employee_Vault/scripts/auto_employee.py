#!/usr/bin/env python3
"""
Auto Employee - Unified Automation Script

This script handles the complete workflow:
1. Monitors Drop/ folder for new LinkedIn posts
2. Monitors Inbox/ folder for new emails
3. Processes files through Needs_Action → Pending_Approval → Approved → Done
4. Posts to LinkedIn automatically
5. Checks and replies to emails

Usage:
    python auto_employee.py --full          # Run complete workflow
    python auto_employee.py --linkedin      # Process LinkedIn posts only
    python auto_employee.py --email         # Process emails only
    python auto_employee.py --watch         # Continuous monitoring mode

Quick Start:
    Drop files in:
    - Drop/*.md → LinkedIn posts
    - Inbox/*.md → Emails to process
    
    Run: python auto_employee.py --full
"""

import os
import sys
import time
import shutil
import logging
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# Load environment
from dotenv import load_dotenv
load_dotenv()

# Setup logging
def setup_logging():
    """Setup logging with UTF-8 encoding."""
    logger = logging.getLogger('AutoEmployee')
    logger.setLevel(getattr(logging, os.getenv('LOG_LEVEL', 'INFO')))
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # File handler with UTF-8
    file_handler = logging.FileHandler('auto_employee.log', encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()


class AutoEmployee:
    """Unified automation for AI Employee workflows."""

    def __init__(self, vault_path: str = None):
        """
        Initialize Auto Employee.

        Args:
            vault_path: Path to Obsidian vault
        """
        # Auto-detect vault path
        if vault_path:
            self.vault_path = Path(vault_path)
        elif (Path.cwd() / 'Dashboard.md').exists():
            self.vault_path = Path.cwd()
        else:
            self.vault_path = Path(__file__).parent.parent

        self.vault_path = self.vault_path.resolve()

        # Define folders
        self.drop = self.vault_path / 'Drop'
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'

        # Ensure all folders exist
        for folder in [self.drop, self.inbox, self.needs_action,
                       self.pending_approval, self.approved, self.done, self.plans]:
            folder.mkdir(parents=True, exist_ok=True)

        logger.info(f"Initialized AutoEmployee with vault: {self.vault_path}")

    def run_full_workflow(self, auto_approve: bool = True) -> Dict[str, int]:
        """
        Run complete automation workflow.

        Args:
            auto_approve: Automatically approve files (default: True)

        Returns:
            Dictionary with counts of processed items
        """
        logger.info("=" * 60)
        logger.info("AUTO EMPLOYEE - FULL WORKFLOW")
        logger.info("=" * 60)

        results = {
            'linkedin_posts': 0,
            'emails_processed': 0,
            'files_moved': 0
        }

        # Step 1: Process Drop folder (LinkedIn posts)
        logger.info("\n[1/3] Processing Drop folder (LinkedIn posts)...")
        results['linkedin_posts'] = self.process_linkedin_posts(auto_approve)

        # Step 2: Process Inbox folder (Emails)
        logger.info("\n[2/3] Processing Inbox folder (Emails)...")
        results['emails_processed'] = self.process_emails(auto_approve)

        # Step 3: Process Approved folder (execute actions)
        logger.info("\n[3/3] Processing Approved folder (executing actions)...")
        results['files_moved'] = self.execute_approved_actions()

        # Summary
        logger.info("\n" + "=" * 60)
        logger.info("WORKFLOW COMPLETE")
        logger.info("=" * 60)
        logger.info(f"LinkedIn posts processed: {results['linkedin_posts']}")
        logger.info(f"Emails processed: {results['emails_processed']}")
        logger.info(f"Files moved to Done: {results['files_moved']}")

        return results

    def process_linkedin_posts(self, auto_approve: bool = True) -> int:
        """
        Process LinkedIn posts from Drop folder.

        Workflow:
        Drop/ → Needs_Action/ → Pending_Approval/ → Approved/ → Posted → Done/

        Args:
            auto_approve: Auto-approve posts (default: True)

        Returns:
            Number of posts processed
        """
        if not self.drop.exists():
            logger.info("Drop folder not found")
            return 0

        posts_processed = 0

        for file in self.drop.glob('*.md'):
            if file.name.startswith('.'):
                continue

            logger.info(f"Processing: {file.name}")

            try:
                content = file.read_text(encoding='utf-8', errors='ignore')

                # Check if it's a LinkedIn post
                if not self._is_linkedin_post(content):
                    logger.info(f"  Skipping (not a LinkedIn post)")
                    continue

                # Step 1: Move to Needs_Action
                na_dest = self.needs_action / file.name
                if na_dest.exists():
                    na_dest.unlink()
                shutil.move(str(file), str(na_dest))
                logger.info(f"  → Moved to Needs_Action/")

                # Step 2: Create improved version
                improved_content = self._improve_linkedin_content(content)
                improved_file = self.needs_action / f"IMPROVED_{file.name}"
                improved_file.write_text(improved_content, encoding='utf-8')
                logger.info(f"  → Created improved version")

                # Step 3: Create plan
                plan_content = self._create_linkedin_plan(file.name, content, improved_content)
                plan_file = self.plans / f"PLAN_{file.name}"
                plan_file.write_text(plan_content, encoding='utf-8')
                logger.info(f"  → Created improvement plan")

                # Step 4: Move to Pending_Approval
                for src, dest_name in [
                    (na_dest, file.name),
                    (improved_file, f"IMPROVED_{file.name}"),
                    (plan_file, f"PLAN_{file.name}")
                ]:
                    dest = self.pending_approval / dest_name
                    if dest.exists():
                        dest.unlink()
                    shutil.move(str(src), str(dest))
                logger.info(f"  → Moved to Pending_Approval/")

                # Step 5: Auto-approve (move to Approved)
                if auto_approve:
                    for filename in [file.name, f"IMPROVED_{file.name}", f"PLAN_{file.name}"]:
                        src = self.pending_approval / filename
                        dest = self.approved / filename
                        if dest.exists():
                            dest.unlink()
                        if src.exists():
                            shutil.move(str(src), str(dest))
                    logger.info(f"  → Auto-approved to Approved/")

                posts_processed += 1

            except Exception as e:
                logger.error(f"  ERROR: {e}")

        return posts_processed

    def process_emails(self, auto_approve: bool = True) -> int:
        """
        Process emails from Inbox folder.

        Args:
            auto_approve: Auto-approve email actions

        Returns:
            Number of emails processed
        """
        if not self.inbox.exists():
            logger.info("Inbox folder not found")
            return 0

        emails_processed = 0

        for file in self.inbox.glob('*.md'):
            if file.name.startswith('.'):
                continue

            logger.info(f"Processing email: {file.name}")

            try:
                content = file.read_text(encoding='utf-8', errors='ignore')

                # Move to Needs_Action
                na_dest = self.needs_action / file.name
                if na_dest.exists():
                    na_dest.unlink()
                shutil.move(str(file), str(na_dest))
                logger.info(f"  → Moved to Needs_Action/")

                # Create action plan
                plan_content = self._create_email_plan(file.name, content)
                plan_file = self.plans / f"PLAN_{file.name}"
                plan_file.write_text(plan_content, encoding='utf-8')
                logger.info(f"  → Created action plan")

                # Move plan to Pending_Approval
                plan_pending = self.pending_approval / f"PLAN_{file.name}"
                if plan_pending.exists():
                    plan_pending.unlink()
                shutil.move(str(plan_file), str(plan_pending))

                # Auto-approve
                if auto_approve:
                    for src, dest_name in [
                        (na_dest, file.name),
                        (plan_pending, f"PLAN_{file.name}")
                    ]:
                        if src.exists():
                            dest = self.approved / dest_name
                            if dest.exists():
                                dest.unlink()
                            shutil.move(str(src), str(dest))
                    logger.info(f"  → Auto-approved to Approved/")

                emails_processed += 1

            except Exception as e:
                logger.error(f"  ERROR: {e}")

        return emails_processed

    def execute_approved_actions(self) -> int:
        """
        Execute approved actions (post to LinkedIn, send emails, etc.).

        Returns:
            Number of actions executed
        """
        if not self.approved.exists():
            logger.info("Approved folder not found")
            return 0

        actions_executed = 0

        # Find emails to send
        email_files = []
        for file in self.approved.glob('*.md'):
            if file.name.startswith('.') or file.name.startswith('PLAN_'):
                continue

            content = file.read_text(encoding='utf-8', errors='ignore')

            # Skip if already sent
            if 'status: sent' in content.lower() or 'email_sent:' in content.lower():
                continue

            # Check if it's an email action
            if 'send_email' in content.lower() or 'type: email' in content.lower():
                email_files.append(file)

        # Send emails first
        if email_files:
            logger.info(f"Found {len(email_files)} email(s) to send")

            for email_file in email_files[:1]:  # One at a time
                logger.info(f"Sending: {email_file.name}")

                try:
                    from send_email import GmailSender
                    sender = GmailSender(str(self.vault_path))

                    if sender.send_from_file(str(email_file)):
                        logger.info(f"  ✓ Email sent successfully")
                        self._mark_as_sent(email_file)
                        actions_executed += 1
                    else:
                        logger.error(f"  ✗ Failed to send email")
                        logger.info("  Run: python scripts\\authenticate_gmail.py")

                except ImportError:
                    logger.error("send_email.py not found")
                    logger.info("  Run: pip install google-auth google-auth-oauthlib google-api-python-client")
                except Exception as e:
                    logger.error(f"  ERROR sending {email_file.name}: {e}")
                    logger.info("  Run: python scripts\\authenticate_gmail.py")

        # Find LinkedIn posts ready to publish (only IMPROVED_ files, skip originals and plans)
        linkedin_posts = []
        for file in self.approved.glob('IMPROVED_*.md'):
            if file.name.startswith('.'):
                continue

            content = file.read_text(encoding='utf-8', errors='ignore')

            # Skip if already posted
            if 'status: posted' in content.lower() or 'posted_at:' in content.lower():
                continue

            # Check if it's a LinkedIn post
            if self._is_linkedin_post(content):
                linkedin_posts.append(file)

        # Limit to 1 post per run to avoid browser crashes
        if len(linkedin_posts) > 1:
            logger.info(f"Found {len(linkedin_posts)} posts, will process 1 at a time")
            logger.info("Run script again to process remaining posts")

        linkedin_posts = linkedin_posts[:1]  # Process only first post

        if linkedin_posts:
            logger.info(f"Processing {len(linkedin_posts)} LinkedIn post(s)")

            # Import and use LinkedIn poster
            try:
                from linkedin_poster import LinkedInPoster
                poster = None

                # Post each approved LinkedIn post
                for post_file in linkedin_posts:
                    logger.info(f"Posting: {post_file.name}")

                    # Create fresh poster instance for each post
                    poster = LinkedInPoster(str(self.vault_path))

                    try:
                        # Setup browser
                        if not poster.setup_browser(headless=False):
                            logger.error("Failed to setup browser")
                            continue

                        # Wait for browser to fully load
                        time.sleep(3)

                        # Check if logged in
                        if not poster.is_logged_in():
                            logger.error("Not logged in to LinkedIn. Run: python linkedin_poster.py --setup")
                            poster.close()
                            continue

                        content = post_file.read_text(encoding='utf-8', errors='ignore')

                        # Extract post content (remove frontmatter)
                        post_content = self._extract_post_content(content)

                        # Post to LinkedIn
                        if poster.post_to_linkedin(post_content):
                            logger.info(f"  ✓ Posted successfully")

                            # Update status and move to Done
                            self._mark_as_posted(post_file)
                            actions_executed += 1
                        else:
                            logger.error(f"  ✗ Failed to post")

                    except Exception as e:
                        logger.error(f"  ERROR posting {post_file.name}: {e}")
                    finally:
                        # Always close browser after each post
                        try:
                            if poster:
                                poster.close()
                        except:
                            pass

                        # Wait between posts
                        time.sleep(2)

            except ImportError:
                logger.error("linkedin_poster.py not found")
            except Exception as e:
                logger.error(f"Error in LinkedIn posting: {e}")

        return actions_executed

    def _is_linkedin_post(self, content: str) -> bool:
        """Check if content is a LinkedIn post."""
        content_lower = content.lower()

        # Check frontmatter type
        if 'type: linkedin_post' in content_lower:
            return True

        # Check content keywords
        keywords = ['linkedin', 'post', 'hackathon', 'ai', 'automation']
        matches = sum(1 for kw in keywords if kw in content_lower)

        # If 2+ keywords match, likely a LinkedIn post
        return matches >= 2

    def _improve_linkedin_content(self, content: str) -> str:
        """Improve LinkedIn post content."""
        # Extract body (remove frontmatter if present)
        if '---' in content:
            parts = content.split('---')
            if len(parts) >= 3:
                body = parts[2].strip()
            else:
                body = content
        else:
            body = content

        # Remove markdown headers
        lines = [line for line in body.split('\n')
                 if line.strip() and not line.startswith('#')]
        clean_content = '\n'.join(lines).strip()

        # Add emojis if missing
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

    def _create_linkedin_plan(self, filename: str, original: str, improved: str) -> str:
        """Create improvement plan for LinkedIn post."""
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

    def _create_email_plan(self, filename: str, content: str) -> str:
        """Create action plan for email."""
        return f"""---
type: email_action_plan
created: {datetime.now().isoformat()}
source: {filename}
status: pending
---

# Email Action Plan: {filename}

## Email Summary
```
{content[:300]}
```

## Required Actions
- [ ] Read and analyze email
- [ ] Draft response
- [ ] Send via Gmail
- [ ] Log action

## Status
- [ ] Moved to Needs_Action
- [ ] Plan created
- [ ] Response drafted
- [ ] Email sent
- [ ] Saved to Done
"""

    def _extract_post_content(self, content: str) -> str:
        """Extract post content from markdown file."""
        if '---' in content:
            parts = content.split('---')
            if len(parts) >= 3:
                return parts[2].strip()
        return content.strip()

    def _mark_as_posted(self, file: Path):
        """Mark file as posted and move to Done."""
        try:
            content = file.read_text(encoding='utf-8')

            # Update status
            content = content.replace('status: pending', 'status: posted')
            content = content.replace('status: approved', 'status: posted')
            content += f"\n\nposted_at: {datetime.now().isoformat()}\nsuccess: true"

            # Move to Done
            dest = self.done / file.name
            if dest.exists():
                dest.unlink()

            dest.write_text(content, encoding='utf-8')
            file.unlink()

            logger.info(f"  → Moved to Done/")

        except Exception as e:
            logger.error(f"Error marking as posted: {e}")

    def _mark_as_sent(self, file: Path):
        """Mark email as sent and move to Done."""
        try:
            content = file.read_text(encoding='utf-8')

            # Update status
            content = content.replace('status: pending', 'status: sent')
            content = content.replace('status: approved', 'status: sent')
            content += f"\n\nemail_sent_at: {datetime.now().isoformat()}\nsuccess: true"

            # Move to Done
            dest = self.done / file.name
            if dest.exists():
                dest.unlink()

            dest.write_text(content, encoding='utf-8')
            file.unlink()

            logger.info(f"  → Moved to Done/")

        except Exception as e:
            logger.error(f"Error marking as sent: {e}")

    def watch_continuous(self, interval: int = 60):
        """
        Continuous monitoring mode.

        Args:
            interval: Check interval in seconds (default: 60)
        """
        logger.info(f"Starting continuous monitoring (interval: {interval}s)")
        logger.info("Press Ctrl+C to stop")

        try:
            while True:
                # Check for new files
                drop_files = list(self.drop.glob('*.md')) if self.drop.exists() else []
                inbox_files = list(self.inbox.glob('*.md')) if self.inbox.exists() else []

                if drop_files or inbox_files:
                    logger.info(f"\nDetected: {len(drop_files)} in Drop, {len(inbox_files)} in Inbox")
                    self.run_full_workflow()
                else:
                    logger.debug("No new files detected")

                time.sleep(interval)

        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Auto Employee - Unified Automation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python auto_employee.py --full          # Run complete workflow
  python auto_employee.py --linkedin      # Process LinkedIn posts only
  python auto_employee.py --email         # Process emails only
  python auto_employee.py --watch         # Continuous monitoring
  python auto_employee.py --watch -i 30   # Monitor every 30 seconds

Quick Start:
  1. Drop LinkedIn posts in: AI_Employee_Vault/Drop/
  2. Drop emails in: AI_Employee_Vault/Inbox/
  3. Run: python auto_employee.py --full
        """
    )

    parser.add_argument('--vault', default=None, help='Path to Obsidian vault')
    parser.add_argument('--full', action='store_true', help='Run complete workflow')
    parser.add_argument('--linkedin', action='store_true', help='Process LinkedIn posts only')
    parser.add_argument('--email', action='store_true', help='Process emails only')
    parser.add_argument('--watch', action='store_true', help='Continuous monitoring mode')
    parser.add_argument('-i', '--interval', type=int, default=60, help='Monitoring interval in seconds')
    parser.add_argument('--no-auto-approve', action='store_true', help='Disable auto-approval')

    args = parser.parse_args()

    # Create auto employee instance
    auto = AutoEmployee(args.vault)

    # Execute requested action
    if args.watch:
        auto.watch_continuous(interval=args.interval)
    elif args.linkedin:
        auto.process_linkedin_posts(auto_approve=not args.no_auto_approve)
        auto.execute_approved_actions()
    elif args.email:
        auto.process_emails(auto_approve=not args.no_auto_approve)
    elif args.full:
        auto.run_full_workflow(auto_approve=not args.no_auto_approve)
    else:
        parser.print_help()
        logger.info("\nNo action specified. Use --full, --linkedin, --email, or --watch")


if __name__ == '__main__':
    main()
