import { useState } from 'react'
import type { ValidationReport as VReport } from '../types'
import './ValidationReport.css'

interface Props {
  report: VReport
}

export default function ValidationReport({ report }: Props) {
  const [expanded, setExpanded] = useState(true)

  const statusCls =
    report.status === 'success' ? 'vr-success'
    : report.status === 'warning' ? 'vr-warning'
    : 'vr-error'

  const statusIcon =
    report.status === 'success' ? '✅'
    : report.status === 'warning' ? '⚠️'
    : '❌'

  return (
    <div className={`vr-root ${statusCls}`}>
      <button className="vr-header" onClick={() => setExpanded((p) => !p)}>
        <span className="vr-icon">{statusIcon}</span>
        <span className="vr-title">Validation Report</span>
        <div className="vr-badges">
          <span className="badge badge-info">{report.total_records} records</span>
          {report.errors.length > 0 && <span className="badge badge-error">{report.errors.length} errors</span>}
          {report.warnings.length > 0 && <span className="badge badge-warning">{report.warnings.length} warnings</span>}
          {report.duplicate_records > 0 && <span className="badge badge-warning">{report.duplicate_records} dupes</span>}
        </div>
        <span className="vr-chevron">{expanded ? '▲' : '▼'}</span>
      </button>

      {expanded && (
        <div className="vr-body animate-fade-in">
          <div className="vr-summary">{report.summary}</div>

          <div className="vr-stats">
            <div className="vr-stat">
              <span className="vr-stat-num">{report.total_records}</span>
              <span className="vr-stat-label">Total</span>
            </div>
            <div className="vr-stat">
              <span className="vr-stat-num vr-ok">{report.valid_records}</span>
              <span className="vr-stat-label">Valid</span>
            </div>
            <div className="vr-stat">
              <span className="vr-stat-num vr-err">{report.errors.length}</span>
              <span className="vr-stat-label">Errors</span>
            </div>
            <div className="vr-stat">
              <span className="vr-stat-num vr-warn">{report.warnings.length}</span>
              <span className="vr-stat-label">Warnings</span>
            </div>
          </div>

          {report.errors.length > 0 && (
            <div className="vr-section">
              <div className="vr-section-title vr-err-title">❌ Errors</div>
              {report.errors.map((e, i) => (
                <div key={i} className="vr-issue vr-issue-err">
                  <span className="vr-issue-type">{e.issue_type}</span>
                  {e.field && <span className="vr-issue-field">{e.field}</span>}
                  {e.row && <span className="vr-issue-row">row {e.row}</span>}
                  <span className="vr-issue-msg">{e.message}</span>
                </div>
              ))}
            </div>
          )}

          {report.warnings.length > 0 && (
            <div className="vr-section">
              <div className="vr-section-title vr-warn-title">⚠️ Warnings</div>
              {report.warnings.map((w, i) => (
                <div key={i} className="vr-issue vr-issue-warn">
                  <span className="vr-issue-type">{w.issue_type}</span>
                  {w.field && <span className="vr-issue-field">{w.field}</span>}
                  {w.row && <span className="vr-issue-row">row {w.row}</span>}
                  <span className="vr-issue-msg">{w.message}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
