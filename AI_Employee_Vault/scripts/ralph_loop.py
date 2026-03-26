#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ralph Wiggum Loop - Autonomous Task Completion

This script implements the "Ralph Wiggum" pattern for keeping Qwen Code
iterating until tasks are complete. It monitors the task files and
re-invokes Qwen Code until all tasks are moved to /Done.

Usage:
    python ralph_loop.py /path/to/vault --max-iterations 10
"""

import sys
import time
import subprocess
import logging
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class RalphLoop:
    """
    Implements the Ralph Wiggum loop pattern.
    
    Keeps invoking Qwen Code until all tasks in Needs_Action are moved to Done.
    """
    
    def __init__(self, vault_path: str, max_iterations: int = 10):
        """
        Initialize the Ralph Loop.
        
        Args:
            vault_path: Path to the Obsidian vault
            max_iterations: Maximum number of iterations before giving up
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.max_iterations = max_iterations
        self.logger = logging.getLogger(self.__class__.__name__)
        
    def get_pending_tasks(self) -> list:
        """Get list of pending task files."""
        if not self.needs_action.exists():
            return []
        
        return [f for f in self.needs_action.iterdir() 
                if f.is_file() and f.suffix == '.md' and not f.name.startswith('.')]
    
    def check_completion(self) -> bool:
        """
        Check if all tasks are complete.
        
        Returns:
            True if no pending tasks remain
        """
        pending = self.get_pending_tasks()
        return len(pending) == 0
    
    def invoke_qwen(self) -> bool:
        """
        Invoke Qwen Code to process tasks.
        
        Returns:
            True if Qwen executed successfully
        """
        try:
            # Find qwen command
            import shutil
            qwen_cmd = shutil.which('qwen')
            
            if not qwen_cmd:
                # Fallback to npm global path
                import os
                appdata = os.getenv('APPDATA', '')
                npm_path = os.path.join(appdata, 'npm', 'qwen.cmd')
                if os.path.exists(npm_path):
                    qwen_cmd = npm_path
            
            if not qwen_cmd:
                self.logger.error('Qwen Code not found')
                return False
            
            # Build prompt
            pending = self.get_pending_tasks()
            prompt = self._build_prompt(pending)
            
            # Run Qwen Code
            self.logger.info(f'Invoking Qwen Code (iteration)...')
            
            cmd_parts = [qwen_cmd, '-p', prompt]
            
            result = subprocess.run(
                cmd_parts,
                cwd=str(self.vault_path),
                capture_output=True,
                text=True,
                timeout=600,
                shell=False,
                creationflags=subprocess.CREATE_NO_PROCESS_WINDOWS if hasattr(subprocess, 'CREATE_NO_PROCESS_WINDOWS') else 0
            )
            
            if result.returncode == 0:
                self.logger.info('Qwen Code iteration completed')
                return True
            else:
                self.logger.error(f'Qwen Code failed: {result.stderr}')
                return False
                
        except Exception as e:
            self.logger.error(f'Error invoking Qwen Code: {e}')
            return False
    
    def _build_prompt(self, task_files: list) -> str:
        """Build prompt for Qwen Code."""
        task_contents = []
        for tf in task_files:
            content = tf.read_text()
            task_contents.append(f"### File: {tf.name}\n\n{content}")
        
        tasks_text = '\n\n'.join(task_contents)
        
        prompt = f'''You are an AI Employee assistant managing tasks in an Obsidian vault.

## Current Location
Vault: {self.vault_path}

## Pending Tasks
{len(task_files)} task(s) found in /Needs_Action

{tasks_text}

## Your Instructions

Process all pending tasks completely:

1. **Review** each task file
2. **Analyze** what action is required
3. **Execute** all actions you can complete autonomously
4. **Create approval requests** for sensitive actions (move to /Pending_Approval)
5. **Update Dashboard.md** with current stats
6. **Move completed tasks** to /Done folder

## Important
- Do not leave tasks half-done
- If you create approval requests, clearly document what needs approval
- Move ALL completed work to /Done
- This is an autonomous loop - you must complete everything

Begin processing now.'''
        
        return prompt
    
    def run(self) -> bool:
        """
        Run the Ralph Loop.
        
        Returns:
            True if all tasks completed successfully
        """
        self.logger.info('=' * 60)
        self.logger.info('Ralph Wiggum Loop - Autonomous Task Completion')
        self.logger.info('=' * 60)
        self.logger.info(f'Vault: {self.vault_path}')
        self.logger.info(f'Max iterations: {self.max_iterations}')
        self.logger.info('')
        
        iteration = 0
        
        while iteration < self.max_iterations:
            iteration += 1
            
            # Check completion
            if self.check_completion():
                self.logger.info('')
                self.logger.info('✅ All tasks completed!')
                self.logger.info(f'Total iterations: {iteration}')
                return True
            
            self.logger.info(f'')
            self.logger.info(f'🔄 Iteration {iteration}/{self.max_iterations}')
            
            pending = self.get_pending_tasks()
            self.logger.info(f'📋 {len(pending)} pending task(s)')
            
            # Invoke Qwen Code
            success = self.invoke_qwen()
            
            if not success:
                self.logger.error('Qwen Code failed to execute')
                break
            
            # Small delay before next iteration
            time.sleep(2)
        
        # Check final state
        if self.check_completion():
            self.logger.info('')
            self.logger.info('✅ All tasks completed!')
            return True
        else:
            pending = self.get_pending_tasks()
            self.logger.warning('')
            self.logger.warning(f'⚠️  Loop ended with {len(pending)} pending task(s)')
            self.logger.warning('Manual intervention may be required')
            return False


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print('Usage: python ralph_loop.py /path/to/vault [--max-iterations N]')
        print('')
        print('Arguments:')
        print('  /path/to/vault       - Path to Obsidian vault (required)')
        print('  --max-iterations N   - Maximum iterations (default: 10)')
        sys.exit(1)
    
    vault_path = sys.argv[1]
    
    # Parse optional arguments
    max_iterations = 10
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--max-iterations' and i + 1 < len(sys.argv):
            max_iterations = int(sys.argv[i + 1])
            i += 2
        else:
            i += 1
    
    if not Path(vault_path).exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    loop = RalphLoop(vault_path, max_iterations)
    success = loop.run()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
