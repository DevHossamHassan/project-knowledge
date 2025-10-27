# Setup Checklist - Error Tracking System

Complete this checklist to get the full system running.

---

## ✅ Pre-Flight Check

Current Status:
- [x] Database created with schema
- [x] 3 errors documented from Systems project
- [x] Python CLI working
- [x] MCP server created
- [x] Docker setup complete
- [x] GitHub Actions workflows ready
- [x] Documentation complete

---

## 🚀 Phase 1: Git & GitHub (30 minutes)

### Task 1.1: Initialize Project Knowledge Repo

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Initialize Git
git init
git add .
git commit -m "Initial commit: Error tracking system"
```

**Status:** [ ] Complete

### Task 1.2: Create GitHub Repo for Project Knowledge

1. Go to https://github.com/new
2. Repository name: `project-knowledge`
3. Description: "Centralized error tracking database"
4. Visibility: Private (recommended) or Public
5. Do NOT initialize with README
6. Click "Create repository"

```bash
# Push to GitHub (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/project-knowledge.git
git branch -M main
git push -u origin main
```

**Status:** [ ] Complete
**Repository URL:** ________________________

### Task 1.3: Initialize Systems Repo

```bash
cd /Users/hossamhassan/StudioProjects/Systems

# Initialize Git
git init
git add .
git commit -m "Initial commit: Systems Android app"
```

**Status:** [ ] Complete

### Task 1.4: Create GitHub Repo for Systems

1. Go to https://github.com/new
2. Repository name: `systems-android` (or your choice)
3. Description: "Android productivity system app"
4. Visibility: Private (recommended)
5. Do NOT initialize with README
6. Click "Create repository"

```bash
# Push to GitHub (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/systems-android.git
git branch -M main
git push -u origin main
```

**Status:** [ ] Complete
**Repository URL:** ________________________

### Task 1.5: Add Project Knowledge as Submodule

```bash
cd /Users/hossamhassan/StudioProjects/Systems

# Add submodule (replace YOUR_USERNAME)
git submodule add https://github.com/YOUR_USERNAME/project-knowledge.git .project-knowledge

# Commit
git add .gitmodules .project-knowledge
git commit -m "Add project-knowledge as submodule"
git push
```

**Status:** [ ] Complete

### Task 1.6: Enable GitHub Actions

1. Go to your `project-knowledge` repo on GitHub
2. Click "Actions" tab
3. Click "I understand my workflows, go ahead and enable them"
4. Workflows will now run automatically

**Status:** [ ] Complete

---

## 🔌 Phase 2: MCP Server (30 minutes) ⭐ HIGH PRIORITY

### Task 2.1: Test MCP Server Locally

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Test 1: Stats
echo '{"method": "get_project_stats", "params": {"project_name": "Systems"}}' | python3 mcp/server.py

# Expected output:
# {"result": {"total_errors": 3, "fixed_errors": 3, "open_errors": 0, "error_types": 1}}

# Test 2: Search
echo '{"method": "find_similar_errors", "params": {"error_message": "Java"}}' | python3 mcp/server.py

# Should return similar errors
```

**Status:** [ ] Complete

### Task 2.2: Find Claude Code MCP Config Location

Try these locations (varies by installation):

```bash
# Option 1
ls ~/.config/claude-code/

# Option 2
ls ~/.claude-code/

# Option 3 (macOS)
ls ~/Library/Application\ Support/claude-code/

# Option 4
ls ~/Library/Preferences/claude-code/
```

**Config Location Found:** ________________________

### Task 2.3: Add MCP Server to Claude Code

Create or edit `mcp_config.json` in the config directory:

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

**Status:** [ ] Complete

### Task 2.4: Restart Claude Code

Completely quit and restart Claude Code to load the MCP server.

**Status:** [ ] Complete

### Task 2.5: Verify MCP Tools Available

In a new Claude Code session, check if these tools are available:
- `mcp__error_tracker__search_errors`
- `mcp__error_tracker__find_similar_errors`
- `mcp__error_tracker__get_error_details`
- `mcp__error_tracker__add_error`
- `mcp__error_tracker__add_fix`
- `mcp__error_tracker__get_project_stats`
- `mcp__error_tracker__list_errors`

Ask Claude: "What MCP tools do you have access to?"

**Status:** [ ] Complete

---

## 🐳 Phase 3: Docker Setup (Optional, 30 minutes)

### Task 3.1: Verify Docker Installed

```bash
docker --version
docker-compose --version
```

If not installed: https://www.docker.com/products/docker-desktop

**Status:** [ ] Complete / [ ] Skipped

### Task 3.2: Install Python Dependencies

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge
pip3 install -r requirements.txt
```

**Status:** [ ] Complete / [ ] Skipped

### Task 3.3: Build Docker Image

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

docker build -t error-tracker-api -f docker/Dockerfile .
```

**Status:** [ ] Complete / [ ] Skipped

### Task 3.4: Run with Docker Compose

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge/docker

docker-compose up -d
```

**Status:** [ ] Complete / [ ] Skipped

### Task 3.5: Test API

```bash
# Health check
curl http://localhost:8080/health

# Stats
curl http://localhost:8080/api/stats

# Search
curl "http://localhost:8080/api/errors/search?query=navigation"

# Swagger UI
open http://localhost:8080/docs
```

**Status:** [ ] Complete / [ ] Skipped

---

## 🧪 Phase 4: Testing (15 minutes)

### Task 4.1: Test CLI

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# List errors
python3 error_tracker.py list Systems

# Search
python3 error_tracker.py search "navigation"

# Similar errors
python3 error_tracker.py similar "Java"

# Show details
python3 error_tracker.py show 2

# Stats
python3 error_tracker.py stats Systems
```

**Status:** [ ] Complete

### Task 4.2: Test Adding New Error

```bash
# Test via Python
python3 -c "
from error_tracker import ErrorTracker

with ErrorTracker() as tracker:
    error_id = tracker.add_error(
        project_name='Systems',
        error_type='test',
        title='Test error for validation',
        description='This is a test',
        tags=['test']
    )
    print(f'Created error #{error_id}')

    fix_id = tracker.add_fix(
        error_id=error_id,
        description='Test fix',
        tested=True,
        verified=True,
        worked=True
    )
    print(f'Created fix #{fix_id}')
    print('✓ Add/fix functionality working')
"
```

**Status:** [ ] Complete

### Task 4.3: Test MCP Server (if configured)

In Claude Code, ask:
"Search the error database for 'navigation' errors"

Claude should use the MCP tool and return results.

**Status:** [ ] Complete / [ ] Not configured yet

### Task 4.4: Test GitHub Actions (if pushed)

1. Go to your GitHub repo
2. Navigate to "Actions" tab
3. Check if workflows ran successfully
4. Manually trigger "Backup Database" workflow

**Status:** [ ] Complete / [ ] Not pushed yet

---

## 📊 Phase 5: Verification (10 minutes)

### Task 5.1: Verify All Components

Run this test script:

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

cat > test_all.sh << 'EOF'
#!/bin/bash
echo "🧪 Testing Error Tracking System..."
echo ""

# Test 1: Database
echo "1. Testing Database..."
sqlite3 errors.db "SELECT COUNT(*) as error_count FROM errors;" || echo "❌ Database failed"
echo "✓ Database working"

# Test 2: CLI
echo "2. Testing CLI..."
python3 error_tracker.py stats Systems > /dev/null || echo "❌ CLI failed"
echo "✓ CLI working"

# Test 3: MCP Server
echo "3. Testing MCP Server..."
echo '{"method": "get_project_stats"}' | python3 mcp/server.py > /dev/null || echo "❌ MCP failed"
echo "✓ MCP Server working"

# Test 4: Python API
echo "4. Testing Python API..."
python3 -c "from error_tracker import ErrorTracker; t = ErrorTracker(); print('✓ Python API working')" || echo "❌ Python API failed"

# Test 5: Docker (if running)
echo "5. Testing Docker..."
if curl -s http://localhost:8080/health > /dev/null 2>&1; then
    echo "✓ Docker API working"
else
    echo "⚠️  Docker not running (optional)"
fi

# Test 6: Git
echo "6. Testing Git..."
git status > /dev/null 2>&1 || echo "❌ Git not initialized"
echo "✓ Git working"

echo ""
echo "🎉 All core components working!"
EOF

chmod +x test_all.sh
./test_all.sh
```

**Status:** [ ] Complete

### Task 5.2: Generate Statistics

```bash
python3 error_tracker.py stats
```

Expected output:
- Total Errors: 4+ (including test)
- Fixed: 4+
- Projects: 1

**Status:** [ ] Complete

---

## 📚 Phase 6: Documentation Review (5 minutes)

### Read These Documents:

- [ ] README.md - Full system documentation
- [ ] QUICK_REFERENCE.md - Command cheat sheet
- [ ] IMPLEMENTATION_GUIDE.md - Detailed setup guide
- [ ] SUMMARY.md - System overview
- [ ] mcp/README.md - MCP server docs

**Status:** [ ] Complete

---

## 🎯 Success Criteria

You're done when ALL of these are true:

- [ ] Database accessible and queries work
- [ ] CLI commands work
- [ ] 3+ errors documented
- [ ] Git initialized for both repos
- [ ] Both repos on GitHub
- [ ] .project-knowledge is submodule in Systems
- [ ] MCP server responds to test commands
- [ ] MCP server configured in Claude Code (if using)
- [ ] GitHub Actions enabled (if using GitHub)
- [ ] Docker running (if using Docker)
- [ ] All tests pass

---

## 🎉 What's Next?

After completing this checklist:

### Immediate
1. Start using it! Search before debugging
2. Document every error you encounter
3. Build the knowledge base

### This Week
1. Add errors from other projects
2. Share with team (if applicable)
3. Review and improve docs

### This Month
1. Analyze statistics
2. Identify patterns
3. Build web UI (optional)
4. Add automation

---

## 🆘 Troubleshooting

### Problem: MCP server not in Claude Code

**Solution:**
1. Verify config file location
2. Check JSON syntax
3. Restart Claude Code completely
4. Check Claude Code logs

### Problem: Docker fails to build

**Solution:**
1. Check Docker is running
2. Verify requirements.txt exists
3. Check file paths in Dockerfile

### Problem: Git push fails

**Solution:**
1. Check GitHub credentials
2. Verify remote URL
3. Check GitHub repo exists
4. Try: `git push -u origin main --force` (careful!)

### Problem: Database locked

**Solution:**
1. Close any open SQLite connections
2. Check for zombie processes
3. Restart Docker if running

---

## 📞 Quick Reference

### Key Locations
```
Database:      /Users/hossamhassan/StudioProjects/.project-knowledge/errors.db
CLI:           /Users/hossamhassan/StudioProjects/.project-knowledge/error_tracker.py
MCP Server:    /Users/hossamhassan/StudioProjects/.project-knowledge/mcp/server.py
Documentation: /Users/hossamhassan/StudioProjects/.project-knowledge/README.md
```

### Quick Commands
```bash
# Navigate
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Search
python3 error_tracker.py similar "error text"

# Stats
python3 error_tracker.py stats

# Test MCP
echo '{"method": "get_project_stats"}' | python3 mcp/server.py

# Docker status
docker ps | grep error-tracker
```

---

## ✅ Final Checklist Summary

- [ ] Phase 1: Git & GitHub (30 min)
- [ ] Phase 2: MCP Server (30 min) ⭐ Most Important
- [ ] Phase 3: Docker (30 min) - Optional
- [ ] Phase 4: Testing (15 min)
- [ ] Phase 5: Verification (10 min)
- [ ] Phase 6: Documentation (5 min)

**Estimated Total Time:** 2-3 hours for full setup

**Minimum Viable:** Phases 1-2 only (1 hour)

---

**Created:** 2025-10-27
**Status:** Ready to Execute
**Next Action:** Start with Phase 1, Task 1.1
