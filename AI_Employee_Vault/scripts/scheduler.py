#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task Scheduler - Schedules and runs periodic tasks for the AI Employee.

This Silver Tier component provides:
- Daily briefing generation (8:00 AM)
- Weekly CEO briefing (Monday 7:00 AM)
- Scheduled LinkedIn posts
- Periodic watcher health checks
- Email digest generation

Usage:
    python scheduler.py              # Run scheduler (continuous)
    python scheduler.py --task daily-briefing   # Run specific task
"""

import sys
import time
import logging
import subprocess
import schedule
from pathlib import Path
from datetime import datetime
from typing import Callable, List

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('task-scheduler')


class AIScheduler:
    """
    Task Scheduler for AI Employee.

    Schedules and executes periodic tasks automatically.
    """

    def __init__(self, vault_path: str = None):
        """
        Initialize the scheduler.

        Args:
            vault_path: Path to the Obsidian vault
        """
        # Find vault path
        if vault_path:
            self.vault_path = Path(vault_path)
        else:
            self.vault_path = self._find_vault_path()

        self.scripts_dir = self.vault_path / 'scripts'
        self.logs_dir = self.vault_path / 'Logs'
        self.logs_dir.mkdir(parents=True, exist_ok=True)

        # Task history
        self.task_history = []

        logger.info(f'AI Scheduler initialized')
        logger.info(f'Vault path: {self.vault_path}')

        # Register scheduled tasks
        self._register_scheduled_tasks()

    def _find_vault_path(self) -> Path:
        """Find the Obsidian vault path."""
        possible_paths = [
            Path(__file__).parent.parent,
            Path.home() / 'AI_Employee_Vault',
            Path.cwd()
        ]

        for path in possible_paths:
            if (path / 'Dashboard.md').exists():
                return path

        return Path(__file__).parent.parent

    def _register_scheduled_tasks(self):
        """Register all scheduled tasks."""

        # Daily Briefing - 8:00 AM every day
        schedule.every().day.at("08:00").do(
            self.run_task,
            name='daily-briefing',
            func=self.generate_daily_briefing,
            description='Generate daily business briefing'
        )

        # Weekly CEO Briefing - Monday 7:00 AM
        schedule.every().monday.at("07:00").do(
            self.run_task,
            name='weekly-ceo-briefing',
            func=self.generate_ceo_briefing,
            description='Generate weekly CEO briefing'
        )

        # LinkedIn Post - Weekdays 9:00 AM
        schedule.every().monday.at("09:00").do(
            self.run_task,
            name='linkedin-post',
            func=self.post_linkedin_update,
            description='Post LinkedIn business update'
        )
        schedule.every().wednesday.at("09:00").do(
            self.run_task,
            name='linkedin-post',
            func=self.post_linkedin_update,
            description='Post LinkedIn business update'
        )
        schedule.every().friday.at("09:00").do(
            self.run_task,
            name='linkedin-post',
            func=self.post_linkedin_update,
            description='Post LinkedIn business update'
        )

        # Execute scheduled LinkedIn posts - Every hour
        schedule.every().hour.do(
            self.run_task,
            name='execute-scheduled-linkedin',
            func=self.execute_scheduled_linkedin_posts,
            description='Execute scheduled LinkedIn posts'
        )

        # Health check - Every 6 hours
        schedule.every(6).hours.do(
            self.run_task,
            name='health-check',
            func=self.health_check,
            description='Check watcher health status'
        )

        # Cleanup old logs - Sunday 3:00 AM
        schedule.every().sunday.at("03:00").do(
            self.run_task,
            name='cleanup-logs',
            func=self.cleanup_old_logs,
            description='Clean up old log files'
        )

        logger.info('Scheduled tasks registered:')
        logger.info('  - Daily Briefing: 8:00 AM')
        logger.info('  - Weekly CEO Briefing: Monday 7:00 AM')
        logger.info('  - LinkedIn Posts: Mon/Wed/Fri 9:00 AM')
        logger.info('  - Health Check: Every 6 hours')
        logger.info('  - Log Cleanup: Sunday 3:00 AM')

    def run_task(self, name: str, func: Callable, description: str):
        """
        Run a scheduled task with logging.

        Args:
            name: Task name
            func: Function to execute
            description: Task description
        """
        logger.info(f'Starting task: {name} - {description}')
        start_time = datetime.now()

        try:
            result = func()

            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            self.task_history.append({
                'name': name,
                'description': description,
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_seconds': duration,
                'status': 'success',
                'result': result
            })

            logger.info(f'Task completed: {name} ({duration:.2f}s)')

        except Exception as e:
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            self.task_history.append({
                'name': name,
                'description': description,
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_seconds': duration,
                'status': 'failed',
                'error': str(e)
            })

            logger.error(f'Task failed: {name} - {e}')

    def generate_daily_briefing(self) -> dict:
        """Generate daily business briefing."""
        try:
            # Run CEO briefing script
            briefing_script = self.scripts_dir / 'ceo_briefing.py'

            if briefing_script.exists():
                result = subprocess.run(
                    ['python', str(briefing_script), str(self.vault_path)],
                    capture_output=True,
                    text=True,
                    timeout=300
                )

                return {
                    'success': result.returncode == 0,
                    'output': result.stdout,
                    'error': result.stderr
                }
            else:
                # Create simple daily summary
                briefing_file = self.vault_path / 'Briefings' / f'daily_{datetime.now().strftime("%Y%m%d")}.md'
                briefing_file.parent.mkdir(parents=True, exist_ok=True)

                content = f'''---
type: daily_briefing
date: {datetime.now().strftime("%Y-%m-%d")}
generated: {datetime.now().isoformat()}
---

# Daily Briefing - {datetime.now().strftime("%B %d, %Y")}

## Overview
Daily business summary generated automatically.

## Tasks Completed Yesterday
*Check /Done folder for completed tasks*

## Today's Priorities
- [ ] Review pending items in /Needs_Action
- [ ] Check /Pending_Approval for actions requiring approval
- [ ] Review Dashboard.md for current status

## Financial Summary
*Review recent transactions in Accounting folder*

## Notes
*Add daily notes here*

---
*Generated by AI Employee Scheduler*
'''
                briefing_file.write_text(content)

                return {
                    'success': True,
                    'briefing_file': str(briefing_file)
                }

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def generate_ceo_briefing(self) -> dict:
        """Generate weekly CEO briefing."""
        try:
            briefing_script = self.scripts_dir / 'ceo_briefing.py'

            if briefing_script.exists():
                result = subprocess.run(
                    ['python', str(briefing_script), str(self.vault_path), '--weekly'],
                    capture_output=True,
                    text=True,
                    timeout=600
                )

                return {
                    'success': result.returncode == 0,
                    'output': result.stdout,
                    'error': result.stderr
                }
            else:
                logger.warning('ceo_briefing.py not found')
                return {'success': False, 'error': 'Briefing script not found'}

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def post_linkedin_update(self) -> dict:
        """Post automatic LinkedIn business update."""
        try:
            poster_script = self.scripts_dir / 'linkedin_poster.py'

            if poster_script.exists():
                # Generate business post
                result = subprocess.run(
                    ['python', str(poster_script), 'generate'],
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                if result.returncode == 0:
                    post_text = result.stdout.strip()

                    # Post to LinkedIn
                    post_result = subprocess.run(
                        ['python', str(poster_script), 'post', '--text', post_text],
                        capture_output=True,
                        text=True,
                        timeout=60
                    )

                    import json
                    try:
                        post_data = json.loads(post_result.stdout)
                        return {
                            'success': post_data.get('success', False),
                            'post_url': post_data.get('post_url', ''),
                            'text': post_text[:100]
                        }
                    except:
                        return {
                            'success': False,
                            'error': post_result.stderr
                        }

                return {'success': False, 'error': result.stderr}

            return {'success': False, 'error': 'LinkedIn poster not found'}

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def execute_scheduled_linkedin_posts(self) -> dict:
        """Execute any scheduled LinkedIn posts that are due."""
        try:
            poster_script = self.scripts_dir / 'linkedin_poster.py'

            if poster_script.exists():
                result = subprocess.run(
                    ['python', str(poster_script), 'execute-scheduled'],
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                return {
                    'success': result.returncode == 0,
                    'output': result.stdout
                }

            return {'success': False, 'error': 'LinkedIn poster not found'}

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def health_check(self) -> dict:
        """Check health status of watchers and systems."""
        try:
            status = {
                'timestamp': datetime.now().isoformat(),
                'vault_path': str(self.vault_path),
                'checks': {}
            }

            # Check folders exist
            folders_to_check = [
                'Needs_Action', 'Done', 'Pending_Approval',
                'Approved', 'Plans', 'Logs', 'Briefings'
            ]

            for folder in folders_to_check:
                folder_path = self.vault_path / folder
                status['checks'][folder] = {
                    'exists': folder_path.exists(),
                    'writable': folder_path.exists() and self._is_writable(folder_path)
                }

            # Check scripts exist
            scripts_to_check = [
                'base_watcher.py', 'filesystem_watcher.py',
                'orchestrator.py', 'gmail_watcher.py',
                'whatsapp_watcher.py', 'linkedin_poster.py'
            ]

            for script in scripts_to_check:
                script_path = self.scripts_dir / script
                status['checks'][f'script_{script}'] = {
                    'exists': script_path.exists()
                }

            # Count pending items
            needs_action = self.vault_path / 'Needs_Action'
            if needs_action.exists():
                pending_count = len([f for f in needs_action.iterdir()
                                    if f.is_file() and f.suffix == '.md'])
                status['pending_tasks'] = pending_count

            # Check for stale files (older than 7 days)
            status['stale_files'] = self._find_stale_files()

            # Write health report
            health_file = self.logs_dir / f'health_{datetime.now().strftime("%Y%m%d")}.json'
            import json
            with open(health_file, 'w') as f:
                json.dump(status, f, indent=2)

            return status

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _is_writable(self, path: Path) -> bool:
        """Check if a path is writable."""
        try:
            test_file = path / '.write_test'
            test_file.touch()
            test_file.unlink()
            return True
        except:
            return False

    def _find_stale_files(self) -> dict:
        """Find files that haven't been processed in 7+ days."""
        stale = {
            'needs_action': [],
            'pending_approval': [],
            'approved': []
        }

        now = datetime.now()
        seven_days = 7 * 24 * 60 * 60  # seconds

        folders = {
            'needs_action': self.vault_path / 'Needs_Action',
            'pending_approval': self.vault_path / 'Pending_Approval',
            'approved': self.vault_path / 'Approved'
        }

        for key, folder in folders.items():
            if folder.exists():
                for file in folder.iterdir():
                    if file.is_file() and file.suffix == '.md':
                        mtime = datetime.fromtimestamp(file.stat().st_mtime)
                        age = (now - mtime).total_seconds()
                        if age > seven_days:
                            stale[key].append({
                                'file': file.name,
                                'age_days': age / (24 * 60 * 60),
                                'modified': mtime.isoformat()
                            })

        return stale

    def cleanup_old_logs(self) -> dict:
        """Clean up log files older than 90 days."""
        try:
            cleaned = []
            ninety_days = 90 * 24 * 60 * 60  # seconds
            now = datetime.now()

            for file in self.logs_dir.rglob('*'):
                if file.is_file():
                    mtime = datetime.fromtimestamp(file.stat().st_mtime)
                    age = (now - mtime).total_seconds()

                    if age > ninety_days:
                        try:
                            file.unlink()
                            cleaned.append(str(file))
                            logger.info(f'Deleted old log: {file}')
                        except Exception as e:
                            logger.warning(f'Failed to delete {file}: {e}')

            return {
                'success': True,
                'deleted_count': len(cleaned),
                'deleted_files': cleaned[:20]  # Limit output
            }

        except Exception as e:
            return {'success': False, 'error': str(e)}

    def run(self):
        """Run the scheduler (continuous loop)."""
        logger.info('=' * 60)
        logger.info('AI Employee Task Scheduler')
        logger.info('=' * 60)
        logger.info('Starting scheduler...')
        logger.info('Press Ctrl+C to stop')
        logger.info('')

        # Run initial health check
        self.run_task(
            name='initial-health-check',
            func=self.health_check,
            description='Initial health check on startup'
        )

        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute

        except KeyboardInterrupt:
            logger.info('Scheduler stopped by user')

    def run_pending(self):
        """Run any pending scheduled tasks (single check)."""
        schedule.run_pending()


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='AI Employee Task Scheduler')
    parser.add_argument('vault_path', nargs='?', help='Path to Obsidian vault')
    parser.add_argument('--task', type=str, help='Run specific task immediately')
    parser.add_argument('--list', action='store_true', help='List scheduled tasks')

    args = parser.parse_args()

    scheduler = AIScheduler(args.vault_path)

    if args.list:
        print('Scheduled Tasks:')
        print('  - Daily Briefing: Every day at 8:00 AM')
        print('  - Weekly CEO Briefing: Every Monday at 7:00 AM')
        print('  - LinkedIn Posts: Mon/Wed/Fri at 9:00 AM')
        print('  - Execute Scheduled LinkedIn: Every hour')
        print('  - Health Check: Every 6 hours')
        print('  - Cleanup Old Logs: Every Sunday at 3:00 AM')
        return

    if args.task:
        # Run specific task
        tasks = {
            'daily-briefing': (scheduler.generate_daily_briefing, 'Generate daily briefing'),
            'weekly-ceo-briefing': (scheduler.generate_ceo_briefing, 'Generate weekly CEO briefing'),
            'linkedin-post': (scheduler.post_linkedin_update, 'Post LinkedIn update'),
            'health-check': (scheduler.health_check, 'Health check'),
            'cleanup-logs': (scheduler.cleanup_old_logs, 'Cleanup old logs')
        }

        if args.task in tasks:
            func, desc = tasks[args.task]
            scheduler.run_task(args.task, func, desc)
        else:
            print(f'Unknown task: {args.task}')
            print(f'Available tasks: {", ".join(tasks.keys())}')
    else:
        # Run continuous scheduler
        scheduler.run()


if __name__ == '__main__':
    main()
