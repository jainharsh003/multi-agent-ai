import { useEffect, useState } from 'react'
import { listRuns, getRun } from '../api'
import type { RunSummary, LineageEvent } from '../types'
import './RunHistory.css'

interface Props {
  onSelectRun?: (runId: string) => void
}

export default function RunHistory({ onSelectRun }: Props) {
  const [runs, setRuns] = useState<RunSummary[]>([])
  const [selectedRun, setSelectedRun] = useState<string | null>(null)
  const [events, setEvents] = useState<LineageEvent[]>([])
  const [loading, setLoading] = useState(false)
  const [eventsLoading, setEventsLoading] = useState(false)

  const fetchRuns = async () => {
    setLoading(true)
    try {
      const data = await listRuns()
      setRuns(data.runs)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchRuns() }, [])

  const selectRun = async (runId: string) => {
    setSelectedRun(runId)
    setEventsLoading(true)
    onSelectRun?.(runId)
    try {
      const data = await getRun(runId)
      setEvents(data.events)
    } finally {
      setEventsLoading(false)
    }
  }

  return (
    <div className="rh-root">
      <div className="rh-header">
        <span className="rh-header-icon">📜</span>
        <span className="rh-header-title">Run History</span>
        <button className="btn-icon" onClick={fetchRuns} title="Refresh" id="rh-refresh-btn">
          <span className={loading ? 'animate-spin' : ''}>↺</span>
        </button>
      </div>

      <div className="rh-list">
        {loading && runs.length === 0 && (
          <div className="rh-empty">Loading…</div>
        )}
        {!loading && runs.length === 0 && (
          <div className="rh-empty">No runs yet.</div>
        )}
        {runs.map((run) => (
          <button
            key={run.run_id}
            className={`rh-item ${selectedRun === run.run_id ? 'rh-item-active' : ''}`}
            onClick={() => selectRun(run.run_id)}
            id={`rh-run-${run.run_id}`}
          >
            <div className="rh-item-top">
              <span className="rh-item-id">{run.run_id}</span>
              <span className="tag">{run.event_count} events</span>
            </div>
            {run.started_at && (
              <div className="rh-item-time">
                {new Date(run.started_at).toLocaleString([], {
                  month: 'short', day: 'numeric',
                  hour: '2-digit', minute: '2-digit'
                })}
              </div>
            )}
          </button>
        ))}
      </div>

      {selectedRun && (
        <div className="rh-events">
          <div className="rh-events-title">
            Events — <span className="rh-events-id">{selectedRun}</span>
          </div>
          {eventsLoading ? (
            <div className="rh-empty">Loading events…</div>
          ) : (
            <div className="rh-events-list">
              {events.map((ev, i) => (
                <div key={i} className="rh-event animate-fade-in-up" style={{ animationDelay: `${i * 0.04}s` }}>
                  <div className="rh-event-top">
                    <span className="rh-event-agent">{ev.agent}</span>
                    <span className={`rh-event-status ${ev.status === 'success' || ev.status === 'completed' ? 'rh-ok' : ev.status === 'failed' || ev.status === 'critical' ? 'rh-err' : 'rh-info'}`}>
                      {ev.status}
                    </span>
                  </div>
                  <div className="rh-event-action">{ev.action}</div>
                  <div className="rh-event-time">
                    {new Date(ev.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                  </div>
                  {ev.error && <div className="rh-event-error">⚠ {ev.error}</div>}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
