-- Error Tracking Database Schema
-- Designed for scalability across multiple projects
-- Created: 2025-10-27

-- Projects table to support multi-project tracking
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    path TEXT,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Main errors table
CREATE TABLE IF NOT EXISTS errors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER,

    -- Error identification
    error_type TEXT NOT NULL, -- build, runtime, dependency, configuration, navigation, ui, etc.
    category TEXT, -- compilation, gradle, kotlin, android, etc.
    title TEXT NOT NULL,
    description TEXT,
    error_message TEXT,
    stack_trace TEXT,

    -- Location information
    file_path TEXT,
    line_number INTEGER,
    module TEXT,

    -- Context
    severity TEXT DEFAULT 'medium', -- low, medium, high, critical
    status TEXT DEFAULT 'open', -- open, investigating, fixed, verified, closed

    -- Tracking
    first_encountered TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_encountered TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    occurrences INTEGER DEFAULT 1,

    -- Environment snapshot
    gradle_version TEXT,
    java_version TEXT,
    kotlin_version TEXT,
    agp_version TEXT,
    os_info TEXT,

    -- Metadata
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);

-- Fixes table for tracking solutions
CREATE TABLE IF NOT EXISTS fixes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    error_id INTEGER NOT NULL,

    -- Fix details
    description TEXT NOT NULL,
    fix_type TEXT, -- code_change, dependency_update, configuration, workaround, etc.

    -- Implementation details
    files_modified TEXT, -- JSON array of file paths
    code_before TEXT,
    code_after TEXT,
    dependencies_changed TEXT, -- JSON object of dependency changes
    config_changes TEXT, -- JSON object of configuration changes

    -- Validation
    tested BOOLEAN DEFAULT 0,
    verified BOOLEAN DEFAULT 0,
    worked BOOLEAN DEFAULT 0,

    -- Attribution
    applied_by TEXT, -- human, claude, automated, etc.
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Related resources
    documentation_url TEXT,
    stackoverflow_url TEXT,
    github_issue_url TEXT,

    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (error_id) REFERENCES errors(id) ON DELETE CASCADE
);

-- Tags for flexible categorization
CREATE TABLE IF NOT EXISTS tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Many-to-many relationship between errors and tags
CREATE TABLE IF NOT EXISTS error_tags (
    error_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,
    PRIMARY KEY (error_id, tag_id),
    FOREIGN KEY (error_id) REFERENCES errors(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
);

-- Search patterns for quick lookup
CREATE TABLE IF NOT EXISTS search_patterns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    error_id INTEGER NOT NULL,
    pattern TEXT NOT NULL, -- regex or keyword pattern
    pattern_type TEXT, -- error_message, stack_trace, symptom, etc.
    confidence INTEGER DEFAULT 100, -- 0-100, how confident this pattern matches
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (error_id) REFERENCES errors(id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_errors_project ON errors(project_id);
CREATE INDEX IF NOT EXISTS idx_errors_type ON errors(error_type);
CREATE INDEX IF NOT EXISTS idx_errors_status ON errors(status);
CREATE INDEX IF NOT EXISTS idx_errors_severity ON errors(severity);
CREATE INDEX IF NOT EXISTS idx_fixes_error ON fixes(error_id);
CREATE INDEX IF NOT EXISTS idx_search_patterns_error ON search_patterns(error_id);
CREATE INDEX IF NOT EXISTS idx_search_patterns_pattern ON search_patterns(pattern);

-- Full-text search for error messages and descriptions
CREATE VIRTUAL TABLE IF NOT EXISTS errors_fts USING fts5(
    title,
    description,
    error_message,
    stack_trace,
    content=errors,
    content_rowid=id
);

-- Triggers to keep FTS index in sync
CREATE TRIGGER IF NOT EXISTS errors_ai AFTER INSERT ON errors BEGIN
    INSERT INTO errors_fts(rowid, title, description, error_message, stack_trace)
    VALUES (new.id, new.title, new.description, new.error_message, new.stack_trace);
END;

CREATE TRIGGER IF NOT EXISTS errors_ad AFTER DELETE ON errors BEGIN
    DELETE FROM errors_fts WHERE rowid = old.id;
END;

CREATE TRIGGER IF NOT EXISTS errors_au AFTER UPDATE ON errors BEGIN
    UPDATE errors_fts
    SET title = new.title,
        description = new.description,
        error_message = new.error_message,
        stack_trace = new.stack_trace
    WHERE rowid = new.id;
END;

-- Update timestamp triggers
CREATE TRIGGER IF NOT EXISTS update_project_timestamp
AFTER UPDATE ON projects
BEGIN
    UPDATE projects SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS update_error_timestamp
AFTER UPDATE ON errors
BEGIN
    UPDATE errors SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;
