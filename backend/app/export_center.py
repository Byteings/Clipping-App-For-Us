"""Export Center for the AI Clipping Platform.

Handles platform-specific export settings, batch exporting,
and publishing preparation for TikTok, YouTube Shorts, and Instagram Reels.
"""

import os
from typing import Dict, List, Any, Optional
from datetime import datetime


class ExportProfile:
    """A reusable export profile for a specific platform."""

    def __init__(self, name: str, aspect_ratio: str, width: int, height: int,
                 safe_area: str = "", caption_style: str = "",
                 caption_color: str = "#FFFFFF", caption_background: str = "none",
                 suggested_title: str = "", suggested_description: str = "",
                 suggested_hashtags: List[str] = None):
        self.name = name
        self.aspect_ratio = aspect_ratio
        self.width = width
        self.height = height
        self.safe_area = safe_area
        self.caption_style = caption_style
        self.caption_color = caption_color
        self.caption_background = caption_background
        self.suggested_title = suggested_title
        self.suggested_description = suggested_description
        self.suggested_hashtags = suggested_hashtags or []


# Platform profiles
PROFILES = {
    "tiktok": ExportProfile(
        name="TikTok",
        aspect_ratio="9:16",
        width=1080,
        height=1920,
        safe_area="Keep important content within the central 80% vertical area",
        caption_style="Bold viral captions",
        caption_color="#FFFFFF",
        caption_background="semi-transparent black bar at bottom",
        suggested_title="",
        suggested_description="",
        suggested_hashtags=["fyp", "viral", "foryou", "trending"]
    ),
    "youtube_shorts": ExportProfile(
        name="YouTube Shorts",
        aspect_ratio="9:16",
        width=1080,
        height=1920,
        safe_area="Keep text away from top and bottom edges",
        caption_style="Clean professional captions",
        caption_color="#FFFFFF",
        caption_background="none",
        suggested_title="",
        suggested_description="Check out this clip!",
        suggested_hashtags=["#shorts", "#youtube", "#vertical"]
    ),
    "instagram_reels": ExportProfile(
        name="Instagram Reels",
        aspect_ratio="9:16",
        width=1080,
        height=1920,
        safe_area="Keep text within safe zone, avoid top/bottom edges",
        caption_style="Instagram Reel captions",
        caption_color="#E1306C",
        caption_background="none",
        suggested_title="",
        suggested_description="",
        suggested_hashtags=["#reels", "#instagram", "#explore"]
    )
}


def get_profile(profile_name: str) -> Optional[ExportProfile]:
    """Get an export profile by name."""
    return PROFILES.get(profile_name)


def get_available_profiles() -> List[str]:
    """Get list of available profile names."""
    return list(PROFILES.keys())


def generate_filename(project_name: str, clip_number: int, platform: str) -> str:
    """Generate a filename for exported clip."""
    safe_project = project_name.replace(" ", "_")
    # Sanitize clip number
    clip_num = str(clip_number).zfill(2)
    extension = ".mp4"
    return f"{safe_project}_Clip{clip_num}_{platform}{extension}"


def prepare_export_settings(
    clip: dict,
    profile: ExportProfile,
    project_name: str
) -> Dict[str, Any]:
    """Prepare export settings for a clip based on a profile."""
    clip_start = clip.get("start", 0)
    clip_end = clip.get("end", 0)
    clip_duration = clip_end - clip_start
    
    # Generate filename
    filename = generate_filename(project_name, clip.get("id", 1), profile.name)
    
    # Prepare metadata
    metadata = {
        "title": profile.suggested_title or clip.get("title", "Untitled Clip"),
        "description": profile.suggested_description or clip.get("description", ""),
        "hashtags": profile.suggested_hashtags or [],
        "duration": clip_duration,
        "aspect_ratio": profile.aspect_ratio,
        "resolution": f"{profile.width}x{profile.height}",
        "platform": profile.name
    }
    
    return {
        "filename": filename,
        "settings": {
            "width": profile.width,
            "height": profile.height,
            "aspect_ratio": profile.aspect_ratio,
            "caption_style": profile.caption_style,
            "caption_color": profile.caption_color,
            "caption_background": profile.caption_background,
            "safe_area": profile.safe_area,
        },
        "metadata": metadata,
        "clip_info": {
            "start": clip_start,
            "end": clip_end,
            "duration": clip_duration,
            "viral_score": clip.get("viralScore", 0),
            "component_scores": clip.get("componentScores", {})
        }
    }


def batch_export(
    project_id: str,
    profile_name: str = "tiktok",
    export_format: str = "mp4"
) -> List[Dict[str, Any]]:
    """Export all clips from a project with a specific profile."""
    from backend.app.main import projects_db
    
    project = projects_db.get(project_id)
    if not project:
        return []
    
    profile = get_profile(profile_name)
    if not profile:
        profile = PROFILES["tiktok"]  # Default to TikTok
    
    clips = project.get("clips", [])
    project_name = project.get("video_url", "Project").split("=")[-1][:30] if "=" in project.get("video_url", "") else "Project"
    
    results = []
    for i, clip in enumerate(clips):
        export_data = prepare_export_settings(clip, profile, project_name)
        export_data["profile"] = profile_name
        results.append(export_data)
    
    return results


# Global export center instance
export_center = None