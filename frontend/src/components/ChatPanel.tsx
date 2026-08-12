import { useCallback, useEffect, useRef, useState } from 'react'
import type { ChatMessage, AgentTraceStep, ValidationReport } from '../types'
import { openPipelineSocket } from '../api'
import ValidationReportCard from './ValidationReport'
import FileUpload from './FileUpload'
import './ChatPanel.css'

interface Props {
  onTraceStep: (step: AgentTraceStep) => void
  onActiveAgentsChange: (agents: Set<string>) => void
  onRunComplete: () => void
  uploadedFilePath: string | null
  onFileUploaded: (path: string, name: string) => void
}

let msgCounter = 0
function newId() { return `msg-${++msgCounter}` }

const QUICK_PROMPTS = [
  { label: '🔍 Validate customers', msg: 'validate customer file at data/incoming/sample_customers.csv' },
  { label: '🩹 Test healing', msg: 'validate customer file at data/incoming/bad_customers.csv' },
  { label: '📋 Last run', msg: 'what happened in the last run?' },
  { label: '📜 Run history', msg: 'show history' },
]

export default function ChatPanel({ onTraceStep, onActiveAgentsChange, onRunComplete, uploadedFilePath, onFileUploaded }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: newId(),
      role: 'system',
      content: '👋 Welcome to the **Multi-Agent AI System**. I am Agent 1 — your conversational interface. You can ask me to validate a CSV file, check the last run, or explore run history.',
      timestamp: new Date(),
    },
  ])
  const [input, setInput] = useState('')
  const [isRunning, setIsRunning] = useState(false)
  const [sourceType, setSourceType] = useState('customer')
  const bottomRef = useRef<HTMLDivElement>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const appendMessage = useCallback((msg: ChatMessage) => {
    setMessages((prev) => [...prev, msg])
  }, [])

  const updateLastAssistant = useCallback((updater: (m: ChatMessage) => ChatMessage) => {
    setMessages((prev) => {
      const idx = [...prev].reverse().findIndex((m) => m.role === 'assistant')
      if (idx === -1) return prev
      const realIdx = prev.length - 1 - idx
      const updated = [...prev]
      updated[realIdx] = updater(updated[realIdx])
      return updated
    })
  }, [])

  const sendMessage = useCallback(
    (text: string) => {
      if (!text.trim() || isRunning) return

      const userMsg: ChatMessage = {
        id: newId(),
        role: 'user',
        content: text.trim(),
        timestamp: new Date(),
      }
      appendMessage(userMsg)
      setInput('')

      const loadingMsg: ChatMessage = {
        id: newId(),
        role: 'assistant',
        content: '',
        timestamp: new Date(),
        isLoading: true,
        agentTrace: [],
      }
      appendMessage(loadingMsg)
      setIsRunning(true)

      const activeSet = new Set<string>()
      const traceSteps: AgentTraceStep[] = []

      const payload: { message: string; file_path?: string; source_type?: string } = {
        message: text.trim(),
      }
      if (uploadedFilePath) payload.file_path = uploadedFilePath
      if (sourceType) payload.source_type = sourceType

      // Check if message mentions a path — override
      const pathMatch = text.match(/data[\\/][^\s,]+\.csv/)
      if (pathMatch) payload.file_path = pathMatch[0].replace(/\\/g, '/')

      wsRef.current = openPipelineSocket(
        payload,
        (event) => {
          const e = event as Record<string, unknown>

          if (e.type === 'agent_step') {
            const agentId = (e.agent as string) || ''
            const step: AgentTraceStep = {
              agent: agentId,
              status: (e.status as string) || 'running',
              timestamp: new Date(),
              errors: (e.errors as unknown[]) || [],
              warnings: (e.warnings as unknown[]) || [],
              healing_status: e.healing_status as string | undefined,
            }
            traceSteps.push(step)
            activeSet.add(agentId)
            onTraceStep(step)
            onActiveAgentsChange(new Set(activeSet))

            updateLastAssistant((m) => ({
              ...m,
              agentTrace: [...(m.agentTrace || []), step],
            }))
          }

          if (e.type === 'pipeline_done') {
            activeSet.clear()
            onActiveAgentsChange(new Set())

            const vr = e.validation_report as ValidationReport | undefined
            const healingActions = (e.healing_actions as string[]) || []
            const healingStatus = e.healing_status as string | undefined
            const lineageSummary = e.lineage_summary as string | undefined
            const finalResponse = (e.final_response as string) || ''

            updateLastAssistant((m) => ({
              ...m,
              isLoading: false,
              content: finalResponse,
              runId: e.run_id as string | undefined,
              status: e.status as string,
              validationReport: vr,
              healingActions,
              healingStatus,
              lineageSummary,
            }))
            setIsRunning(false)
            onRunComplete()
          }

          if (e.type === 'error') {
            updateLastAssistant((m) => ({
              ...m,
              isLoading: false,
              content: `❌ Pipeline error: ${e.message as string}`,
              status: 'error',
            }))
            setIsRunning(false)
            onActiveAgentsChange(new Set())
          }
        },
        () => {
          setIsRunning(false)
          onActiveAgentsChange(new Set())
        },
      )
    },
    [isRunning, uploadedFilePath, sourceType, appendMessage, updateLastAssistant, onTraceStep, onActiveAgentsChange, onRunComplete],
  )

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage(input)
    }
  }

  // Auto-resize textarea
  const handleInput = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value)
    const ta = textareaRef.current
    if (ta) {
      ta.style.height = 'auto'
      ta.style.height = Math.min(ta.scrollHeight, 120) + 'px'
    }
  }

  return (
    <div className="cp-root">
      {/* Header */}
      <div className="cp-header">
        <div className="cp-header-left">
          <div className="cp-logo">
            <span className="cp-logo-icon">🤖</span>
            <div>
              <div className="cp-logo-title">Multi-Agent AI</div>
              <div className="cp-logo-sub">6-Agent Orchestration Pipeline</div>
            </div>
          </div>
        </div>
        <div className="cp-header-right">
          <div className={`cp-status-dot ${isRunning ? 'cp-status-running' : 'cp-status-idle'}`} />
          <span className="cp-status-text">{isRunning ? 'Pipeline Running' : 'Ready'}</span>
        </div>
      </div>

      {/* Messages */}
      <div className="cp-messages">
        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} />
        ))}
        <div ref={bottomRef} />
      </div>

      {/* Quick prompts */}
      {!isRunning && (
        <div className="cp-quick-prompts">
          {QUICK_PROMPTS.map((p) => (
            <button
              key={p.label}
              className="cp-quick-btn"
              onClick={() => sendMessage(p.msg)}
              id={`qp-${p.label.replace(/\s+/g, '-').toLowerCase()}`}
            >
              {p.label}
            </button>
          ))}
        </div>
      )}

      {/* Upload + Source type row */}
      <div className="cp-upload-row">
        <div className="cp-upload-wrap">
          <FileUpload onUploaded={onFileUploaded} />
        </div>
        <div className="cp-source-wrap">
          <label className="cp-source-label">Source</label>
          <select
            className="cp-source-select"
            value={sourceType}
            onChange={(e) => setSourceType(e.target.value)}
            id="cp-source-select"
          >
            <option value="customer">Customer</option>
            <option value="order">Order</option>
            <option value="product">Product</option>
          </select>
        </div>
      </div>

      {/* Input */}
      <div className="cp-input-row">
        <textarea
          ref={textareaRef}
          className="cp-input"
          value={input}
          onChange={handleInput}
          onKeyDown={handleKeyDown}
          placeholder="Ask me anything — e.g. 'validate customer file at data/incoming/sample_customers.csv'"
          rows={1}
          disabled={isRunning}
          id="cp-message-input"
        />
        <button
          className={`btn btn-primary cp-send-btn ${isRunning ? 'cp-send-loading' : ''}`}
          onClick={() => sendMessage(input)}
          disabled={isRunning || !input.trim()}
          id="cp-send-btn"
        >
          {isRunning ? <span className="animate-spin">⟳</span> : '↑'}
        </button>
      </div>
    </div>
  )
}

/* ---- Message bubble ---- */
function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === 'user'
  const isSystem = message.role === 'system'

  return (
    <div className={`cp-msg-wrap ${isUser ? 'cp-msg-wrap-user' : ''} animate-fade-in-up`}>
      {!isUser && (
        <div className="cp-msg-avatar">
          {isSystem ? '🔧' : '🤖'}
        </div>
      )}

      <div className={`cp-msg-bubble ${isUser ? 'cp-msg-user' : isSystem ? 'cp-msg-system' : 'cp-msg-assistant'}`}>
        {message.isLoading ? (
          <div className="cp-msg-loading">
            <span className="typing-dot" />
            <span className="typing-dot" />
            <span className="typing-dot" />
            {(message.agentTrace?.length ?? 0) > 0 && (
              <span className="cp-msg-loading-text">
                {message.agentTrace![message.agentTrace!.length - 1].agent.replace(/_agent$/, '').replace(/_/g, ' ')} running…
              </span>
            )}
          </div>
        ) : (
          <>
            <div className="cp-msg-text">{renderMarkdown(message.content)}</div>

            {message.runId && (
              <div className="cp-msg-run-id">
                Run: <span className="cp-msg-run-id-val">{message.runId}</span>
              </div>
            )}

            {message.healingActions && message.healingActions.length > 0 && (
              <div className="cp-msg-healing">
                <div className="cp-msg-healing-title">🩹 Self-Healing Actions</div>
                {message.healingActions.map((a, i) => (
                  <div key={i} className="cp-msg-healing-item">• {a}</div>
                ))}
              </div>
            )}

            {message.validationReport && (
              <ValidationReportCard report={message.validationReport} />
            )}

            {message.lineageSummary && !message.validationReport && (
              <div className="cp-msg-lineage">
                <div className="cp-msg-lineage-title">📋 Lineage Summary</div>
                <pre className="cp-msg-lineage-body">{message.lineageSummary}</pre>
              </div>
            )}
          </>
        )}

        <div className="cp-msg-time">
          {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>

      {isUser && (
        <div className="cp-msg-avatar cp-msg-avatar-user">👤</div>
      )}
    </div>
  )
}

function renderMarkdown(text: string): React.ReactNode {
  // Basic bold/code rendering
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g)
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={i}>{part.slice(2, -2)}</strong>
    }
    if (part.startsWith('`') && part.endsWith('`')) {
      return <code key={i} className="cp-inline-code">{part.slice(1, -1)}</code>
    }
    return <span key={i}>{part}</span>
  })
}
