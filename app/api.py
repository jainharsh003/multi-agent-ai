"""
FastAPI application — Multi-Agent AI System
Exposes the LangGraph pipeline via REST + WebSocket.
"""

from __future__ import annotations

import asyncio
import json
import shutil
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.core.config import settings
from app.core.startup import ensure_directories
from app.graph.workflow import build_graph
from app.services.lineage_service import LineageService

# ---------------------------------------------------------------------------
# App bootstrap
# ---------------------------------------------------------------------------

ensure_directories()

app = FastAPI(
    title="Multi-Agent AI System",
    description="6-agent orchestration pipeline with validation, self-healing, and lineage",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Single compiled graph instance (thread-safe for concurrent calls)
_graph = build_graph()


# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    message: str
    file_path: str | None = None
    source_type: str | None = None


class ChatResponse(BaseModel):
    run_id: str | None
    status: str
    final_response: str
    intent: str | None = None
    validation_report: dict[str, Any] | None = None
    healing_actions: list[str] = []
    healing_status: str | None = None
    lineage_events: list[dict[str, Any]] = []
    lineage_summary: str | None = None
    errors: list[Any] = []
    warnings: list[Any] = []
    agent_trace: list[dict[str, Any]] = []


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _safe_serialise(obj: Any) -> Any:
    """Recursively make an object JSON-serialisable."""
    if obj is None:
        return None
    if isinstance(obj, dict):
        return {k: _safe_serialise(v) for k, v in obj.items() if not callable(v)}
    if isinstance(obj, list):
        return [_safe_serialise(i) for i in obj]
    try:
        json.dumps(obj)
        return obj
    except (TypeError, ValueError):
        return str(obj)


def _run_pipeline(initial_state: dict) -> dict:
    """Invoke the compiled LangGraph and return the final state."""
    final_state: dict = {}
    for chunk in _graph.stream(initial_state):
        for node_name, node_output in chunk.items():
            final_state.update(node_output)
    return final_state


# ---------------------------------------------------------------------------
# REST Endpoints
# ---------------------------------------------------------------------------

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Main conversational endpoint.
    Accepts plain-text message + optional file path / source type,
    runs the full 6-agent pipeline, and returns a structured result.
    """
    initial_state: dict = {
        "user_message": request.message,
    }

    if request.file_path:
        initial_state["file_path"] = request.file_path

    if request.source_type:
        initial_state["source_type"] = request.source_type

    try:
        final_state = await asyncio.get_event_loop().run_in_executor(
            None, _run_pipeline, initial_state
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Pipeline error: {str(exc)}",
        ) from exc

    validation_report = _safe_serialise(final_state.get("validation_report"))
    lineage_events = _safe_serialise(final_state.get("lineage_events", []))
    errors = _safe_serialise(final_state.get("errors", []))
    warnings = _safe_serialise(final_state.get("warnings", []))

    return ChatResponse(
        run_id=final_state.get("run_id"),
        status=final_state.get("status", "unknown"),
        final_response=final_state.get("final_response", ""),
        intent=final_state.get("intent"),
        validation_report=validation_report,
        healing_actions=final_state.get("healing_actions", []),
        healing_status=final_state.get("healing_status"),
        lineage_events=lineage_events or [],
        lineage_summary=final_state.get("lineage_summary"),
        errors=errors or [],
        warnings=warnings or [],
    )


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)) -> dict:
    """
    Upload a CSV file to the data/incoming directory.
    Returns the saved file path for use in /api/chat.
    """
    incoming_dir = Path(settings.data_incoming_dir)
    incoming_dir.mkdir(parents=True, exist_ok=True)

    dest = incoming_dir / file.filename
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    return {
        "filename": file.filename,
        "saved_path": str(dest).replace("\\", "/"),
        "size_bytes": dest.stat().st_size,
    }


@app.get("/api/runs")
async def list_runs() -> dict:
    """Return a list of all run IDs found in the logs directory."""
    log_dir = Path(settings.log_dir)
    if not log_dir.exists():
        return {"runs": []}

    run_files = sorted(
        log_dir.glob("RUN-*.jsonl"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )

    runs = []
    for f in run_files:
        stat = f.stat()
        # Count events in the file
        try:
            lines = [l for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
            event_count = len(lines)
            # Grab timestamps from first and last event
            first_ts = json.loads(lines[0]).get("timestamp") if lines else None
            last_ts = json.loads(lines[-1]).get("timestamp") if lines else None
        except Exception:
            event_count = 0
            first_ts = last_ts = None

        runs.append({
            "run_id": f.stem,
            "event_count": event_count,
            "started_at": first_ts,
            "finished_at": last_ts,
            "size_bytes": stat.st_size,
        })

    return {"runs": runs}


@app.get("/api/runs/latest")
async def get_latest_run() -> dict:
    """Return events for the most recent run."""
    service = LineageService(log_directory=settings.log_dir)
    latest_id = service.get_latest_run_id()
    if not latest_id:
        return {"run_id": None, "events": [], "summary": "No runs found."}

    events = service.get_run_events(latest_id)
    return {
        "run_id": latest_id,
        "events": events,
        "event_count": len(events),
    }


@app.get("/api/runs/{run_id}")
async def get_run(run_id: str) -> dict:
    """Return all lineage events for a specific run ID."""
    service = LineageService(log_directory=settings.log_dir)
    events = service.get_run_events(run_id)
    if not events:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found.")
    return {
        "run_id": run_id,
        "events": events,
        "event_count": len(events),
    }


@app.get("/api/schemas")
async def list_schemas() -> dict:
    """List all available source type schemas from the configs directory."""
    config_dir = Path("configs")
    if not config_dir.exists():
        return {"schemas": []}

    schemas = [p.stem for p in sorted(config_dir.glob("*.yaml"))]
    return {"schemas": schemas}


@app.get("/api/health")
async def health() -> dict:
    """Health check endpoint."""
    return {
        "status": "ok",
        "app": settings.app_name,
        "env": settings.app_env,
        "llm_provider": settings.llm_provider,
        "llm_model": settings.llm_model,
    }


# ---------------------------------------------------------------------------
# WebSocket — live agent trace streaming
# ---------------------------------------------------------------------------

@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket) -> None:
    """
    WebSocket endpoint that streams agent trace events as the pipeline runs.
    Client sends JSON: { "message": "...", "file_path": "...", "source_type": "..." }
    Server pushes JSON events per agent step, then a final "done" event.
    """
    await websocket.accept()

    try:
        raw = await websocket.receive_text()
        payload = json.loads(raw)

        initial_state: dict = {
            "user_message": payload.get("message", ""),
        }
        if payload.get("file_path"):
            initial_state["file_path"] = payload["file_path"]
        if payload.get("source_type"):
            initial_state["source_type"] = payload["source_type"]

        await websocket.send_json({
            "type": "pipeline_start",
            "message": "Pipeline started",
        })

        final_state: dict = {}

        # Stream node-by-node events
        for chunk in _graph.stream(initial_state):
            for node_name, node_output in chunk.items():
                final_state.update(node_output)

                event = {
                    "type": "agent_step",
                    "agent": node_name,
                    "status": node_output.get("status", "running"),
                    "current_agent": node_output.get("current_agent", node_name),
                    "healing_status": node_output.get("healing_status"),
                    "errors": _safe_serialise(node_output.get("errors", [])),
                    "warnings": _safe_serialise(node_output.get("warnings", [])),
                }

                await websocket.send_json(event)
                await asyncio.sleep(0)  # yield control

        # Final result
        await websocket.send_json({
            "type": "pipeline_done",
            "run_id": final_state.get("run_id"),
            "status": final_state.get("status", "unknown"),
            "final_response": final_state.get("final_response", ""),
            "validation_report": _safe_serialise(final_state.get("validation_report")),
            "healing_actions": final_state.get("healing_actions", []),
            "healing_status": final_state.get("healing_status"),
            "lineage_summary": final_state.get("lineage_summary"),
            "errors": _safe_serialise(final_state.get("errors", [])),
            "warnings": _safe_serialise(final_state.get("warnings", [])),
        })

    except WebSocketDisconnect:
        pass
    except Exception as exc:
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(exc),
            })
        except Exception:
            pass
