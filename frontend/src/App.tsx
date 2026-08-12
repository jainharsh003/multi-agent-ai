import { useCallback, useState } from 'react'
import type { AgentTraceStep } from './types'
import ChatPanel from './components/ChatPanel'
import AgentTrace from './components/AgentTrace'
import AgentFlowDiagram from './components/AgentFlowDiagram'
import RunHistory from './components/RunHistory'
import './App.css'

export default function App() {
  const [traceSteps, setTraceSteps] = useState<AgentTraceStep[]>([])
  const [activeAgents, setActiveAgents] = useState<Set<string>>(new Set())
  const [isRunning, setIsRunning] = useState(false)
  const [uploadedFilePath, setUploadedFilePath] = useState<string | null>(null)
  const [_uploadedFileName, setUploadedFileName] = useState<string | null>(null)
  const [rightPanel, setRightPanel] = useState<'trace' | 'diagram' | 'history'>('trace')
  const [refreshHistoryKey, setRefreshHistoryKey] = useState(0)

  const handleTraceStep = useCallback((step: AgentTraceStep) => {
    setTraceSteps((prev) => [...prev, step])
    setIsRunning(true)
  }, [])

  const handleActiveAgents = useCallback((agents: Set<string>) => {
    setActiveAgents(new Set(agents))
    if (agents.size === 0) setIsRunning(false)
  }, [])

  const handleRunComplete = useCallback(() => {
    setIsRunning(false)
    setRefreshHistoryKey((k) => k + 1)
  }, [])

  const handleNewRun = useCallback(() => {
    setTraceSteps([])
    setActiveAgents(new Set())
  }, [])

  const handleFileUploaded = useCallback((path: string, name: string) => {
    setUploadedFilePath(path)
    setUploadedFileName(name)
  }, [])

  return (
    <div className="app-root">
      {/* Background gradient blobs */}
      <div className="app-blob app-blob-1" />
      <div className="app-blob app-blob-2" />
      <div className="app-blob app-blob-3" />

      <div className="app-layout">
        {/* LEFT — Chat panel */}
        <div className="app-left glass">
          <ChatPanel
            onTraceStep={handleTraceStep}
            onActiveAgentsChange={handleActiveAgents}
            onRunComplete={handleRunComplete}
            uploadedFilePath={uploadedFilePath}
            onFileUploaded={handleFileUploaded}
          />
        </div>

        {/* RIGHT — Tab panel */}
        <div className="app-right glass">
          {/* Tab bar */}
          <div className="app-tabs">
            <button
              className={`app-tab ${rightPanel === 'trace' ? 'app-tab-active' : ''}`}
              onClick={() => setRightPanel('trace')}
              id="tab-trace"
            >
              ⚡ Live Trace
              {isRunning && <span className="app-tab-dot" />}
            </button>
            <button
              className={`app-tab ${rightPanel === 'diagram' ? 'app-tab-active' : ''}`}
              onClick={() => setRightPanel('diagram')}
              id="tab-diagram"
            >
              🏗️ Architecture
            </button>
            <button
              className={`app-tab ${rightPanel === 'history' ? 'app-tab-active' : ''}`}
              onClick={() => setRightPanel('history')}
              id="tab-history"
            >
              📜 History
            </button>
          </div>

          {/* Tab content */}
          <div className="app-tab-body">
            {rightPanel === 'trace' && (
              <div className="app-trace-panel">
                <AgentTrace steps={traceSteps} isRunning={isRunning} />
                {traceSteps.length > 0 && !isRunning && (
                  <div className="app-clear-row">
                    <button className="btn btn-ghost" onClick={handleNewRun} id="clear-trace-btn">
                      Clear Trace
                    </button>
                  </div>
                )}
              </div>
            )}

            {rightPanel === 'diagram' && (
              <div className="app-diagram-panel">
                <AgentFlowDiagram
                  activeAgents={activeAgents}
                  traceSteps={traceSteps}
                />
              </div>
            )}

            {rightPanel === 'history' && (
              <div className="app-history-panel">
                <RunHistory key={refreshHistoryKey} />
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
