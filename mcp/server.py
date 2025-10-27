#!/usr/bin/env python3
"""
MCP Server for Error Tracking System
Allows Claude Code to query and update the error database
"""

import sys
import json
import os
from pathlib import Path

# Add parent directory to path to import error_tracker
sys.path.insert(0, str(Path(__file__).parent.parent))

from error_tracker import ErrorTracker

# MCP Server Implementation
class ErrorTrackerMCPServer:
    def __init__(self):
        self.db_path = os.getenv('DB_PATH', str(Path(__file__).parent.parent / 'errors.db'))

    def handle_request(self, request):
        """Handle MCP tool requests"""
        method = request.get('method')
        params = request.get('params', {})

        handlers = {
            'search_errors': self.search_errors,
            'find_similar_errors': self.find_similar_errors,
            'get_error_details': self.get_error_details,
            'add_error': self.add_error,
            'add_fix': self.add_fix,
            'get_project_stats': self.get_project_stats,
            'list_errors': self.list_errors,
        }

        handler = handlers.get(method)
        if not handler:
            return {'error': f'Unknown method: {method}'}

        try:
            return {'result': handler(params)}
        except Exception as e:
            return {'error': str(e)}

    def search_errors(self, params):
        """Search errors using full-text search"""
        query = params.get('query')
        project_name = params.get('project_name')

        if not query:
            return {'error': 'query parameter required'}

        with ErrorTracker(self.db_path) as tracker:
            results = tracker.search_errors(query, project_name)

        return {
            'count': len(results),
            'errors': results
        }

    def find_similar_errors(self, params):
        """Find similar errors based on error message or type"""
        error_message = params.get('error_message')
        error_type = params.get('error_type')
        project_name = params.get('project_name')

        if not error_message and not error_type:
            return {'error': 'error_message or error_type required'}

        with ErrorTracker(self.db_path) as tracker:
            results = tracker.find_similar_errors(
                error_message=error_message,
                error_type=error_type,
                project_name=project_name
            )

        return {
            'count': len(results),
            'errors': results,
            'message': f'Found {len(results)} similar error(s)'
        }

    def get_error_details(self, params):
        """Get detailed error information with all fixes"""
        error_id = params.get('error_id')

        if not error_id:
            return {'error': 'error_id parameter required'}

        with ErrorTracker(self.db_path) as tracker:
            error = tracker.get_error_with_fixes(error_id)

        return error

    def add_error(self, params):
        """Add a new error to the database"""
        required = ['project_name', 'error_type', 'title']
        for field in required:
            if field not in params:
                return {'error': f'{field} is required'}

        with ErrorTracker(self.db_path) as tracker:
            error_id = tracker.add_error(**params)

        return {
            'error_id': error_id,
            'message': f'Error #{error_id} added successfully'
        }

    def add_fix(self, params):
        """Add a fix for an error"""
        if 'error_id' not in params or 'description' not in params:
            return {'error': 'error_id and description are required'}

        with ErrorTracker(self.db_path) as tracker:
            fix_id = tracker.add_fix(**params)

        return {
            'fix_id': fix_id,
            'message': f'Fix #{fix_id} added successfully'
        }

    def get_project_stats(self, params):
        """Get statistics for a project"""
        project_name = params.get('project_name')

        with ErrorTracker(self.db_path) as tracker:
            stats = tracker.get_stats(project_name)

        return stats

    def list_errors(self, params):
        """List errors with optional filtering"""
        with ErrorTracker(self.db_path) as tracker:
            results = tracker.list_errors(
                project_name=params.get('project_name'),
                status=params.get('status'),
                error_type=params.get('error_type'),
                limit=params.get('limit', 50)
            )

        return {
            'count': len(results),
            'errors': results
        }


def main():
    """MCP Server main loop"""
    server = ErrorTrackerMCPServer()

    # MCP Server protocol: read JSON-RPC from stdin, write to stdout
    for line in sys.stdin:
        try:
            request = json.loads(line)
            response = server.handle_request(request)
            print(json.dumps(response))
            sys.stdout.flush()
        except json.JSONDecodeError as e:
            error_response = {'error': f'Invalid JSON: {str(e)}'}
            print(json.dumps(error_response))
            sys.stdout.flush()
        except Exception as e:
            error_response = {'error': f'Server error: {str(e)}'}
            print(json.dumps(error_response))
            sys.stdout.flush()


if __name__ == '__main__':
    main()
