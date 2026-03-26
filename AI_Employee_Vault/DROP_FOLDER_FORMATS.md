# 📥 Drop Folder File Formats - Quick Reference

## Quick Start

**Location:** `AI_Employee_Vault/Drop/`

**Rule:** Every file MUST have a `type:` field in the frontmatter (top section between `---`)

---

## 1️⃣ LinkedIn Post (Auto-Post)

**File:** `Drop/my_post.md`

```markdown
---
type: linkedin_post
status: draft
priority: normal
---

Your LinkedIn post content here...

#Hashtags #Here
```

**Action:** Posts to LinkedIn automatically

---

## 2️⃣ Email (Auto-Send)

**File:** `Drop/send_email.md`

```markdown
---
type: email
send_email: recipient@example.com
subject: Email Subject
---

Email body content here...

Best regards,
Your Name
```

**Action:** Sends via Gmail automatically

---

## 3️⃣ Email with CC/BCC

**File:** `Drop/email_cc.md`

```markdown
---
type: email
send_email: primary@example.com
subject: Email with CC
cc:
  - manager@example.com
  - team@example.com
bcc:
  - archive@example.com
---

Email content...
```

**Action:** Sends with CC/BCC recipients

---

## 4️⃣ Bulk Email (Multiple Recipients)

**File:** `Drop/newsletter.md`

```markdown
---
type: email
recipients:
  - client1@example.com
  - client2@example.com
  - client3@example.com
subject: Newsletter
---

Newsletter content...
```

**Action:** Sends to all recipients

---

## 5️⃣ LinkedIn Post with Hashtags

**File:** `Drop/tech_post.md`

```markdown
---
type: linkedin_post
hashtags:
  - #AI
  - #Automation
  - #Technology
---

Post content here...
```

**Action:** Posts with specified hashtags

---

## 6️⃣ Email with Attachments

**File:** `Drop/report_email.md`

```markdown
---
type: email
send_email: client@example.com
subject: Q1 Report
attachments:
  - ./Documents/Q1_Report.pdf
  - ./Documents/Budget.xlsx
---

Please find the attached report...
```

**Action:** Sends email with attachments

---

## 7️⃣ Task/Action Item

**File:** `Drop/task.md`

```markdown
---
type: task
priority: high
due_date: 2026-03-30
---

Call client about project update
Schedule meeting for next week
Review and approve budget
```

**Action:** Creates task in Needs_Action/

---

## 8️⃣ File Drop (Process Attachment)

**File:** `Drop/invoice.md`

```markdown
---
type: file_drop
original_file: invoice_march.pdf
category: accounting
---

Process this invoice for payment.

Vendor: ABC Corp
Amount: $500
Due: 2026-04-15
```

**Action:** Processes file and creates action item

---

## 📋 Frontmatter Fields Reference

### Common Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | ✅ Yes | `linkedin_post`, `email`, `task`, `file_drop` |
| `status` | string | ❌ No | `draft`, `pending`, `approved` |
| `priority` | string | ❌ No | `low`, `normal`, `high`, `urgent` |

### LinkedIn Post Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | ✅ Yes | Must be `linkedin_post` |
| `hashtags` | array | ❌ No | List of hashtags |
| `format` | string | ❌ No | `post` (default) or `article` |
| `title` | string | ❌ No | For articles only |
| `scheduled` | boolean | ❌ No | `true`/`false` (future feature) |

### Email Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | ✅ Yes | Must be `email` |
| `send_email` | string | ⚠️ If single recipient | Recipient email address |
| `recipients` | array | ⚠️ If multiple | List of recipient emails |
| `subject` | string | ✅ Yes | Email subject |
| `cc` | array | ❌ No | CC recipients |
| `bcc` | array | ❌ No | BCC recipients |
| `attachments` | array | ❌ No | File paths to attach |

### Task Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | ✅ Yes | Must be `task` |
| `priority` | string | ❌ No | Task priority |
| `due_date` | date | ❌ No | Due date (YYYY-MM-DD) |
| `assignee` | string | ❌ No | Who should do it |

---

## 🎯 Complete Workflow

```
1. Create file in Drop/
   ↓
2. Add type: field (linkedin_post or email)
   ↓
3. Add content below frontmatter
   ↓
4. Run: auto-employee.bat
   ↓
5. AI processes and executes
   ↓
6. File moves to Done/
```

---

## ⚡ Quick Commands

```bash
# Process all files in Drop/
auto-employee.bat

# Process LinkedIn posts only
python scripts\auto_employee.py --linkedin

# Process emails only
python scripts\auto_employee.py --email

# Continuous monitoring (checks every 60 seconds)
auto-employee-watch.bat 60
```

---

## ✅ Examples by Use Case

### Share Achievement
```markdown
---
type: linkedin_post
---

🎉 Just completed [Project Name]!

Proud of what we accomplished...

#Achievement #Success
```

### Send Meeting Request
```markdown
---
type: email
send_email: colleague@example.com
subject: Meeting Request
---

Hi,

Can we schedule a meeting next week?

Best,
You
```

### Post Job Opening
```markdown
---
type: linkedin_post
hashtags:
  - #Hiring
  - #JobOpening
---

📢 We're Hiring!

Join our team as a [Position]...

Apply now! 👇
```

### Send Invoice
```markdown
---
type: email
send_email: client@example.com
subject: Invoice #123
attachments:
  - ./Invoices/Invoice_123.pdf
---

Please find attached invoice #123.

Payment due in 30 days.

Thank you!
```

---

## ❗ Common Mistakes

### ❌ Missing type field
```markdown
<!-- WRONG - Won't be processed -->
---
status: draft
---

Content here...
```

### ✅ Correct
```markdown
<!-- RIGHT - Will be processed -->
---
type: linkedin_post
status: draft
---

Content here...
```

---

### ❌ Wrong email field
```markdown
<!-- WRONG - Won't know recipient -->
---
type: email
subject: Hello
---

Hi there!
```

### ✅ Correct
```markdown
<!-- RIGHT - Has recipient -->
---
type: email
send_email: person@example.com
subject: Hello
---

Hi there!
```

---

## 🔍 Troubleshooting

**File not processed?**
- Check `type:` field exists
- Ensure file is `.md` format
- Run `auto-employee.bat`

**Email not sent?**
- Authenticate Gmail: `setup-gmail.bat`
- Check recipient email is valid
- Look in logs: `ai_employee.log`

**LinkedIn post failed?**
- Check session: `python scripts\linkedin_poster.py --test`
- Re-authenticate if needed: `switch-linkedin-account.bat`

---

**Quick Reference Card - Save this!**
**Last Updated:** 2026-03-26
