# SENTINEL 2.0 – AI-Powered Application Monitoring and Automated Recovery

<p align="center">
  <b>Intelligent Monitoring • Anomaly Detection • Root-Cause Analysis • Human-Approved Recovery</b>
</p>

SENTINEL 2.0 is an AI-powered application monitoring and incident management platform designed to identify abnormal system behaviour, investigate potential root causes, recommend remediation actions, and support controlled recovery.

It combines real host-level telemetry, simulated application and infrastructure failures, structured logs, operational events, evidence-based AI investigation, and human-approved recovery into a unified dashboard.

Developed as part of the **TRIVORA Hackathon**.

---

## 1. Problem Statement

Modern applications and cloud-based systems can experience unexpected failures, performance degradation, resource exhaustion, and service interruptions.

Traditional monitoring systems primarily generate alerts, leaving engineers to manually investigate logs, correlate metrics, identify root causes, and decide how to restore services.

SENTINEL addresses this challenge by providing an integrated monitoring and incident response workflow.

## 2. Solution Overview

SENTINEL continuously collects system telemetry, identifies abnormal conditions, correlates operational evidence, investigates potential causes, and recommends appropriate remediation actions.

The platform follows this workflow:

**Monitoring → Anomaly Detection → Incident Creation → AI Investigation → Root-Cause Analysis → Remediation Recommendation → Human Approval → Recovery → Health Verification**

## 3. Key Features

### 3.1 System Monitoring
- Real-time CPU utilization monitoring.
- Memory and disk utilization monitoring.
- Network traffic counters.
- Application performance indicators.
- Database and container health indicators.
- Automatic dashboard updates.

### 3.2 Anomaly Detection
- Threshold-based anomaly detection.
- Identification of abnormal resource utilization.
- API latency and HTTP error monitoring.
- Database connection and query-latency checks.
- Detection of multiple simultaneous failure scenarios.

### 3.3 AI-Powered Investigation
- Evidence-based root-cause analysis.
- Primary and alternative failure hypotheses.
- Supporting evidence identification.
- Contradictory evidence and investigation cautions.
- Confidence assessment.
- Context-specific remediation recommendations.

The local evidence engine works without an external AI API. An optional Adaption Labs integration provides additional LLM-based review.

### 3.4 Structured Log Monitoring
- Centralized log collection.
- INFO, WARN, ERROR and CRITICAL severity levels.
- Service-based filtering.
- Trace and request ID association.
- Incident-linked log investigation.

### 3.5 Operational Event Tracking
- Incident lifecycle events.
- Event correlation.
- Approval and rejection records.
- Recovery execution events.
- Historical incident tracking.

### 3.6 Human-Approved Recovery
- Explicit approval before recovery.
- Ability to reject recommended recovery.
- Controlled recovery execution.
- Post-recovery health verification.
- Recovery status and audit records.

### 3.7 Incident Analytics
- Historical incident records.
- Incident distribution by scenario.
- Active incident tracking.
- Recovery success rate.
- Visual incident analytics.

---

## 4. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| Web Framework | Flask |
| Frontend | HTML, CSS, JavaScript |
| Visualization | Chart.js |
| AI Investigation | Python-based evidence engine |
| Optional External AI | Adaption Labs API |
| Database | SQLite |
| System Monitoring | psutil |
| API Communication | REST API |
| Deployment | Docker / Gunicorn |
| Testing | Pytest |

---

## 5. System Architecture

```text
                 SENTINEL 2.0
                       |
                       v
              Monitoring Layer
                       |
             +---------+---------+
             |                   |
             v                   v
        Host Metrics       Simulated Metrics
        CPU / RAM / Disk   API / DB / Container
             |                   |
             +---------+---------+
                       |
                       v
               Anomaly Detection
                       |
                       v
                Incident Manager
                       |
             +---------+---------+
             |                   |
             v                   v
        Structured Logs     Operational Events
             |                   |
             +---------+---------+
                       |
                       v
                AI Investigation
                       |
             +---------+---------+
             |                   |
             v                   v
       Local Evidence      Optional External
           Engine             AI Review
             |                   |
             +---------+---------+
                       |
                       v
                Root-Cause Analysis
                       |
                       v
             Remediation Recommendation
                       |
                       v
                Human Approval
                       |
                       v
                Recovery Engine
                       |
                       v
               Health Verification
                       |
                       v
                SQLite Database
                       |
                       v
                Dashboard & Analytics
```

---

## 6. Project Structure

```text
TRIVORA_SENTINEL_/
│
├── app.py
├── ai_engine.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── Dockerfile
├── Procfile
├── sentinel.db
│
├── core/
│   ├── monitor.py
│   ├── anomaly.py
│   ├── ai_engine.py
│   ├── recovery.py
│   ├── verification.py
│   ├── incident_manager.py
│   ├── structured_logging.py
│   └── events.py
│
├── database/
│   └── db.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       └── app.js
│
├── tests/
│   └── test_sentinel.py
│
├── docs/
│
└── README.md
```

**Important files:**

- `app.py`: Main Flask application and REST API endpoints.
- `config.py`: Application configuration and environment variables.
- `core/monitor.py`: System telemetry and failure simulation.
- `core/anomaly.py`: Anomaly detection logic.
- `core/ai_engine.py`: Local investigation and optional external AI review.
- `core/recovery.py`: Controlled simulation recovery.
- `core/verification.py`: Post-recovery verification.
- `database/db.py`: SQLite database operations.
- `templates/index.html`: Dashboard structure.
- `static/js/app.js`: Frontend functionality and API communication.
- `tests/test_sentinel.py`: Application tests.

---

# 7. Installation and Setup

Follow these instructions to run SENTINEL on a fresh computer.

## 7.1 Prerequisites

Install the following software:

| Software | Requirement |
|---|---|
| Python | 3.11 recommended |
| Git | Latest available version |
| VS Code | Recommended |
| Web Browser | Chrome, Edge or Firefox |
| Internet | Required for initial dependency installation |

Download:

- Python: https://www.python.org/downloads/
- Git: https://git-scm.com/downloads
- VS Code: https://code.visualstudio.com/

**Windows users:** During Python installation, enable the `Add Python to PATH` option.

Verify installation:

```bash
python --version
git --version
```

## 7.2 Download the Repository

Open PowerShell, Command Prompt, or a terminal.

Clone the repository:

```bash
git clone https://github.com/siranjeevimr040807/TRIVORA_SENTINEL_.git
```

Move into the project directory:

```bash
cd TRIVORA_SENTINEL_
```

Alternatively:

1. Open the GitHub repository.
2. Click the green **Code** button.
3. Select **Download ZIP**.
4. Extract the downloaded ZIP.
5. Open the extracted `TRIVORA_SENTINEL_` folder in VS Code.

Repository:

https://github.com/siranjeevimr040807/TRIVORA_SENTINEL_

## 7.3 Create a Python Virtual Environment

A virtual environment keeps the project's Python dependencies separate from other Python projects.

**Windows PowerShell:**

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
venv\Scripts\activate.bat
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

Once activated, your terminal should display `(venv)`.

## 7.4 Install Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install all project dependencies:

```bash
pip install -r requirements.txt
```

The requirements file includes:

- Flask
- python-dotenv
- requests
- psutil
- pytest
- gunicorn

No separate frontend package installation is required for the current dashboard.

## 7.5 Configure Environment Variables

The repository includes an environment template:

```text
.env.example
```

Create your local `.env` file.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

The default configuration is suitable for local demonstration:

```env
SECRET_KEY=replace-with-a-random-secret
DATABASE_PATH=sentinel.db
DEMO_MODE=true
AI_PROVIDER=adaption
ADAPTION_API_KEY=
ADAPTION_API_URL=https://api.prod.adaptionlabs.ai/api/v1/responses
ADAPTION_MODEL=qwen3.5-397b
AI_REQUEST_TIMEOUT=25
```

### Environment Configuration Explained

| Variable | Purpose |
|---|---|
| SECRET_KEY | Flask application secret |
| DATABASE_PATH | SQLite database location |
| DEMO_MODE | Enables failure simulation |
| AI_PROVIDER | Selects the AI provider |
| ADAPTION_API_KEY | Optional external AI API key |
| ADAPTION_API_URL | External AI API endpoint |
| ADAPTION_MODEL | External AI model |
| AI_REQUEST_TIMEOUT | External AI request timeout |

**Optional AI configuration:**

SENTINEL can run without an Adaption Labs API key.

Without an API key, the local evidence-based investigation engine performs the root-cause analysis.

To enable external AI review, configure a valid API key and the required provider settings in `.env`.

Never commit your actual `.env` file or API credentials to GitHub.

---

# 8. Run the Application

After completing the installation and configuration steps, start the application.

Ensure that:

- You are inside the `TRIVORA_SENTINEL_` directory.
- Your virtual environment is activated.
- Dependencies are installed.
- The `.env` file exists.

Run:

```bash
python app.py
```

The Flask development server starts at:

```text
http://127.0.0.1:5000
```

Open your browser and visit:

**http://127.0.0.1:5000**

You should now see the SENTINEL 2.0 operations dashboard.

To stop the application:

```text
CTRL + C
```

**Note:** The application initializes its SQLite database automatically when the Flask application starts. A new database is created at the configured database path if it does not already exist.

---

# 9. Complete Application Demonstration

Follow this sequence to demonstrate SENTINEL from beginning to end.

## Step 1 – Open the Dashboard

Navigate to:

```text
http://127.0.0.1:5000
```

The dashboard displays:

- Service status.
- CPU utilization.
- RAM utilization.
- Disk utilization.
- API response time.
- HTTP error rate.
- Active incidents.
- Recovery success rate.

The dashboard automatically refreshes host and service health information every six seconds.

No account creation or login is required in the current prototype.

## Step 2 – Explore Live Monitoring

Navigate to the Monitoring section.

Observe the 12 monitored parameters:

1. CPU utilization.
2. RAM utilization.
3. Disk utilization.
4. Network traffic.
5. API response time.
6. Request rate.
7. HTTP error rate.
8. Database query latency.
9. Active database connections.
10. Service availability.
11. Container health.
12. Container restart count.

The dashboard identifies the telemetry source for each parameter.

Remember that some infrastructure and application values are simulated rather than collected from real production services.

## Step 3 – Inject a Failure Scenario

Navigate to the Controlled Failure Lab.

Select one or more failure scenarios from the dropdown.

Recommended first demonstration:

```text
db_connection_exhaustion
```

Click:

**Inject selected failure(s)**

SENTINEL will:

1. Inject the selected simulated failure.
2. Generate abnormal telemetry values.
3. Perform anomaly detection.
4. Create a new incident.
5. Generate structured logs.
6. Record operational events.
7. Investigate the incident.
8. Generate a root-cause hypothesis.
9. Recommend a remediation action.

## Step 4 – Examine AI Investigation

Navigate to the Incident Intelligence section.

Review the generated investigation:

- Primary suspected root cause.
- Root-cause confidence.
- Impact assessment.
- Supporting evidence.
- Alternative hypotheses.
- Contradictory evidence.
- Relevant structured logs.
- Recommended remediation.
- Recovery risk.

The local investigation engine uses available metrics, logs, events, and failure scenarios to generate evidence-based hypotheses.

An external AI review can supplement this analysis when configured.

## Step 5 – Review Structured Logs

Navigate to the Logs section.

Explore:

- Timestamp.
- Severity.
- Service name.
- Log message.
- Trace/request ID.
- Associated incident.

Use the severity and service filters to inspect relevant logs.

## Step 6 – Explore Operational Events

Navigate to the Events section.

Review the event timeline, including:

- Incident creation.
- Approval requests.
- Approval decisions.
- Recovery execution.
- Recovery completion.
- Health verification.

This provides an operational history of the incident response workflow.

## Step 7 – Approve Recovery

Return to Incident Intelligence.

Review the recommended action and recovery risk.

Enter an approver name if required.

Click:

**Approve & recover**

SENTINEL will:

1. Record the approval decision.
2. Execute the isolated recovery procedure.
3. Clear the in-memory simulated fault conditions.
4. Collect post-recovery metrics.
5. Perform health verification.
6. Record the recovery outcome.

The result will display one of the following:

```text
RECOVERED
PARTIALLY_RECOVERED
RECOVERY_FAILED
```

Recovery verification is based on independent post-recovery checks.

**Safety limitation:** This prototype only resets its own simulated fault conditions. It does not modify actual operating-system services, production databases, containers, or cloud infrastructure.

## Step 8 – Test Recovery Rejection

To demonstrate the approval workflow:

1. Inject another failure scenario.
2. Review the AI investigation.
3. Click **Reject** instead of approving recovery.
4. Observe the rejection status.
5. Verify that recovery was not executed.

This demonstrates the human-in-the-loop control mechanism.

## Step 9 – Explore Incident History and Analytics

Navigate to:

- Incident History.
- Analytics.

Observe previously recorded incidents, scenario distribution, recovery outcomes, and historical records.

## Step 10 – Reset the Demonstration

Click:

**Reset simulation**

This returns the in-memory failure simulation to its healthy state.

Previously recorded incident history is retained in SQLite.

---

# 10. Available Failure Scenarios

SENTINEL currently supports the following simulated failure scenarios:

| Scenario | Description |
|---|---|
| `cpu_saturation` | High CPU utilization |
| `ram_exhaustion` | High memory utilization |
| `disk_exhaustion` | Disk capacity exhaustion |
| `network_degradation` | Network-related degradation |
| `api_latency_spike` | Increased API response time |
| `http_500_surge` | Increased server-side errors |
| `http_404_surge` | Increased client-side errors |
| `db_connection_exhaustion` | Database connection pool exhaustion |
| `slow_db_queries` | Increased database query latency |
| `health_check_failure` | Service health-check failure |
| `container_crash_loop` | Container instability simulation |
| `bad_deployment` | Deployment regression simulation |
| `traffic_spike` | Increased request rate |
| `combined_failure` | Multiple simultaneous failures |

You can select individual scenarios or combine multiple scenarios to demonstrate more complex incidents.

---

# 11. REST API Endpoints

The backend exposes REST API endpoints for monitoring, incident management, logging, and recovery.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Application health and telemetry |
| GET | `/api/metrics` | Current metrics |
| GET | `/api/scenarios` | Available failure scenarios |
| GET | `/api/incidents` | Incident history |
| GET | `/api/logs` | Structured logs |
| GET | `/api/events` | Operational events |
| GET | `/api/analytics` | Incident analytics |
| POST | `/api/demo/failure` | Inject simulated failures |
| POST | `/api/demo/reset` | Reset simulation |
| POST | `/api/logs/ingest` | Ingest external structured logs |
| POST | `/api/incidents/<id>/approve` | Approve recovery |
| POST | `/api/incidents/<id>/reject` | Reject recovery |
| POST | `/api/incidents/<id>/recover` | Legacy approval-protected recovery endpoint |

### Example API Requests

Check application health:

```bash
curl http://127.0.0.1:5000/api/health
```

Retrieve current metrics:

```bash
curl http://127.0.0.1:5000/api/metrics
```

Retrieve available scenarios:

```bash
curl http://127.0.0.1:5000/api/scenarios
```

Inject a simulated database failure:

```bash
curl -X POST http://127.0.0.1:5000/api/demo/failure \
-H "Content-Type: application/json" \
-d "{\"scenarios\":[\"db_connection_exhaustion\"]}"
```

Retrieve incidents:

```bash
curl http://127.0.0.1:5000/api/incidents
```

Reset the simulation:

```bash
curl -X POST http://127.0.0.1:5000/api/demo/reset \
-H "Content-Type: application/json" \
-d "{}"
```

**Windows PowerShell users:** If `curl` causes command conflicts, use `curl.exe` instead.

---

# 12. Database and Data Persistence

SENTINEL uses SQLite for persistent application data.

The database is initialized automatically.

The database maintains records for:

- Incidents.
- Metrics.
- Metric snapshots.
- Structured logs.
- Operational events.
- Investigation results.
- Remediation recommendations.
- Approval records.
- Recovery records.
- Service registry.
- Deployment history.

The default database file is:

```text
sentinel.db
```

You can change the database location through `DATABASE_PATH` in `.env`.

Incident history and audit information remain available after restarting the application, provided the same database file is retained.

---

# 13. Run Automated Tests

SENTINEL includes automated tests using Pytest.

Ensure the virtual environment is activated and dependencies are installed.

Run:

```bash
python -m pytest -v
```

The test suite covers:

- Dashboard and health endpoint.
- Metric availability.
- Failure scenario generation.
- Combined failure investigation.
- Invalid scenario handling.
- Recovery approval enforcement.
- Recovery rejection.
- Recovery verification.
- Structured log ingestion.
- External AI provider failure fallback.

To run a specific test file:

```bash
python -m pytest tests/test_sentinel.py -v
```

---

# 14. Docker Deployment

SENTINEL includes a Dockerfile for containerized execution.

Ensure Docker Desktop or Docker Engine is installed.

Build the image:

```bash
docker build -t sentinel-ai .
```

Run the container:

```bash
docker run --rm -p 5000:5000 sentinel-ai
```

Open:

```text
http://127.0.0.1:5000
```

For persistent database storage and custom environment configuration, configure a volume and environment file when starting the container.

Example:

```bash
docker run --rm \
  -p 5000:5000 \
  --env-file .env \
  -v sentinel-data:/app/data \
  -e DATABASE_PATH=/app/data/sentinel.db \
  sentinel-ai
```

The Dockerfile uses Gunicorn to serve the Flask application.

---

# 15. Troubleshooting

### Problem 1: Python is not recognized

**Solution:**

Install Python and enable Add Python to PATH during installation.

Verify:

```bash
python --version
```

### Problem 2: Virtual environment activation fails

**Solution:**

For PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Activate again:

```powershell
.\venv\Scripts\Activate.ps1
```

### Problem 3: ModuleNotFoundError

**Solution:**

Activate the virtual environment and reinstall dependencies:

```bash
pip install -r requirements.txt
```

### Problem 4: Port 5000 is already in use

**Solution:**

Stop the other application using port 5000 or free that port before launching SENTINEL.

### Problem 5: AI provider fails

**Solution:**

Check the external API key, URL, model configuration, and network connection.

SENTINEL automatically falls back to its local evidence engine when the optional external provider is unavailable.

### Problem 6: Failure simulation is disabled

**Solution:**

Check `.env`:

```env
DEMO_MODE=true
```

Restart the application after changing environment variables.

### Problem 7: Dashboard does not display metrics

**Solution:**

1. Check whether the Flask server is running.
2. Open `http://127.0.0.1:5000/api/health`.
3. Check the terminal for backend errors.
4. Refresh the dashboard.

---

# 16. Security and Safety

SENTINEL is currently a prototype designed for controlled demonstration and development.

Important considerations:

- Never publish API keys or secrets.
- Keep `.env` outside version control.
- Replace the default secret key before deployment.
- Use HTTPS and appropriate authentication before exposing the application publicly.
- Restrict access to operational endpoints in a production environment.
- Review remediation recommendations before executing real infrastructure changes.

The current recovery engine only modifies Sentinel's in-memory simulation.

It does not execute production recovery operations.

---

# 17. Current Project Status

**Project Stage:** Prototype / Development

Implemented capabilities:

- Host telemetry collection.
- Simulated infrastructure failure scenarios.
- Threshold-based anomaly detection.
- Incident generation.
- Structured log monitoring.
- Operational event tracking.
- Local evidence-based AI investigation.
- Optional external AI review.
- Human-approved recovery workflow.
- Recovery verification.
- SQLite persistence.
- Incident analytics.
- REST API.
- Automated tests.
- Docker configuration.

Future development possibilities:

- Integration with real cloud monitoring services.
- Distributed tracing.
- Real application log connectors.
- Production infrastructure integrations.
- Advanced predictive anomaly detection.
- Role-based access control.
- Multi-service monitoring.
- Secure automated remediation.

---

# 18. Contributing

Contributions and improvements are welcome.

To contribute:

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Run the automated tests.
5. Submit a pull request.

---

# 19. License

No explicit open-source license is currently specified in this repository.

Please contact the repository owner before redistributing or using the project beyond the permissions granted by the repository.

---

# 20. Acknowledgement

Developed as part of the **TRIVORA Hackathon**.

**SENTINEL 2.0 – Intelligent Application Monitoring and Controlled Automated Recovery.**

GitHub Repository:

https://github.com/siranjeevimr040807/TRIVORA_SENTINEL_
