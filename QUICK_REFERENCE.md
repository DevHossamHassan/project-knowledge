# Error Tracker - Quick Reference Card

## 📍 Location
```
/Users/hossamhassan/StudioProjects/.project-knowledge/
```

## ⚡ Quick Commands

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Search for similar errors BEFORE investigating
python3 error_tracker.py similar "your error message"

# List all errors in current project
python3 error_tracker.py list Systems

# Show error details with fix
python3 error_tracker.py show <id>

# Get statistics
python3 error_tracker.py stats Systems
```

## 🔍 When You Hit an Error

### Step 1: Search First
```bash
python3 error_tracker.py similar "Could not find dependency"
```
If found → Apply the fix from the database
If not found → Continue to Step 2

### Step 2: Add to Database While Fixing
```python
from error_tracker import ErrorTracker

with ErrorTracker() as tracker:
    # Add the error
    error_id = tracker.add_error(
        project_name="Systems",
        error_type="build",           # build, runtime, dependency, etc.
        category="gradle",             # More specific category
        title="Short description",
        error_message="The actual error text",
        description="What happened",
        file_path="path/to/file.kt",
        line_number=42,
        severity="high",               # low, medium, high, critical
        tags=["gradle", "dependency"]
    )
```

### Step 3: Document the Fix
```python
    # After you fix it
    fix_id = tracker.add_fix(
        error_id=error_id,
        description="What you did to fix it",
        fix_type="code_change",        # or dependency_update, configuration
        files_modified=["file1.kt", "file2.gradle"],
        code_before="old code",
        code_after="new code",
        tested=True,
        verified=True,
        worked=True
    )
```

## 📋 Common Error Types

| Type | Use For |
|------|---------|
| `build` | Compilation, Gradle build errors |
| `runtime` | App crashes, exceptions |
| `dependency` | Dependency resolution |
| `configuration` | Config file issues |
| `navigation` | Navigation problems |
| `ui` | UI rendering issues |

## 🏷️ Useful Tags

```python
tags=["gradle", "kotlin", "android", "compose", "hilt",
      "navigation", "room", "retrofit", "dependency"]
```

## 💡 Pro Tips

1. **Always search first** - Someone (maybe you!) might have solved this before
2. **Add patterns** - Help future searches find this error
   ```python
   tracker.add_search_pattern(error_id, "Could not find.*", "error_message")
   ```
3. **Be detailed** - Future you will thank present you
4. **Verify fixes** - Only mark as verified after testing

## 🔗 Integration with Claude

When Claude encounters an error:
1. First search the database: `tracker.find_similar_errors(error_message="...")`
2. If found, apply known fix
3. If new, add to database with fix
4. This builds institutional knowledge!

## 📊 Database Schema Quick Reference

```
projects (id, name, path)
    ↓
errors (id, project_id, error_type, title, error_message, ...)
    ↓
fixes (id, error_id, description, code_before, code_after, ...)
    ↓
tags (via error_tags junction table)
search_patterns (for quick lookups)
```

## 🛠️ Maintenance

```bash
# Backup
cp errors.db "errors_backup_$(date +%Y%m%d).db"

# View in SQLite
sqlite3 errors.db
```

## 📖 Full Documentation

See `README.md` for complete documentation.

---

**Remember**: This database learns with you. The more you use it, the more valuable it becomes!
