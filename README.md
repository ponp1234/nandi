# Nandi model quality platform

Nandi is a FastAPI application for defining, executing, monitoring, and reporting model quality gates. All application state is stored in a local SQLite database (`nandi.db`); Redis and PostgreSQL are not required.

## Included

- Versioned SQLite schema ledger and repeatable seed data
- CRUD APIs for models and quality gates
- Six executable test types: data quality, statistical drift, performance, fairness, behavior, and integration
- Persisted runs, individual metrics, trend history, comparisons, HTML/CSV/JSON reports, and advanced analytics
- Live run-status endpoints and an automatic one-minute schedule dispatcher
- Metric alerts with acknowledgement history
- GitHub, GitLab, Azure DevOps, Jenkins, and generic CI quality-gate integrations
- SQLite-backed users, PBKDF2 password hashing, roles, and expiring sessions
- Responsive operations dashboard

## Start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Open `http://localhost:5000`. The API reference is at `http://localhost:5000/docs`.

Demo accounts:

| Role | Username | Password |
|---|---|---|
| Administrator | `admin` | `password123` |
| User | `user` | `user123` |

The server creates missing tables, records applied versions in `schema_migrations`, and seeds one model plus six example quality gates on first start. Set `DATABASE_URL=sqlite:///./another.db` to use a different SQLite file.

## Main API groups

| Capability | Endpoints |
|---|---|
| Quality gates | `/api/tests`, `/api/tests/{id}/execute`, `/api/tests/batch/execute` |
| Monitoring | `/api/tests/runs/active`, `/api/tests/{id}/runs/{run_id}` |
| Results | `/api/results`, `/api/results/summary/overall`, `/api/results/history/trends` |
| Compare/report | `/api/results/compare`, `/api/results/{id}/report?format=html|csv|json` |
| Alerts | `/api/alerts`, `/api/alert-events` |
| Schedules | `/api/schedules`, `/api/schedules/run-due` |
| CI/CD | `/api/integrations`, `/api/ci/{integration_id}/run/{test_id}` |
| Users | `/api/users`, `/api/users/{id}/status` |
| Analytics | `/api/analytics` |

## Execution payloads

Execution requests use `{"data": ...}`. Examples by test type:

```json
{"data":{"columns":{"age":[22,31,null],"region":["east","west","east"]}}}
```

```json
{"data":{"y_true":[1,0,1],"y_pred":[1,0,1]}}
```

```json
{"data":{"protected_groups":["a","a","b","b"],"y_pred":[1,0,1,0]}}
```

The Swagger page documents the full request/response contract. CI calls may supply an `X-Nandi-Secret` header when a secret is configured for the integration.

## Tests

```powershell
pytest
```

The core engine tests exercise all six test types and invalid-input handling.
