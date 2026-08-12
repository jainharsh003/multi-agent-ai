// =========================================================
// Shared types across the application
// =========================================================

export type AgentStatus = 'idle' | 'running' | 'done' | 'error' | 'warning'

export interface ValidationIssue {
  row?: number
  field?: string
  issue_type: string
  message: string
  severity: 'critical' | 'warning'
}

export interface ValidationReport {
  status: 'success' | 'warning' | 'critical'
  total_records: number
  valid_records: number
  errors: ValidationIssue[]
  warnings: ValidationIssue[]
  duplicate_records: number
  is_empty: boolean
  summary: string
}

export interface LineageEvent {
  run_id: string
  timestamp: string
  agent: string
  action: string
  status: string
  input_data: Record<string, unknown>
  output_data: Record<string, unknown>
  error?: string
  duration_ms?: number
}

export interface ChatResponse {
  run_id: string | null
  status: string
  final_response: string
  intent?: string
  validation_report?: ValidationReport
  healing_actions: string[]
  healing_status?: string
  lineage_events: LineageEvent[]
  lineage_summary?: string
  errors: unknown[]
  warnings: unknown[]
}

export interface AgentStepEvent {
  type: 'agent_step'
  agent: string
  status: string
  current_agent: string
  healing_status?: string
  errors: unknown[]
  warnings: unknown[]
}

export interface PipelineDoneEvent {
  type: 'pipeline_done'
  run_id?: string
  status: string
  final_response: string
  validation_report?: ValidationReport
  healing_actions: string[]
  healing_status?: string
  lineage_summary?: string
  errors: unknown[]
  warnings: unknown[]
}

export interface PipelineStartEvent {
  type: 'pipeline_start'
  message: string
}

export interface ErrorEvent {
  type: 'error'
  message: string
}

export type WsEvent = PipelineStartEvent | AgentStepEvent | PipelineDoneEvent | ErrorEvent

export interface RunSummary {
  run_id: string
  event_count: number
  started_at?: string
  finished_at?: string
  size_bytes: number
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: Date
  runId?: string
  status?: string
  validationReport?: ValidationReport
  healingActions?: string[]
  healingStatus?: string
  lineageSummary?: string
  agentTrace?: AgentTraceStep[]
  isLoading?: boolean
}

export interface AgentTraceStep {
  agent: string
  status: string
  timestamp: Date
  errors?: unknown[]
  warnings?: unknown[]
  healing_status?: string
}
