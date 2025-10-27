#!/usr/bin/env python3
"""
FastAPI REST API for Error Tracking Database
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
import sys
import os

# Add parent to path
sys.path.insert(0, '/app')
from error_tracker import ErrorTracker

app = FastAPI(
    title="Error Tracking API",
    description="REST API for querying and managing the error database",
    version="1.0.0"
)

# Enable CORS for web interface
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = os.getenv('DB_PATH', '/app/errors.db')

# Pydantic models
class ErrorCreate(BaseModel):
    project_name: str
    error_type: str
    title: str
    description: Optional[str] = None
    error_message: Optional[str] = None
    stack_trace: Optional[str] = None
    file_path: Optional[str] = None
    line_number: Optional[int] = None
    module: Optional[str] = None
    category: Optional[str] = None
    severity: str = 'medium'
    tags: Optional[List[str]] = None

class FixCreate(BaseModel):
    error_id: int
    description: str
    fix_type: str = 'code_change'
    files_modified: Optional[List[str]] = None
    code_before: Optional[str] = None
    code_after: Optional[str] = None
    tested: bool = False
    verified: bool = False
    worked: bool = True
    notes: Optional[str] = None

# Endpoints
@app.get("/")
def root():
    return {
        "service": "Error Tracking API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/api/errors/search")
def search_errors(
    query: str,
    project_name: Optional[str] = None
):
    """Search errors using full-text search"""
    with ErrorTracker(DB_PATH) as tracker:
        results = tracker.search_errors(query, project_name)
    return {"count": len(results), "errors": results}

@app.get("/api/errors/similar")
def find_similar_errors(
    error_message: Optional[str] = None,
    error_type: Optional[str] = None,
    project_name: Optional[str] = None
):
    """Find similar errors"""
    if not error_message and not error_type:
        raise HTTPException(400, "error_message or error_type required")

    with ErrorTracker(DB_PATH) as tracker:
        results = tracker.find_similar_errors(
            error_message=error_message,
            error_type=error_type,
            project_name=project_name
        )
    return {"count": len(results), "errors": results}

@app.get("/api/errors/{error_id}")
def get_error(error_id: int):
    """Get error details with fixes"""
    with ErrorTracker(DB_PATH) as tracker:
        try:
            error = tracker.get_error_with_fixes(error_id)
            return error
        except Exception as e:
            raise HTTPException(404, f"Error not found: {str(e)}")

@app.get("/api/errors")
def list_errors(
    project_name: Optional[str] = None,
    status: Optional[str] = None,
    error_type: Optional[str] = None,
    limit: int = Query(50, le=500)
):
    """List errors with filtering"""
    with ErrorTracker(DB_PATH) as tracker:
        results = tracker.list_errors(
            project_name=project_name,
            status=status,
            error_type=error_type,
            limit=limit
        )
    return {"count": len(results), "errors": results}

@app.post("/api/errors")
def create_error(error: ErrorCreate):
    """Create a new error"""
    with ErrorTracker(DB_PATH) as tracker:
        error_id = tracker.add_error(**error.dict())
    return {"error_id": error_id, "message": "Error created"}

@app.post("/api/fixes")
def create_fix(fix: FixCreate):
    """Add a fix to an error"""
    with ErrorTracker(DB_PATH) as tracker:
        fix_id = tracker.add_fix(**fix.dict())
    return {"fix_id": fix_id, "message": "Fix created"}

@app.get("/api/stats")
def get_stats(project_name: Optional[str] = None):
    """Get statistics"""
    with ErrorTracker(DB_PATH) as tracker:
        stats = tracker.get_stats(project_name)
    return stats

@app.get("/api/projects")
def list_projects():
    """List all projects"""
    with ErrorTracker(DB_PATH) as tracker:
        cursor = tracker.conn.cursor()
        cursor.execute("SELECT * FROM projects ORDER BY name")
        projects = [dict(row) for row in cursor.fetchall()]
    return {"count": len(projects), "projects": projects}

if __name__ == '__main__':
    uvicorn.run(app, host="0.0.0.0", port=8080)
