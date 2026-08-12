import type { AgentTraceStep } from '../types'
import './AgentTrace.css'

interface Props {
  steps: AgentTraceStep[]
  isRunning: boolean
}

const AGENT_DISPLAY: Record<string, { icon: string; label: string }> = {
  conversational:       { icon: '💬', label: 'Conversational Agent' },
  conversational_agent: { icon: '💬', label: 'Conversational Agent' },
  orchestrator:         { icon: '🎯', label: 'Orchestration Agent' },
  orchestrator_agent:   { icon: '🎯', label: 'Orchestration Agent' },
  config:               { icon: '⚙️',  label: 'Config Agent' },
  config_agent:         { icon: '⚙️',  label: 'Config Agent' },
  validation:           { icon: '🔍', label: 'Validation Agent' },
  validation_agent:     { icon: '🔍', label: 'Validation Agent' },
  healing:              { icon: '🩹', label: 'Self-Healing Agent' },
  healing_agent:        { icon: '🩹', label: 'Self-Healing Agent' },
  lineage:              { icon: '📋', label: 'Lineage Agent' },
  lineage_agent:        { icon: '📋', label: 'Lineage Agent' },
  final_response:       { icon: '✅', label: 'Final Response' },
}

function fmtStatus(s: string, healingStatus?: string): { text: string; cls: string } {
  if (s === 'success') return { text: 'Success', cls: 'at-status-ok' }
  if (s === 'warning') return { text: 'Warning', cls: 'at-status-warn' }
  if (s === 'critical' || s === 'failed' || s === 'escalated') return { text: s.charAt(0).toUpperCase() + s.slice(1), cls: 'at-status-err' }
  if (healingStatus === 'repaired') return { text: 'Repaired', cls: 'at-status-ok' }
  if (healingStatus === 'retry') return { text: 'Retrying', cls: 'at-status-warn' }
  return { text: s.charAt(0).toUpperCase() + s.slice(1), cls: 'at-status-info' }
}

export default function AgentTrace({ steps, isRunning }: Props) {
  return (
    <div className="at-root">
      <div className="at-header">
        <span className="at-header-icon">⚡</span>
        <span className="at-header-title">Live Agent Trace</span>
        {isRunning && (
          <span className="at-running-badge">
            <span className="at-running-dot" />
            Running
          </span>
        )}
      </div>

      <div className="at-body">
        {steps.length === 0 && !isRunning && (
          <div className="at-empty">
            <span className="at-empty-icon">🔬</span>
            <span>No pipeline run yet. Send a message to begin.</span>
          </div>
        )}

        {isRunning && steps.length === 0 && (
          <div className="at-loading-row">
            <span className="typing-dot" />
            <span className="typing-dot" />
            <span className="typing-dot" />
            <span className="at-loading-text">Initialising pipeline…</span>
          </div>
        )}

        <div className="at-steps">
          {steps.map((step, i) => {
            const display = AGENT_DISPLAY[step.agent] ?? { icon: '🤖', label: step.agent }
            const { text: statusText, cls: statusCls } = fmtStatus(step.status, step.healing_status)
            const isLast = i === steps.length - 1

            return (
              <div
                key={i}
                className={`at-step animate-fade-in-up ${isLast && isRunning ? 'at-step-active' : ''}`}
                style={{ animationDelay: `${i * 0.05}s` }}
              >
                {/* Connector line */}
                {i < steps.length - 1 && <div className="at-connector" />}

                <div className="at-step-left">
                  <div className={`at-step-icon ${isLast && isRunning ? 'at-step-icon-pulse' : ''}`}>
                    {display.icon}
                  </div>
                </div>

                <div className="at-step-body">
                  <div className="at-step-top">
                    <span className="at-step-name">{display.label}</span>
                    <span className={`at-step-status ${statusCls}`}>{statusText}</span>
                  </div>
                  <div className="at-step-time">
                    {step.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                  </div>
                  {step.healing_status && step.healing_status !== 'not_required' && (
                    <div className="at-step-tag">🩹 Heal: {step.healing_status}</div>
                  )}
                  {step.errors && step.errors.length > 0 && (
                    <div className="at-step-errors">
                      {(step.errors as string[]).slice(0, 2).map((e, j) => (
                        <div key={j} className="at-step-error-item">
                          ⚠ {typeof e === 'string' ? e : JSON.stringify(e)}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            )
          })}
        </div>

        {isRunning && steps.length > 0 && (
          <div className="at-loading-row at-loading-row-bottom">
            <span className="typing-dot" />
            <span className="typing-dot" />
            <span className="typing-dot" />
          </div>
        )}
      </div>
    </div>
  )
}
