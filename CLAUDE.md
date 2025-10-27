# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is a centralized error tracking system designed to capture and learn from errors, bugs, and crashes across all your projects. The system enables you to never solve the same problem twice by maintaining a searchable knowledge base of errors and their verified fixes.

## Database Structure

**Location:** `/Users/hossamhassan/StudioProjects/.project-knowledge/errors.db`

Core SQLite database with FTS5 full-text search capabilities:

- **projects** - Multi-project support
- **errors** - Error records with rich metadata (type, category, severity, status, environment details)
- **fixes** - Solutions with verification status, before/after code, and dependency changes
- **tags** - Flexible categorization via many-to-many relationship
- **search_patterns** - Regex patterns for error matching
- **errors_fts** - Full-text search index (FTS5) for fast searching

Schema is defined in `schema.sql` with automatic timestamp updates and FTS index synchronization via triggers.

## Common Commands

### CLI Operations

```bash
# Navigate to project directory
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Search for errors
python3 error_tracker.py search "keyword"
python3 error_tracker.py similar "error message"

# List errors
python3 error_tracker.py list                    # All errors
python3 error_tracker.py list Systems           # By project
python3 error_tracker.py list Systems fixed     # By status

# Show error details with fixes
python3 error_tracker.py show <error_id>

# Get statistics
python3 error_tracker.py stats
python3 error_tracker.py stats Systems
```

### Direct Database Access

```bash
sqlite3 /Users/hossamhassan/StudioProjects/.project-knowledge/errors.db

# Useful queries
SELECT error_type, COUNT(*) FROM errors GROUP BY error_type;
SELECT * FROM errors WHERE status = 'open';
```

### Docker API (Optional)

```bash
# Start API server
cd docker && docker-compose up -d

# Access API documentation
open http://localhost:8080/docs

# Query endpoints
curl http://localhost:8080/api/stats
curl http://localhost:8080/api/errors/search?query=navigation
```

### Testing

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
pytest
```

## Architecture

### Core Components

1. **error_tracker.py** (15KB) - Main library and CLI
   - `ErrorTracker` class with context manager support
   - Methods: `add_error()`, `add_fix()`, `find_similar_errors()`, `search_errors()`
   - Full SQLite abstraction with prepared statements

2. **mcp/server.py** - Model Context Protocol server for Claude Code integration
   - Exposes 7 tools for automated error tracking
   - JSON-RPC over stdin/stdout
   - See MCP Integration section below

3. **docker/api_server.py** - FastAPI REST API (optional)
   - RESTful endpoints for remote access
   - Swagger documentation at `/docs`

4. **populate_initial_errors.py** - Initial data seeding script
   - Demonstrates proper error/fix documentation pattern

### Error Classification

**Error Types:** build, runtime, dependency, configuration, navigation, ui, network, database

**Fix Types:** code_change, dependency_update, configuration, workaround, refactoring

**Severity Levels:** low, medium, high, critical

**Status Values:** open, investigating, fixed, verified, closed

## MCP Integration

When this repository is configured as an MCP server in Claude Code, the following tools become available:

- `mcp__error_tracker__search_errors` - Full-text search
- `mcp__error_tracker__find_similar_errors` - Pattern matching for similar errors
- `mcp__error_tracker__get_error_details` - Get error with all fixes
- `mcp__error_tracker__add_error` - Document new errors
- `mcp__error_tracker__add_fix` - Document solutions
- `mcp__error_tracker__get_project_stats` - Statistics
- `mcp__error_tracker__list_errors` - List with filters

See `mcp/README.md` for configuration instructions.

## Workflow for Claude Code

### When Encountering an Error

1. **FIRST: Search for similar errors**
   ```python
   with ErrorTracker() as tracker:
       similar = tracker.find_similar_errors(
           error_message="<error text>",
           error_type="build",
           project_name="Systems"
       )
   ```

2. **If found:** Review fixes and apply the verified solution
   ```python
   error_with_fixes = tracker.get_error_with_fixes(similar[0]['id'])
   # Apply the fix that has worked=True
   ```

3. **If new:** Document the error immediately
   ```python
   error_id = tracker.add_error(
       project_name="ProjectName",
       error_type="build",  # or runtime, dependency, etc.
       category="gradle",   # specific category
       title="Short descriptive title",
       description="Detailed context",
       error_message="The actual error message",
       stack_trace="Full stack trace if available",
       file_path="path/to/file.kt",
       line_number=42,
       severity="high",
       tags=["gradle", "dependency"]
   )
   ```

4. **After finding solution:** Document the fix
   ```python
   fix_id = tracker.add_fix(
       error_id=error_id,
       description="Clear description of what was done",
       fix_type="dependency_update",
       files_modified=["app/build.gradle.kts"],
       code_before="old code",
       code_after="new code",
       dependencies_changed={
           "androidx.core:core-ktx": {"from": "1.13.0", "to": "1.12.0"}
       },
       tested=True,
       verified=True,
       worked=True
   )
   ```

### Best Practices for Documentation

1. **Be Specific** - Include exact error messages, file paths, line numbers
2. **Add Context** - Environment details (Gradle version, Java version, OS)
3. **Complete Fixes** - Include before/after code, modified files, dependency changes
4. **Verify Status** - Only mark `worked=True` after confirming the fix resolves the issue
5. **Use Tags** - Add relevant tags for easier future searches
6. **Add Search Patterns** - For errors that might appear with different wording

## Project-Specific Patterns

### Systems Project

The database currently contains 3 documented errors from the Systems Android project:

1. Navigation Issue - Empty NavHost implementation
2. Java Version Mismatch - AGP requiring Java 17+
3. Hilt Dependency - Wrong Maven group

These serve as examples of proper error/fix documentation structure.

## GitHub Integration

- `.github/workflows/backup.yml` - Weekly automated database backups
- `.github/workflows/validate.yml` - Database integrity validation on push
- Backups stored in `backups/` directory with timestamps

## Important Notes

- This is a **singleton knowledge base** - one database for ALL projects
- Database uses SQLite with proper transaction handling
- Full-text search is indexed automatically via triggers
- All timestamps are UTC
- The database file (`errors.db`) should be backed up regularly
- When used as a git submodule, it should be at `.project-knowledge/` in parent projects

## File Organization

```
.
├── errors.db                    # SQLite database (the core asset)
├── schema.sql                   # Schema documentation
├── error_tracker.py             # Python library and CLI
├── populate_initial_errors.py   # Initial data script
├── requirements.txt             # Python dependencies
├── mcp/
│   ├── server.py               # MCP server implementation
│   └── README.md               # MCP setup guide
├── docker/
│   ├── Dockerfile              # API server container
│   ├── api_server.py           # FastAPI implementation
│   └── docker-compose.yml      # Orchestration config
└── .github/
    └── workflows/              # CI/CD automation
        ├── backup.yml          # Weekly backups
        └── validate.yml        # Integrity checks
```

## Dependencies

Python 3.7+ with built-in `sqlite3` module for CLI.

Optional dependencies (see `requirements.txt`):
- FastAPI, uvicorn, pydantic - For REST API server
- pytest, pytest-cov - For testing

## Success Metrics

The database currently tracks:
- 3 errors (all fixed)
- 1 project (Systems)
- 100% fix success rate

Goal: Build a comprehensive knowledge base that reduces debugging time by 50%+ through fix reuse.
