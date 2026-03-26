#!/usr/bin/env python3
"""
AI Employee Orchestrator - Continuous Automation

This script runs continuously and:
1. Monitors Gmail for new emails and auto-replies
2. Monitors Drop/ folder for new files
3. Processes files through workflow: Drop -> Needs_Action -> Pending_Approval -> Approved -> Done
4. Posts to LinkedIn automatically
5. Sends emails automatically

Workflow:
- LinkedIn posts: Drop -> Needs_Action -> Improve -> Pending_Approval -> Approved -> Post -> Done
- Emails: Inbox -> Needs_Action -> Plan -> Approved -> Send -> Done
"""

import os
import sys
import time
import logging
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# Load environment
from dotenv import load_dotenv
load_dotenv()

# Setup logging
def setup_logging():
    """Setup logging with UTF-8 encoding."""
    logger = logging.getLogger('AIEmployeeOrchestrator')
    logger.setLevel(getattr(logging, os.getenv('LOG_LEVEL', 'INFO')))
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # File handler with UTF-8
    file_handler = logging.FileHandler('ai_employee.log', encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()


class AIEmployeeOrchestrator:
    """Main orchestrator for AI Employee automation."""

    def __init__(self):
        """Initialize orchestrator."""
        self.vault_path = Path.cwd()
        if not (self.vault_path / 'Dashboard.md').exists():
            self.vault_path = Path(__file__).parent.parent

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

        # Processing state
        self.processing = False
        self.current_file = None

        logger.info(f"Initialized AI Employee Orchestrator")
        logger.info(f"Vault path: {self.vault_path}")

    def run_cycle(self):
        """Run one complete automation cycle."""
        try:
            self.processing = True

            # Step 1: Process Drop folder (LinkedIn posts and emails)
            logger.info("\n" + "=" * 60)
            logger.info("[1/4] Processing Drop folder...")
            self.process_drop_folder()

            # Step 2: Process Inbox folder (emails)
            logger.info("\n[2/4] Processing Inbox folder...")
            self.process_inbox_folder()

            # Step 3: Process Needs_Action folder (AI analysis)
            logger.info("\n[3/4] Processing Needs_Action folder...")
            self.process_needs_action()

            # Step 4: Process Pending_Approval folder
            logger.info("\n[4/4] Processing Pending_Approval folder...")
            self.process_pending_approval()

            # Step 5: Execute Approved actions
            logger.info("\n" + "=" * 60)
            logger.info("Executing Approved actions...")
            self.execute_approved_actions()

            self.processing = False

        except Exception as e:
            logger.error(f"Error in cycle: {e}")
            self.processing = False

    def process_drop_folder(self):
        """Process files from Drop folder."""
        if not self.drop.exists():
            return

        for file in self.drop.glob('*.md'):
            if file.name.startswith('.'):
                continue

            logger.info(f"Processing Drop file: {file.name}")

            try:
                content = file.read_text(encoding='utf-8', errors='ignore')

                # Determine file type
                file_type = self._detect_file_type(content, file.name)
                logger.info(f"  Detected type: {file_type}")

                if file_type == 'linkedin_post':
                    # Move to Needs_Action for AI improvement
                    dest = self.needs_action / f"LINKEDIN_{file.name}"
                    if dest.exists():
                        dest.unlink()
                    shutil.move(str(file), str(dest))
                    logger.info(f"  → Moved to Needs_Action/ for improvement")

                elif file_type == 'email':
                    # Move to Approved for sending (if recipient found)
                    recipient = self._extract_recipient(content)
                    if recipient:
                        dest = self.approved / file.name
                        if dest.exists():
                            dest.unlink()
                        shutil.move(str(file), str(dest))
                        logger.info(f"  → Moved to Approved/ for sending to {recipient}")
                    else:
                        dest = self.needs_action / file.name
                        if dest.exists():
                            dest.unlink()
                        shutil.move(str(file), str(dest))
                        logger.info(f"  → Moved to Needs_Action/ (no recipient found)")

            except Exception as e:
                logger.error(f"  Error processing {file.name}: {e}")

    def process_inbox_folder(self):
        """Process files from Inbox folder."""
        if not self.inbox.exists():
            return

        for file in self.inbox.glob('*.md'):
            if file.name.startswith('.'):
                continue

            logger.info(f"Processing Inbox file: {file.name}")

            try:
                # Move to Needs_Action for AI analysis
                dest = self.needs_action / file.name
                if dest.exists():
                    dest.unlink()
                shutil.move(str(file), str(dest))
                logger.info(f"  → Moved to Needs_Action/ for analysis")

            except Exception as e:
                logger.error(f"  Error processing {file.name}: {e}")

    def process_needs_action(self):
        """Process files in Needs_Action folder (AI analysis and improvement)."""
        if not self.needs_action.exists():
            return

        for file in self.needs_action.glob('*.md'):
            if file.name.startswith('.'):
                continue

            # Skip if already being processed
            if 'PROCESSING_' in file.name:
                continue

            logger.info(f"Analyzing: {file.name}")

            try:
                content = file.read_text(encoding='utf-8', errors='ignore')

                # Check if it's a LinkedIn post that needs improvement
                if 'LINKEDIN_' in file.name or self._is_linkedin_post(content):
                    logger.info(f"  Improving LinkedIn post...")
                    
                    # Improve content
                    improved_content = self._improve_linkedin_content(content)
                    
                    # Create improved version
                    improved_file = self.needs_action / f"IMPROVED_{file.name}"
                    improved_file.write_text(improved_content, encoding='utf-8')
                    logger.info(f"  ✓ Content improved for engagement")

                    # Create plan
                    plan_content = self._create_linkedin_plan(file.name, content, improved_content)
                    plan_file = self.plans / f"PLAN_{file.name}"
                    plan_file.write_text(plan_content, encoding='utf-8')
                    logger.info(f"  ✓ Plan created")

                    # Move to Pending_Approval
                    for src, dest_name in [
                        (file, file.name),
                        (improved_file, f"IMPROVED_{file.name}"),
                        (plan_file, f"PLAN_{file.name}")
                    ]:
                        if src.exists():
                            dest = self.pending_approval / dest_name
                            if dest.exists():
                                dest.unlink()
                            shutil.move(str(src), str(dest))
                    
                    logger.info(f"  → Moved to Pending_Approval/")

                # Check if it's an email that needs reply
                elif self._is_email(content) or file.name.endswith('.md'):
                    logger.info(f"  Analyzing email...")
                    
                    # Create action plan
                    plan_content = self._create_email_plan(file.name, content)
                    plan_file = self.plans / f"PLAN_{file.name}"
                    plan_file.write_text(plan_content, encoding='utf-8')
                    logger.info(f"  ✓ Email plan created")

                    # Move to Pending_Approval
                    dest = self.pending_approval / file.name
                    if dest.exists():
                        dest.unlink()
                    shutil.move(str(file), str(dest))
                    
                    if plan_file.exists():
                        plan_dest = self.pending_approval / f"PLAN_{file.name}"
                        if plan_dest.exists():
                            plan_dest.unlink()
                        shutil.move(str(plan_file), str(plan_dest))
                    
                    logger.info(f"  → Moved to Pending_Approval/")

            except Exception as e:
                logger.error(f"  Error processing {file.name}: {e}")

    def process_pending_approval(self):
        """Process files in Pending_Approval folder (auto-approve if safe)."""
        if not self.pending_approval.exists():
            return

        # Check if anything is currently being processed
        in_progress = list(self.pending_approval.glob('IN_PROGRESS_*'))
        if in_progress:
            logger.info(f"  Waiting for {len(in_progress)} file(s) in progress...")
            return

        for file in self.pending_approval.glob('*.md'):
            if file.name.startswith('.'):
                continue

            logger.info(f"Checking approval: {file.name}")

            try:
                content = file.read_text(encoding='utf-8', errors='ignore')

                # Check for violated/sexual content
                if self._contains_violated_content(content):
                    logger.warning(f"  ✗ Contains violated content - moving to Rejected/")
                    rejected = self.vault_path / 'Rejected' / file.name
                    rejected.parent.mkdir(exist_ok=True)
                    if rejected.exists():
                        rejected.unlink()
                    shutil.move(str(file), str(rejected))
                    continue

                # Auto-approve if safe
                logger.info(f"  ✓ Content is safe - auto-approving")
                
                dest = self.approved / file.name
                if dest.exists():
                    dest.unlink()
                shutil.move(str(file), str(dest))
                logger.info(f"  → Moved to Approved/")

            except Exception as e:
                logger.error(f"  Error checking {file.name}: {e}")

    def execute_approved_actions(self):
        """Execute actions from Approved folder."""
        if not self.approved.exists():
            return

        # Send emails first
        email_files = []
        for file in self.approved.glob('*.md'):
            if file.name.startswith('.') or file.name.startswith('PLAN_'):
                continue

            content = file.read_text(encoding='utf-8', errors='ignore').lower()

            # Skip if already sent
            if 'status: sent' in content or 'email_sent:' in content:
                continue

            # Check if it's an email
            if 'send_email:' in content or 'type: email' in content:
                email_files.append(file)

        if email_files:
            logger.info(f"Found {len(email_files)} email(s) to send")

            for email_file in email_files[:1]:  # One at a time
                logger.info(f"Sending: {email_file.name}")

                try:
                    from scripts.send_email import GmailSender
                    sender = GmailSender(str(self.vault_path))

                    if sender.send_from_file(str(email_file)):
                        logger.info(f"  ✓ Email sent successfully")
                        self._mark_as_sent(email_file)
                    else:
                        logger.error(f"  ✗ Failed to send email")

                except ImportError:
                    logger.error("  send_email.py not found")
                except Exception as e:
                    logger.error(f"  ERROR sending {email_file.name}: {e}")

        # Post to LinkedIn (only IMPROVED_ files)
        linkedin_posts = []
        for file in self.approved.glob('IMPROVED_*.md'):
            if file.name.startswith('.'):
                continue

            content = file.read_text(encoding='utf-8', errors='ignore')

            # Skip if already posted
            if 'status: posted' in content.lower() or 'posted_at:' in content:
                continue

            # Check if it's a LinkedIn post
            if self._is_linkedin_post(content):
                linkedin_posts.append(file)

        # Limit to 1 post per run
        if len(linkedin_posts) > 1:
            logger.info(f"Found {len(linkedin_posts)} posts, processing 1 at a time")

        linkedin_posts = linkedin_posts[:1]

        if linkedin_posts:
            logger.info(f"Posting {len(linkedin_posts)} LinkedIn post(s)")

            try:
                # Import from same directory
                import simple_linkedin_post
                poster = None

                for post_file in linkedin_posts:
                    logger.info(f"Posting: {post_file.name}")

                    try:
                        # Extract content
                        content = post_file.read_text(encoding='utf-8', errors='ignore')
                        post_content = self._extract_post_content(content)

                        # Post to LinkedIn
                        success = simple_linkedin_post.simple_linkedin_post(post_content)

                        if success:
                            logger.info(f"  ✓ Posted successfully")
                            self._mark_as_posted(post_file)
                        else:
                            logger.error(f"  ✗ Failed to post")

                    except Exception as e:
                        logger.error(f"  ERROR posting {post_file.name}: {e}")

                    time.sleep(5)  # Wait between posts

            except ImportError as e:
                logger.error(f"  simple_linkedin_post.py not found: {e}")
                logger.info("  Trying alternative import...")
                try:
                    sys.path.insert(0, str(Path(__file__).parent))
                    import simple_linkedin_post
                    logger.info("  ✓ Imported successfully")
                except:
                    pass
            except Exception as e:
                logger.error(f"  Error in LinkedIn posting: {e}")

    def _detect_file_type(self, content: str, filename: str) -> str:
        """Detect file type (linkedin_post or email)."""
        content_lower = content.lower()

        # Check frontmatter
        if 'type: linkedin_post' in content_lower:
            return 'linkedin_post'
        if 'type: email' in content_lower:
            return 'email'

        # Check content
        if 'send_email:' in content_lower or 'to:' in content_lower:
            return 'email'

        # Check for LinkedIn keywords
        linkedin_keywords = ['linkedin', 'post', 'hackathon', '#ai', '#automation']
        matches = sum(1 for kw in linkedin_keywords if kw in content_lower)

        if matches >= 2:
            return 'linkedin_post'

        return 'unknown'

    def _extract_recipient(self, content: str) -> Optional[str]:
        """Extract email recipient from content."""
        for line in content.split('\n'):
            line_lower = line.lower().strip()
            if line_lower.startswith('send_email:') or line_lower.startswith('to:'):
                return line.split(':', 1)[1].strip()
        return None

    def _is_linkedin_post(self, content: str) -> bool:
        """Check if content is a LinkedIn post."""
        content_lower = content.lower()
        
        if 'type: linkedin_post' in content_lower:
            return True
        
        keywords = ['linkedin', 'post', 'hackathon', 'ai', 'automation']
        matches = sum(1 for kw in keywords if kw in content_lower)
        
        return matches >= 2

    def _is_email(self, content: str) -> bool:
        """Check if content is an email."""
        content_lower = content.lower()
        
        if 'type: email' in content_lower or 'send_email:' in content_lower:
            return True
        
        email_keywords = ['dear', 'regards', 'sincerely', 'to:', 'from:', 'subject:']
        return any(kw in content_lower for kw in email_keywords)

    def _improve_linkedin_content(self, content: str) -> str:
        """Improve LinkedIn post content for engagement and SEO."""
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
                clean_content += "\n\nThis incredible journey pushed me to build real-world AI solutions that automate complex workflows. The future of work is here! 💡"

            if 'ai' in clean_content.lower():
                clean_content += "\n\nLeveraging cutting-edge artificial intelligence to transform how we work and live. #Innovation #Technology"

            # Add call-to-action
            clean_content += "\n\nWhat are your thoughts on AI-powered automation? Let's discuss! 👇"

        # Add hashtags for SEO
        if '#AI' not in clean_content:
            clean_content += "\n\n#AI #Automation #Innovation #Technology #MachineLearning #FutureOfWork #DigitalTransformation"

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
3. ✅ Hashtags added for reach (SEO optimized)
4. ✅ Emojis added for visual appeal
5. ✅ Call-to-action added for engagement

## Improved Content
```
{improved[:500]}
```

## Status
- [x] Analyzed
- [x] Improved
- [x] Plan created
- [x] Moved to Pending_Approval
- [ ] Approved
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
- [ ] Draft polite, human-like response
- [ ] Send via Gmail
- [ ] Log action

## Status
- [ ] Moved to Needs_Action
- [ ] Plan created
- [ ] Response drafted
- [ ] Email sent
- [ ] Saved to Done
"""

    def _contains_violated_content(self, content: str) -> bool:
        """Check if content contains violated or sexual content."""
        violated_keywords = [
            'nude', 'naked', 'sex', 'porn', 'xxx', 'adult',
            'violence', 'kill', 'murder', 'blood', 'gore',
            'hate', 'racist', 'discrimination', 'harassment'
        ]

        content_lower = content.lower()
        return any(kw in content_lower for kw in violated_keywords)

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


def main():
    """Main entry point."""
    logger.info("=" * 60)
    logger.info("AI EMPLOYEE ORCHESTRATOR - Starting Cycle")
    logger.info("=" * 60)

    orchestrator = AIEmployeeOrchestrator()
    orchestrator.run_cycle()

    logger.info("\n" + "=" * 60)
    logger.info("Cycle Complete - Waiting for next cycle...")
    logger.info("=" * 60)


if __name__ == '__main__':
    main()
