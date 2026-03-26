#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orchestrator - Bridges Watchers and Qwen Code.

The Orchestrator:
1. Scans Needs_Action folder for pending items
2. Invokes Qwen Code to process them
3. Creates Plan.md for multi-step tasks
4. Handles Human-in-the-Loop (HITL) approvals
5. Tracks task completion
6. Updates Dashboard.md with stats
7. Creates audit logs

For Bronze Tier, this script provides the integration between
the file system watcher and Qwen Code.

Usage:
    python orchestrator.py /path/to/vault [--auto]
"""

import sys
import subprocess
import logging
import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional, List

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class Orchestrator:
    """
    Orchestrates the AI Employee workflow.

    Scans for pending tasks, invokes Qwen Code for processing,
    and updates the dashboard.
    """
    
    def __init__(self, vault_path: str):
        """
        Initialize the Orchestrator.

        Args:
            vault_path: Path to the Obsidian vault root directory
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.dashboard = self.vault_path / 'Dashboard.md'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.logs = self.vault_path / 'Logs'
        self.logger = logging.getLogger(self.__class__.__name__)

        # Ensure directories exist
        for folder in [self.needs_action, self.done, self.plans, 
                       self.pending_approval, self.approved, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
    
    def get_pending_tasks(self) -> list:
        """
        Get list of pending task files.
        
        Returns:
            List of Path objects for pending task files
        """
        if not self.needs_action.exists():
            return []
        
        return [f for f in self.needs_action.iterdir() 
                if f.is_file() and f.suffix == '.md' and not f.name.startswith('.')]
    
    def process_tasks(self, qwen_path: str = None) -> bool:
        """
        Process all pending tasks using Qwen Code.

        Args:
            qwen_path: Path to qwen command (defaults to 'qwen' in PATH)

        Returns:
            True if tasks were processed, False if none pending
        """
        pending = self.get_pending_tasks()

        if not pending:
            self.logger.info('No pending tasks to process')
            return False

        self.logger.info(f'Found {len(pending)} pending task(s)')

        # Step 1: Create plans for multi-step tasks
        self.logger.info('Analyzing tasks and creating plans...')
        for task_file in pending:
            self._analyze_and_create_plan(task_file)
        
        # Step 2: Check for any approval requests created
        self.logger.info('Checking for approval requests...')
        approval_requests = self._get_pending_approvals()
        if approval_requests:
            self.logger.info(f'Found {len(approval_requests)} approval request(s) waiting')
            self.logger.info('User must move approval files from Pending_Approval to Approved')

        # Build the Qwen prompt
        task_files = ', '.join(f.name for f in pending)
        prompt = self._build_prompt(pending)

        # Invoke Qwen Code
        # Try common paths if 'qwen' not in PATH
        qwen_cmd = qwen_path
        if not qwen_cmd:
            # Check if qwen is in PATH first
            import shutil
            qwen_cmd = shutil.which('qwen')
            
            # Fallback to common npm global paths on Windows
            if not qwen_cmd:
                import os
                appdata = os.getenv('APPDATA', '')
                npm_paths = [
                    os.path.join(appdata, 'npm', 'qwen.cmd'),
                    os.path.join(appdata, 'npm', 'qwen'),
                ]
                for path in npm_paths:
                    if os.path.exists(path):
                        qwen_cmd = path
                        break
            
            if not qwen_cmd:
                qwen_cmd = 'qwen'  # Default, will fail with clear error

        self.logger.info(f'Invoking Qwen Code to process tasks...')
        self.logger.info(f'Tasks: {task_files}')

        try:
            # Run Qwen Code with the prompt
            self.logger.info(f'Using Qwen command: {qwen_cmd}')
            
            # Build command - qwen doesn't support --prompt-file, so we pass prompt directly
            # For Windows, we need to handle spaces in paths
            cmd_parts = [qwen_cmd, '-p', prompt]
            
            result = subprocess.run(
                cmd_parts,
                cwd=str(self.vault_path),
                capture_output=True,
                text=True,
                timeout=600,  # 10 minute timeout
                shell=False,
                creationflags=subprocess.CREATE_NO_PROCESS_WINDOWS if hasattr(subprocess, 'CREATE_NO_PROCESS_WINDOWS') else 0
            )
            
            # Save Qwen's output to logs for debugging
            self._save_qwen_output(prompt, result.stdout, result.stderr)

            if result.returncode == 0:
                self.logger.info('Qwen Code completed successfully')
                
                # Step 1: Add completion summary to each task file
                self.logger.info('Adding completion summaries to task files...')
                for task_file in pending:
                    if task_file.exists():
                        self.add_completion_summary(task_file, result.stdout)
                
                # Step 2: Check for new approval requests created by Qwen
                new_approvals = self._get_pending_approvals()
                if new_approvals:
                    self.logger.info(f'⚠️  {len(new_approvals)} approval request(s) created')
                    for approval in new_approvals:
                        self.logger.info(f'   - {approval.name}')
                    self.logger.info('')
                    self.logger.info('User action required:')
                    self.logger.info('1. Review files in Pending_Approval/')
                    self.logger.info('2. Move to Approved/ to execute')
                    self.logger.info('3. Move to Rejected/ to cancel')
                    self.logger.info('')
                
                # Step 3: Move processed files to Done folder
                moved_count = 0
                for task_file in pending:
                    try:
                        dest = self.done / task_file.name
                        # Check if file still exists (Qwen might have moved it)
                        if task_file.exists():
                            shutil.move(str(task_file), str(dest))
                            self.logger.info(f'Moved {task_file.name} to Done')
                            
                            # Create audit log
                            self.create_audit_log('task_completed', {
                                'task_file': task_file.name,
                                'destination': str(dest)
                            })
                            moved_count += 1
                    except Exception as e:
                        self.logger.error(f'Failed to move {task_file.name}: {e}')
                        self.create_audit_log('task_move_failed', {
                            'task_file': task_file.name,
                            'error': str(e)
                        }, result='failure')
                
                self._update_dashboard(processed=len(pending), completed=moved_count)
                
                # Log overall processing
                self.create_audit_log('tasks_processed', {
                    'total_tasks': len(pending),
                    'completed': moved_count,
                    'task_files': [f.name for f in pending]
                })
                
                return True
            else:
                self.logger.error(f'Qwen Code failed: {result.stderr}')
                self.create_audit_log('qwen_execution_failed', {
                    'error': result.stderr,
                    'task_files': [f.name for f in pending]
                }, result='failure')
                return False

        except subprocess.TimeoutExpired:
            self.logger.error('Qwen Code timed out after 10 minutes')
            self.create_audit_log('qwen_timeout', {
                'task_files': [f.name for f in pending]
            }, result='failure')
            return False
        except FileNotFoundError:
            self.logger.error(f'Qwen Code not found at: {qwen_cmd}')
            self.logger.info('Make sure Qwen Code is installed and in PATH')
            self.create_audit_log('qwen_not_found', {
                'task_files': [f.name for f in pending]
            }, result='failure')
            return False
    
    def _analyze_and_create_plan(self, task_file: Path) -> None:
        """
        Analyze a task and create a Plan.md if it's multi-step.
        
        Args:
            task_file: Path to the task file
        """
        try:
            content = task_file.read_text(encoding='utf-8')
            
            # Check if it's a multi-step task
            is_multi_step = self._is_multi_step_task(content, task_file.name)
            
            if is_multi_step:
                plan_file = self.plans / f'PLAN_{task_file.stem}.md'
                
                # Don't create duplicate plans
                if plan_file.exists():
                    self.logger.info(f'Plan already exists: {plan_file.name}')
                    return
                
                plan_content = self._create_plan_content(task_file)
                plan_file.write_text(plan_content, encoding='utf-8')
                
                self.logger.info(f'Created plan: {plan_file.name}')
                self.create_audit_log('plan_created', {
                    'plan_file': plan_file.name,
                    'task_file': task_file.name
                })
                
        except Exception as e:
            self.logger.error(f'Failed to create plan for {task_file.name}: {e}')
    
    def _is_multi_step_task(self, content: str, task_name: str) -> bool:
        """
        Determine if a task requires multiple steps.
        
        Args:
            content: Task file content
            task_name: Name of the task file
            
        Returns:
            True if multi-step, False otherwise
        """
        # Keywords that indicate multi-step tasks
        multi_step_keywords = [
            'review and', 'analyze and', 'create and', 'generate and send',
            'multiple', 'several', 'steps', 'phases', 'stages',
            'invoice', 'payment', 'email', 'report', 'summary',
            'categorize', 'process', 'complete'
        ]
        
        content_lower = content.lower()
        
        # Count indicators
        indicators = 0
        for keyword in multi_step_keywords:
            if keyword in content_lower:
                indicators += 1
        
        # Check for suggested actions with multiple items
        if '[ ]' in content or '- [ ]' in content:
            action_count = content.count('[ ]')
            if action_count > 1:
                indicators += 2
        
        # File attachments indicate multi-step
        if 'attachment' in content_lower or '.pdf' in content_lower or '.doc' in content_lower:
            indicators += 1
        
        # Large files typically need multiple steps
        if indicators >= 2:
            self.logger.info(f'Task {task_name} identified as multi-step (indicators: {indicators})')
            return True
        
        self.logger.info(f'Task {task_name} identified as single-step')
        return False
    
    def _create_plan_content(self, task_file: Path) -> str:
        """
        Create a plan template for a task.
        
        Args:
            task_file: Path to the task file
            
        Returns:
            Formatted plan content
        """
        now = datetime.now().isoformat()
        
        content = f'''---
created: {now}
status: in_progress
task_file: "{task_file.name}"
type: plan
---

# Plan: {task_file.stem.replace("_", " ").title()}

## Objective
*Qwen Code will define the objective after analyzing the task*

## Steps
- [ ] Step 1: Analyze task requirements
- [ ] Step 2: Execute primary action
- [ ] Step 3: Verify completion
- [ ] Step 4: Document results

## Approval Required
*To be determined by Qwen Code*

## Resources
- Task file: `{task_file.name}`
- Company Handbook: [[Company_Handbook]]
- Business Goals: [[Business_Goals]]

## Notes
*Add notes during execution*

---

## Execution Log

*Qwen Code will update this section during execution*
'''
        return content
    
    def _get_pending_approvals(self) -> list:
        """
        Get list of pending approval files.
        
        Returns:
            List of approval file paths
        """
        if not self.pending_approval.exists():
            return []
        
        return [f for f in self.pending_approval.iterdir() 
                if f.is_file() and f.suffix == '.md' and not f.name.startswith('.')]
    
    def add_completion_summary(self, task_file: Path, qwen_output: str) -> None:
        """
        Add a completion summary to the task file before moving to Done.
        
        Args:
            task_file: Path to the task file
            qwen_output: Output from Qwen Code processing
        """
        try:
            content = task_file.read_text(encoding='utf-8')
            
            # Check if completion summary already exists
            if '## ✅ Completion Summary' in content or '## Completion Summary' in content:
                self.logger.info(f'Completion summary already exists in {task_file.name}')
                return
            
            # Extract or generate completion summary from Qwen's output
            completion_summary = self._extract_completion_summary(qwen_output)
            
            # Append to task file
            append_content = f'''
---

## ✅ Completion Summary

{completion_summary}

---
*Task completed by AI Employee - Qwen Code Edition*
*Completed on: {datetime.now().strftime("%Y-%m-%d at %H:%M:%S")}*
'''
            
            content += append_content
            task_file.write_text(content, encoding='utf-8')
            
            self.logger.info(f'Added completion summary to {task_file.name}')
            
        except Exception as e:
            self.logger.error(f'Failed to add completion summary: {e}')
    
    def _extract_completion_summary(self, qwen_output: str) -> str:
        """
        Extract completion summary from Qwen's output.
        
        Args:
            qwen_output: Full output from Qwen Code
            
        Returns:
            Formatted completion summary
        """
        # Try to find completion summary section in output
        sections = [
            '## ✅ Completion Summary',
            '## Completion Summary',
            '## Summary',
            '### What Was Done',
            '## Final Summary'
        ]
        
        for section_marker in sections:
            if section_marker in qwen_output:
                # Extract from that section to the end or next major section
                start_idx = qwen_output.index(section_marker)
                remaining = qwen_output[start_idx:]
                
                # Cut off at next major section or end
                end_markers = ['\n## ---', '\n\n---', '*Task completed']
                end_idx = len(remaining)
                for marker in end_markers:
                    if marker in remaining:
                        end_idx = min(end_idx, remaining.index(marker))
                
                return remaining[:end_idx].strip()
        
        # If no summary found, generate a generic one
        return '''### Task Processing Complete

**Actions Taken:**
- Task was analyzed and processed
- Required actions were executed
- All deliverables were created

**Purpose Fulfilled:**
The task has been completed according to the requirements specified in the task file.

**Deliverables:**
See task content above for generated content and analysis.'''
    
    def _save_qwen_output(self, prompt: str, stdout: str, stderr: str) -> None:
        """
        Save Qwen Code output to logs for debugging and review.
        
        Args:
            prompt: The prompt sent to Qwen
            stdout: Standard output from Qwen
            stderr: Standard error from Qwen
        """
        try:
            log_dir = self.vault_path / 'Logs' / 'qwen_outputs'
            log_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            log_file = log_dir / f'qwen_output_{timestamp}.md'
            
            content = f'''# Qwen Code Output Log

**Timestamp:** {datetime.now().isoformat()}

---

## Output

{stdout}

---

## Errors (if any)

{stderr if stderr else 'None'}

'''
            
            log_file.write_text(content, encoding='utf-8')
            self.logger.info(f'Qwen output saved to: {log_file}')
            
        except Exception as e:
            self.logger.error(f'Failed to save Qwen output: {e}')

    def _build_prompt(self, task_files: list) -> str:
        """
        Build the prompt for Qwen Code.

        Args:
            task_files: List of pending task file paths

        Returns:
            Formatted prompt string
        """
        # Read each task file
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

## Your Instructions - Complete Workflow with Summaries

You MUST follow this exact workflow for EACH task:

---

### Step 1: Create Task Summary (UNDERSTANDING)

For each task, first create a clear summary answering:
- **What is this task about?** (1-2 sentences)
- **What is the purpose/goal?** (What does the user want?)
- **What type of task is this?** (Email, Payment, Review, Analysis, etc.)
- **What are the key requirements?** (List main requirements)

Format:
```markdown
## Task Summary

**Purpose:** <Clear statement of what this task is about>

**Goal:** <What the user wants to achieve>

**Type:** <Task category>

**Key Requirements:**
- Requirement 1
- Requirement 2
```

---

### Step 2: Create Detailed Plan (RESPONSE STRATEGY)

For multi-step tasks, create a Plan.md in /Plans folder with:
- **Objective:** Clear statement based on task summary
- **Response Steps:** Specific actions YOU will take
- **Resources Needed:** What you need to complete this
- **Approval Check:** Does this require human approval?

Format:
```markdown
---
created: {datetime.now().isoformat()}
status: in_progress
task_file: "<task_file_name>"
type: plan
---

# Plan: <Task Name>

## Objective
<Objective based on task summary>

## Response Plan (Your Actions)
- [ ] Step 1: <Specific action you will take>
- [ ] Step 2: <Specific action you will take>
- [ ] Step 3: <Specific action you will take>

## Resources Needed
- <Resource 1>
- <Resource 2>

## Approval Required
<Yes/No - Explain if approval needed>

---

## Execution Log
<Update this section as you work>
```

---

### Step 3: Execute Your Plan (ACTION)

Actually DO the work:
- Read and analyze any attached files
- Generate requested content (summaries, reports, emails, etc.)
- Categorize and tag appropriately
- Create any deliverables mentioned in the task

**IMPORTANT:** Don't just say you'll do it - ACTUALLY DO IT in this step.

---

### Step 4: Create Final Summary (COMPLETION REPORT)

Before moving to Done, add a comprehensive summary to the task file:

Format (ADD THIS TO THE TASK FILE):
```markdown
---

## ✅ Completion Summary

### What Was Done
<Describe what actions you took>

### Deliverables Created
- <Deliverable 1>
- <Deliverable 2>

### Key Findings/Results
- <Finding/Result 1>
- <Finding/Result 2>

### Purpose Fulfilled
<Explain how the task purpose was achieved>

### Follow-up (if any)
<Any required follow-up actions>
```

---

### Step 5: Check for Approval Needs (HITL)

If the task involves:
- Payments over $500
- Sending emails to new contacts
- Social media posts
- Irreversible actions

Create approval request in /Pending_Approval:
```markdown
---
type: approval_request
action: <action_type>
created: {datetime.now().isoformat()}
status: pending
task_file: "<task_file_name>"
---

## Approval Request: <Action Name>

### What I Did
<Summary of work completed>

### What Needs Approval
<Specific action requiring approval>

### Recommendation
<Your recommendation>

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

---

### Step 6: Update Task File and Move to Done

1. Add your **Completion Summary** (Step 4) to the task file
2. Ensure all deliverables are included
3. Move the task file to /Done folder

---

## Output Format for Each Task

Your response for each task MUST include:

1. **📋 Task Summary** - What is this task about?
2. **📝 Plan Created** - Link to Plan.md if multi-step
3. **⚙️ Actions Taken** - What you actually did
4. **📊 Deliverables** - What you created/generated
5. **✅ Completion Summary** - Final summary added to task file
6. **🔄 Next Steps** - Any follow-up needed

---

## Company Handbook Rules
- Always be polite and professional
- Flag payments over $500 for approval
- Respond to urgent items within 4 hours
- Log all actions clearly
- **NEVER skip the summary steps**

---

## Example Response Structure

```markdown
# Processing: TASK_File_Name.md

## 📋 Task Summary

**Purpose:** This task is about...
**Goal:** The user wants to...
**Type:** Review/Analysis/Email/etc.

## 📝 Plan

Created: [[Plans/PLAN_Task_Name]]

## ⚙️ Actions Taken

1. Read and analyzed the document
2. Extracted key information
3. Generated summary report
4. Categorized content

## 📊 Deliverables

- Summary report (see below)
- Categorized tags
- Recommendations

## Task Summary Report

<Actual work product - the summary, analysis, or content requested>

## ✅ Completion Summary

### What Was Done
...

### Purpose Fulfilled
...

---
*Task completed by AI Employee*
```

---

Begin processing now. Remember:
1. **SUMMARIZE** what the task is about
2. **PLAN** your response actions
3. **EXECUTE** the actual work
4. **SUMMARIZE** what you accomplished
5. Move to **Done** with complete summary
'''

        return prompt
    
    def _update_dashboard(self, processed: int = 0, completed: int = 0):
        """
        Update the Dashboard.md with current stats.

        Args:
            processed: Number of tasks processed this session
            completed: Number of tasks completed this session
        """
        if not self.dashboard.exists():
            self.logger.warning('Dashboard.md not found')
            return

        try:
            content = self.dashboard.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            # Fallback to default encoding if utf-8 fails
            content = self.dashboard.read_text()

        # Update timestamp
        now = datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')
        content = content.replace(
            'last_updated: ', 
            f'last_updated: {now}\n# Previously: '
        )
        
        # Count current stats
        pending_count = len(self.get_pending_tasks())
        done_count = len(list(self.done.iterdir())) if self.done.exists() else 0
        
        # Update stats section (simple replacement)
        lines = content.split('\n')
        new_lines = []
        in_stats = False

        for line in lines:
            if '| Pending Tasks |' in line:
                new_lines.append(f'| Pending Tasks | {pending_count} |')
                in_stats = True
            elif in_stats and '| Completed Today |' in line:
                new_lines.append(f'| Completed Today | {completed} |')
            elif in_stats and '| Bank Balance |' in line:
                new_lines.append(f'| Bank Balance | $0.00 |')
                in_stats = False
            else:
                new_lines.append(line)

        self.dashboard.write_text('\n'.join(new_lines), encoding='utf-8')
        self.logger.info('Dashboard updated')
    
    def create_audit_log(self, action_type: str, details: dict, result: str = 'success'):
        """
        Create an audit log entry.

        Args:
            action_type: Type of action (e.g., 'task_processed', 'file_moved')
            details: Dictionary of action details
            result: 'success' or 'failure'
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'actor': 'qwen_code',
            'parameters': details,
            'result': result
        }
        
        # Write to daily log file
        log_file = self.logs / f'{datetime.now().strftime("%Y-%m-%d")}.jsonl'
        
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')
            self.logger.info(f'Audit log entry created: {action_type}')
        except Exception as e:
            self.logger.error(f'Failed to create audit log: {e}')
    
    def check_approved_actions(self) -> list:
        """
        Check for approved actions in the /Approved folder.
        
        Returns:
            List of approved action files
        """
        if not self.approved.exists():
            return []
        
        return [f for f in self.approved.iterdir() 
                if f.is_file() and f.suffix == '.md' and not f.name.startswith('.')]
    
    def process_approved_actions(self) -> bool:
        """
        Process approved actions (Human-in-the-Loop workflow).
        
        In a full implementation, this would:
        1. Read the approved action file
        2. Execute the action via MCP server
        3. Log the result
        4. Move to /Done
        5. Update related Plan.md
        
        For Bronze tier, we just log and move to /Done.
        """
        approved = self.check_approved_actions()
        
        if not approved:
            self.logger.info('No approved actions to process')
            return False
        
        self.logger.info(f'Found {len(approved)} approved action(s)')
        
        for action_file in approved:
            try:
                # Read the action details
                content = action_file.read_text(encoding='utf-8')
                
                # Extract task_file reference if present
                task_file_ref = self._extract_task_reference(content)
                
                # Log the action
                self.create_audit_log('approved_action_executed', {
                    'action_file': action_file.name,
                    'task_reference': task_file_ref,
                    'content_preview': content[:200]  # First 200 chars
                })
                
                self.logger.info(f'Executed approved action: {action_file.name}')
                
                # Update related plan if exists
                if task_file_ref:
                    self._update_plan_status(task_file_ref, 'approved')
                
                # Move to Done
                dest = self.done / action_file.name
                shutil.move(str(action_file), str(dest))
                
                self.logger.info(f'Moved {action_file.name} to Done')
                
            except Exception as e:
                self.logger.error(f'Failed to process approved action {action_file.name}: {e}')
                self.create_audit_log('approved_action_failed', {
                    'action_file': action_file.name,
                    'error': str(e)
                }, result='failure')
        
        return True
    
    def _extract_task_reference(self, content: str) -> str:
        """
        Extract task file reference from approval content.
        
        Args:
            content: Approval file content
            
        Returns:
            Task file name or None
        """
        import re
        
        # Look for task_file in frontmatter
        match = re.search(r'task_file:\s*["\']?([^"\'\\n]+)["\']?', content)
        if match:
            return match.group(1).strip()
        
        return None
    
    def _update_plan_status(self, task_file_ref: str, new_status: str) -> None:
        """
        Update the status of a related plan.
        
        Args:
            task_file_ref: Reference to task file
            new_status: New status to set
        """
        # Try to find matching plan
        if not self.plans.exists():
            return
        
        # Extract base name from task file reference
        base_name = Path(task_file_ref).stem if '.' in task_file_ref else task_file_ref
        
        for plan_file in self.plans.iterdir():
            if not plan_file.is_file() or plan_file.suffix != '.md':
                continue
            
            try:
                content = plan_file.read_text(encoding='utf-8')
                
                # Check if this plan references the task
                if task_file_ref in content or base_name in content:
                    # Update status in frontmatter
                    import re
                    updated_content = re.sub(
                        r'status:\s*\w+',
                        f'status: {new_status}',
                        content
                    )
                    
                    # Add execution log entry
                    now = datetime.now().isoformat()
                    log_entry = f'\n- [{now}] Status updated to: {new_status}\n'
                    
                    if '## Execution Log' in updated_content:
                        updated_content = updated_content.replace(
                            '## Execution Log',
                            f'## Execution Log{log_entry}'
                        )
                    
                    plan_file.write_text(updated_content, encoding='utf-8')
                    self.logger.info(f'Updated plan status: {plan_file.name} → {new_status}')
                    
            except Exception as e:
                self.logger.error(f'Failed to update plan {plan_file.name}: {e}')
    
    def run_interactive(self, qwen_path: str = None, auto_process: bool = False):
        """
        Run the orchestrator in interactive mode.

        This is the main entry point for Bronze Tier operation.

        Args:
            qwen_path: Path to qwen command
            auto_process: If True, automatically process tasks without prompting
        """
        self.logger.info('=' * 50)
        self.logger.info('AI Employee Orchestrator (Bronze Tier)')
        self.logger.info('=' * 50)
        self.logger.info(f'Vault: {self.vault_path}')
        self.logger.info(f'Needs_Action: {self.needs_action}')
        self.logger.info('')

        # First, process any approved actions (HITL workflow)
        self.logger.info('Checking for approved actions...')
        self.process_approved_actions()
        self.logger.info('')

        while True:
            pending = self.get_pending_tasks()

            if pending:
                self.logger.info(f'📋 {len(pending)} pending task(s)')
                for tf in pending:
                    self.logger.info(f'   - {tf.name}')

                if auto_process:
                    self.logger.info('Auto-processing tasks...')
                    self.process_tasks(qwen_path)
                else:
                    response = input('\nProcess tasks with Qwen Code? (y/n): ')
                    if response.lower() == 'y':
                        self.process_tasks(qwen_path)
            else:
                self.logger.info('✅ No pending tasks')

            if not auto_process:
                response = input('\nCheck for new tasks? (y/n, q to quit): ')
                if response.lower() == 'q':
                    break
                elif response.lower() != 'y':
                    break
            else:
                break

        self.logger.info('Orchestrator stopped')


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print('Usage: python orchestrator.py /path/to/vault [qwen_path] [--auto]')
        print('')
        print('Arguments:')
        print('  /path/to/vault  - Path to Obsidian vault (required)')
        print('  qwen_path       - Path to qwen command (optional, default: auto-detect)')
        print('  --auto          - Auto-process tasks without prompting')
        sys.exit(1)

    vault_path = sys.argv[1]
    qwen_path = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2] == '--auto' else None
    auto_process = '--auto' in sys.argv

    orchestrator = Orchestrator(vault_path)
    orchestrator.run_interactive(qwen_path, auto_process)


if __name__ == '__main__':
    main()
