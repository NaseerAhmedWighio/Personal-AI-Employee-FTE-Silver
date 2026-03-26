# 🚀 Quick Start - One-Command Automation

## ✅ Solution Complete!

Your AI Employee now has **one-command automation** for the complete workflow:

```
Drop/ → Auto-Process → LinkedIn Posted → Done/
Inbox/ → Auto-Process → Email Sent → Done/
```

---

## 📋 How to Use

### Step 1: Drop Your Files

- **LinkedIn Posts**: Create `.md` files in `Drop/` folder
- **Emails**: Create `.md` files in `Inbox/` folder

### Step 2: Run One Command

**Option A: Double-click** (Easiest)
```
Double-click: auto-employee.bat
```

**Option B: Command line**
```bash
cd AI_Employee_Vault
auto-employee.bat
```

Or:
```bash
python scripts\auto_employee.py --full
```

### Step 3: Done! ✅

- Files automatically move: `Drop/` → `Needs_Action/` → `Approved/` → `Done/`
- LinkedIn posts get published
- Emails get processed
- Everything is logged

---

## 🎯 Your Current Status

**LinkedIn Posts Pending**: Check `Approved/` folder
- `IMPROVED_new_post.md` - Ready to post
- `IMPROVED_hackathon_0_complete.md` - Already posted ✓

**What to do**:
1. Run `auto-employee.bat` 
2. It will post remaining posts one at a time
3. Run again for each additional post

---

## 🔧 Commands Cheat Sheet

```bash
# Full automation (LinkedIn + Email)
auto-employee.bat

# Or via Python
python scripts\auto_employee.py --full

# LinkedIn only
python scripts\auto_employee.py --linkedin

# Email only
python scripts\auto_employee.py --email

# Continuous monitoring (checks every 60s)
auto-employee-watch.bat

# Custom interval (30 seconds)
python scripts\auto_employee.py --watch -i 30

# Require manual approval
python scripts\auto_employee.py --full --no-auto-approve
```

---

## 📁 Folder Structure

```
AI_Employee_Vault/
├── Drop/                    ← Drop new LinkedIn posts here
├── Inbox/                   ← Drop new emails here
├── Needs_Action/            ← Auto-processed
├── Pending_Approval/        ← Waiting for review
├── Approved/                ← Ready to execute
├── Done/                    ← Completed items
└── scripts/
    ├── auto_employee.py     ← Main automation
    ├── linkedin_poster.py   ← LinkedIn automation
    └── gmail_watcher.py     ← Email automation
```

---

## ⚠️ Troubleshooting

### Browser Crashes During Posting

**Normal behavior** - Script processes 1 post at a time to avoid this.

**Solution**: Just run the command again for remaining posts.

### "Not Logged In" Error

```bash
# First-time setup
python scripts\linkedin_poster.py --setup
```

### Python Not Found

Install Python 3.10+ and add to PATH during installation.

---

## 📊 What Happens When You Run

```
[1/3] Processing Drop folder (LinkedIn posts)...
  → Moves to Needs_Action/
  → Creates improved version
  → Creates improvement plan
  → Moves to Pending_Approval/
  → Auto-approves to Approved/

[2/3] Processing Inbox folder (Emails)...
  → Moves to Needs_Action/
  → Creates action plan
  → Auto-approves to Approved/

[3/3] Processing Approved folder (executing actions)...
  → Posts LinkedIn content
  → Sends emails
  → Moves to Done/

WORKFLOW COMPLETE!
```

---

## 🎉 Success Indicators

✅ File moved to `Done/` folder  
✅ `linkedin_post_success.png` screenshot created  
✅ Log shows "✓ Posted successfully"  
✅ Status updated to `status: posted`

---

## 📖 Full Documentation

See `AUTO_EMPLOYEE_GUIDE.md` for complete details.

---

**Created for Personal AI Employee Hackathon 0**  
**Your 24/7 Digital FTE**
