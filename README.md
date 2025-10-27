# Project Knowledge Base - Error Tracking System

This directory contains a smart, scalable error tracking database designed to capture and learn from errors, bugs, and crashes across all your projects.

## 📁 Files

- **`errors.db`** - SQLite database containing all errors and fixes
- **`schema.sql`** - Database schema definition (for reference)
- **`error_tracker.py`** - Python library and CLI tool for managing errors
- **`populate_initial_errors.py`** - Initial data population script

## 🎯 Purpose

This system helps you:
1. **Learn from past mistakes** - Never solve the same problem twice
2. **Find solutions faster** - Search for similar errors and their fixes
3. **Track patterns** - Identify recurring issues across projects
4. **Build knowledge** - Accumulate debugging wisdom over time
5. **Scale across projects** - One database for all your work

## 🗃️ Database Structure

### Core Tables

- **`projects`** - All your projects
- **`errors`** - Errors, bugs, and crashes encountered
- **`fixes`** - Solutions applied to errors
- **`tags`** - Flexible categorization system
- **`search_patterns`** - Quick lookup patterns for common errors

### Key Features

- **Full-text search** - Fast searching across error messages and descriptions
- **Pattern matching** - Find similar errors automatically
- **Multi-project support** - Track errors across all projects
- **Rich metadata** - Environment details, file paths, line numbers, etc.
- **Fix verification** - Track which solutions actually worked

## 🚀 Quick Start

### Using the CLI

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# List all errors
python3 error_tracker.py list

# List errors for a specific project
python3 error_tracker.py list Systems

# List only fixed errors
python3 error_tracker.py list Systems fixed

# Search for errors
python3 error_tracker.py search "navigation"
python3 error_tracker.py search "gradle" Systems

# Find similar errors
python3 error_tracker.py similar "Could not find"

# Show error details with fixes
python3 error_tracker.py show 1

# Get statistics
python3 error_tracker.py stats
python3 error_tracker.py stats Systems
```

### Using the Python Library

```python
from error_tracker import ErrorTracker

with ErrorTracker() as tracker:
    # Add a new error
    error_id = tracker.add_error(
        project_name="MyProject",
        error_type="build",
        category="gradle",
        title="Dependency resolution failed",
        description="Could not resolve androidx.core:core-ktx:1.13.0",
        error_message="Could not find androidx.core:core-ktx:1.13.0",
        file_path="app/build.gradle.kts",
        severity="high",
        tags=["dependency", "gradle"]
    )

    # Add a fix
    fix_id = tracker.add_fix(
        error_id=error_id,
        description="Updated to available version 1.12.0",
        fix_type="dependency_update",
        files_modified=["app/build.gradle.kts"],
        dependencies_changed={
            "androidx.core:core-ktx": {"from": "1.13.0", "to": "1.12.0"}
        },
        tested=True,
        verified=True,
        worked=True
    )

    # Search for similar errors before investigating
    similar = tracker.find_similar_errors(
        error_message="Could not find",
        error_type="build"
    )

    for err in similar:
        print(f"Found: {err['title']}")
        # Check the fixes for this error
        full_error = tracker.get_error_with_fixes(err['id'])
        for fix in full_error['fixes']:
            print(f"  Fix: {fix['description']}")
```

## 🔄 Recommended Workflow

### When You Encounter an Error

1. **Search first** - Check if this error was solved before:
   ```bash
   python3 error_tracker.py similar "error message here"
   ```

2. **If found** - Review the fixes and apply them:
   ```bash
   python3 error_tracker.py show <error_id>
   ```

3. **If not found** - Add it as you work on it:
   ```python
   error_id = tracker.add_error(
       project_name="CurrentProject",
       error_type="build",  # or runtime, dependency, configuration, etc.
       title="Short description",
       description="Detailed description",
       error_message="The actual error message",
       # ... other details
   )
   ```

4. **When you find a fix** - Document it:
   ```python
   tracker.add_fix(
       error_id=error_id,
       description="What you did to fix it",
       fix_type="code_change",  # or dependency_update, configuration, etc.
       files_modified=["path/to/file.kt"],
       code_before="old code",
       code_after="new code",
       tested=True
   )
   ```

5. **After testing** - Verify it works:
   ```python
   tracker.mark_fix_verified(fix_id, worked=True)
   ```

### For Claude Code Instances

When I (Claude) encounter an error, I should:

1. **First**: Search the database for similar errors
2. **Then**: If found, apply known fixes
3. **Finally**: Document new errors and fixes for future reference

## 📊 Error Categories

### Error Types
- **`build`** - Compilation and build errors
- **`runtime`** - Runtime exceptions and crashes
- **`dependency`** - Dependency resolution issues
- **`configuration`** - Configuration problems
- **`navigation`** - Navigation-related issues
- **`ui`** - UI rendering problems
- **`network`** - API and network errors
- **`database`** - Database and persistence errors

### Fix Types
- **`code_change`** - Changed source code
- **`dependency_update`** - Updated dependencies
- **`configuration`** - Modified configuration files
- **`workaround`** - Temporary workaround
- **`refactoring`** - Code refactoring

### Severity Levels
- **`low`** - Minor issues, cosmetic
- **`medium`** - Standard bugs
- **`high`** - Breaks functionality
- **`critical`** - Blocks development/production

## 🔍 Advanced Queries

### Direct SQL Queries

```bash
# Open the database
sqlite3 /Users/hossamhassan/StudioProjects/.project-knowledge/errors.db

# Example queries:
.mode column
.headers on

-- Errors by type
SELECT error_type, COUNT(*) as count
FROM errors
GROUP BY error_type
ORDER BY count DESC;

-- Most common fixes
SELECT fix_type, COUNT(*) as count
FROM fixes
WHERE worked = 1
GROUP BY fix_type;

-- Recent errors
SELECT e.id, e.title, e.status, p.name as project
FROM errors e
JOIN projects p ON e.project_id = p.id
ORDER BY e.created_at DESC
LIMIT 10;
```

## 🌟 Best Practices

1. **Be specific** - Good titles and descriptions help future searches
2. **Add tags** - Make errors easier to categorize and find
3. **Include context** - File paths, line numbers, environment details
4. **Document fixes thoroughly** - Include before/after code
5. **Verify fixes** - Mark as verified only after testing
6. **Add search patterns** - For errors that might appear with different messages
7. **Regular cleanup** - Review and close outdated errors

## 📈 Scaling to Multiple Projects

The database is designed to scale:

```python
# Track errors across multiple projects
tracker.add_project("Project1", "/path/to/project1")
tracker.add_project("Project2", "/path/to/project2")

# Search across all projects
all_gradle_errors = tracker.find_similar_errors(
    error_type="build",
    error_message="gradle"
)

# Or limit to one project
project_errors = tracker.find_similar_errors(
    error_type="build",
    project_name="Project1"
)
```

## 🔧 Maintenance

### Backup
```bash
cp errors.db errors_backup_$(date +%Y%m%d).db
```

### View Statistics
```bash
python3 error_tracker.py stats
```

### Export Data
```bash
sqlite3 errors.db .dump > errors_export.sql
```

## 📝 Example: Current Database Contents

As of initialization, the database contains 3 fixed errors from the Systems project:

1. **Navigation Issue** - Empty NavHost implementation
2. **Java Version Mismatch** - AGP requiring Java 17+
3. **Hilt Dependency Issue** - Wrong dependency group

All include detailed fixes and have been verified as working.

## 🚀 Future Enhancements

Potential additions:
- Web interface for browsing errors
- Integration with CI/CD pipelines
- Automatic error detection from logs
- ML-based similar error suggestions
- Export to shared team database
- Integration with issue trackers (JIRA, GitHub Issues)

## 📞 Usage in CI/CD

You can query the database in scripts:

```bash
#!/bin/bash
# Check if error is known before investigating
ERROR_MSG="$1"
SIMILAR=$(python3 error_tracker.py similar "$ERROR_MSG")

if [ -n "$SIMILAR" ]; then
    echo "Known error found! Check database for fixes."
    exit 1
fi
```

---

**Location**: `/Users/hossamhassan/StudioProjects/.project-knowledge/`

**Database**: `errors.db`

**Last Updated**: 2025-10-27
