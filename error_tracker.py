#!/usr/bin/env python3
"""
Error Tracker - Smart Error and Fix Database Manager
Designed for scalability across multiple projects
"""

import sqlite3
import json
import sys
import os
from datetime import datetime
from typing import Optional, List, Dict, Any

DB_PATH = os.path.join(os.path.dirname(__file__), 'errors.db')


class ErrorTracker:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.conn = None

    def __enter__(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.conn:
            self.conn.close()

    # ==================== Project Management ====================

    def add_project(self, name: str, path: str = None, description: str = None) -> int:
        """Add or get a project"""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO projects (name, path, description) VALUES (?, ?, ?)",
            (name, path, description)
        )
        self.conn.commit()

        cursor.execute("SELECT id FROM projects WHERE name = ?", (name,))
        return cursor.fetchone()[0]

    # ==================== Error Management ====================

    def add_error(
        self,
        project_name: str,
        error_type: str,
        title: str,
        description: str = None,
        error_message: str = None,
        stack_trace: str = None,
        file_path: str = None,
        line_number: int = None,
        module: str = None,
        category: str = None,
        severity: str = 'medium',
        gradle_version: str = None,
        java_version: str = None,
        kotlin_version: str = None,
        agp_version: str = None,
        os_info: str = None,
        notes: str = None,
        tags: List[str] = None
    ) -> int:
        """Add a new error to the database"""
        project_id = self.add_project(project_name)

        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO errors (
                project_id, error_type, category, title, description,
                error_message, stack_trace, file_path, line_number, module,
                severity, gradle_version, java_version, kotlin_version,
                agp_version, os_info, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            project_id, error_type, category, title, description,
            error_message, stack_trace, file_path, line_number, module,
            severity, gradle_version, java_version, kotlin_version,
            agp_version, os_info, notes
        ))

        error_id = cursor.lastrowid

        # Add tags if provided
        if tags:
            for tag_name in tags:
                self._add_tag_to_error(error_id, tag_name)

        self.conn.commit()
        return error_id

    def add_search_pattern(
        self,
        error_id: int,
        pattern: str,
        pattern_type: str = 'error_message',
        confidence: int = 100
    ):
        """Add a search pattern for quick error lookup"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO search_patterns (error_id, pattern, pattern_type, confidence)
            VALUES (?, ?, ?, ?)
        """, (error_id, pattern, pattern_type, confidence))
        self.conn.commit()

    def _add_tag_to_error(self, error_id: int, tag_name: str):
        """Internal method to add a tag to an error"""
        cursor = self.conn.cursor()

        # Create tag if it doesn't exist
        cursor.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag_name,))
        cursor.execute("SELECT id FROM tags WHERE name = ?", (tag_name,))
        tag_id = cursor.fetchone()[0]

        # Link tag to error
        cursor.execute(
            "INSERT OR IGNORE INTO error_tags (error_id, tag_id) VALUES (?, ?)",
            (error_id, tag_id)
        )

    # ==================== Fix Management ====================

    def add_fix(
        self,
        error_id: int,
        description: str,
        fix_type: str = 'code_change',
        files_modified: List[str] = None,
        code_before: str = None,
        code_after: str = None,
        dependencies_changed: Dict = None,
        config_changes: Dict = None,
        tested: bool = False,
        verified: bool = False,
        worked: bool = True,
        applied_by: str = 'claude',
        documentation_url: str = None,
        stackoverflow_url: str = None,
        github_issue_url: str = None,
        notes: str = None
    ) -> int:
        """Add a fix for an error"""
        cursor = self.conn.cursor()

        # Convert lists/dicts to JSON
        files_json = json.dumps(files_modified) if files_modified else None
        deps_json = json.dumps(dependencies_changed) if dependencies_changed else None
        config_json = json.dumps(config_changes) if config_changes else None

        cursor.execute("""
            INSERT INTO fixes (
                error_id, description, fix_type, files_modified,
                code_before, code_after, dependencies_changed, config_changes,
                tested, verified, worked, applied_by,
                documentation_url, stackoverflow_url, github_issue_url, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            error_id, description, fix_type, files_json,
            code_before, code_after, deps_json, config_json,
            tested, verified, worked, applied_by,
            documentation_url, stackoverflow_url, github_issue_url, notes
        ))

        fix_id = cursor.lastrowid

        # Update error status
        cursor.execute("""
            UPDATE errors SET status = 'fixed', updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (error_id,))

        self.conn.commit()
        return fix_id

    def mark_fix_verified(self, fix_id: int, worked: bool = True):
        """Mark a fix as verified"""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE fixes SET verified = 1, worked = ?, tested = 1
            WHERE id = ?
        """, (worked, fix_id))

        if worked:
            cursor.execute("""
                UPDATE errors SET status = 'verified'
                WHERE id = (SELECT error_id FROM fixes WHERE id = ?)
            """, (fix_id,))

        self.conn.commit()

    # ==================== Search Operations ====================

    def search_errors(self, query: str, project_name: str = None) -> List[Dict]:
        """Full-text search for errors"""
        cursor = self.conn.cursor()

        if project_name:
            cursor.execute("""
                SELECT e.*, p.name as project_name
                FROM errors e
                JOIN projects p ON e.project_id = p.id
                WHERE e.id IN (
                    SELECT rowid FROM errors_fts WHERE errors_fts MATCH ?
                ) AND p.name = ?
                ORDER BY e.updated_at DESC
            """, (query, project_name))
        else:
            cursor.execute("""
                SELECT e.*, p.name as project_name
                FROM errors e
                JOIN projects p ON e.project_id = p.id
                WHERE e.id IN (
                    SELECT rowid FROM errors_fts WHERE errors_fts MATCH ?
                )
                ORDER BY e.updated_at DESC
            """, (query,))

        return [dict(row) for row in cursor.fetchall()]

    def find_similar_errors(
        self,
        error_message: str = None,
        error_type: str = None,
        project_name: str = None
    ) -> List[Dict]:
        """Find similar errors based on patterns or error messages"""
        cursor = self.conn.cursor()
        results = []

        # Search by pattern
        if error_message:
            cursor.execute("""
                SELECT DISTINCT e.*, p.name as project_name, sp.pattern, sp.confidence
                FROM errors e
                JOIN projects p ON e.project_id = p.id
                LEFT JOIN search_patterns sp ON e.id = sp.error_id
                WHERE (e.error_message LIKE ? OR sp.pattern LIKE ?)
                AND e.status IN ('fixed', 'verified')
                ORDER BY sp.confidence DESC, e.updated_at DESC
                LIMIT 10
            """, (f'%{error_message}%', f'%{error_message}%'))
            results.extend([dict(row) for row in cursor.fetchall()])

        # Search by type
        if error_type and not results:
            where_clause = "e.error_type = ? AND e.status IN ('fixed', 'verified')"
            params = [error_type]

            if project_name:
                where_clause += " AND p.name = ?"
                params.append(project_name)

            cursor.execute(f"""
                SELECT e.*, p.name as project_name
                FROM errors e
                JOIN projects p ON e.project_id = p.id
                WHERE {where_clause}
                ORDER BY e.updated_at DESC
                LIMIT 10
            """, params)
            results.extend([dict(row) for row in cursor.fetchall()])

        return results

    def get_error_with_fixes(self, error_id: int) -> Dict:
        """Get error details with all its fixes"""
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT e.*, p.name as project_name
            FROM errors e
            JOIN projects p ON e.project_id = p.id
            WHERE e.id = ?
        """, (error_id,))

        error = dict(cursor.fetchone())

        # Get fixes
        cursor.execute("SELECT * FROM fixes WHERE error_id = ? ORDER BY applied_at", (error_id,))
        error['fixes'] = [dict(row) for row in cursor.fetchall()]

        # Get tags
        cursor.execute("""
            SELECT t.name FROM tags t
            JOIN error_tags et ON t.id = et.tag_id
            WHERE et.error_id = ?
        """, (error_id,))
        error['tags'] = [row[0] for row in cursor.fetchall()]

        return error

    def list_errors(
        self,
        project_name: str = None,
        status: str = None,
        error_type: str = None,
        limit: int = 50
    ) -> List[Dict]:
        """List errors with optional filtering"""
        cursor = self.conn.cursor()

        where_clauses = []
        params = []

        if project_name:
            where_clauses.append("p.name = ?")
            params.append(project_name)

        if status:
            where_clauses.append("e.status = ?")
            params.append(status)

        if error_type:
            where_clauses.append("e.error_type = ?")
            params.append(error_type)

        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
        params.append(limit)

        cursor.execute(f"""
            SELECT e.*, p.name as project_name
            FROM errors e
            JOIN projects p ON e.project_id = p.id
            WHERE {where_sql}
            ORDER BY e.updated_at DESC
            LIMIT ?
        """, params)

        return [dict(row) for row in cursor.fetchall()]

    # ==================== Statistics ====================

    def get_stats(self, project_name: str = None) -> Dict:
        """Get error statistics"""
        cursor = self.conn.cursor()

        where_clause = ""
        params = []
        if project_name:
            where_clause = "WHERE p.name = ?"
            params = [project_name]

        cursor.execute(f"""
            SELECT
                COUNT(*) as total_errors,
                SUM(CASE WHEN e.status = 'fixed' OR e.status = 'verified' THEN 1 ELSE 0 END) as fixed_errors,
                SUM(CASE WHEN e.status = 'open' THEN 1 ELSE 0 END) as open_errors,
                COUNT(DISTINCT e.error_type) as error_types
            FROM errors e
            JOIN projects p ON e.project_id = p.id
            {where_clause}
        """, params)

        return dict(cursor.fetchone())


# ==================== CLI Interface ====================

def main():
    if len(sys.argv) < 2:
        print("""
Error Tracker CLI

Usage:
  python error_tracker.py search <query> [project_name]
  python error_tracker.py list [project_name] [status]
  python error_tracker.py show <error_id>
  python error_tracker.py stats [project_name]
  python error_tracker.py similar <error_message>

Examples:
  python error_tracker.py search "navigation"
  python error_tracker.py list Systems fixed
  python error_tracker.py show 1
  python error_tracker.py stats Systems
  python error_tracker.py similar "Could not find"
        """)
        return

    command = sys.argv[1]

    with ErrorTracker() as tracker:
        if command == 'search':
            query = sys.argv[2]
            project = sys.argv[3] if len(sys.argv) > 3 else None
            results = tracker.search_errors(query, project)
            print(f"\nFound {len(results)} errors:")
            for err in results:
                print(f"\n[{err['id']}] {err['title']} ({err['error_type']})")
                print(f"    Status: {err['status']} | Project: {err['project_name']}")
                if err['description']:
                    print(f"    {err['description'][:100]}...")

        elif command == 'list':
            project = sys.argv[2] if len(sys.argv) > 2 else None
            status = sys.argv[3] if len(sys.argv) > 3 else None
            results = tracker.list_errors(project_name=project, status=status)
            print(f"\nListing {len(results)} errors:")
            for err in results:
                print(f"[{err['id']}] {err['title']} - {err['status']} ({err['project_name']})")

        elif command == 'show':
            error_id = int(sys.argv[2])
            error = tracker.get_error_with_fixes(error_id)
            print(f"\nError #{error['id']}: {error['title']}")
            print(f"Type: {error['error_type']} | Status: {error['status']}")
            print(f"Project: {error['project_name']}")
            if error['description']:
                print(f"\nDescription:\n{error['description']}")
            if error['error_message']:
                print(f"\nError Message:\n{error['error_message']}")
            print(f"\n{len(error['fixes'])} Fix(es):")
            for fix in error['fixes']:
                print(f"\n  - {fix['description']}")
                print(f"    Type: {fix['fix_type']} | Verified: {fix['verified']}")

        elif command == 'stats':
            project = sys.argv[2] if len(sys.argv) > 2 else None
            stats = tracker.get_stats(project)
            print(f"\nStatistics{' for ' + project if project else ''}:")
            print(f"  Total Errors: {stats['total_errors']}")
            print(f"  Fixed: {stats['fixed_errors']}")
            print(f"  Open: {stats['open_errors']}")
            print(f"  Error Types: {stats['error_types']}")

        elif command == 'similar':
            error_msg = sys.argv[2]
            results = tracker.find_similar_errors(error_message=error_msg)
            print(f"\nFound {len(results)} similar errors:")
            for err in results:
                print(f"\n[{err['id']}] {err['title']}")
                print(f"    Status: {err['status']} | Project: {err['project_name']}")


if __name__ == '__main__':
    main()
