# Multi-Agent AI System

A production-ready, 6-agent orchestration pipeline that validates CSV data, performs self-healing, tracks full data lineage, and exposes everything through a real-time chat interface.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     USER (Browser)                      │
│              React + Vite Chat Interface                │
└─────────────────────┬───────────────────────────────────┘
                      │  REST / WebSocket
                      ▼
┌─────────────────────────────────────────────────────────┐
│               FastAPI Backend (:8000)                   │
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Agent 1 — Conversational Interface Agent        │   │
│  │  • Only agent the user talks to                  │   │
│  │  • Parses plain-text intent                      │   │
│  │  • Returns plain-English response                │   │
│  └──────────────────────┬───────────────────────────┘   │
│                         │ structured request            │
│  ┌──────────────────────▼───────────────────────────┐   │
│  │  Agent 2 — Orchestration Agent                   │   │
│  │  • Decides which sub-agent runs next             │   │
│  │  • Does NO data work itself                      │   │
│  │  • Routes via LangGraph conditional edges        │   │
│  └──┬──────────┬──────────┬───────────┬────────────┘    │
│     │          │          │           │                 │
│  ┌──▼───┐  ┌──▼───┐  ┌──▼────┐  ┌──▼──────────┐         │
│  │Agent │  │Agent │  │Agent  │  │Agent 6       │        │
│  │  3   │  │  4   │  │  5    │  │Documentation │        │
│  │Config│  │Valid-│  │Self-  │  │& Lineage     │        │
│  │Driven│  │ation │  │Healing│  │              │        │
│  └──────┘  └──────┘  └───────┘  └──────────────┘        │
│                                                         │
│  LangGraph StateGraph  ──  JSONL Lineage Logs           │
└─────────────────────────────────────────────────────────┘
```

### Message Flow

```
User → Agent 1 → Agent 2 → Agent 3 (load schema)
                          → Agent 4 (validate data)
                          → Agent 5 (self-heal if needed)
                          → Agent 6 (record lineage)
                          → Agent 1 (build plain-English reply)
```

---

## Agent Descriptions

| # | Agent | Role |
|---|-------|------|
| 1 | **Conversational Interface** | Parses user's natural language; translates pipeline results back into human-readable text |
| 2 | **Orchestration** | Decides step order; routes via LangGraph conditional edges; never touches data directly |
| 3 | **Config-Driven** | Reads YAML schemas from `configs/`; returns field definitions, types, constraints |
| 4 | **Validation & Anomaly** | Checks data against schema; flags missing fields, bad types, out-of-range values, duplicates |
| 5 | **Self-Healing** | Auto-fills optional fields with defaults; retries missing files up to 3× then escalates |
| 6 | **Documentation & Lineage** | Logs every agent action to `logs/RUN-*.jsonl`; answers "what happened in the last run?" |

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12+, FastAPI, LangGraph, Pydantic |
| Frontend | React 18, TypeScript, Vite |
| Schemas | YAML config files in `configs/` |
| Logging | JSONL lineage logs + `agent_execution.log` |
| LLM (optional) | Ollama (`qwen2.5:7b`) — only needed for LLM-enhanced intent parsing |

---

## Project Structure

```
multi-agent-ai/
├── app/
│   ├── agents/           # The 6 agents
│   │   ├── conversational_agent.py   # Agent 1
│   │   ├── orchestrator_agent.py     # Agent 2
│   │   ├── config_agent.py           # Agent 3
│   │   ├── validation_agent.py       # Agent 4
│   │   ├── healing_agent.py          # Agent 5
│   │   └── lineage_agent.py          # Agent 6
│   ├── core/
│   │   ├── config.py     # Pydantic settings (reads .env)
│   │   ├── constants.py  # Status/route enums
│   │   └── startup.py    # Directory bootstrap
│   ├── graph/
│   │   ├── state.py      # LangGraph AgentState TypedDict
│   │   ├── workflow.py   # StateGraph definition + compilation
│   │   └── node_wrapper.py  # Wraps each node with logging
│   ├── models/           # Pydantic models (validation, lineage, conversation)
│   ├── services/         # Business logic for each agent
│   ├── api.py            # FastAPI app (REST + WebSocket)
│   └── main.py           # Uvicorn entry point
├── configs/              # YAML schema files (one per data source)
│   ├── customer.yaml
│   ├── order.yaml
│   └── product.yaml
├── data/
│   ├── incoming/         # Input & sample CSV files
│   ├── healed/           # Repaired CSV files output by Agent 5 (healed_<filename>.csv)
│   ├── processed/        # Successfully validated CSV files (processed_<filename>.csv)
│   └── failed/           # Failed / escalated CSV files (failed_<filename>.csv)
├── frontend/             # React + Vite UI
│   └── src/
│       ├── components/   # ChatPanel, AgentTrace, AgentFlowDiagram, etc.
│       ├── api.ts        # Backend HTTP + WebSocket client
│       └── types.ts      # Shared TypeScript types
├── logs/                 # JSONL lineage logs + agent_execution.log
├── tests/
│   ├── unit/
│   └── integration/
├── .env                  # Environment configuration
└── requirements.txt
```

---

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 18+
- (Optional) [Ollama](https://ollama.com/) with `qwen2.5:7b` model for LLM intent parsing

### 1. Clone & set up Python environment

```bash
cd multi-agent-ai
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

### 2. Configure environment

```bash
# .env is pre-configured for Ollama; edit if needed
APP_NAME=Multi-Agent AI System
LLM_PROVIDER=ollama
LLM_MODEL=qwen2.5:7b
MAX_HEALING_RETRIES=3
LOG_DIR=logs
```

> **Note:** The system works without Ollama — intent detection falls back to keyword matching.

### 3. Start the backend

```bash
python -m app.main
```

The API will be live at `http://localhost:8000`.
Interactive docs: `http://localhost:8000/docs`

### 4. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Basic Inputs & Example Queries

### Chat Interface (Natural Language)

| Intent | Example Message |
|--------|----------------|
| Validate a CSV | `validate customer file at data/incoming/sample_customers.csv` |
| Validate orders | `validate order file at data/incoming/sample_orders.csv` |
| Test self-healing | `validate customer file at data/incoming/bad_customers.csv` |
| Last run lineage | `what happened in the last run?` |
| Show run history | `show history` |
| Show logs | `show logs` |

### REST API (curl examples)

**Validate a CSV file:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "validate customer file",
    "file_path": "data/incoming/sample_customers.csv",
    "source_type": "customer"
  }'
```

**Upload a file:**
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@data/incoming/sample_customers.csv"
```

**Ask about the last run:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "what happened in the last run?"}'
```

**List all run IDs:**
```bash
curl http://localhost:8000/api/runs
```

**Get a specific run's lineage:**
```bash
curl http://localhost:8000/api/runs/RUN-XXXXXXXX
```

**List available schemas:**
```bash
curl http://localhost:8000/api/schemas
```

**Health check:**
```bash
curl http://localhost:8000/api/health
```

---

## Sample Data Files

Pre-built CSV files are in `data/incoming/`:

| File | Purpose |
|------|---------|
| `sample_customers.csv` | 5 valid customer rows — all fields correct |
| `bad_customers.csv` | Mix of valid/invalid rows — triggers validation errors & self-healing |
| `sample_orders.csv` | 5 valid order rows |
| `sample_products.csv` | 5 valid product rows |

---

## Adding a New Data Source

Only the config file needs to change — no code changes required (Agent 3 design):

1. Create `configs/<source_name>.yaml`:

```yaml
source_name: employee
file_type: csv
delimiter: ","
fields:
  employee_id:
    type: string
    required: true
  full_name:
    type: string
    required: true
  email:
    type: string
    required: true
    format: email
  salary:
    type: integer
    required: false
    default: 0
    min: 0
```

2. Restart the backend (or it will auto-reload in `DEBUG=true` mode).

3. Validate: `validate employee file at data/incoming/employees.csv`

---

## Self-Healing Scenarios

| Scenario | Behavior |
|----------|---------|
| Missing/empty input file | Retry up to 3 times (`MAX_HEALING_RETRIES=3`), then escalate |
| Optional field missing from CSV | Auto-fill with schema `default` value and continue |
| Optional field has null values | Fill null cells with schema `default` value |

---

## Logging & Lineage

Every run produces two log artifacts:

### `logs/agent_execution.log`
Human-readable JSON lines with every agent action (started, completed, failed):
```json
{"timestamp": "2026-08-11T12:00:00+00:00", "run_id": "RUN-A1B2C3D4", "agent": "config_agent", "action": "completed", "status": "success", ...}
```

### `logs/RUN-<id>.jsonl`
Full lineage trace for each run (input, output, timestamps per agent step).

### Querying lineage
```bash
# Last run events
curl http://localhost:8000/api/runs/latest

# Specific run
curl http://localhost:8000/api/runs/RUN-A1B2C3D4
```

---

## Running Tests

```bash
# All tests
.venv\Scripts\python.exe -m pytest tests/ -v

# Unit tests only
.venv\Scripts\python.exe -m pytest tests/unit/ -v

# Integration tests only
.venv\Scripts\python.exe -m pytest tests/integration/ -v
```

Expected: **30 passed, 0 failed**.

---

## Code Workflow — Step by Step

```
1. User types a message in the chat UI
        │
        ▼
2. Frontend opens WebSocket to /ws/chat and sends JSON payload
        │
        ▼
3. FastAPI receives the message and starts the LangGraph pipeline
        │
        ▼
4. Agent 1 (Conversational) parses intent:
   - "validate ... customer ... data/incoming/x.csv" → PROCESS_FILE
   - "what happened in the last run?" → GET_LAST_RUN
   - Assigns a unique run_id (e.g. RUN-A1B2C3D4)
        │
        ▼
5. Agent 2 (Orchestrator) decides next step based on intent + current status
        │
   ┌────┴────────────────┐
   ▼                     ▼
PROCESS_FILE         GET_LAST_RUN
   │                     │
   ▼                     ▼
6. Agent 3            Agent 6 (reads
   loads schema        latest JSONL log,
   from YAML           returns summary)
   │
   ▼
7. Agent 4 validates CSV against schema:
   - missing fields → error / warning
   - bad types, out-of-range → error
   - duplicates → warning
   │
   ├── SUCCESS/WARNING → Agent 6 (record lineage) → DONE
   │
   └── CRITICAL errors → Agent 5 (self-heal)
           │
           ├── repaired → re-run Agent 4
           ├── retry (file missing) → back to healing (up to 3×)
           └── escalated → DONE (error reported)
        │
        ▼
8. Agent 6 records all actions to logs/RUN-*.jsonl
        │
        ▼
9. Final response node builds human-readable summary
        │
        ▼
10. WebSocket pushes pipeline_done event to UI
         │
         ▼
11. Agent 1 presents result to user in plain English
```

---

## Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | `Multi-Agent AI System` | App display name |
| `APP_ENV` | `development` | Environment tag |
| `DEBUG` | `true` | Enable auto-reload |
| `LLM_PROVIDER` | `ollama` | LLM backend |
| `LLM_MODEL` | `qwen2.5:7b` | Model name |
| `LLM_TEMPERATURE` | `0` | Generation temperature |
| `MAX_HEALING_RETRIES` | `3` | Max self-healing retries |
| `DATA_INCOMING_DIR` | `data/incoming` | Where to place CSV files |
| `LOG_DIR` | `logs` | Directory for all log files |
| `LOG_LEVEL` | `INFO` | Logging verbosity |
