# Sentinel 2.0 demonstration guide

## Suggested 5–7 minute walkthrough

1. Open the dashboard and explain that CPU, RAM, disk and cumulative network counters originate from the demo host; API, database, service and container telemetry are labelled simulated.
2. Select `cpu_saturation` and `api_latency_spike`. Show the separate metric signals, evidence and local investigation.
3. Inject `db_connection_exhaustion` in a separate run. Compare the database-specific hypothesis and remediation with the CPU scenario.
4. Select `combined_failure` to demonstrate multiple ranked hypotheses and evidence from different components.
5. Review supporting and contradictory evidence, confidence, remediation risk and verification criteria.
6. Reject one incident to show that no recovery action runs. Inject another and approve it as `demo-operator`.
7. Show before/after measurements, independent verification status, recovery lifecycle events and the audit history.
8. Show structured logs and use the severity/service filters. Optionally POST a structured record to `/api/logs/ingest`.
9. Reset the simulation. Explain that only the in-memory demo state is cleared.

## Supported simulation scenarios

`cpu_saturation`, `ram_exhaustion`, `disk_exhaustion`, `network_degradation`, `api_latency_spike`, `http_500_surge`, `http_404_surge`, `db_connection_exhaustion`, `slow_db_queries`, `health_check_failure`, `container_crash_loop`, `bad_deployment`, `traffic_spike`, `combined_failure`.

## Demonstration honesty

The current version does not connect to Prometheus, Docker, a production database, or production service health endpoints. It does not restart real processes or modify cloud infrastructure. LLM output is an optional secondary review; local evidence analysis remains the fallback. Historical analytics are computed from persisted records and are not fabricated.
