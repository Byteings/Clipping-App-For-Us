"""Main FastAPI application for the AI Clipping Platform."""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import asyncio
from datetime import datetime

from app.processing import process_video_pipeline_sync
from app.assistant import router as assistant_router
from app.export_center import (
    get_profile, get_available_profiles, 
    generate_filename, prepare_export_settings,
    batch_export
)

app = FastAPI(
    title="AI Clipping Platform",
    description="AI-powered viral clipping platform for YouTube, Instagram, and TikTok videos",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for projects (replace with SQLite later)
projects_db = {}

# Include assistant router
app.include_router(assistant_router, prefix="/api")


@app.get("/")
async def root():
    return {"message": "AI Clipping Platform API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.post("/api/projects")
async def create_project(request: dict):
    """Create a new project from a video URL."""
    video_url = request.get("video_url", "")
    requirements = request.get("requirements", {})
    
    project_id = f"proj_{datetime.utcnow().timestamp()}"
    
    projects_db[project_id] = {
        "id": project_id,
        "video_url": video_url,
        "requirements": requirements,
        "status": "initializing",
        "clips": [],
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    return {
        "project_id": project_id,
        "status": "created",
        "message": "Project created. Start processing pipeline."
    }


@app.get("/api/projects/{project_id}")
async def get_project(project_id: str):
    """Get project status and clips."""
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return projects_db[project_id]


def _run_processing(project_id: str):
    """Run processing in a separate thread."""
    try:
        asyncio.run(process_video_pipeline(project_id, projects_db[project_id]["video_url"], 
                                            projects_db[project_id].get("requirements", {})))
    except Exception as e:
        print(f"Processing error for {project_id}: {e}")


@app.post("/api/projects/{project_id}/process")
async def start_processing(project_id: str):
    """Start the processing pipeline for a project."""
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project = projects_db[project_id]
    project["status"] = "processing"
    
    try:
        # Run processing synchronously in the event loop
        await process_video_pipeline_sync(project_id, project["video_url"], 
                                          project.get("requirements", {}))
        project["status"] = "completed"
    except Exception as e:
        project["status"] = "failed"
        project["error"] = str(e)
        print(f"Processing error for {project_id}: {e}")
    
    return {
        "project_id": project_id,
        "status": project["status"],
        "message": "Processing completed"
    }


@app.post("/api/projects/{project_id}/export")
async def export_project(
    project_id: str,
    profile_name: str = "tiktok"
):
    """Export all clips from a project using a platform profile."""
    from backend.app.main import projects_db
    
    project = projects_db.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    profile = get_profile(profile_name)
    if not profile:
        profile = PROFILES.get(profile_name, {})
    
    # Get available profiles for response
    available = get_available_profiles()
    
    # Export all clips
    results = batch_export(project_id, profile_name)
    
    return {
        "project_id": project_id,
        "profile": profile_name,
        "available_profiles": available,
        "export_results": results,
        "message": f"Exported {len(results)} clips with {profile_name} profile"
    }