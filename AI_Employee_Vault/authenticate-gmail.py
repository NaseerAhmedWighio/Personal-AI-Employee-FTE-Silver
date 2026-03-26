#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gmail Authentication Helper

This script helps you authenticate with Gmail.
It will display the authorization URL and wait for you to complete auth.
"""

import os
import sys
import pickle
import webbrowser
from pathlib import Path
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# Configuration
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
CREDENTIALS_FILE = 'scripts/credentials/credentials.json'
TOKEN_FILE = 'scripts/credentials/token.pickle'

print("=" * 80)
print("GMAIL AUTHENTICATION HELPER")
print("=" * 80)
print()

# Check if credentials file exists
if not Path(CREDENTIALS_FILE).exists():
    print(f"❌ ERROR: Credentials file not found: {CREDENTIALS_FILE}")
    print()
    print("Please download credentials.json from Google Cloud Console:")
    print("1. Visit: https://console.cloud.google.com/")
    print("2. Select your project")
    print("3. APIs & Services → Credentials")
    print("4. Download OAuth2 credentials")
    print("5. Save as: scripts/credentials/credentials.json")
    sys.exit(1)

print("✅ Credentials file found")
print()

# Check if token already exists
if Path(TOKEN_FILE).exists():
    print("⚠️  Token file already exists!")
    print()
    response = input("Do you want to delete it and re-authenticate? (y/n): ")
    if response.lower() != 'y':
        print("Exiting...")
        sys.exit(0)
    
    # Delete old token
    Path(TOKEN_FILE).unlink()
    print("Old token deleted")
    print()

print("=" * 80)
print("STEP 1: Add Yourself as Test User (IMPORTANT!)")
print("=" * 80)
print()
print("BEFORE proceeding, make sure you've added yourself as a Test User:")
print()
print("1. Visit: https://console.cloud.google.com/")
print("2. Select project: gen-lang-client-0605511400")
print("3. Go to: APIs & Services → OAuth consent screen")
print("4. Scroll to: Test users")
print("5. Click: + ADD USERS")
print("6. Add your Gmail address")
print("7. Click: SAVE")
print("8. Wait: 2 minutes")
print()
print("☐ I have added myself as a Test User and waited 2 minutes")
print()
input("Press Enter to continue...")
print()

print("=" * 80)
print("STEP 2: Authentication")
print("=" * 80)
print()
print("Opening browser for authentication...")
print()

try:
    # Create flow
    flow = InstalledAppFlow.from_client_secrets_file(
        CREDENTIALS_FILE, SCOPES
    )
    
    # Run local server flow
    # This will open browser and listen for redirect
    print("📱 Browser should open now...")
    print()
    print("In the browser:")
    print("1. Sign in with your Gmail account")
    print("2. Click 'Allow' to grant permissions")
    print("3. Browser may show 'This site can't be reached' - THIS IS NORMAL!")
    print("4. Come back to this window")
    print()
    
    # Run the OAuth2 flow
    creds = flow.run_local_server(port=0, open_browser=True)
    
    print()
    print("=" * 80)
    print("✅ AUTHENTICATION SUCCESSFUL!")
    print("=" * 80)
    print()
    
    # Save credentials
    with open(TOKEN_FILE, 'wb') as token:
        pickle.dump(creds, token)
    
    print(f"✅ Token saved to: {TOKEN_FILE}")
    print()
    print("Testing authentication...")
    
    # Test the authentication
    from googleapiclient.discovery import build
    service = build('gmail', 'v1', credentials=creds)
    
    # Get user profile
    profile = service.users().getProfile(userId='me').execute()
    
    print()
    print("=" * 80)
    print("🎉 GMAIL AUTHENTICATION COMPLETE!")
    print("=" * 80)
    print()
    print(f"Logged in as: {profile['emailAddress']}")
    print(f"Account: {profile['displayName']}")
    print()
    print("Next steps:")
    print("1. Send yourself a test email")
    print("2. Run: python scripts\\gmail_watcher.py .")
    print("3. Watch for action file creation in Needs_Action/ folder")
    print()
    print("=" * 80)
    
except Exception as e:
    print()
    print("=" * 80)
    print("❌ AUTHENTICATION FAILED")
    print("=" * 80)
    print()
    print(f"Error: {e}")
    print()
    print("Common issues:")
    print("1. You didn't add yourself as Test User")
    print("   → Go to Google Cloud Console → OAuth consent screen → Test users")
    print()
    print("2. You didn't wait 2 minutes after adding test user")
    print("   → Wait 2 minutes and try again")
    print()
    print("3. You used a different email than the one you added")
    print("   → Sign in with the exact email you added as test user")
    print()
    print("4. Browser cache issue")
    print("   → Try Incognito/Private mode")
    print()
    sys.exit(1)
