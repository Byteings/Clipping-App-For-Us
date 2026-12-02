"""Viral Intelligence Engine for the AI Clipping Platform.

This module analyzes video content and identifies the most engaging moments
based on patterns associated with successful short-form content.
"""

import re
from typing import Dict, List, Any, Optional


class ViralScoreComponent:
    """A component of the viral score with its own weighting and calculation."""

    def __init__(self, name: str, weight: float, min_score: float = 0, max_score: float = 10):
        self.name = name
        self.weight = weight  # Weight contribution to total score (out of 100)
        self.min_score = min_score
        self.max_score = max_score

    def calculate(self, **kwargs) -> float:
        """Calculate the score component. Returns a value between min_score and max_score."""
        raise NotImplementedError


class HookStrength(ViralScoreComponent):
    """Score based on the first 1-3 seconds of the clip."""

    def calculate(self, transcript_segments: List[dict], clip_start: float, clip_end: float) -> float:
        """Analyze hook strength based on opening segments."""
        if not transcript_segments:
            return 0

        # Get the first few segments that fall within the hook period (first 3 seconds)
        hook_segments = [
            s for s in transcript_segments
            if s.get("start", 0) < 3.0
        ]

        if not hook_segments:
            return 0

        # Look for high-impact words or phrases in the hook
        high_impact_words = [
            "wow", "omg", "no way", "wait", "listen", "you won't believe",
            "shocking", "crazy", "insane", "unbelievable"
        ]

        hook_text = " ".join(
            s.get("text", "").lower() for s in hook_segments
        )

        score = 0
        for word in high_impact_words:
            if word in hook_text:
                score += 1

        # Normalize to 0-10 scale
        score = min(score * 2, 10)
        return round(score, 1)


class EngagementPotential(ViralScoreComponent):
    """Score based on engagement potential (likes, comments, shares)."""

    def calculate(self, **kwargs) -> float:
        """Base engagement potential score."""
        # In a real implementation, this would use historical data
        # For now, return a moderate base score
        return 5.0


class RetentionPotential(ViralScoreComponent):
    """Score based on retention potential (how long people watch)."""

    def calculate(self, transcript_segments: List[dict], clip_start: float, clip_end: float) -> float:
        """Analyze retention potential based on content structure."""
        if not transcript_segments:
            return 0

        # Look for engaging content patterns
        # Count sentences with questions, calls to action, or transitions
        engaging_patterns = ["?", "so", "but", "because", "now", "watch"]

        total_score = 0
        for segment in transcript_segments:
            text = segment.get("text", "").lower()
            for pattern in engaging_patterns:
                if pattern in text:
                    total_score += 1

        # Normalize to 0-10 scale
        score = min(total_score * 0.5, 10)
        return round(score, 1)


class EmotionalImpact(ViralScoreComponent):
    """Score based on emotional impact."""

    def calculate(self, **kwargs) -> float:
        """Base emotional impact score."""
        return 5.0


class Shareability(ViralScoreComponent):
    """Score based on shareability (how likely people are to share)."""

    def calculate(self, **kwargs) -> float:
        """Base shareability score."""
        return 5.0


class StandaloneContext(ViralScoreComponent):
    """Score based on whether the clip makes sense on its own."""

    def calculate(self, transcript_segments: List[dict], clip_start: float, clip_end: float) -> float:
        """Analyze standalone context."""
        if not transcript_segments:
            return 0

        # Check if the clip has a complete thought or joke
        complete_sentences = 0
        for segment in transcript_segments:
            text = segment.get("text", "").strip()
            if text.endswith((".", "!", "?")):
                complete_sentences += 1

        if not transcript_segments:
            return 0

        ratio = complete_sentences / len(transcript_segments)
        score = ratio * 10  # Scale to 0-10
        return round(min(score, 10), 1)


class ViralIntelligenceEngine:
    """Main viral intelligence engine that combines multiple scoring components."""

    def __init__(self):
        self.components = [
            HookStrength("hook_strength", 20.0),
            EngagementPotential("engagement_potential", 20.0),
            RetentionPotential("retention_potential", 20.0),
            EmotionalImpact("emotional_impact", 15.0),
            Shareability("shareability", 15.0),
            StandaloneContext("standalone_context", 10.0),
        ]
        self.total_weight = sum(c.weight for c in self.components)

    def score_clip(
        self,
        transcript_segments: List[dict],
        clip_start: float,
        clip_end: float,
        **kwargs
    ) -> Dict[str, Any]:
        """Score a clip based on viral potential.

        Returns a dict with component scores and total score out of 100.
        """
        component_scores = {}
        total_score = 0

        for component in self.components:
            try:
                # Try to call calculate with relevant kwargs
                if hasattr(component, 'calculate'):
                    score = component.calculate(
                        transcript_segments=transcript_segments,
                        clip_start=clip_start,
                        clip_end=clip_end,
                        **kwargs
                    )
                else:
                    score = component.calculate(**kwargs)

                # Clip to valid range
                score = max(component.min_score, min(component.max_score, score))
                component_scores[component.name] = score
                total_score += score * (component.weight / 10.0)  # Component weight scales to 100

            except Exception as e:
                component_scores[component.name] = 0
                print(f"Error calculating {component.name}: {e}")

        # Normalize to 0-100
        total_score = min(total_score, 100)
        total_score = round(total_score, 1)

        return {
            "total_score": total_score,
            "component_scores": component_scores,
            "engine_version": "1.0",
        }

    def identify_viral_moments(
        self,
        transcript: dict,
        video_duration: float,
        requirements: dict = None
    ) -> List[Dict[str, Any]]:
        """Identify the most viral moments in a video.

        Returns a list of scored moments with timestamps.
        """
        segments = transcript.get("segments", [])
        if not segments:
            return []

        moments = []
        min_clip_duration = requirements.get("duration_min", 30) if requirements else 30
        max_clip_duration = requirements.get("duration_max", 60) if requirements else 60

        # Group segments into potential clip moments
        # Use a sliding window approach to find engaging segments
        for i, segment in enumerate(segments):
            segment_text = segment.get("text", "").strip()
            segment_start = segment.get("start", 0)
            segment_end = segment.get("end", 0)

            # Skip very short segments
            if segment_end - segment_start < 1.0:
                continue

            # Calculate score for this potential clip
            score_result = self.score_clip(
                transcript_segments=segments[max(0, i-2):min(len(segments), i+3)],
                clip_start=segment_start,
                clip_end=segment_end,
            )

            # Determine clip duration based on content type
            suggested_duration = min(
                max_clip_duration,
                max(min_clip_duration, segment_end - segment_start)
            )

            moments.append({
                "start": segment_start,
                "end": min(segment_end, video_duration),
                "title": segment_text[:80] + "..." if len(segment_text) > 80 else segment_text,
                "viral_score": score_result["total_score"],
                "component_scores": score_result["component_scores"],
                "suggested_duration": round(suggested_duration, 1),
            })

        # Sort by viral score and return top moments
        moments.sort(key=lambda x: x["viral_score"], reverse=True)
        return moments[:15]  # Return top 15 potential moments


# Global engine instance
engine = ViralIntelligenceEngine()