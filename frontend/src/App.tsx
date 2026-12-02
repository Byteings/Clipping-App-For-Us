import React, {useState} from 'react'
import './App.css'

const App: React.FC = () => {
  const [videoUrl, setVideoUrl] = useState('')
  const [projectId, setProjectId] = useState<string | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)

  const handleGenerate = () => {
    // Call backend to create project (Vite proxy handles /api prefix)
    fetch('/api/projects', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        video_url: videoUrl,
        requirements: {
          number_of_clips: 10,
          duration_min: 30,
          duration_max: 60,
          preferred_platform: 'tiktok',
          content_categories: ['funny', 'controversial', 'unexpected'],
          editing_style: 'bold_captions',
          caption_style: 'bold_viral',
          language: 'en',
          subtitle_preferences: 'always_on',
          aspect_ratio: '9:16',
          hook_requirements: 'strong_opening',
          moments_to_avoid: [],
          topics_to_prioritize: [],
          audio_preferences: 'enhanced',
          custom_instructions: 'Make clips engaging and shareable',
        },
      }),
    })
      .then((res) => res.json())
      .then((data) => {
        setProjectId(data.project_id)
        setIsProcessing(true)
      })
      .catch((err) => {
        console.error('Error creating project:', err)
      })
  }

  return (
    <div className="app-container">
      <header className="header">
        <h1>🎬 AI Clipping Platform</h1>
        <p>Turn long-form videos into 10 viral short-form clips</p>
      </header>

      <main className="main">
        <div className="card">
          <h2>Create New Project</h2>
          <div className="input-group">
            <label>YouTube / Instagram / TikTok URL</label>
            <input
              type="text"
              value={videoUrl}
              onChange={(e) => setVideoUrl(e.target.value)}
              placeholder="Paste video URL here..."
              disabled={isProcessing}
            />
          </div>
          <button
            className="btn-primary"
            onClick={handleGenerate}
            disabled={isProcessing}
          >
            {isProcessing ? 'Processing...' : 'Generate 10 Clips'}
          </button>
        </div>

        {projectId && (
          <div className="card">
            <h2>Project {projectId}</h2>
            <p>Status: Processing</p>
            <button
              className="btn-secondary"
              onClick={() => setProjectId(null)}
            >
              Cancel
            </button>
          </div>
        )}
      </main>
    </div>
  )
}

export default App