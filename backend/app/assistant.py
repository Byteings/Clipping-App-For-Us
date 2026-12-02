"""AI Assistant endpoint for the Clipping Platform."""

from fastapi import APIRouter, HTTPException
from typing import Optional
import json

router = APIRouter()


@router.post("/assistant")
async def assistant_request(
    project_id: str,
    message: str,
):
    """Handle AI assistant requests for clip editing."""
    
    from backend.app.main import projects_db
    
    project = projects_db.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Parse the user's message
    msg = message.lower().strip()
    
    # Check what the project contains
    clips = project.get('clips', [])
    requirements = project.get('requirements', {})
    
    # Generate response based on message content
    response = ""
    
    # Clip-related requests
    if any(word in msg for word in ['clip', 'clips']):
        if 'clip 1' in msg or 'first clip' in msg:
            clip = clips[0] if clips else None
            if clip:
                response = f"Clip 1 runs from {clip.get('start', 0)}s to {clip.get('end', 0)}s ({clip.get('duration', 0)}s). Viral score: {clip.get('viralScore', 0)}/100. Would you like me to trim it, add captions, or make other edits?"
            else:
                response = "No clips have been generated yet. Would you like me to start the processing pipeline?"
        elif 'clip 2' in msg or 'second clip' in msg:
            clip = clips[1] if len(clips) > 1 else None
            if clip:
                response = f"Clip 2 runs from {clip.get('start', 0)}s to {clip.get('end', 0)}s ({clip.get('duration', 0)}s). Viral score: {clip.get('viralScore', 0)}/100. What would you like to edit?"
            else:
                response = "Only clip 1 is available. Would you like me to generate more clips?"
        elif 'all clips' in msg or 'every clip' in msg:
            if clips:
                scores = [c.get('viralScore', 0) for c in clips]
                response = f"I have {len(clips)} clips generated. Viral scores range from {min(scores)}/100 to {max(scores)}/100. Which clip would you like to focus on?"
            else:
                response = "No clips have been generated yet."
        elif 'score' in msg or 'rank' in msg:
            if clips:
                sorted_clips = sorted(clips, key=lambda c: c.get('viralScore', 0), reverse=True)
                response = "Clip ranking by viral potential:\n"
                for i, clip in enumerate(sorted_clips[:3]):
                    response += f"{i+1}. Clip {clip.get('id', i)}: {clip.get('viralScore', 0)}/100 - {clip.get('title', 'Unnamed')}\n"
                response += "\nWould you like me to focus on the top-rated clip?"
            else:
                response = "No clips to rank."
    
    # Editing requests
    elif any(word in msg for word in ['edit', 'trim', 'cut', 'remove']):
        if 'silence' in msg or 'pause' in msg:
            response = "I can remove silence and pauses from clips. This will make them more punchy and engaging for short-form content. Which clip should I process?"
        elif 'caption' in msg or 'subtitle' in msg:
            response = "I can add or modify captions for your clips. I can use various styles like MrBeast-style bold captions, minimal subtitles, or gaming captions. Which clip and what style preference?"
        elif 'zoom' in msg:
            response = "I can add zoom effects to emphasize speaking moments. This works well for keeping viewers engaged. Which clip should I enhance?"
        elif 'style' in msg or 'preset' in msg:
            response = "I have several editing presets: MrBeast-style, minimal subtitles, bold viral captions, gaming captions, podcast captions, and clean professional. Which style would you like to apply?"
        elif 'duration' in msg:
            response = "I can adjust clip durations. Short-form platforms prefer 15-60 second clips. What duration would you like for which clip?"
        else:
            response = "I can help you edit clips in several ways: trim silence, add captions, change styles, adjust duration, add zoom effects, or change the editing style. What would you like to do?"
    
    # Requirements requests
    elif any(word in msg for word in ['requirement', 'preset', 'settings']):
        if 'save' in msg or 'preset' in msg:
            response = "I can help you save editing presets for future use. Would you like to save the current clip settings as a preset?"
        elif 'apply' in msg:
            response = "I can apply reusable editing presets. What preset would you like to apply, or should I create one based on your requirements?"
        else:
            response = f"Current requirements: {requirements.get('number_of_clips', 10)} clips, duration {requirements.get('duration_min', 30)}-{requirements.get('duration_max', 60)}s. Would you like to modify these?"
    
    # Default response
    else:
        response = "I'm the AI editing assistant for your clipping platform. I can help you with: clip trimming, caption generation, style changes, duration adjustment, viral scoring, and export preparation. What would you like to work on?"
    
    return {
        "response": response,
        "error": None,
    }


# For direct import
assistant = assistant_request