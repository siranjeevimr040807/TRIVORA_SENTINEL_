# SENTINEL 2.0

Evidence-driven SRE incident management prototype built incrementally on the existing Flask + SQLite project.

## What's included

- 12 monitored parameter groups. Host CPU, RAM, disk and cumulative network counters are collected with `psutil`. Application, database, service-health and container telemetry are explicitly labelled simulated until real adapters are configured. CPU/RAM/disk fault overlays retain the underlying host observation separately.
- Structured log ingestion at `POST /api/logs/ingest`, log filtering, per-incident logs and trace/request IDs.
- Operational event timeline, deployment history, incident audit records, approval decisions and recovery records.
- 14 independently selectable simulation scenarios, including combined failure. All simulation actions are in-memory and isolated from host infrastructure.
- Evidence-based local investigation with ranked hypotheses, supporting/contradictory evidence, condition-specific remediation, and optional Adaption Labs review. Local investigation remains available if the external provider is absent or fails.
- Human approval or rejection. Recovery only clears Sentinel's in-process simulation; it never changes host processes, Docker, databases or cloud resources.
- Independent before/after verification and RECOVERED / PARTIALLY_RECOVERED / RECOVERY_FAILED classification.
- Dashboard views for overview, monitoring, incidents, investigation, logs, events, recovery and historical analytics.

## Windows PowerShell setup

```powershell
cd PROJECT_SENTINELv2
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` as required. External AI is optional:

```env
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_PATH=sentinel.db
DEMO_MODE=true
AI_PROVIDER=adaption
ADAPTION_API_KEY=
ADAPTION_API_URL=https://api.prod.adaptionlabs.ai/api/v1/responses
ADAPTION_MODEL=qwen3.5-397b
AI_REQUEST_TIMEOUT=25
```

Never commit `.env` or expose API keys in frontend code. When the key is empty, local evidence analysis is used.

## Run and test

```powershell
python app.py
# Open http://127.0.0.1:5000
```

In a second PowerShell terminal:

```powershell
.\.venv\Scripts\Activate.ps1
pytest -v
```

## API quick reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health state and latest mixed-source metrics |
| GET | `/api/metrics` | Metric snapshot |
| GET | `/api/scenarios` | Supported simulation scenarios |
| POST | `/api/demo/failure` | Inject `{ "scenarios": ["cpu_saturation", "api_latency_spike"] }` |
| POST | `/api/demo/reset` | Clear in-memory simulation faults |
| GET | `/api/incidents` | Incident history |
| POST | `/api/incidents/<id>/approve` | Approve and run simulated recovery |
| POST | `/api/incidents/<id>/reject` | Reject without recovery |
| POST | `/api/incidents/<id>/recover` | Backward-compatible approval route (`approved: true` required) |
| POST | `/api/logs/ingest` | Ingest normalized structured logs |
| GET | `/api/logs?severity=ERROR&service=database` | Search/filter logs |
| GET | `/api/events` | Operational event timeline |
| GET | `/api/analytics` | Data-derived historical counts and recovery metrics |

## Telemetry boundaries and integrations

`real_host` values come from the machine running Flask. In an injected CPU/RAM/disk failure, the displayed parameter is a labelled `simulated_fault_overlay`; `host_observed` retains the actual host measurement. Network RX/TX are cumulative counters, not per-second throughput. API latency, request rate, HTTP status rates, database query/connection metrics, service availability and container health/restarts are simulated.

`core/telemetry.py` defines a normalized provider contract and a real host provider. Prometheus, Docker, application health endpoints and database instrumentation are not falsely represented as connected; add authorized providers implementing `TelemetryProvider.collect()` when those systems are available. Do not point this demo at production or enable real recovery actions without a separately designed, authenticated, allowlisted integration and approval policy.

## Database and preservation

SQLite schema initialization is additive (`CREATE TABLE IF NOT EXISTS`) and retains the existing `incidents` table and payload history. New normalized tables and indexes are created on startup. Keep a backup of `sentinel.db` before upgrading or moving the project.

## Safety and limitations

This is a hackathon/demo prototype, not a production SRE control plane. The external LLM is a review layer over deterministic local findings, not an autonomous authority. Correlation is not proof of causation. Recovery is always human-approved and simulation-only. Historical metrics and analytics are based on records collected after this version is run; the application does not fabricate backfilled history.
