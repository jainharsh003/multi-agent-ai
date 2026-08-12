// =========================================================
// API client — talks to the FastAPI backend
// =========================================================

import type { ChatResponse, RunSummary, LineageEvent } from './types'

const BASE = '/api'

export async function sendChatMessage(
  message: string,
  filePath?: string,
  sourceType?: string,
): Promise<ChatResponse> {
  const res = await fetch(`${BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message,
      file_path: filePath ?? null,
      source_type: sourceType ?? null,
    }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail ?? 'Request failed')
  }
  return res.json()
}

export async function uploadFile(file: File): Promise<{ filename: string; saved_path: string; size_bytes: number }> {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch(`${BASE}/upload`, { method: 'POST', body: form })
  if (!res.ok) throw new Error('Upload failed')
  return res.json()
}

export async function listRuns(): Promise<{ runs: RunSummary[] }> {
  const res = await fetch(`${BASE}/runs`)
  if (!res.ok) throw new Error('Failed to fetch runs')
  return res.json()
}

export async function getRun(runId: string): Promise<{ run_id: string; events: LineageEvent[]; event_count: number }> {
  const res = await fetch(`${BASE}/runs/${runId}`)
  if (!res.ok) throw new Error('Run not found')
  return res.json()
}

export async function getLatestRun(): Promise<{ run_id: string | null; events: LineageEvent[]; event_count: number }> {
  const res = await fetch(`${BASE}/runs/latest`)
  if (!res.ok) throw new Error('Failed to fetch latest run')
  return res.json()
}

export async function listSchemas(): Promise<{ schemas: string[] }> {
  const res = await fetch(`${BASE}/schemas`)
  if (!res.ok) throw new Error('Failed to fetch schemas')
  return res.json()
}

export async function healthCheck(): Promise<{ status: string; app: string }> {
  const res = await fetch(`${BASE}/health`)
  if (!res.ok) throw new Error('Health check failed')
  return res.json()
}

// WebSocket helper — opens a streaming connection and yields events
export function openPipelineSocket(
  payload: { message: string; file_path?: string; source_type?: string },
  onEvent: (e: Record<string, unknown>) => void,
  onClose?: () => void,
): WebSocket {
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
  const host = window.location.hostname
  const ws = new WebSocket(`${protocol}://${host}:8000/ws/chat`)

  ws.onopen = () => {
    ws.send(JSON.stringify(payload))
  }

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      onEvent(data)
    } catch {
      // ignore parse errors
    }
  }

  ws.onclose = () => onClose?.()
  ws.onerror = () => ws.close()

  return ws
}
