# 🔧 SETUP REQUIRED - Real Working Automation

## ⚠️ Current Status

### LinkedIn Posting: NOT WORKING
**Problem**: Not logged in / Session expired  
**Error**: `Not logged in to LinkedIn!`  
**Solution**: Re-authenticate required

### Email Sending: NOT CONFIGURED
**Problem**: Gmail API credentials needed  
**Error**: No credentials file found  
**Solution**: OAuth setup required

---

## 🚀 Step-by-Step Setup

### Step 1: Fix LinkedIn Authentication

**Run this command:**
```bash
cd AI_Employee_Vault
python scripts\linkedin_poster.py --setup
```

**What happens:**
1. Browser opens
2. Login to LinkedIn manually
3. Session saved for future use

**Verify it works:**
```bash
python scripts\linkedin_poster.py --test
```

Expected output: `[OK] LinkedIn session valid!`

---

### Step 2: Setup Gmail API (For Email Sending)

#### 2.1: Get Google Credentials

1. Go to: https://console.cloud.google.com/
2. Create new project (or select existing)
3. Enable **Gmail API**
4. Create **OAuth 2.0 credentials**:
   - Application type: **Desktop app**
   - Download `credentials.json`
5. Create folder: `scripts/credentials/`
6. Move `credentials.json` to: `scripts/credentials/credentials.json`

#### 2.2: Authenticate Gmail

**Run this command:**
```bash
cd AI_Employee_Vault
python scripts\authenticate_gmail.py
```

**OR use the new script:**
```bash
python scripts\send_email.py --auth
```

**What happens:**
1. Browser opens with Google login
2. Grant Gmail permissions
3. Token saved to: `scripts/credentials/token.pickle`

#### 2.3: Install Required Libraries

If you get import errors:
```bash
pip install --upgrade google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

---

### Step 3: Test Everything

#### Test LinkedIn:
```bash
python scripts\linkedin_poster.py --test
```

#### Test Gmail:
```bash
python scripts\send_email.py --auth
```

#### Test Full Workflow:
```bash
auto-employee.bat
```

---

## 📊 Current Files Status

### In Approved/ Folder:

| File | Status | Action Needed |
|------|--------|---------------|
| `IMPROVED_new_post.md` | ⏳ Pending | **LinkedIn auth required** |
| `email.md` | ⏳ Pending | **Gmail auth required** |
| `new_post.md` | ⏳ Pending | Will be posted with IMPROVED version |
| `PLAN_*.md` | 📋 Plans | Reference only |

### What Will Happen After Setup:

1. **LinkedIn Post** (`IMPROVED_new_post.md`):
   - Browser opens
   - Logs into LinkedIn
   - Posts content
   - Takes screenshot
   - Moves to Done/

2. **Email** (`email.md`):
   - Sends to: `naseerahmadwighio@gmail.com`
   - Subject: "Hackathon 0 Complete"
   - Body: "i am happy to inform you that, I had completed my Hackathon 0"
   - Moves to Done/

---

## 🎯 Quick Commands After Setup

### Post LinkedIn Content:
```bash
python scripts\auto_employee.py --linkedin
```

### Send Email:
```bash
python scripts\send_email.py --file Approved/email.md
```

### Run Everything:
```bash
auto-employee.bat
```

---

## 🔍 Troubleshooting

### LinkedIn: "Not logged in"

**Solution 1: Re-authenticate**
```bash
python scripts\linkedin_poster.py --setup
```

**Solution 2: Check credentials in .env**
```
LINKEDIN_EMAIL=naseerahmedwighio@gmail.com
LINKEDIN_PASSWORD=SFN.seer@456
```

**Solution 3: Delete old session**
```bash
rmdir /s /q linkedin_session
python scripts\linkedin_poster.py --setup
```

### Gmail: "Credentials not found"

**Check file exists:**
```bash
dir scripts\credentials\credentials.json
```

**If missing:**
1. Download from Google Cloud Console
2. Place in: `scripts/credentials/credentials.json`

**If exists but auth fails:**
```bash
del scripts\credentials\token.pickle
python scripts\authenticate_gmail.py
```

### "Module not found" Errors

**Install Playwright:**
```bash
pip install playwright
python -m playwright install chromium
```

**Install Google libraries:**
```bash
pip install --upgrade google-auth google-auth-oauthlib google-api-python-client
```

---

## 📋 Complete Setup Checklist

- [ ] LinkedIn authentication working
  - [ ] `python scripts\linkedin_poster.py --setup`
  - [ ] `python scripts\linkedin_poster.py --test`
  
- [ ] Gmail API configured
  - [ ] credentials.json downloaded
  - [ ] Placed in `scripts/credentials/`
  - [ ] `python scripts\authenticate_gmail.py`
  
- [ ] Required libraries installed
  - [ ] `pip install playwright`
  - [ ] `python -m playwright install chromium`
  - [ ] `pip install google-auth google-auth-oauthlib google-api-python-client`

- [ ] Test run successful
  - [ ] `auto-employee.bat` runs without errors
  - [ ] LinkedIn post appears on your profile
  - [ ] Email received in inbox

---

## 🎉 After Setup Is Complete

Once everything is configured, just run:

```bash
auto-employee.bat
```

And your AI Employee will:
- ✅ Post to LinkedIn automatically
- ✅ Send emails via Gmail API
- ✅ Move files to Done/ when complete
- ✅ Log all actions

---

## 📞 What To Do NOW

**Immediate Actions:**

1. **Fix LinkedIn** (5 minutes):
   ```bash
   cd AI_Employee_Vault
   python scripts\linkedin_poster.py --setup
   ```

2. **Fix Gmail** (10 minutes):
   - Get credentials from Google Cloud
   - Run: `python scripts\authenticate_gmail.py`

3. **Test** (2 minutes):
   ```bash
   auto-employee.bat
   ```

**Total Time**: ~17 minutes  
**Result**: Fully working AI Employee!

---

**Created**: 2026-03-26  
**Status**: ⚠️ Setup Required  
**Next Step**: Run LinkedIn authentication
