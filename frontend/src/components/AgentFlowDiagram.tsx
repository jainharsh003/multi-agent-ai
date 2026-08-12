import { type AgentTraceStep } from '../types'
import './AgentFlowDiagram.css'

interface Props {
  activeAgents: Set<string>
  traceSteps: AgentTraceStep[]
}

const AGENTS = [
  { id: 'conversational_agent', label: 'Agent 1', sub: 'Conversational Interface', icon: '💬', col: 1, row: 0 },
  { id: 'orchestrator_agent',   label: 'Agent 2', sub: 'Orchestration',            icon: '🎯', col: 1, row: 1 },
  { id: 'config_agent',         label: 'Agent 3', sub: 'Config-Driven',            icon: '⚙️',  col: 0, row: 2 },
  { id: 'validation_agent',     label: 'Agent 4', sub: 'Validation & Anomaly',     icon: '🔍', col: 1, row: 2 },
  { id: 'healing_agent',        label: 'Agent 5', sub: 'Self-Healing',             icon: '🩹', col: 2, row: 2 },
  { id: 'lineage_agent',        label: 'Agent 6', sub: 'Documentation & Lineage',  icon: '📋', col: 3, row: 2 },
]

function statusForAgent(id: string, steps: AgentTraceStep[]): 'idle' | 'done' | 'error' | 'warning' {
  const matches = steps.filter((s) => s.agent === id || s.agent === id.replace('_agent', ''))
  if (!matches.length) return 'idle'
  const last = matches[matches.length - 1]
  if (last.status === 'success' || last.status === 'warning') return last.status === 'warning' ? 'warning' : 'done'
  if (last.status === 'failed' || last.status === 'critical' || last.status === 'escalated') return 'error'
  return 'done'
}

export default function AgentFlowDiagram({ activeAgents, traceSteps }: Props) {
  return (
    <div className="afd-root">
      <div className="afd-title">
        <span className="afd-title-icon">🏗️</span>
        Agent Architecture
      </div>

      <div className="afd-grid">
        {/* Row 0 — Agent 1 */}
        <div className="afd-row afd-row-top">
          {AGENTS.filter((a) => a.row === 0).map((a) => (
            <AgentBox
              key={a.id}
              agent={a}
              isActive={activeAgents.has(a.id)}
              status={statusForAgent(a.id, traceSteps)}
            />
          ))}
        </div>

        {/* Connector Agent1 → Agent2 */}
        <div className="afd-connector-v">
          <div className={`afd-connector-line ${activeAgents.has('orchestrator_agent') ? 'active' : ''}`} />
          <svg width="12" height="8" viewBox="0 0 12 8" className="afd-arrow">
            <path d="M6 8 L0 0 L12 0 Z" fill="currentColor" />
          </svg>
        </div>

        {/* Row 1 — Agent 2 */}
        <div className="afd-row afd-row-mid">
          {AGENTS.filter((a) => a.row === 1).map((a) => (
            <AgentBox
              key={a.id}
              agent={a}
              isActive={activeAgents.has(a.id)}
              status={statusForAgent(a.id, traceSteps)}
            />
          ))}
        </div>

        {/* Horizontal bar */}
        <div className="afd-hbar">
          {[0, 1, 2, 3].map((i) => (
            <div key={i} className={`afd-hbar-segment ${i < 3 ? 'gap' : ''}`} />
          ))}
        </div>

        {/* Row 2 — Agents 3-6 */}
        <div className="afd-row afd-row-bottom">
          {AGENTS.filter((a) => a.row === 2).map((a) => (
            <AgentBox
              key={a.id}
              agent={a}
              isActive={activeAgents.has(a.id)}
              status={statusForAgent(a.id, traceSteps)}
            />
          ))}
        </div>
      </div>

      {/* Legend */}
      <div className="afd-legend">
        <span className="afd-legend-item"><span className="afd-dot idle" />Idle</span>
        <span className="afd-legend-item"><span className="afd-dot running" />Running</span>
        <span className="afd-legend-item"><span className="afd-dot done" />Done</span>
        <span className="afd-legend-item"><span className="afd-dot error" />Error</span>
      </div>
    </div>
  )
}

interface AgentBoxProps {
  agent: typeof AGENTS[0]
  isActive: boolean
  status: 'idle' | 'done' | 'error' | 'warning'
}

function AgentBox({ agent, isActive, status }: AgentBoxProps) {
  const cls = ['afd-box', `afd-box-${status}`, isActive ? 'afd-box-running' : ''].join(' ')
  return (
    <div className={cls}>
      <span className="afd-box-icon">{agent.icon}</span>
      <div className="afd-box-labels">
        <span className="afd-box-label">{agent.label}</span>
        <span className="afd-box-sub">{agent.sub}</span>
      </div>
      <span className={`afd-dot afd-dot-inline ${isActive ? 'running' : status}`} />
    </div>
  )
}
