# AI Clipping Platform - Windows Installation & Startup Guide

## Prerequisites

- Windows 10 or Windows 11
- Python 3.12 installed
- Git (optional, for version control)
- FFmpeg (added to PATH during installation)

## Step 1: Install Dependencies

1. **Install Python**: Download from https://python.org if not already installed
   - During installation, check "Add Python to PATH"

2. **Install FFmpeg**: 
   - Download from https://ffmpeg.org/download.html
   - Or use Chocolatey: `choco install ffmpeg`
   - Add FFmpeg to System PATH after installation

3. **Clone or download the project**:
   - Extract the `Clipping App` folder to your desired location

## Step 2: Install Backend Dependencies

Open Command Prompt (cmd) or PowerShell and run:

```cmd
cd C:\Users\user\OneDrive\Documents\Clipping App\backend
pip install fastapi uvicorn python-multipart python-jose cffi ffmpeg-python openai-whisper
```

## Step 3: Install Frontend Dependencies

```cmd
cd C:\Users\user\OneDrive\Documents\Clipping App\frontend
npm install
npm run dev
```

## Step 4: Start the Application

### Option A: Start both servers separately

**Terminal 1 - Backend:**
```cmd
cd C:\Users\user\OneDrive\Documents\Clipping App\backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```cmd
cd C:\Users\user\OneDrive\Documents\Clipping App\frontend
npm run dev
```

### Option B: Start with a single script (recommended)

I've created a startup script that launches both servers:

```cmd
cd C:\Users\user\OneDrive\Documents\Clipping App
start-both.bat
```

Or manually run the included script:
```cmd
python start_application.py
```

## Step 5: Access the Application

Once both servers are running:

- **Open your browser** and go to: http://localhost:3000
- **Backend API**: http://localhost:8000 (internal use)
- The application will automatically proxy API calls between frontend and backend

## Using the Application

### 1. Create a New Project
- Paste a YouTube, Instagram, or TikTok video URL in the input field
- Click "Generate 10 Clips"
- The application will validate the URL and start the processing pipeline

### 2. Processing Pipeline
The application will automatically:
1. Validate the URL and detect the platform
2. Extract video metadata and audio
3. Transcribe speech-to-text using Whisper AI
4. Detect scenes and key moments
5. Analyze content for viral potential
6. Generate 10 ranked clips with viral scores
7. Add automatic subtitles/captions
8. Apply vertical reframing (9:16 aspect ratio)
9. Render and export clips

### 3. AI Editing Assistant
After clips are generated, you can:
- Click the "AI Assistant" panel on the right
- Type natural language instructions like:
  - "Make clip 1 more engaging"
  - "Add animated captions"
  - "Remove silence from clip 3"
  - "Make captions bigger"
  - "Change clip 2 to vertical format"
  - "Add a hook at the beginning"
  - "Cut out the boring parts"
  - "Make this clip 30 seconds"
  - "Change the editing style to gaming"

### 4. Export Center
- Select a clip and choose a platform profile:
  - **TikTok**: 9:16 vertical, 1080×1920, bold captions
  - **YouTube Shorts**: 9:16 vertical, 1080×1920, title/description suggestions
  - **Instagram Reels**: 9:16 vertical, 1080×1920, reel-specific metadata
- Click "Export" to render and download
- Filenames follow the format: `ProjectName_Clip01_TikTok.mp4`

### 5. Platform Profiles
- **TikTok**: Vertical 9:16, 1080×1920, safe area warnings, fyp/hashtag suggestions
- **YouTube Shorts**: Vertical 9:16, 1080×1920, suggested titles and descriptions
- **Instagram Reels**: Vertical 9:16, 1080×1920, reel-specific captions and hashtags

### 6. Reusable Presets
- Save editing presets for future projects
- Apply consistent styles across all clips
- Configure default durations, caption styles, and platform settings

## Project Structure

The application stores projects locally with:
- Original video URL and metadata
- Generated clips with timestamps and viral scores
- AI analysis and content detection
- Editing history and applied changes
- Export settings and filenames

Projects are saved in: `C:\Users\user\OneDrive\Documents\Clipping App\projects\`

## Troubleshooting

### Common Issues

1. **FFmpeg not found**:
   - Ensure FFmpeg is installed and added to Windows PATH
   - Or specify the full path to ffmpeg.exe

2. **Memory errors during processing**:
   - Shorter videos process more efficiently
   - The application uses temporary files and cleans up automatically

3. **URL validation failed**:
   - Ensure the URL is from a supported platform (YouTube, Instagram, TikTok)
   - Some restricted or age-limited videos may not be accessible

4. **Processing takes too long**:
   - Processing time depends on video length and complexity
   - Typical 5-minute videos take 30-60 seconds to process

5. **Assistant not responding**:
   - Ensure the processing pipeline has completed (status should show "completed")
   - The assistant references actual clip data after processing

### Logs

- Backend logs: Console output where uvicorn is running
- Frontend logs: Browser console (F12)
- Project-specific logs are stored in each project directory

## Security & Privacy

- Video URLs are processed locally where possible
- No video content is stored permanently - only metadata and clip timestamps
- Export files are saved to your chosen location
- The application respects platform terms of service and copyright

## Future Enhancements

- Tauri 2 desktop wrapper for native Windows application
- Direct platform publishing (TikTok, YouTube, Instagram APIs)
- Advanced AI models for better viral prediction
- Batch processing and queue management
- Local AI model support (Ollama, etc.)
- Cloud backup and project synchronization

## Need Help?

For issues or questions, check the console output for error messages or contact support.