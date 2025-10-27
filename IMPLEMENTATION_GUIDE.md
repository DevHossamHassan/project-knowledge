# Implementation Guide

Step-by-step guide to set up GitHub, MCP server, Docker, and CI/CD for the Error Tracking System.

---

## 🚀 Phase 1: Git & GitHub Setup (START HERE)

### Step 1.1: Initialize Git for Project Knowledge

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Initialize Git
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Error tracking system

- SQLite database with error tracking schema
- Python CLI and library (error_tracker.py)
- MCP server for Claude Code integration
- Docker setup for API server
- GitHub Actions workflows
- Documentation"
```

### Step 1.2: Create GitHub Repository for Project Knowledge

```bash
# On GitHub.com:
# 1. Go to https://github.com/new
# 2. Repository name: project-knowledge
# 3. Description: "Centralized error tracking database across all projects"
# 4. Keep it Private (or Public if you want)
# 5. DO NOT initialize with README (we already have one)
# 6. Click "Create repository"

# Then push:
git remote add origin https://github.com/YOUR_USERNAME/project-knowledge.git
git branch -M main
git push -u origin main
```

### Step 1.3: Initialize Git for Systems Project

```bash
cd /Users/hossamhassan/StudioProjects/Systems

# Initialize Git
git init

# Create .gitignore for Android
cat > .gitignore << 'EOF'
# Built application files
*.apk
*.ap_
*.aab

# Files for the ART/Dalvik VM
*.dex

# Java class files
*.class

# Generated files
bin/
gen/
out/
build/

# Gradle files
.gradle/
gradle-app.setting

# Local configuration file (sdk path, etc)
local.properties

# Android Studio
*.iml
.idea/
.DS_Store
/build
/captures
.externalNativeBuild
.cxx

# Signing files
.signing/
*.jks
*.keystore

# Project-specific
.project-knowledge/  # This will be a submodule
EOF

# Initial commit
git add .
git commit -m "Initial commit: Systems Android app

- Multi-module Android architecture
- Jetpack Compose UI
- Hilt dependency injection
- Navigation setup
- Feature modules: people, journal, settings, editor, media, notifications"
```

### Step 1.4: Create GitHub Repository for Systems

```bash
# On GitHub.com:
# 1. Create new repo: systems-android
# 2. Description: "Android productivity system app with modular architecture"
# 3. Private or Public
# 4. DO NOT initialize

# Push:
git remote add origin https://github.com/YOUR_USERNAME/systems-android.git
git branch -M main
git push -u origin main
```

### Step 1.5: Add Project Knowledge as Git Submodule

```bash
cd /Users/hossamhassan/StudioProjects/Systems

# Add as submodule
git submodule add https://github.com/YOUR_USERNAME/project-knowledge.git .project-knowledge

# Commit the submodule
git add .gitmodules .project-knowledge
git commit -m "Add project-knowledge as submodule"
git push
```

**To clone Systems repo with submodules in the future:**
```bash
git clone --recurse-submodules https://github.com/YOUR_USERNAME/systems-android.git
```

---

## 🔌 Phase 2: MCP Server Setup (HIGH PRIORITY)

### Step 2.1: Test MCP Server Locally

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Test the server
echo '{"method": "get_project_stats", "params": {"project_name": "Systems"}}' | python3 mcp/server.py

# Should output:
# {"result": {"total_errors": 3, "fixed_errors": 3, "open_errors": 0, "error_types": 1}}
```

### Step 2.2: Configure Claude Code

Find your Claude Code configuration directory (varies by installation):

```bash
# Possible locations:
# ~/.config/claude-code/
# ~/.claude-code/
# ~/Library/Application Support/claude-code/

# Create or edit mcp_config.json
```

Add this configuration:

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

### Step 2.3: Restart Claude Code

After adding the MCP configuration, restart Claude Code to load the server.

### Step 2.4: Test in Claude Code

In your next Claude Code session, the tools should be available:
- `mcp__error_tracker__search_errors`
- `mcp__error_tracker__find_similar_errors`
- `mcp__error_tracker__get_error_details`
- `mcp__error_tracker__add_error`
- `mcp__error_tracker__add_fix`
- `mcp__error_tracker__get_project_stats`
- `mcp__error_tracker__list_errors`

---

## 🐳 Phase 3: Docker Setup

### Step 3.1: Install Docker (if not installed)

```bash
# Check if Docker is installed
docker --version

# If not, install from https://www.docker.com/products/docker-desktop
```

### Step 3.2: Build and Run Error Tracker API

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Build Docker image
docker build -t error-tracker-api -f docker/Dockerfile .

# Run container
docker run -d \
  --name error-tracker-api \
  -p 8080:8080 \
  -v $(pwd)/errors.db:/app/errors.db \
  error-tracker-api

# Check logs
docker logs error-tracker-api

# Test API
curl http://localhost:8080/health
curl http://localhost:8080/api/stats
```

### Step 3.3: Or Use Docker Compose (Recommended)

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge/docker

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Step 3.4: Access API Documentation

Once running, visit:
- API Docs: http://localhost:8080/docs
- Health Check: http://localhost:8080/health
- Stats: http://localhost:8080/api/stats

---

## ⚙️ Phase 4: GitHub Actions CI/CD

### Step 4.1: Enable GitHub Actions

Both workflows are already created in `.github/workflows/`:
- `backup.yml` - Weekly database backups
- `validate.yml` - Database integrity checks on push

### Step 4.2: Test Workflows Locally (Optional)

```bash
# Install act (GitHub Actions local runner)
brew install act  # macOS
# or download from https://github.com/nektos/act

# Test validate workflow
cd /Users/hossamhassan/StudioProjects/.project-knowledge
act -j validate
```

### Step 4.3: Verify on GitHub

After pushing to GitHub:
1. Go to your repo → Actions tab
2. Workflows should run automatically
3. Check for any failures

### Step 4.4: Manual Backup Trigger

You can manually trigger backups:
1. Go to Actions → Backup Database
2. Click "Run workflow"
3. Check the backups/ directory after completion

---

## 📱 Phase 5: Systems Project CI/CD

### Step 5.1: Create GitHub Actions for Android

```bash
cd /Users/hossamhassan/StudioProjects/Systems
mkdir -p .github/workflows
```

Create `.github/workflows/build.yml`:

```yaml
name: Android Build

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        with:
          submodules: recursive

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          java-version: '17'
          distribution: 'temurin'

      - name: Grant execute permission for gradlew
        run: chmod +x gradlew

      - name: Build with Gradle
        run: ./gradlew build

      - name: Run tests
        run: ./gradlew test

      - name: Run lint
        run: ./gradlew lint

      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: app-debug
          path: app/build/outputs/apk/debug/app-debug.apk

      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: test-results
          path: '**/build/test-results/**/*.xml'
```

Commit and push:

```bash
git add .github/workflows/build.yml
git commit -m "Add GitHub Actions CI/CD workflow"
git push
```

---

## 🧪 Phase 6: Testing Everything

### Test Checklist

- [ ] Git repositories initialized and pushed
- [ ] Submodule working in Systems project
- [ ] MCP server responds to commands
- [ ] MCP server accessible in Claude Code
- [ ] Docker API server starts and responds
- [ ] GitHub Actions workflows run successfully
- [ ] Can add errors via CLI
- [ ] Can search errors via CLI
- [ ] Can query errors via API (if using Docker)

### Quick Test Script

```bash
#!/bin/bash
echo "Testing Error Tracking System..."

cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Test 1: CLI
echo "✓ Testing CLI..."
python3 error_tracker.py stats Systems

# Test 2: MCP Server
echo "✓ Testing MCP Server..."
echo '{"method": "get_project_stats"}' | python3 mcp/server.py

# Test 3: Database
echo "✓ Testing Database..."
sqlite3 errors.db "SELECT COUNT(*) FROM errors;"

# Test 4: Git
echo "✓ Testing Git..."
git status

# Test 5: Docker (if running)
if command -v docker &> /dev/null; then
    echo "✓ Testing Docker API..."
    curl -s http://localhost:8080/health || echo "Docker not running"
fi

echo "All tests complete!"
```

---

## 📚 Additional Resources

### Git Submodules

```bash
# Update submodule to latest
cd /Users/hossamhassan/StudioProjects/Systems
git submodule update --remote .project-knowledge

# Clone repo with submodules
git clone --recurse-submodules <repo-url>

# If already cloned without submodules
git submodule init
git submodule update
```

### Docker Management

```bash
# View running containers
docker ps

# Stop container
docker stop error-tracker-api

# Remove container
docker rm error-tracker-api

# View logs
docker logs -f error-tracker-api

# Rebuild after changes
docker build -t error-tracker-api -f docker/Dockerfile .
```

### Database Backup (Manual)

```bash
cd /Users/hossamhassan/StudioProjects/.project-knowledge

# Create backup
cp errors.db "backups/errors_$(date +%Y%m%d).db"

# Restore from backup
cp backups/errors_20251027.db errors.db
```

---

## 🎯 Success Criteria

You'll know everything is working when:

1. ✅ Both repos are on GitHub
2. ✅ Systems project has .project-knowledge as submodule
3. ✅ MCP server shows up in Claude Code tools
4. ✅ Claude can search and add errors automatically
5. ✅ Docker API is accessible at localhost:8080
6. ✅ GitHub Actions run successfully
7. ✅ Weekly backups are being created

---

## 🆘 Troubleshooting

### MCP Server not showing in Claude Code

1. Check MCP config path
2. Verify server runs manually
3. Restart Claude Code
4. Check Claude Code logs

### Git Submodule Issues

```bash
# Remove and re-add submodule
git submodule deinit -f .project-knowledge
rm -rf .git/modules/.project-knowledge
git rm -f .project-knowledge
git submodule add <repo-url> .project-knowledge
```

### Docker Build Fails

1. Check Docker is running
2. Verify requirements.txt has all dependencies
3. Check Dockerfile paths
4. Review build logs

### GitHub Actions Failing

1. Check workflow syntax
2. Verify permissions in repo settings
3. Review action logs on GitHub
4. Test locally with `act`

---

## 📝 Next Steps After Implementation

1. Update CLAUDE.md in Systems project to reference MCP tools
2. Create more GitHub Actions for deployment
3. Build web UI for error browsing
4. Set up database replication for team sharing
5. Add more projects to the knowledge base

---

**Last Updated:** 2025-10-27
