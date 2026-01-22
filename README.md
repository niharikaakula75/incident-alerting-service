# Incident Alerting Service (FastAPI)

A practical, recruiter-friendly Python project that simulates real-time incident alerting:
- Create incidents (like production alerts)
- Acknowledge/resolve incidents
- Configure alert rules (simple severity + keyword match)
- Background worker sends "notifications" (simulated) with retry
- SQLite persistence, clean API design, and tests

## Tech Stack
- Python 3.11+
- FastAPI
- SQLAlchemy (SQLite)
- Pydantic
- Uvicorn
- Pytest

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8090
```

Swagger UI:
- http://localhost:8090/docs

## Quick demo
Create an incident:
```bash
curl -X POST http://localhost:8090/api/v1/incidents \
  -H "Content-Type: application/json" \
  -d '{"title":"Payment latency spike","description":"p95 > 2s","service":"payments","severity":"HIGH"}'
```

List incidents:
```bash
curl http://localhost:8090/api/v1/incidents
```

Acknowledge:
```bash
curl -X POST http://localhost:8090/api/v1/incidents/1/ack
```

Resolve:
```bash
curl -X POST http://localhost:8090/api/v1/incidents/1/resolve
```

## Why this impresses recruiters
This mirrors real operational systems:
- incident lifecycle
- alert rules + routing
- async/background processing
- delivery attempts & retry
- clean API + persistence + tests
