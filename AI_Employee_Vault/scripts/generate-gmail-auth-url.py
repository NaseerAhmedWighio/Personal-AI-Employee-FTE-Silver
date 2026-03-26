#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gmail OAuth URL Generator

This script generates a fresh Gmail authorization URL
when the default flow doesn't work.
"""

import os
import sys
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

# Gmail API scope
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

# Credentials file path
credentials_path = Path(__file__).parent / 'credentials' / 'credentials.json'

print("=" * 70)
print("Gmail OAuth Authorization URL Generator")
print("=" * 70)
print()

# Check if credentials file exists
if not credentials_path.exists():
    print(f"❌ ERROR: credentials.json not found!")
    print()
    print(f"Expected location: {credentials_path}")
    print()
    print("Please download credentials.json from Google Cloud Console:")
    print("1. Visit: https://console.cloud.google.com/")
    print("2. Create project and enable Gmail API")
    print("3. Create OAuth2 credentials (Desktop app)")
    print("4. Download and save to: scripts/credentials/credentials.json")
    sys.exit(1)

print(f"✓ Credentials file found: {credentials_path}")
print()

try:
    # Create OAuth flow
    flow = InstalledAppFlow.from_client_secrets_file(
        credentials_path,
        SCOPES
    )
    
    # Generate authorization URL (don't open browser automatically)
    auth_url, _ = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent'  # Force consent screen to show
    )
    
    print("=" * 70)
    print("📧 GMAIL AUTHORIZATION URL")
    print("=" * 70)
    print()
    print("Copy and paste this URL into your browser:")
    print()
    print("-" * 70)
    print(auth_url)
    print("-" * 70)
    print()
    print("=" * 70)
    print()
    print("Next Steps:")
    print("1. Click the URL above (or copy to browser)")
    print("2. Sign in with your Google account")
    print("3. Click 'Allow' to grant Gmail API access")
    print("4. After authorization, token will be saved automatically")
    print()
    print("Then run:")
    print("  python scripts/gmail_watcher.py .")
    print()
    print("=" * 70)
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    print()
    print("Possible issues:")
    print("1. credentials.json is invalid or corrupted")
    print("2. Missing required Python packages")
    print("3. Network connectivity issues")
    print()
    print("Try:")
    print("  pip install --upgrade google-auth google-auth-oauthlib")
    sys.exit(1)
