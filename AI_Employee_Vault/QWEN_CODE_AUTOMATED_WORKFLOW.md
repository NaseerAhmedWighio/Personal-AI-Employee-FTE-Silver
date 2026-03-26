# 🤖 Automated LinkedIn Posting Workflow with Qwen Code

## 🎯 **Complete Autonomous Workflow**

When you drop a file in `Drop/`, Qwen Code should automatically:

```
Drop/ 
  ↓ (Qwen Code detects)
Needs_Action/
  ↓ (Qwen Code processes)
Plans/
  ↓ (Qwen Code creates plan)
Pending_Approval/
  ↓ (Human reviews)
Approved/
  ↓ (Script posts)
Done/
```

---

## 📋 **Step-by-Step Automation**

### **Step 1: File Dropped** 
**Location:** `Drop/your_post.md`

**Example:**
```markdown
# Hackathon Complete!

I just finished building an AI Employee!

#AI #Automation
```

---

### **Step 2: Qwen Code Detects & Moves to Needs_Action/**

**Trigger:** File system watcher detects new `.md` file in `Drop/`

**Action:**
```bash
# Move to Needs_Action for processing
move Drop/your_post.md Needs_Action/
```

**File becomes:** `Needs_Action/your_post.md`

---

### **Step 3: Qwen Code Reads & Analyzes**

**Qwen Code reads the file and:**
1. Identifies it's a LinkedIn post
2. Extracts content
3. Suggests improvements
4. Creates action plan

**Output:** `Plans/PLAN_your_post.md`

```markdown
---
type: action_plan
status: planning
source: Needs_Action/your_post.md
---

## Objective
Post to LinkedIn about Hackathon completion

## Analysis
- Content type: LinkedIn announcement
- Sentiment: Positive, celebratory
- Hashtags: #AI, #Automation
- Length: Good (short & sweet)

## Suggested Improvements
1. Add more details about what you built
2. Include 3-5 hashtags for better reach
3. Add emoji for engagement

## Enhanced Version
# 🎉 Hackathon 0 Complete!

I just finished building an AI Employee that:
✅ Processes emails automatically
✅ Posts to LinkedIn autonomously  
✅ Monitors WhatsApp 24/7

The future of work is here! 🚀

#AI #Automation #Hackathon #Innovation

## Next Steps
- [ ] Review enhanced version
- [ ] Move to Pending_Approval/
- [ ] Wait for human approval
- [ ] Move to Approved/ when ready
- [ ] Script will post automatically
```

---

### **Step 4: Move to Pending_Approval/**

**After Qwen Code creates plan:**

```bash
# Move original + plan to Pending_Approval
move Needs_Action/your_post.md Pending_Approval/
move Plans/PLAN_your_post.md Pending_Approval/
```

**Status:** Awaiting human review

---

### **Step 5: Human Reviews in Obsidian**

**Human opens Obsidian and:**
1. Reads `Pending_Approval/your_post.md`
2. Reviews `Plans/PLAN_your_post.md`
3. Makes any desired edits
4. **Moves to Approved/ when ready**

```bash
move Pending_Approval/your_post.md Approved/
```

---

### **Step 6: Script Posts to LinkedIn**

**Run:**
```bash
python scripts/linkedin_poster.py --post
```

**What happens:**
1. ✅ Browser opens (visible)
2. ✅ Logs into LinkedIn
3. ✅ Clicks "Start a post"
4. ✅ Enters content
5. ✅ Clicks "Post"
6. ✅ Moves file to `Done/`

**Result:**
```
Done/LINKEDIN_POSTED_your_post.md
```

---

## 🤖 **Qwen Code Automation Rules**

### **Rule 1: Monitor Drop/**

**When:** New `.md` file appears in `Drop/`

**Then:**
1. Move to `Needs_Action/`
2. Read content
3. Identify type (LinkedIn post, email, task, etc.)

---

### **Rule 2: Analyze Content**

**For LinkedIn posts:**
- Check if contains "linkedin" OR "post" OR "hackathon"
- Extract main message
- Identify hashtags
- Suggest improvements

---

### **Rule 3: Create Plan**

**Always create:** `Plans/PLAN_<filename>.md`

**Include:**
- Objective
- Analysis
- Suggestions
- Enhanced version
- Next steps checklist

---

### **Rule 4: Move to Pending_Approval**

**After analysis complete:**
```bash
move Needs_Action/<file>.md Pending_Approval/
```

**Status:** Ready for human review

---

### **Rule 5: Wait for Approval**

**DO NOT auto-move to Approved/**

**Human must manually move:**
```
Pending_Approval/ → Approved/
```

**This is the Human-in-the-Loop safety check!**

---

### **Rule 6: Post When Approved**

**When file appears in `Approved/`:**

Run:
```bash
python scripts/linkedin_poster.py --post
```

**After successful post:**
- Move to `Done/`
- Log success
- Update Dashboard

---

## 📊 **Folder Status Meanings**

| Folder | Status | Who Acts |
|--------|--------|----------|
| **Drop/** | 📥 New | Qwen Code detects |
| **Needs_Action/** | 🔍 Processing | Qwen Code analyzes |
| **Plans/** | 📋 Planning | Qwen Code creates plan |
| **Pending_Approval/** | ⏳ Review | **Human reviews** |
| **Approved/** | ✅ Ready | Script posts |
| **Done/** | ✔️ Complete | Archive |

---

## 🎯 **Example Full Flow**

### **User Action:**
```bash
# User drops file
cat > Drop/hackathon_post.md << 'EOF'
# Hackathon Done!

Built an AI Employee!

#AI #Automation
EOF
```

### **Qwen Code Automation:**

**1. Detect & Move:**
```bash
move Drop/hackathon_post.md Needs_Action/
```

**2. Read & Analyze:**
```
Content: Hackathon announcement
Type: LinkedIn post
Sentiment: Positive
Hashtags: #AI, #Automation
```

**3. Create Plan:**
```markdown
# Plans/PLAN_hackathon_post.md

## Objective
Post hackathon completion to LinkedIn

## Enhanced Version
🎉 Hackathon 0 Complete!

Built an AI Employee that:
✅ Processes emails
✅ Posts to LinkedIn
✅ Monitors WhatsApp

#AI #Automation #Hackathon
```

**4. Move for Review:**
```bash
move Needs_Action/hackathon_post.md Pending_Approval/
move Plans/PLAN_hackathon_post.md Pending_Approval/
```

### **Human Review:**

**Opens Obsidian:**
- Reads `Pending_Approval/hackathon_post.md`
- Likes the enhanced version
- **Moves to Approved/**

```bash
move Pending_Approval/hackathon_post.md Approved/
```

### **Script Posts:**

```bash
python scripts/linkedin_poster.py --post
```

**Output:**
```
Browser launched successfully
Found approved post: hackathon_post.md
Posting to LinkedIn...
Successfully on LinkedIn feed
Successfully entered content
[OK] Post button clicked
Moved to Done: hackathon_post.md
```

---

## 🔧 **Implementation for Qwen Code**

### **Watcher Script (Python):**

```python
# drop_folder_watcher.py
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import shutil
from pathlib import Path

class DropFolderHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        
        source = Path(event.src_path)
        if source.suffix == '.md':
            # Move to Needs_Action
            dest = Path('Needs_Action') / source.name
            shutil.move(str(source), str(dest))
            print(f"Moved {source.name} to Needs_Action/")
            
            # Trigger Qwen Code analysis
            analyze_file(dest)

def analyze_file(filepath):
    """Qwen Code reads and analyzes"""
    content = filepath.read_text()
    
    # Identify type
    if 'linkedin' in content.lower():
        create_linkedin_plan(filepath, content)

def create_linkedin_plan(filepath, content):
    """Create action plan"""
    plan_content = f"""
## Objective
Post to LinkedIn

## Analysis
{content[:200]}

## Next Steps
- Review content
- Move to Pending_Approval/
- Wait for approval
"""
    
    plan_file = Path('Plans') / f"PLAN_{filepath.name}"
    plan_file.write_text(plan_content)

# Start watcher
observer = Observer()
observer.schedule(DropFolderHandler(), path='Drop', recursive=False)
observer.start()
```

---

## ✅ **Checklist for Qwen Code**

- [ ] Monitor `Drop/` for new `.md` files
- [ ] Move to `Needs_Action/`
- [ ] Read and analyze content
- [ ] Identify type (LinkedIn, email, task, etc.)
- [ ] Create plan in `Plans/`
- [ ] Move to `Pending_Approval/`
- [ ] **WAIT for human approval**
- [ ] When in `Approved/`, run poster script
- [ ] Move to `Done/` after posting
- [ ] Update Dashboard

---

## 🐛 **Error Handling**

### **If file has no LinkedIn content:**
```
Move to: Needs_Action/Other/
Log: "Not a LinkedIn post"
```

### **If posting fails:**
```
Keep in: Approved/
Log error to: Logs/linkedin_errors.log
Retry: Next run
```

### **If LinkedIn down:**
```
Wait: 5 minutes
Retry: 3 times
Then: Log failure, notify human
```

---

**Last Updated:** 2026-03-25  
**Version:** 8.0 (Complete Qwen Code automation workflow)
