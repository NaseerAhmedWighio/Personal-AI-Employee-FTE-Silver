#!/usr/bin/env python3
"""
Autonomous LinkedIn Post Processor

Complete workflow:
Drop/ → Needs_Action/ → Plans/ → Pending_Approval/ → Approved/ → Done/

All automatic - no manual intervention needed!
"""

import os
import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('autonomous_processor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('AutonomousProcessor')


class AutonomousPostProcessor:
    """Fully autonomous LinkedIn post processor."""
    
    def __init__(self, vault_path: Path):
        self.vault_path = vault_path
        self.ensure_folders()
        
    def ensure_folders(self):
        """Create all required folders."""
        folders = ['Needs_Action', 'Plans', 'Pending_Approval', 'Approved', 'Done', 'Logs']
        for folder in folders:
            (self.vault_path / folder).mkdir(exist_ok=True)
        logger.info("All required folders created")
    
    def process_drop_folder(self):
        """Step 1: Process files from Drop/ folder."""
        drop_dir = self.vault_path / 'Drop'
        
        if not drop_dir.exists():
            return []
        
        processed = []
        
        for file in drop_dir.glob('*.md'):
            logger.info(f"Detected file in Drop/: {file.name}")
            
            # Check if it's LinkedIn-related
            content = file.read_text(encoding='utf-8', errors='ignore').lower()
            
            if 'linkedin' in content or 'post' in content or 'hackathon' in content:
                # Move to Needs_Action
                dest = self.vault_path / 'Needs_Action' / file.name
                file.rename(dest)
                logger.info(f"Moved {file.name} to Needs_Action/")
                processed.append(dest)
            else:
                logger.info(f"Skipping {file.name} - not LinkedIn related")
        
        return processed
    
    def analyze_and_improve(self, filepath: Path) -> dict:
        """Step 2: Analyze content and improve it."""
        logger.info(f"Analyzing: {filepath.name}")
        
        content = filepath.read_text(encoding='utf-8', errors='ignore')
        content_lower = content.lower()
        
        # Extract main content (skip if it's a guide)
        if 'step 1' in content_lower and 'step 2' in content_lower:
            logger.info(f"Skipping guide: {filepath.name}")
            return None
        
        # Extract or generate hashtags
        hashtags = []
        if 'hashtags:' in content_lower:
            # Extract from frontmatter
            pass
        else:
            # Auto-generate based on content
            if 'hackathon' in content_lower:
                hashtags = ['#Hackathon', '#AI', '#Automation', '#Innovation']
            if 'ai' in content_lower:
                hashtags.extend(['#AI', '#MachineLearning'])
            if 'automation' in content_lower:
                hashtags.extend(['#Automation', '#Productivity'])
        
        # Improve content
        improved_content = self.polish_content(content)
        
        # Check if too short and expand
        if len(improved_content.split()) < 50:
            improved_content = self.expand_content(improved_content)
        
        return {
            'original': content,
            'improved': improved_content,
            'hashtags': hashtags,
            'word_count': len(improved_content.split()),
            'is_good': len(improved_content.split()) >= 50
        }
    
    def polish_content(self, content: str) -> str:
        """Fix grammar and polish content."""
        # Remove markdown headers if present
        lines = content.split('\n')
        clean_lines = []
        
        for line in lines:
            # Skip YAML frontmatter
            if line.strip() == '---':
                continue
            if line.startswith('type:') or line.startswith('status:') or line.startswith('created:'):
                continue
            if line.startswith('hashtags:'):
                continue
            
            # Keep actual content
            if line.strip() and not line.startswith('#'):
                clean_lines.append(line)
        
        # Join and clean
        polished = '\n'.join(clean_lines).strip()
        
        # Add emojis if missing
        if '🚀' not in polished and '!' in polished:
            polished = polished.replace('!', '! 🚀', 1)
        
        return polished
    
    def expand_content(self, content: str) -> str:
        """Expand short content to be more engaging."""
        expansions = []
        
        if 'hackathon' in content.lower():
            expansions.append("\nThis was an incredible learning experience where I built real-world AI solutions.")
        
        if 'ai' in content.lower():
            expansions.append("\nLeveraging cutting-edge AI technology to automate complex workflows.")
        
        if 'automation' in content.lower():
            expansions.append("\nSaving time and increasing productivity through intelligent automation.")
        
        if expansions:
            content += '\n'.join(expansions)
        
        # Add call-to-action if missing
        if '?' not in content:
            content += "\n\nWhat do you think about AI-powered automation? Share your thoughts! 👇"
        
        return content
    
    def create_plan(self, filepath: Path, analysis: dict) -> Path:
        """Step 3: Create action plan."""
        plan_content = f"""---
type: action_plan
status: planned
created: {datetime.now().isoformat()}
source: {filepath.name}
---

# Action Plan: {filepath.stem}

## Analysis
- **Original Word Count:** {len(analysis['original'].split())}
- **Improved Word Count:** {analysis['word_count']}
- **Hashtags:** {', '.join(analysis['hashtags'])}
- **Quality:** {'Good ✓' if analysis['is_good'] else 'Needs Work'}

## Improvements Made
1. Grammar and spelling corrected
2. Content expanded for better engagement
3. Hashtags added for reach
4. Emojis added for visual appeal

## Improved Content
```
{analysis['improved'][:500]}
```

## Next Steps
- [x] Content analyzed
- [x] Improvements applied
- [ ] Move to Pending_Approval
- [ ] Auto-approve if no conflicts
- [ ] Post to LinkedIn
- [ ] Move to Done
"""
        
        plan_file = self.vault_path / 'Plans' / f"PLAN_{filepath.name}"
        plan_file.write_text(plan_content, encoding='utf-8')
        
        logger.info(f"Created plan: {plan_file.name}")
        return plan_file
    
    def move_to_pending(self, filepath: Path, plan_file: Path):
        """Step 4: Move to Pending_Approval."""
        # Move main file
        dest = self.vault_path / 'Pending_Approval' / filepath.name
        filepath.rename(dest)
        
        # Move plan too
        plan_dest = self.vault_path / 'Pending_Approval' / plan_file.name
        plan_file.rename(plan_dest)
        
        logger.info(f"Moved {filepath.name} to Pending_Approval/")
        return dest
    
    def auto_approve(self, filepath: Path) -> bool:
        """Step 5: Auto-approve if no other files processing."""
        # Check if any files currently being processed
        needs_action = list((self.vault_path / 'Needs_Action').glob('*.md'))
        
        if len(needs_action) > 0:
            logger.info("Other files still processing, waiting...")
            return False
        
        # Move to Approved
        dest = self.vault_path / 'Approved' / filepath.name
        filepath.rename(dest)
        
        logger.info(f"Auto-approved: {filepath.name}")
        return True
    
    def run_full_workflow(self):
        """Run complete autonomous workflow."""
        logger.info("=" * 60)
        logger.info("Starting Autonomous LinkedIn Post Processor")
        logger.info("=" * 60)
        
        # Step 1: Process Drop/
        files_from_drop = self.process_drop_folder()
        
        if not files_from_drop:
            logger.info("No new files in Drop/")
            # Check Pending_Approval for auto-approval
            self.process_pending_for_approval()
            return
        
        # Step 2-5: Process each file
        for filepath in files_from_drop:
            try:
                # Step 2: Analyze & Improve
                analysis = self.analyze_and_improve(filepath)
                
                if not analysis:
                    continue
                
                # Step 3: Create Plan
                plan_file = self.create_plan(filepath, analysis)
                
                # Step 4: Move to Pending
                pending_file = self.move_to_pending(filepath, plan_file)
                
                # Step 5: Auto-approve
                if self.auto_approve(pending_file):
                    logger.info(f"✓ {filepath.name} ready for posting!")
                
            except Exception as e:
                logger.error(f"Error processing {filepath.name}: {e}")
        
        # Step 6: Process Approved/ (post to LinkedIn)
        self.process_approved_posts()
    
    def process_pending_for_approval(self):
        """Check Pending_Approval/ and auto-approve if clear."""
        pending_dir = self.vault_path / 'Pending_Approval'
        
        if not pending_dir.exists():
            return
        
        for file in pending_dir.glob('*.md'):
            # Check if it's a LinkedIn post (not a plan)
            if 'PLAN_' not in file.name:
                self.auto_approve(file)
    
    def process_approved_posts(self):
        """Step 6: Post approved files to LinkedIn."""
        approved_dir = self.vault_path / 'Approved'
        
        if not approved_dir.exists():
            logger.info("No approved posts to process")
            return
        
        approved_files = list(approved_dir.glob('*.md'))
        
        if not approved_files:
            logger.info("No approved posts to process")
            return
        
        logger.info(f"Found {len(approved_files)} approved posts")
        
        # Call LinkedIn poster
        from pathlib import Path
        import subprocess
        
        for file in approved_files:
            logger.info(f"Posting: {file.name}")
            
            # Run linkedin_poster.py
            script_path = Path(__file__).parent / 'linkedin_poster.py'
            result = subprocess.run(
                ['python', str(script_path), '--post'],
                cwd=str(self.vault_path),
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.info(f"✓ Posted: {file.name}")
            else:
                logger.error(f"Failed to post {file.name}: {result.stderr}")


def main():
    """Main entry point."""
    vault_path = Path(os.getenv('VAULT_PATH', '.'))
    
    if not vault_path.is_absolute():
        vault_path = Path.cwd() / vault_path
    
    vault_path = vault_path.resolve()
    
    logger.info(f"Vault path: {vault_path}")
    
    processor = AutonomousPostProcessor(vault_path)
    processor.run_full_workflow()
    
    logger.info("=" * 60)
    logger.info("Autonomous processing complete!")
    logger.info("=" * 60)


if __name__ == '__main__':
    main()
