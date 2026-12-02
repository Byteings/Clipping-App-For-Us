# Clipping App - Agent Guidelines

## Project Overview
AI-powered viral clipping platform that takes YouTube/Instagram/TikTok URLs and generates 10 professionally edited short-form clips with viral intelligence scoring.

## Key Components
- **Frontend**: React + TypeScript + Vite + Tailwind CSS
- **Backend**: Python FastAPI
- **Video Processing**: FFmpeg, PySceneDetect, OpenCV
- **AI/ML**: Whisper transcription, modular viral scoring engine
- **Database**: SQLite (local), extensible to PostgreSQL
- **Desktop**: Tauri 2 wrapper

## Commands
- `npm run dev` - Start frontend dev server
- `python -m uvicorn app.main:app --reload` - Start backend
- `tauri dev` - Start desktop application

## Architecture
- Modular AI provider system (local + OpenAI-compatible)
- Async processing pipeline with 13 stages
- Project-based workflow with history
- Export center with platform profiles

## Development Rules
- No fake processing or placeholder functionality
- Actual video pipeline implementation
- Real AI integration, not simulated
- Premium, professional UI throughout
- Error handling and user feedback required