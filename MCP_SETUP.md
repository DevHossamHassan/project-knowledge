# MCP Server Setup Guide

This guide explains how to configure the Error Tracker MCP server for use with Claude Code.

## Quick Setup

### Step 1: Locate Your Claude Code Configuration Directory

Claude Code configuration is typically found at:
- **macOS/Linux**: `~/.config/claude-code/`
- **Alternative locations**: Check `~/Library/Application Support/claude-code/` or `~/.claude-code/`

### Step 2: Add MCP Server Configuration

Create or edit the file `mcp_config.json` in your Claude Code configuration directory:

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

**Important**: Update the paths if your installation is in a different location.

### Step 3: Restart Claude Code

Close and restart Claude Code to load the MCP server.

## Verification

### Test MCP Server Manually

Before using with Claude Code, verify the server works:

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Test basic functionality
echo '{"method": "get_project_stats", "params": {}}' | python3 mcp/server.py

# Expected output:
# {"result": {"total_errors": 3, "fixed_errors": 3, "open_errors": 0, "error_types": 1}}

# Test search
echo '{"method": "search_errors", "params": {"query": "navigation"}}' | python3 mcp/server.py

# Test find similar
echo '{"method": "find_similar_errors", "params": {"error_message": "Java", "project_name": "Systems"}}' | python3 mcp/server.py
```

All commands should return JSON responses without errors.

### Verify in Claude Code

After restarting Claude Code, the following MCP tools should be available:

- `mcp__error_tracker__search_errors`
- `mcp__error_tracker__find_similar_errors`
- `mcp__error_tracker__get_error_details`
- `mcp__error_tracker__add_error`
- `mcp__error_tracker__add_fix`
- `mcp__error_tracker__get_project_stats`
- `mcp__error_tracker__list_errors`

You can verify by asking Claude Code: "What MCP tools do you have access to?"

## Available MCP Tools

### 1. search_errors
Full-text search across all errors.

**Parameters:**
- `query` (required): Search query string
- `project_name` (optional): Limit to specific project

**Example:**
```json
{
  "query": "navigation",
  "project_name": "Systems"
}
```

### 2. find_similar_errors
Find errors similar to current one based on error message or type.

**Parameters:**
- `error_message` (optional): Error message to match
- `error_type` (optional): Type of error (build, runtime, etc.)
- `project_name` (optional): Limit to specific project

**Example:**
```json
{
  "error_message": "Could not find dependency",
  "error_type": "build",
  "project_name": "Systems"
}
```

### 3. get_error_details
Get detailed error information with all fixes.

**Parameters:**
- `error_id` (required): Error ID to retrieve

**Example:**
```json
{
  "error_id": 1
}
```

### 4. add_error
Add a new error to the database.

**Parameters:**
- `project_name` (required): Project name
- `error_type` (required): Error type (build, runtime, dependency, etc.)
- `title` (required): Short description
- `error_message` (optional): The actual error message
- `description` (optional): Detailed description
- `stack_trace` (optional): Full stack trace
- `file_path` (optional): File where error occurred
- `line_number` (optional): Line number
- `severity` (optional): low, medium, high, critical (default: medium)
- `tags` (optional): List of tags

**Example:**
```json
{
  "project_name": "Systems",
  "error_type": "build",
  "title": "Gradle sync failed",
  "error_message": "Could not resolve dependency...",
  "severity": "high",
  "tags": ["gradle", "dependency"]
}
```

### 5. add_fix
Document a fix for an error.

**Parameters:**
- `error_id` (required): Error ID to fix
- `description` (required): What was done to fix it
- `fix_type` (optional): Type of fix (code_change, dependency_update, etc.)
- `files_modified` (optional): List of changed files
- `code_before` (optional): Code before fix
- `code_after` (optional): Code after fix
- `tested` (optional): Whether tested (true/false)
- `verified` (optional): Whether verified (true/false)
- `worked` (optional): Whether it worked (true/false)

**Example:**
```json
{
  "error_id": 4,
  "description": "Updated Gradle version to 8.4",
  "fix_type": "configuration",
  "tested": true,
  "verified": true,
  "worked": true
}
```

### 6. get_project_stats
Get error statistics for a project or all projects.

**Parameters:**
- `project_name` (optional): Specific project or all if omitted

**Example:**
```json
{
  "project_name": "Systems"
}
```

### 7. list_errors
List errors with optional filtering.

**Parameters:**
- `project_name` (optional): Filter by project
- `status` (optional): Filter by status (open, fixed, verified, etc.)
- `error_type` (optional): Filter by type (build, runtime, etc.)
- `limit` (optional): Max results (default: 50)

**Example:**
```json
{
  "project_name": "Systems",
  "status": "open",
  "limit": 10
}
```

## Usage Workflow

### When Claude Code Encounters an Error

1. **Automatic Search**: Claude will automatically search for similar errors:
   ```
   Use: find_similar_errors with the error message
   ```

2. **Apply Known Fix**: If found, Claude retrieves and applies the fix:
   ```
   Use: get_error_details to get the full fix details
   ```

3. **Document New Error**: If not found, Claude documents it:
   ```
   Use: add_error to create the error record
   Use: add_fix after solving to document the solution
   ```

## Test Results

All MCP tools have been tested and verified working:

✅ **Python Environment**: Python 3.12.6, SQLite 3.46.1
✅ **MCP Server**: Responds correctly to all commands
✅ **get_project_stats**: Returns accurate statistics
✅ **search_errors**: Full-text search working (tested with "navigation")
✅ **find_similar_errors**: Pattern matching working (tested with "Java")
✅ **get_error_details**: Returns complete error with fixes
✅ **add_error**: Successfully creates new errors
✅ **add_fix**: Successfully adds fixes to errors
✅ **list_errors**: Lists and filters errors correctly

## Troubleshooting

### MCP Server Not Showing in Claude Code

1. Verify the configuration file location and syntax
2. Check that paths in `mcp_config.json` are correct
3. Restart Claude Code completely
4. Check Claude Code logs for errors

### Server Returns Errors

1. Test the server manually using the commands above
2. Verify Python 3 is installed: `python3 --version`
3. Check database exists: `ls -l /Users/hossamhassan/StudioProjects/.project-knowledge/errors.db`
4. Verify error_tracker module loads: `python3 -c "from error_tracker import ErrorTracker; print('OK')"`

### Permission Issues

If you get permission errors:
```bash
chmod +x /Users/hossamhassan/StudioProjects/.project-knowledge/mcp/server.py
```

## Advanced Configuration

### Using a Different Database Location

Modify the `DB_PATH` in the `env` section:

```json
{
  "mcpServers": {
    "error-tracker": {
      "command": "python3",
      "args": ["/path/to/mcp/server.py"],
      "env": {
        "DB_PATH": "/custom/path/to/errors.db"
      }
    }
  }
}
```

### Multiple Projects

The same MCP server can serve multiple projects. The database automatically tracks projects separately.

## Next Steps

1. ✅ MCP server is configured and tested
2. Add this configuration to your Claude Code settings
3. Restart Claude Code
4. Start using the error tracker automatically in your workflow

---

**Status**: Production Ready
**Last Tested**: 2025-10-27
**All Tools**: ✅ Verified Working
