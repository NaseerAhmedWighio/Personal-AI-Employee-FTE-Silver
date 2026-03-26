#!/usr/bin/env python3
"""
Start All Watchers
==================

Starts all AI Employee watchers (Gmail, WhatsApp, FileSystem) using
configuration from .env file.

Usage:
    python start_all_watchers.py              # Start all watchers
    python start_all_watchers.py --gmail      # Start only Gmail watcher
    python start_all_watchers.py --whatsapp   # Start only WhatsApp watcher
    python start_all_watchers.py --filesystem # Start only FileSystem watcher
"""

import os
import sys
import argparse
import logging
import threading
import time
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=getattr(logging, os.getenv('LOG_LEVEL', 'INFO')),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.getenv('LOG_FILE', 'ai_employee.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('Watchers')

# Get configuration from .env
VAULT_PATH = os.getenv('VAULT_PATH', './AI_Employee_Vault')
GMAIL_CHECK_INTERVAL = int(os.getenv('GMAIL_CHECK_INTERVAL', '120'))
WHATSAPP_CHECK_INTERVAL = int(os.getenv('WHATSAPP_CHECK_INTERVAL', '30'))
GMAIL_CREDENTIALS_PATH = os.getenv('GMAIL_CREDENTIALS_PATH', './scripts/credentials/credentials.json')
WHATSAPP_SESSION_PATH = os.getenv('WHATSAPP_SESSION_PATH', './whatsapp_session')


def start_gmail_watcher():
    """Start Gmail watcher."""
    try:
        from gmail_watcher import GmailWatcher
        
        watcher = GmailWatcher(
            vault_path=VAULT_PATH,
            credentials_path=GMAIL_CREDENTIALS_PATH,
            check_interval=GMAIL_CHECK_INTERVAL
        )
        
        if not watcher.authenticate():
            logger.error("Gmail authentication failed")
            return
        
        logger.info("[OK] Gmail Watcher started")
        watcher.run()
        
    except Exception as e:
        logger.error(f"Gmail Watcher error: {e}")


def start_whatsapp_watcher():
    """Start WhatsApp watcher."""
    try:
        from whatsapp_watcher import WhatsAppWatcher
        
        watcher = WhatsAppWatcher(
            vault_path=VAULT_PATH,
            session_path=WHATSAPP_SESSION_PATH,
            check_interval=WHATSAPP_CHECK_INTERVAL
        )
        
        logger.info("Starting WhatsApp Watcher...")
        watcher.run()
        
    except Exception as e:
        logger.error(f"WhatsApp Watcher error: {e}")


def start_filesystem_watcher():
    """Start FileSystem watcher."""
    try:
        from filesystem_watcher import FileDropHandler
        
        drop_folder = Path(VAULT_PATH) / 'Drop'
        drop_folder.mkdir(parents=True, exist_ok=True)
        
        watcher = FileDropHandler(
            vault_path=VAULT_PATH,
            watch_folder=str(drop_folder)
        )
        
        logger.info("Starting FileSystem Watcher...")
        watcher.run_watchdog()
        
    except Exception as e:
        logger.error(f"FileSystem Watcher error: {e}")


def main():
    parser = argparse.ArgumentParser(description='Start AI Employee Watchers')
    parser.add_argument('--gmail', action='store_true', help='Start Gmail watcher')
    parser.add_argument('--whatsapp', action='store_true', help='Start WhatsApp watcher')
    parser.add_argument('--filesystem', action='store_true', help='Start FileSystem watcher')
    parser.add_argument('--all', action='store_true', help='Start all watchers')
    
    args = parser.parse_args()
    
    # If no specific watcher specified, start all
    if not (args.gmail or args.whatsapp or args.filesystem or args.all):
        args.all = True
    
    logger.info("=" * 60)
    logger.info("AI Employee Watcher Launcher")
    logger.info("=" * 60)
    logger.info(f"Vault Path: {VAULT_PATH}")
    logger.info(f"Gmail Check Interval: {GMAIL_CHECK_INTERVAL}s")
    logger.info(f"WhatsApp Check Interval: {WHATSAPP_CHECK_INTERVAL}s")
    logger.info("=" * 60)
    
    threads = []
    
    if args.gmail or args.all:
        logger.info("Starting Gmail Watcher...")
        t = threading.Thread(target=start_gmail_watcher, daemon=True)
        t.start()
        threads.append(t)
        time.sleep(2)  # Stagger startup
    
    if args.whatsapp or args.all:
        logger.info("Starting WhatsApp Watcher...")
        t = threading.Thread(target=start_whatsapp_watcher, daemon=True)
        t.start()
        threads.append(t)
        time.sleep(2)  # Stagger startup
    
    if args.filesystem or args.all:
        logger.info("Starting FileSystem Watcher...")
        t = threading.Thread(target=start_filesystem_watcher, daemon=True)
        t.start()
        threads.append(t)
    
    logger.info("=" * 60)
    logger.info("All watchers started!")
    logger.info("Press Ctrl+C to stop")
    logger.info("=" * 60)
    
    # Keep main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("\nShutting down watchers...")
        sys.exit(0)


if __name__ == '__main__':
    main()
