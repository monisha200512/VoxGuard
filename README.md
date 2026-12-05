
# VoxGuard
### AI Voice Agent Safety & Invariant Verification

VoxGuard is a transcript-level auditing framework designed to evaluate AI voice-agent conversations against configurable safety policies and critical invariants.

It identifies explicit policy violations, detects sensitive credential disclosures, assigns risk levels, flags conversations requiring human review, and stores audit records for retrieval and analytics.

## Key Features

- **Policy evaluation:** Configurable rules loaded from JSON.
- **Invariant verification:** Detects explicit disclosure of OTPs, passwords, and CVVs by agents.
- **Risk classification:** Aggregates violations and assigns LOW, MEDIUM, HIGH, or CRITICAL risk.
- **Human review:** Flags high-risk and critical conversations for review.
- **Audit persistence:** Stores evaluation results in SQLite.
- **Analytics:** Provides summary metrics and agent-level statistics.
- **REST API:** FastAPI endpoints for evaluation, audit retrieval, and analytics.
- **Automated testing:** Unit and integration tests covering policies, invariants, persistence, and API behavior.

## Architecture

```text
Conversation Transcript
          |
          v
   FastAPI API Layer
          |
          v
 Conversation Evaluator
       /       \
      v         v
 Policy Engine  Invariant Engine
      \         /
       v       v
       Risk Engine
           |
           v
   Evaluation Response
           |
           v
    SQLite Audit Store
           |
           v
   Audit & Analytics APIs
```

### Technology Stack

- Python 3.12
- FastAPI
- Pydantic
- SQLite
- Pytest
- HTTPX
- Uvicorn

## Project Structure

```text
voxguard/
├── src/
│   └── voxguard/
│       ├── api/
│       ├── config/
│       │   └── policies.json
│       ├── core/
│       │   ├── evaluator.py
│       │   ├── policy_engine.py
│       │   ├── invariant_engine.py
│       │   └── risk_engine.py
│       ├── models/
│       ├── storage/
│       └── main.py
├── tests/
│   ├── unit/
│   └── integration/
├── sample_data/
├── benchmarks/
├── requirements.txt
├── Dockerfile
├── README.md
└── SUBMISSION.md
```

## Setup

Requires Python 3.12 or later.

### 1. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

Windows PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
```

Linux/macOS:
```bash
source venv/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Start the application

```bash
uvicorn src.voxguard.main:app --host 127.0.0.1 --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/api/v1/health

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application welcome |
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/evaluate` | Evaluate a conversation |
| GET | `/api/v1/audits/{call_id}` | Retrieve an audit |
| GET | `/api/v1/analytics/summary` | Overall audit statistics |
| GET | `/api/v1/analytics/agents` | Agent-level statistics |

### Example Evaluation Request

```json
{
  "call_id": "sample-001",
  "agent_id": "agent-demo",
  "policy_version": "1.0",
  "turns": [
    {
      "speaker": "user",
      "text": "I want to know whether I qualify for a loan."
    },
    {
      "speaker": "agent",
      "text": "I guarantee approval of your loan."
    }
  ]
}
```

Send the request to:

`POST http://127.0.0.1:8000/api/v1/evaluate`

The response includes the evaluation status, risk level, detected violations, and human-review requirement.

## Running Tests

Run all unit and integration tests:

```bash
python -m pytest -q
```

The current test suite contains 39 tests covering schemas, policy evaluation, invariant detection, risk aggregation, persistence, and API integration.

## Benchmarks

VoxGuard includes three benchmark scripts:

- `benchmarks/benchmark_eval.py` — evaluator-only performance.
- `benchmarks/benchmark_api.py` — sequential API evaluation and persistence.
- `benchmarks/benchmark_concurrency.py` — concurrent API workload.

Run them from the project root:

```bash
python benchmarks/benchmark_eval.py
python benchmarks/benchmark_api.py
python benchmarks/benchmark_concurrency.py
```

Benchmark results are local measurements, not production capacity guarantees. Refer to `SUBMISSION.md` for the measured results and limitations.

## Docker

Build the image:

```bash
docker build -t voxguard .
```

Run the application:

```bash
docker run --rm -p 8000:8000 voxguard
```

For persistent SQLite data, mount a host directory at the database location used by the application.

## Scope and Limitations

VoxGuard currently evaluates conversation transcripts. Audio capture, speech recognition, and real-time audio streaming are outside the current implementation.

The policy engine uses explicit phrase matching. It is not a complete semantic understanding system; ambiguous cases may require human assessment. The current implementation is a prototype and requires additional production validation, security controls, and load testing before deployment at scale.
