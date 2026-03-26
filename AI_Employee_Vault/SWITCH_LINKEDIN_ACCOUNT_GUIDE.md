# 🔐 Switch LinkedIn Account - Quick Guide

## Problem
Your LinkedIn session is cached and you want to switch to a different account for posting.

---

## ✅ Solution (3 Methods)

### Method 1: One-Click Switch (EASIEST)

**Double-click this file:**
```
switch-linkedin-account.bat
```

**What it does:**
1. Clears your LinkedIn session automatically
2. Opens browser for login
3. You login with new account
4. Session is saved for future use

---

### Method 2: Two-Step Process

**Step 1: Clear Session**
```bash
# Double-click this file:
clear-linkedin-session.bat

# Or run manually:
rmdir /s /q AI_Employee_Vault\linkedin_session
```

**Step 2: Login with New Account**
```bash
python scripts\linkedin_poster.py --setup
```

---

### Method 3: Command Line

**Clear and Re-authenticate in One Command:**
```bash
python scripts\clear_linkedin_session.py --reauth
```

**Clear Only (login later):**
```bash
python scripts\clear_linkedin_session.py --clear
```

---

## 📁 What Gets Deleted

When you clear the LinkedIn session, these folders are removed:

| Folder | Contents |
|--------|----------|
| `AI_Employee_Vault/linkedin_session/` | Browser cookies, cache, local storage |
| `AI_Employee_Vault/.linkedin_temp/` | Temporary browser data |

---

## 🔄 Complete Workflow

### Before Switching:
```
Current State:
- Logged in as: john@example.com
- Session saved in: linkedin_session/
- Automated posting works for: john@example.com
```

### After Running Switch Script:
```
1. Session folder deleted ✓
2. Browser opens automatically
3. You login with: jane@example.com
4. New session saved ✓
5. Future posts will use: jane@example.com
```

---

## 🎯 Step-by-Step Instructions

### Using switch-linkedin-account.bat (Recommended)

**1. Run the Script**
```
Double-click: AI_Employee_Vault/switch-linkedin-account.bat
```

**2. Read the Instructions**
```
============================================================================
LINKEDIN ACCOUNT SWITCHER
============================================================================

This will clear your LinkedIn session and let you login with a new account.

BEFORE WE START:
- Make sure you know your new LinkedIn email and password
- Update .env file with new credentials (optional)

  LINKEDIN_EMAIL=your-new-email@example.com
  LINKEDIN_PASSWORD=your-new-password

Press any key to continue...
```

**3. Session Clears Automatically**
```
Step 1: Clearing LinkedIn session...
✓ Session cleared successfully!
```

**4. Browser Opens**
```
Step 2: Re-authenticating with new account
Launching browser...
Opening LinkedIn login page...
```

**5. Login with New Account**
- Enter your new LinkedIn email
- Enter your new password
- Complete any verification steps
- Wait until you see your LinkedIn feed

**6. Success!**
```
============================================================================
SUCCESS!
============================================================================

✓ LinkedIn authenticated with new account!
✓ Session saved to: AI_Employee_Vault\linkedin_session

You can now post to LinkedIn with:
  mcp-post-linkedin.bat
  OR
  python scripts\linkedin_poster.py --post
```

---

## 📋 Update .env File (Optional)

After switching accounts, you may want to update your `.env` file:

**Open:** `AI_Employee_Vault/.env`

**Update these lines:**
```bash
# Old credentials
LINKEDIN_EMAIL=john@example.com
LINKEDIN_PASSWORD=oldpassword

# New credentials
LINKEDIN_EMAIL=jane@example.com
LINKEDIN_PASSWORD=newpassword
```

**Note:** The session is saved separately, so the password in `.env` is only used as a fallback. The browser session takes priority.

---

## 🧪 Verify New Account

After switching, verify the new account is active:

**Method 1: Test Login Status**
```bash
python scripts\linkedin_poster.py --test
```

**Expected Output:**
```
Browser launched successfully
Already logged in to LinkedIn!
✓ LinkedIn session is valid
```

**Method 2: Manual Check**
1. Open Chrome/Edge
2. Go to https://www.linkedin.com
3. Check profile picture in top-right
4. Should show your new account

**Method 3: Test Post**
```bash
# Create a test post
echo "Testing new account" > AI_Employee_Vault/Drop/test.md

# Run posting
mcp-post-linkedin.bat

# Check LinkedIn - should be posted from new account
```

---

## ❗ Troubleshooting

### Problem: Browser Doesn't Open

**Solution:**
```bash
# Run manually with verbose logging
python scripts\clear_linkedin_session.py --reauth --vault ./AI_Employee_Vault
```

---

### Problem: Session Not Clearing

**Solution:**
```bash
# Manually delete folder
rmdir /s /q AI_Employee_Vault\linkedin_session

# Verify it's gone
dir AI_Employee_Vault\linkedin_session
# Should say "File Not Found"
```

---

### Problem: Can't Login (Wrong Password)

**Solution:**
1. Reset password on LinkedIn.com
2. Run switch script again
3. Use new password

---

### Problem: LinkedIn Asks for Verification Code

**This is normal!** LinkedIn may ask for:
- Email verification code
- Phone SMS code
- CAPTCHA

**What to do:**
1. Complete the verification
2. Browser will save the session
3. Future automated posts won't need verification

---

## 🔒 Security Notes

### Session Storage
- Sessions are stored locally in `linkedin_session/` folder
- Contains browser cookies and authentication tokens
- **Do not share this folder with others**

### Credentials in .env
- Password in `.env` is optional (session takes priority)
- For better security, use Windows Credential Manager
- Or update `.env` only when needed

### Multiple Accounts
- You can switch accounts anytime
- Each switch creates a fresh session
- Old sessions are permanently deleted

---

## 📞 Quick Reference

| Task | Command |
|------|---------|
| **Switch account (easy)** | `switch-linkedin-account.bat` |
| **Clear session only** | `clear-linkedin-session.bat` |
| **Clear + re-auth** | `python scripts\clear_linkedin_session.py --reauth` |
| **Clear only** | `python scripts\clear_linkedin_session.py --clear` |
| **Setup (after clear)** | `python scripts\linkedin_poster.py --setup` |
| **Test connection** | `python scripts\linkedin_poster.py --test` |
| **Post to LinkedIn** | `mcp-post-linkedin.bat` |

---

## 🎯 Summary

**To switch LinkedIn accounts:**

1. **Run:** `switch-linkedin-account.bat`
2. **Login:** With new account in browser
3. **Done:** Future posts use new account!

**That's it!** 🎉

---

**Created:** 2026-03-26  
**For:** Personal AI Employee - Silver Tier  
**Purpose:** Easy LinkedIn account switching guide
