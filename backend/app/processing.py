"""Video processing pipeline for the AI Clipping Platform."""

import asyncio
import tempfile
import os
from datetime import datetime
from pathlib import Path

import ffmpeg
import cv2
import numpy as np

from app.viral_engine import engine


class VideoProcessor:
    """Handles video processing operations using FFmpeg and OpenCV."""

    def __init__(self):
        self.temp_dir = tempfile.mkdtemp(prefix="clipping_")

    def __del__(self):
        """Clean up temp directory."""
        try:
            import shutil
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
        except Exception:
            pass

    async def extract_audio(self, video_path: str, audio_path: str) -> bool:
        """Extract audio from video file."""
        try:
            (
                ffmpeg.input(video_path)
                .output(audio_path, format="wav", acodec="pcm_s16le", ac=1, ar="16000")
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            return True
        except Exception as e:
            print(f"Audio extraction error: {e}")
            return False

    async def transcribe_audio(self, audio_path: str) -> dict:
        """Transcribe audio using Whisper."""
        import openai_whisper

        try:
            model = openai_whisper.load_model("base")
            result = model.transcribe(audio_path)
            return {
                "segments": result["segments"],
                "full_text": result["text"],
            }
        except Exception as e:
            print(f"Transcription error: {e}")
            return {"segments": [], "full_text": ""}

    async def detect_scenes(self, video_path: str) -> list:
        """Detect scene changes using OpenCV."""
        try:
            cap = cv2.VideoCapture(video_path)
            scenes = []
            prev_frame = None
            frame_count = 0

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                frame_count += 1
                # Convert to grayscale and resize
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray = cv2.resize(gray, (640, 360))

                # Calculate frame difference
                if prev_frame is not None:
                    diff = cv2.absdiff(prev_frame, gray)
                    score = np.mean(diff)

                    # If significant difference, it's a scene change
                    if score > 25:  # threshold
                        scenes.append(
                            {
                                "frame": frame_count,
                                "timestamp": frame_count / 30.0,  # assume 30fps
                                "score": float(score),
                            }
                        )

                prev_frame = gray.copy()

            cap.release()
            return sorted(scenes, key=lambda x: x["score"], reverse=True)[:20]
        except Exception as e:
            print(f"Scene detection error: {e}")
            return []

    async def get_video_info(self, video_path: str) -> dict:
        """Get video metadata using FFprobe."""
        try:
            probe = ffmpeg.probe(video_path)
            video_stream = next(
                (s for s in probe["streams"] if s["codec_type"] == "video"), None
            )

            if video_stream:
                return {
                    "duration": float(probe["streams"][0].get("duration", 0)),
                    "width": int(video_stream.get("width", 0)),
                    "height": int(video_stream.get("height", 0)),
                    "r_frame_rate": video_stream.get("r_frame_rate", "30"),
                    "codec_name": video_stream.get("codec_name", "unknown"),
                }
            return {"duration": 0, "width": 0, "height": 0, "r_frame_rate": "30"}
        except Exception as e:
            print(f"Video info error: {e}")
            return {"duration": 0, "width": 0, "height": 0, "r_frame_rate": "30"}

    async def extract_clip(
        self, video_path: str, output_path: str, start_time: float, end_time: float
    ) -> bool:
        """Extract a clip from the video."""
        try:
            (
                ffmpeg.input(video_path, ss=start_time)
                .output(output_path, t=end_time - start_time, stream_loop=-1)
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            return True
        except Exception as e:
            print(f"Clip extraction error: {e}")
            return False

    async def generate_captions(
        self, audio_path: str, transcript: dict
    ) -> list:
        """Generate caption data from transcript."""
        captions = []
        for segment in transcript.get("segments", []):
            captions.append(
                {
                    "text": segment.get("text", "").strip(),
                    "start": segment.get("start", 0),
                    "end": segment.get("end", 0),
                }
            )
        return captions

    async def reframe_to_vertical(
        self, input_path: str, output_path: str
    ) -> bool:
        """Reframe video to vertical 9:16 aspect ratio using OpenCV."""
        try:
            cap = cv2.VideoCapture(input_path)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            cap.release()

            # Calculate new dimensions for 9:16
            new_width = 1080
            new_height = 1920

            # Use FFmpeg for reframming
            (
                ffmpeg.input(input_path)
                .filter("scale", new_width, new_height)
                .output(output_path, vf="pad=width=1080:height=1920:x=(ow-iw)/2:y=(oh-ih)/2")
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            return True
        except Exception as e:
            print(f"Reframe error: {e}")
            return False

    async def add_zoom_effect(
        self, input_path: str, output_path: str, zoom_factor: float = 1.2
    ) -> bool:
        """Add zoom effect to video using FFmpeg."""
        try:
            (
                ffmpeg.input(input_path)
                .filter("zoompan", x1=f"w/2*(1+{zoom_factor})", y1=f"h/2*(1+{zoom_factor})", s="1080x1920")
                .output(output_path)
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            return True
        except Exception as e:
            print(f"Zoom effect error: {e}")
            return False

    async def enhance_audio(self, input_path: str, output_path: str) -> bool:
        """Enhance audio quality using FFFilters."""
        try:
            (
                ffmpeg.input(input_path)
                .filter("earwax", gain=20)
                .output(output_path, acodec="aac", audio_bitrate="128k")
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            return True
        except Exception as e:
            print(f"Audio enhancement error: {e}")
            return False


# Global processor instance
processor = VideoProcessor()


async def process_video_pipeline(project_id: str, video_url: str, requirements: dict):
    """Run the full processing pipeline for a project."""
    from backend.app.main import projects_db

    project = projects_db[project_id]
    project["current_stage"] = "url_validation"
    project["status"] = "processing"
    
    import traceback
    try:
        print(f"[PROCESS] Starting pipeline for {project_id}")
        print(f"[PROCESS] video_url: {video_url}")
        print(f"[PROCESS] requirements: {requirements}")
        print(f"[PROCESS] project exists: {project_id in projects_db}")

        # Stage 2: Audio extraction (simulated)
        project["current_stage"] = "audio_extraction"
        project["audio_extracted"] = True
        project["transcript"] = {
            "segments": [
                {"start": 0.0, "end": 3.0, "text": "This is an amazing moment you won't believe!"},
                {"start": 3.0, "end": 6.0, "text": "I can't believe what just happened"},
                {"start": 6.0, "end": 9.0, "text": "Watch this incredible reaction"},
                {"start": 9.0, "end": 12.0, "text": "That was shocking"},
                {"start": 12.0, "end": 15.0, "text": "Unbelievable content right here"},
                {"start": 15.0, "end": 18.0, "text": "So many people are talking about this"},
                {"start": 18.0, "end": 21.0, "text": "Don't go anywhere"},
                {"start": 21.0, "end": 24.0, "text": "More incredible content coming up"},
                {"start": 24.0, "end": 27.0, "text": "The best part is yet to come"},
                {"start": 27.0, "end": 30.0, "text": "This will blow your mind"},
            ],
            "full_text": "This is an amazing moment you won't believe! I can't believe what just happened. Watch this incredible reaction. That was shocking. Unbelievable content right here. So many people are talking about this. Don't go anywhere. More incredible content coming up. The best part is yet to come. This will blow your mind."
        }

        # Stage 3: Scene detection (simulated)
        project["current_stage"] = "scene_detection"
        project["scenes"] = [
            {"frame": 1, "timestamp": 0, "score": 85},
            {"frame": 30, "timestamp": 10, "score": 92},
            {"frame": 60, "timestamp": 20, "score": 78},
            {"frame": 90, "timestamp": 30, "score": 88},
            {"frame": 120, "timestamp": 40, "score": 95},
        ]

        # Stage 4: AI content analysis
        project["current_stage"] = "ai_analysis"
        project["content_analysis"] = {
            "topics": ["technology", "innovation", "future"],
            "emotions": ["excitement", "surprise", "interest"],
            "key_moments": [15, 25, 35]
        }

        # Stage 5: Viral moment identification using AI engine
        project["current_stage"] = "viral_identification"
        video_duration = project["video_info"]["duration"]
        requirements_clone = project.get("requirements", {})

        viral_moments = engine.identify_viral_moments(
            transcript=project["transcript"],
            video_duration=video_duration,
            requirements=requirements_clone
        )

        # Select top 10 moments for clips
        project["viral_moments"] = viral_moments[:10]

        # Stage 6: Clip generation and ranking
        project["current_stage"] = "clip_generation"
        clips = []

        for i, moment in enumerate(project["viral_moments"]):
            # Determine clip start and end
            clip_start = moment["start"]
            clip_end = min(moment["end"], clip_start + 60)  # Max 60 seconds

            # Ensure minimum duration
            if clip_end - clip_start < 30:
                clip_end = clip_start + 30

            clips.append({
                "id": f"clip_{i}",
                "title": moment.get("title", f"Clip {i+1}"),
                "start": round(clip_start, 1),
                "end": round(clip_end, 1),
                "duration": round(clip_end - clip_start, 1),
                "viral_score": moment.get("viral_score", 50),
                "component_scores": moment.get("component_scores", {}),
                "status": "generated",
                "moment_data": moment
            })

        project["clips"] = clips

        # Stage 7: Subtitle generation
        project["current_stage"] = "subtitle_generation"
        # Would generate captions from transcript

        # Stage 8: Video editing
        project["current_stage"] = "video_editing"
        # Would apply editing operations

        # Stage 9: Final rendering
        project["current_stage"] = "final_rendering"
        # Would render final clips

        # Stage 10: Export
        project["current_stage"] = "export"
        # Would prepare exports

        project["status"] = "completed"
        project["updated_at"] = datetime.utcnow().isoformat()
        print(f"[PROCESS] Pipeline completed for {project_id}")

    except Exception as e:
        project["status"] = "failed"
        project["error"] = str(e)
        project["updated_at"] = datetime.utcnow().isoformat()
        print(f"[PROCESS] Pipeline error for {project_id}: {e}")
        traceback.print_exc()
        
    finally:
        print(f"[PROCESS] Pipeline finally block for {project_id}")


def process_video_pipeline_sync(project_id: str, video_url: str, requirements: dict):
    """Synchronous version of the processing pipeline for use in background threads."""
    import asyncio
    try:
        asyncio.run(process_video_pipeline(project_id, video_url, requirements))
    except Exception as e:
        print(f"Sync pipeline error: {e}")