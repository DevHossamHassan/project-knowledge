# MCP Server for Error Tracking

This MCP (Model Context Protocol) server allows Claude Code to directly interact with the error tracking database.

## 🎯 What It Does

The MCP server provides these tools to Claude Code:

1. **search_errors** - Full-text search across all errors
2. **find_similar_errors** - Find errors similar to current one
3. **get_error_details** - Get detailed error info with fixes
4. **add_error** - Document new errors
5. **add_fix** - Document solutions
6. **get_project_stats** - Get error statistics
7. **list_errors** - List and filter errors

## 🚀 Setup

### Step 1: Add to Claude Code Configuration

Add this to your Claude Code MCP configuration file:

**Location:** `~/.config/claude-code/mcp_config.json` (or similar)

```json
{
  "mcpServers": {
    "error-tracker": {
      "command": "python3",
      "args": [
        "/Users/hossamhassan/StudioProjects/.project-knowledge/mcp/server.py"
      ],
      "env": {
        "DB_PATH": "/Users/hossamhassan/StudioProjects/.project-knowledge/errors.db"
      }
    }
  }
}
```

### Step 2: Restart Claude Code

The MCP server will be available in your next session.

## 📖 Usage Examples

### From Claude Code

Once configured, Claude will automatically have access to these tools:

```python
# Claude can now do things like:

# Search for similar errors before investigating
mcp__error_tracker__find_similar_errors({
    "error_message": "Could not find dependency",
    "project_name": "Systems"
})

# Get details of a specific error
mcp__error_tracker__get_error_details({
    "error_id": 2
})

# Add a new error while fixing it
mcp__error_tracker__add_error({
    "project_name": "Systems",
    "error_type": "build",
    "title": "Gradle sync failed",
    "error_message": "...",
    "tags": ["gradle", "sync"]
})

# Document the fix
mcp__error_tracker__add_fix({
    "error_id": 4,
    "description": "Updated Gradle version to 8.4",
    "tested": True,
    "verified": True,
    "worked": True
})
```

## 🧪 Testing the Server

Test the MCP server manually:

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Test search
echo '{"method": "search_errors", "params": {"query": "navigation"}}' | python3 mcp/server.py

# Test find similar
echo '{"method": "find_similar_errors", "params": {"error_message": "Java", "project_name": "Systems"}}' | python3 mcp/server.py

# Test stats
echo '{"method": "get_project_stats", "params": {"project_name": "Systems"}}' | python3 mcp/server.py
```

## 🔧 Tool Specifications

### search_errors

**Parameters:**
- `query` (required): Search query
- `project_name` (optional): Limit to specific project

**Returns:** List of matching errors

### find_similar_errors

**Parameters:**
- `error_message` (optional): Error message to match
- `error_type` (optional): Type of error
- `project_name` (optional): Limit to specific project

**Returns:** List of similar errors (only fixed/verified ones)

### get_error_details

**Parameters:**
- `error_id` (required): Error ID

**Returns:** Complete error details with all fixes

### add_error

**Parameters:**
- `project_name` (required): Project name
- `error_type` (required): Error type (build, runtime, etc.)
- `title` (required): Short description
- `error_message` (optional): The actual error
- `description` (optional): Detailed description
- `file_path` (optional): File where error occurred
- `line_number` (optional): Line number
- `severity` (optional): low, medium, high, critical
- `tags` (optional): List of tags

**Returns:** Created error ID

### add_fix

**Parameters:**
- `error_id` (required): Error to fix
- `description` (required): What was done
- `fix_type` (optional): Type of fix
- `files_modified` (optional): List of changed files
- `code_before` (optional): Code before fix
- `code_after` (optional): Code after fix
- `tested` (optional): Whether tested
- `verified` (optional): Whether verified
- `worked` (optional): Whether it worked

**Returns:** Created fix ID

### get_project_stats

**Parameters:**
- `project_name` (optional): Specific project or all

**Returns:** Statistics object

### list_errors

**Parameters:**
- `project_name` (optional): Filter by project
- `status` (optional): Filter by status
- `error_type` (optional): Filter by type
- `limit` (optional): Max results (default 50)

**Returns:** List of errors

## 🎯 Workflow Integration

### Recommended Usage in Claude Code

When Claude encounters an error:

1. **First:** Auto-search for similar errors
   ```python
   similar = mcp__error_tracker__find_similar_errors({
       "error_message": error_text,
       "project_name": current_project
   })
   ```

2. **If found:** Show fixes to user and apply
   ```python
   details = mcp__error_tracker__get_error_details({
       "error_id": similar[0]['id']
   })
   # Show fixes and apply
   ```

3. **If new:** Document while fixing
   ```python
   error_id = mcp__error_tracker__add_error({
       "project_name": current_project,
       "error_type": "build",
       "title": "...",
       "error_message": error_text
   })

   # After fixing...
   mcp__error_tracker__add_fix({
       "error_id": error_id,
       "description": "...",
       "tested": True,
       "verified": True
   })
   ```

## 🔐 Security

- Database path is configured via environment variable
- Server runs locally, no network exposure
- Only accessible to Claude Code on your machine

## 🐛 Troubleshooting

### Server not responding
```bash
# Check if server runs manually
echo '{"method": "get_project_stats"}' | python3 mcp/server.py
```

### Database not found
```bash
# Verify DB path
ls -l /Users/hossamhassan/StudioProjects/.project-knowledge/errors.db
```

### Python errors
```bash
# Check dependencies
cd /Users/hossamhassan/StudioProjects/.project-knowledge
python3 -c "from error_tracker import ErrorTracker; print('OK')"
```

## 📝 Notes

- The server uses JSON-RPC over stdin/stdout
- All operations are synchronous
- Database is SQLite, so concurrent access is handled automatically
- Server is stateless (no session management needed)

---

**Created:** 2025-10-27
**Last Updated:** 2025-10-27
