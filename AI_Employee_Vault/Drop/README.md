# 🚀 DROP FOLDER QUICK START

## Location
`AI_Employee_Vault/Drop/`

## Rule #1
**EVERY file MUST have a `type:` field in the frontmatter!**

---

## 📝 File Templates

### Template 1: LinkedIn Post
**File:** `Drop/my_post.md`

```markdown
---
type: linkedin_post
---

Your post content here...

#Hashtags
```

**Result:** Posts to LinkedIn automatically

---

### Template 2: Email
**File:** `Drop/email.md`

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

**Result:** Sends via Gmail automatically

---

## ⚡ Quick Commands

```bash
# Create and process LinkedIn post
echo "---
type: linkedin_post
---

Test post! 🚀

#Test" > Drop/test.md

auto-employee.bat

# Create and process email
echo "---
type: email
send_email: test@example.com
subject: Test
---

Test email" > Drop/email.md

auto-employee.bat
```

---

## 📋 Complete Examples

See **`DROP_FOLDER_FORMATS.md`** for:
- 8 complete file format examples
- All frontmatter fields reference
- Common mistakes & fixes
- Troubleshooting guide

---

## 🔐 Security Note

Files in `Drop/` are **NOT committed to Git** (ignored by `.gitignore`).

Your drafts and content stay private! ✅

---

**Quick Reference - Keep this handy!**
