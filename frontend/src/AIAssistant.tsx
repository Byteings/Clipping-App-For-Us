import React, {useState, useEffect} from 'react'
import './App.css'

interface ClipInfo {
  id: string
  title: string
  start: number
  end: number
  duration: number
  viralScore: number
  status: 'pending' | 'generated' | 'edited' | 'exported'
}

interface AssistantMessage {
  id: string
  text: string
  isUser: boolean
  timestamp: number
}

const AIAssistant: React.FC = ({projectId}: {projectId: string | null}) => {
  const [messages, setMessages] = useState<AssistantMessage[]>([])
  const [input, setInput] = useState('')
  const [isProcessing, setIsProcessing] = useState(false)
  const [showAssistant, setShowAssistant] = useState(false)

  // Toggle assistant visibility
  useEffect(() => {
    setShowAssistant(true)
  }, [projectId])

  // Send message to assistant
  const sendMessage = async (text: string) => {
    if (!text.trim() || isProcessing) return

    setIsProcessing(true)
    const userMessage: AssistantMessage = {
      id: Date.now().toString(),
      text: text,
      isUser: true,
      timestamp: Date.now(),
    }
    setMessages(prev => [...prev, userMessage])
    setInput('')

    try {
      // Call backend assistant endpoint
      const response = await fetch(`/api/assistant`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          projectId,
          message: text,
        }),
      })

      const data = await response.json()
      
      if (data.error) {
        const errorMsg: AssistantMessage = {
          id: (Date.now() + 1).toString(),
          text: `Error: ${data.error}`,
          isUser: false,
          timestamp: Date.now(),
        }
        setMessages(prev => [...prev, errorMsg])
      } else {
        // Add assistant response
        const assistantMsg: AssistantMessage = {
          id: (Date.now() + 2).toString(),
          text: data.response,
          isUser: false,
          timestamp: Date.now(),
        }
        setMessages(prev => [...prev, assistantMsg])
      }
    } catch (err) {
      console.error('Assistant error:', err)
      const errorMsg: AssistantMessage = {
        id: (Date.now() + 1).toString(),
        text: 'Sorry, I encountered an error. Please try again.',
        isUser: false,
        timestamp: Date.now(),
      }
      setMessages(prev => [...prev, errorMsg])
    } finally {
      setIsProcessing(false)
    }
  }

  // Handle Enter key
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      sendMessage(input)
    }
  }

  return (
    <div className="assistant-panel" style={{display: showAssistant ? 'block' : 'none'}}>
      <div className="assistant-header">
        <h3>AI Editing Assistant</h3>
        <button 
          className="btn-close"
          onClick={() => setShowAssistant(false)}
          title="Close assistant"
        >
          ✕
        </button>
      </div>

      <div className="assistant-messages" style={{
        height: `calc(100vh - 300px)`,
        overflowY: 'auto',
        padding: '1rem',
        background: '#16161e',
        borderRadius: '8px 8px 0 0',
      }}>
        {messages.map(msg => (
          <div 
            key={msg.id}
            style={{
              marginBottom: '1rem',
              display: msg.isUser ? 'flex' : 'block',
              justifyContent: msg.isUser ? 'flex-end' : 'flex-start',
            }}
          >
            <div 
              style={{
                maxWidth: '80%',
                padding: '0.5rem 0.75rem',
                borderRadius: '12px',
                fontSize: '0.875rem',
                lineHeight: '1.4',
              }}
            >
              {msg.isUser
                ? <div style={{background: 'linear-gradient(135deg, #ff6b35, #feb42d)', color: '#0a0a0f'}}>
                    You: {msg.text}
                  </div>
                : <div style={{background: '#2a2a36', color: '#e8e8ec'}}>
                    AI: {msg.text}
                  </div>}
              </div>
            </div>
          </div>
        ))}
        {messages.length === 0 && (
          <div style={{color: '#6b6b80', padding: '1rem', textAlign: 'center'}}>
            Ask me to edit a clip, generate captions, or change settings
          </div>
        )}
      </div>

      <div className="assistant-input" style={{
        padding: '1rem',
        background: '#0a0a0f',
        borderTop: '1px solid #2a2a36',
        borderRadius: '0 0 8px 8px',
      }}>
        <div style={{{display: 'flex', gap: '0.5'}}}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type an editing instruction..."
            disabled={isProcessing}
            style={{
              flex: 1,
              padding: '0.5rem 0.75rem',
              background: '#0d0d14',
              border: '1px solid #3a3a4a',
              borderRadius: '20px',
              color: '#e8e8ec',
              fontSize: '0.875rem',
            }}
          />
          <button
            onClick={sendMessage}
            disabled={isProcessing || !input.trim()}
            style={{
              padding: '0.5rem 1rem',
              background: input.trim() ? '#ff6b35' : '#5a5a6a',
              color: '#0a0a0f',
              border: 'none',
              borderRadius: '20px',
              fontWeight: '500',
              cursor: input.trim() ? 'pointer' : 'not-allowed',
            }}
          >
            Send
          </button>
        </div>
        {isProcessing && (
          <span style={{marginLeft: '0.5rem', color: '#6b6b80', fontSize: '0.75rem'}}>
            Sending...
          </span>
        )}
      </div>
    </div>
  )
}

export default AIAssistant