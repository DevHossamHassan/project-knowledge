# GitHub & Tooling Strategy

## 🎯 Overview

This document outlines the complete strategy for version control, GitHub integration, MCP servers, Docker containerization, and automation for:
1. **Project Knowledge Base** - Error tracking database
2. **Systems Project** - Android application

---

## 📦 Repository Strategy

### Option A: Separate Repositories (Recommended)

#### Repository 1: `project-knowledge` (Shared Across Projects)
```
project-knowledge/
├── errors.db                    # SQLite database (tracked)
├── error_tracker.py            # Python library/CLI
├── schema.sql                  # Schema definition
├── mcp/                        # MCP server implementation
│   ├── server.py
│   └── config.json
├── docker/                     # Docker setup
│   ├── Dockerfile
│   └── docker-compose.yml
├── .github/
│   └── workflows/
│       ├── backup.yml          # Auto-backup database
│       └── sync.yml            # Sync across projects
├── README.md
└── .gitignore
```

**Why separate?**
- ✅ One knowledge base for ALL projects
- ✅ Can be used as a submodule in any project
- ✅ Central backup and versioning
- ✅ Shareable with team or across machines

#### Repository 2: `systems-android`
```
systems-android/
├── .project-knowledge/         # Git submodule → project-knowledge repo
├── app/
├── core/
├── [other modules]/
├── docker/                     # Development environment
│   ├── Dockerfile.dev
│   └── docker-compose.yml
├── .github/
│   └── workflows/
│       ├── build.yml           # CI/CD
│       ├── test.yml
│       └── lint.yml
├── CLAUDE.md
└── .gitignore
```

### Option B: Monorepo (Alternative)
Single repository containing everything, with proper .gitignore to manage the database.

---

## 🔧 Missing Tools & Components

### 1. MCP Server for Error Tracking ⭐ PRIORITY

**What it does:**
- Allows Claude Code to directly query the error database
- Auto-search for similar errors before investigating
- Add errors and fixes during conversations
- Provides context-aware error suggestions

**Implementation Plan:**

```
/Users/hossamhassan/StudioProjects/.project-knowledge/mcp/
├── server.py              # MCP server implementation
├── config.json            # Server configuration
├── tools.json             # MCP tool definitions
└── README.md
```

**MCP Tools to Implement:**
1. `search_errors` - Search error database
2. `find_similar_errors` - Pattern matching
3. `get_error_details` - Get error with fixes
4. `add_error` - Document new error
5. `add_fix` - Document solution
6. `get_project_stats` - Statistics

**Integration:**
```json
// Claude Code MCP config
{
  "mcpServers": {
    "error-tracker": {
      "command": "python3",
      "args": ["/Users/hossamhassan/StudioProjects/.project-knowledge/mcp/server.py"],
      "env": {
        "DB_PATH": "/Users/hossamhassan/StudioProjects/.project-knowledge/errors.db"
      }
    }
  }
}
```

### 2. Docker Containers

#### A. Error Tracking API Container
```dockerfile
# Expose error database as REST API
FROM python:3.11-slim
WORKDIR /app
COPY error_tracker.py .
COPY errors.db .
COPY requirements.txt .
RUN pip install -r requirements.txt
EXPOSE 8080
CMD ["python", "api_server.py"]
```

**Use Cases:**
- Web UI for browsing errors
- Team sharing
- Remote access from any project
- Backup automation

#### B. Android Development Container
```dockerfile
# Standardized Android dev environment
FROM ubuntu:22.04
RUN apt-get update && apt-get install -y \
    openjdk-17-jdk \
    android-sdk \
    git
# Pre-configured environment
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk
```

**Use Cases:**
- Consistent build environment
- Easy onboarding
- CI/CD runners

### 3. GitHub Actions Workflows

#### For `project-knowledge` repo:

**A. Auto-Backup Database**
```yaml
# .github/workflows/backup.yml
name: Backup Database
on:
  schedule:
    - cron: '0 0 * * 0'  # Weekly
  workflow_dispatch:

jobs:
  backup:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Create backup
        run: |
          DATE=$(date +%Y%m%d)
          cp errors.db "backups/errors_$DATE.db"
      - name: Commit backup
        run: |
          git config user.name "GitHub Actions"
          git config user.email "actions@github.com"
          git add backups/
          git commit -m "Auto-backup: $(date)"
          git push
```

**B. Validate Database Integrity**
```yaml
# .github/workflows/validate.yml
name: Validate Database
on: [push, pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Check database integrity
        run: sqlite3 errors.db "PRAGMA integrity_check;"
      - name: Run tests
        run: python3 -m pytest tests/
```

#### For `systems-android` repo:

**A. Build and Test**
```yaml
# .github/workflows/build.yml
name: Android Build
on: [push, pull_request]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
        with:
          submodules: recursive  # Include project-knowledge

      - name: Set up JDK 17
        uses: actions/setup-java@v3
        with:
          java-version: '17'
          distribution: 'temurin'

      - name: Build with Gradle
        run: ./gradlew build

      - name: Run tests
        run: ./gradlew test

      - name: Upload APK
        uses: actions/upload-artifact@v3
        with:
          name: app-debug
          path: app/build/outputs/apk/debug/app-debug.apk
```

**B. Check Error Database Before Build**
```yaml
# .github/workflows/check-errors.yml
name: Check Known Errors
on: [pull_request]

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
        with:
          submodules: recursive

      - name: Search for known build errors
        run: |
          cd .project-knowledge
          python3 error_tracker.py stats Systems
```

### 4. Web Interface (Optional but Recommended)

**Tech Stack:**
- Frontend: React/Next.js or simple HTML/CSS
- Backend: FastAPI (Python)
- Database: SQLite (existing)

**Features:**
- Browse errors by project
- Search and filter
- View fixes with code snippets
- Add/edit errors via web form
- Statistics dashboard
- Export/import functionality

**File Structure:**
```
web/
├── backend/
│   ├── api_server.py       # FastAPI server
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
└── docker-compose.yml      # Run entire stack
```

### 5. Sync Mechanism

**Problem:** Keep error database in sync across:
- Local development
- GitHub repository
- Multiple projects (if used as submodule)

**Solutions:**

**A. Git LFS for Database**
```bash
# Track database with Git LFS for better performance
git lfs track "*.db"
```

**B. Sync Script**
```bash
#!/bin/bash
# sync_knowledge.sh
cd /Users/hossamhassan/StudioProjects/.project-knowledge
git pull
git add errors.db
git commit -m "Update error database: $(date)"
git push
```

**C. Pre-commit Hook**
```bash
# .git/hooks/pre-commit
#!/bin/bash
# Auto-update error database timestamp
sqlite3 errors.db "UPDATE projects SET updated_at = CURRENT_TIMESTAMP"
```

### 6. CLI Enhancements

**Missing Features:**
- Interactive mode
- Bulk import/export
- Migration tools
- Database cleanup utilities
- Merge tool for conflicts

### 7. Documentation Portal

**Using GitHub Pages:**
- Auto-generated docs from database
- Error catalog
- Statistics
- Search interface

---

## 📋 Implementation Checklist

### Phase 1: Git & GitHub Setup ⚡ START HERE

- [ ] Initialize Git in `.project-knowledge`
- [ ] Create `.gitignore` for `.project-knowledge`
- [ ] Create GitHub repo: `project-knowledge`
- [ ] Push initial commit
- [ ] Initialize Git in `Systems`
- [ ] Create `.gitignore` for `Systems` (Android)
- [ ] Create GitHub repo: `systems-android`
- [ ] Add `.project-knowledge` as Git submodule
- [ ] Push initial commit

### Phase 2: MCP Server 🚀 HIGH PRIORITY

- [ ] Design MCP server API
- [ ] Implement MCP tools (6 tools)
- [ ] Create server.py
- [ ] Test with Claude Code
- [ ] Add to Claude Code MCP config
- [ ] Document usage

### Phase 3: Docker Setup 🐳

- [ ] Create Dockerfile for error tracker API
- [ ] Create docker-compose.yml
- [ ] Test Docker setup
- [ ] Create Android dev Dockerfile
- [ ] Document Docker usage

### Phase 4: CI/CD 🔄

- [ ] Create backup workflow
- [ ] Create validation workflow
- [ ] Create build workflow for Systems
- [ ] Create test workflow
- [ ] Create lint workflow
- [ ] Test all workflows

### Phase 5: Web Interface (Optional) 🌐

- [ ] Set up FastAPI backend
- [ ] Create REST API endpoints
- [ ] Build simple frontend
- [ ] Deploy locally
- [ ] Add authentication (if needed)

### Phase 6: Advanced Features 📈

- [ ] Git LFS for database
- [ ] Sync scripts
- [ ] Pre-commit hooks
- [ ] GitHub Pages documentation
- [ ] Team sharing features

---

## 🔐 Security Considerations

### What to Track in Git:

**✅ INCLUDE:**
- Schema (schema.sql)
- Scripts (error_tracker.py)
- Documentation
- MCP server code
- Docker configs
- GitHub Actions
- Sample/test data

**❌ EXCLUDE (or encrypt):**
- Production database with sensitive errors
- API keys in error messages
- Private credentials
- Environment-specific paths (use env vars)

### .gitignore Strategy:

```gitignore
# For project-knowledge repo
__pycache__/
*.pyc
*.backup
.env
.DS_Store

# Consider: only track schema, not actual DB
# errors.db  # Uncomment if DB should NOT be tracked

# For Systems repo
*.iml
.gradle
.idea/
local.properties
.DS_Store
build/
captures/
*.apk
*.ap_
*.dex
```

---

## 🌟 Recommended Architecture

```
┌─────────────────────────────────────────────────┐
│          GitHub: project-knowledge              │
│  ┌───────────────────────────────────────────┐  │
│  │  SQLite DB (errors.db)                    │  │
│  │  ↓                                         │  │
│  │  Python Library (error_tracker.py)        │  │
│  │  ↓                                         │  │
│  │  MCP Server ←→ Claude Code                │  │
│  │  ↓                                         │  │
│  │  REST API (optional)                      │  │
│  │  ↓                                         │  │
│  │  Web UI (optional)                        │  │
│  └───────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
                    ↓ Git Submodule
┌─────────────────────────────────────────────────┐
│        GitHub: systems-android                  │
│  ┌───────────────────────────────────────────┐  │
│  │  Android App (Kotlin + Compose)           │  │
│  │  ↓                                         │  │
│  │  .project-knowledge/ (submodule)          │  │
│  │  ↓                                         │  │
│  │  CI/CD (GitHub Actions)                   │  │
│  └───────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

---

## 💡 Next Steps

**Immediate Actions:**

1. **Initialize Git repositories** (15 min)
2. **Create MCP server** (2-3 hours) ⭐ Most valuable
3. **Set up GitHub repos** (30 min)
4. **Create basic Docker setup** (1 hour)
5. **Add CI/CD workflows** (1-2 hours)

**Priority Order:**
1. Git + GitHub (foundation)
2. MCP Server (most impactful for development)
3. Docker (portability)
4. CI/CD (automation)
5. Web UI (nice to have)

---

**Created:** 2025-10-27
**Next Review:** After MCP server implementation
