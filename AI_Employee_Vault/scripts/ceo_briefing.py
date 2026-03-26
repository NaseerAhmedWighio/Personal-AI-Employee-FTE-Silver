#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CEO Briefing Generator - Weekly Business Audit

Generates a "Monday Morning CEO Briefing" by analyzing:
- Completed tasks from the past week
- Business goals and metrics
- Accounting transactions
- Subscription patterns

Usage:
    python ceo_briefing.py /path/to/vault
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class CEOBriefingGenerator:
    """
    Generates weekly CEO briefings.
    """
    
    def __init__(self, vault_path: str):
        """
        Initialize the briefing generator.
        
        Args:
            vault_path: Path to the Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.done = self.vault_path / 'Done'
        self.business_goals = self.vault_path / 'Business_Goals.md'
        self.briefings = self.vault_path / 'Briefings'
        self.logs = self.vault_path / 'Logs'
        self.accounting = self.vault_path / 'Accounting'
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Ensure briefings folder exists
        self.briefings.mkdir(parents=True, exist_ok=True)
        
        # Subscription patterns to detect
        self.subscription_patterns = {
            'netflix.com': 'Netflix',
            'spotify.com': 'Spotify',
            'adobe.com': 'Adobe Creative Cloud',
            'notion.so': 'Notion',
            'slack.com': 'Slack',
            'github.com': 'GitHub',
            'aws.amazon.com': 'Amazon Web Services',
            'azure.microsoft.com': 'Microsoft Azure',
        }
    
    def get_week_date_range(self) -> tuple:
        """
        Get the date range for the past week.
        
        Returns:
            Tuple of (start_date, end_date) as datetime objects
        """
        today = datetime.now()
        # Find last Monday
        days_since_monday = today.weekday()
        last_monday = today - timedelta(days=days_since_monday, weeks=1)
        last_sunday = last_monday + timedelta(days=6)
        
        return last_monday, last_sunday
    
    def analyze_completed_tasks(self, start_date: datetime, end_date: datetime) -> Dict:
        """
        Analyze completed tasks from the past week.
        
        Args:
            start_date: Start of week
            end_date: End of week
            
        Returns:
            Dictionary with task analysis
        """
        if not self.done.exists():
            return {'completed': [], 'count': 0}
        
        completed = []
        
        for task_file in self.done.iterdir():
            if not task_file.is_file() or task_file.suffix != '.md':
                continue
            
            try:
                content = task_file.read_text(encoding='utf-8')
                
                # Try to extract completion date from file
                # For now, include all files (simplified)
                completed.append({
                    'file': task_file.name,
                    'summary': self._extract_summary(content)
                })
            except Exception as e:
                self.logger.error(f'Error reading {task_file.name}: {e}')
        
        return {
            'completed': completed,
            'count': len(completed)
        }
    
    def _extract_summary(self, content: str) -> str:
        """Extract a brief summary from task content."""
        lines = content.split('\n')
        
        # Look for processing notes or original task description
        for i, line in enumerate(lines):
            if '## Processing Notes' in line or '## Summary' in line:
                # Get next few lines
                return '\n'.join(lines[i+1:i+4])[:200]
        
        # Fallback: return first meaningful line
        for line in lines:
            if line.strip() and not line.startswith('---') and not line.startswith('type:'):
                return line[:200]
        
        return 'No summary available'
    
    def analyze_subscriptions(self) -> List[Dict]:
        """
        Analyze subscription transactions.
        
        Returns:
            List of detected subscriptions
        """
        subscriptions = []
        
        # Look for transaction logs
        if not self.logs.exists():
            return subscriptions
        
        # Get this week's log file
        today = datetime.now()
        log_file = self.logs / f'{today.strftime("%Y-%m-%d")}.jsonl'
        
        if not log_file.exists():
            return subscriptions
        
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        
                        # Check if it's a financial transaction
                        if entry.get('action_type') == 'transaction':
                            description = entry.get('parameters', {}).get('description', '').lower()
                            
                            for pattern, name in self.subscription_patterns.items():
                                if pattern in description:
                                    subscriptions.append({
                                        'name': name,
                                        'pattern': pattern,
                                        'amount': entry.get('parameters', {}).get('amount', 'Unknown'),
                                        'date': entry.get('timestamp', '')[:10]
                                    })
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            self.logger.error(f'Error analyzing subscriptions: {e}')
        
        return subscriptions
    
    def read_business_goals(self) -> Dict:
        """
        Read business goals from Business_Goals.md.
        
        Returns:
            Dictionary with goal information
        """
        goals = {
            'monthly_target': '$10,000',
            'current_mtd': '$0',
            'key_metrics': []
        }
        
        if not self.business_goals.exists():
            return goals
        
        try:
            content = self.business_goals.read_text(encoding='utf-8')
            
            # Simple parsing - in production, use proper frontmatter parser
            for line in content.split('\n'):
                if 'Monthly Goal' in line:
                    # Extract value from markdown table
                    parts = line.split('|')
                    if len(parts) >= 3:
                        goals['monthly_target'] = parts[2].strip()
        except Exception as e:
            self.logger.error(f'Error reading business goals: {e}')
        
        return goals
    
    def generate_briefing(self) -> str:
        """
        Generate the CEO briefing document.
        
        Returns:
            Formatted briefing content
        """
        # Get date range
        start_date, end_date = self.get_week_date_range()
        
        # Analyze data
        tasks = self.analyze_completed_tasks(start_date, end_date)
        subscriptions = self.analyze_subscriptions()
        goals = self.read_business_goals()
        
        # Generate content
        today = datetime.now()
        briefing_date = today.strftime('%Y-%m-%d')
        week_number = today.isocalendar()[1] - 1
        
        content = f'''---
type: ceo_briefing
generated: {today.isoformat()}
period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}
week: {week_number}
---

# Monday Morning CEO Briefing

**Generated:** {briefing_date}  
**Period:** {start_date.strftime('%B %d')} - {end_date.strftime('%B %d, %Y')}

---

## Executive Summary

{self._generate_executive_summary(tasks, goals)}

---

## Revenue

| Metric | Value |
|--------|-------|
| This Week | *Calculate from transactions* |
| MTD | {goals['current_mtd']} |
| Monthly Goal | {goals['monthly_target']} |
| Trend | *Analyze from data* |

---

## Completed Tasks

**Total:** {tasks['count']} task(s) completed this week

'''
        
        # Add completed tasks
        if tasks['completed']:
            for task in tasks['completed'][:10]:  # Limit to 10
                content += f'- [x] {task["summary"]}\n'
            
            if tasks['count'] > 10:
                content += f'- *...and {tasks["count"] - 10} more tasks*\n'
        else:
            content += '*No tasks completed this week*\n'
        
        content += f'''
---

## Bottlenecks

| Task | Expected | Actual | Delay |
|------|----------|--------|-------|
| *Track task duration* | - | - | - |

---

## Proactive Suggestions

### Cost Optimization

'''
        
        # Add subscription analysis
        if subscriptions:
            content += 'Detected subscriptions:\n\n'
            for sub in subscriptions:
                content += f'- **{sub["name"]}**: {sub["amount"]} (last charged: {sub["date"]})\n'
            content += '\n**Action:** Review subscriptions for unused services\n'
        else:
            content += '*No subscription data available*\n'
        
        content += f'''
### Upcoming Deadlines

*Add project deadlines from Business_Goals.md*

---

## Action Items

- [ ] Review completed tasks
- [ ] Approve pending actions in /Pending_Approval
- [ ] Review subscription costs
- [ ] Update business goals if needed

---

## Notes

*Add additional CEO notes here*

---

*Generated by AI Employee v0.1 - Qwen Code Edition*
'''
        
        return content
    
    def _generate_executive_summary(self, tasks: Dict, goals: Dict) -> str:
        """Generate executive summary text."""
        if tasks['count'] == 0:
            return 'Quiet week with no completed tasks. Review pending items in Needs_Action folder.'
        elif tasks['count'] < 5:
            return f'Moderate week with {tasks["count"]} tasks completed. Consider reviewing workflow efficiency.'
        else:
            return f'Productive week with {tasks["count"]} tasks completed. Good progress on business objectives.'
    
    def save_briefing(self, content: str) -> Path:
        """
        Save the briefing to file.
        
        Args:
            content: Briefing content
            
        Returns:
            Path to saved file
        """
        today = datetime.now()
        filename = f'{today.strftime("%Y-%m-%d")}_Monday_Briefing.md'
        filepath = self.briefings / filename
        
        filepath.write_text(content, encoding='utf-8')
        self.logger.info(f'Briefing saved to: {filepath}')
        
        return filepath
    
    def run(self) -> Path:
        """
        Generate and save the CEO briefing.
        
        Returns:
            Path to saved briefing
        """
        self.logger.info('=' * 60)
        self.logger.info('CEO Briefing Generator')
        self.logger.info('=' * 60)
        self.logger.info(f'Vault: {self.vault_path}')
        self.logger.info('')
        
        self.logger.info('Analyzing completed tasks...')
        self.logger.info('Analyzing subscriptions...')
        self.logger.info('Reading business goals...')
        self.logger.info('')
        
        content = self.generate_briefing()
        filepath = self.save_briefing(content)
        
        self.logger.info('')
        self.logger.info('✅ CEO Briefing generated successfully!')
        self.logger.info(f'Saved to: {filepath}')
        
        return filepath


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print('Usage: python ceo_briefing.py /path/to/vault')
        print('')
        print('Arguments:')
        print('  /path/to/vault  - Path to Obsidian vault (required)')
        sys.exit(1)
    
    vault_path = sys.argv[1]
    
    if not Path(vault_path).exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    generator = CEOBriefingGenerator(vault_path)
    generator.run()


if __name__ == '__main__':
    main()
