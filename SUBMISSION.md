
# Submission Header

**Problem Number & Title:** Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** S Monisha

**Institution & Roll Identifier:** Vellore Institute of Technology (VIT), Vellore | 23BCI0071

**GitHub Repository Link:** https://github.com/monisha200512/VoxGuard

**Target Commit Hash:** bd8f0ed7e5c80f2c8ab04f9cc3c6f86f63bc4351

# VoxGuard — AI Voice Agent Safety & Invariant Verification

## 1. Problem Definition

Autonomous voice agents can make unauthorized promises, disclose sensitive credentials, or violate operational policies during customer interactions. These failures can create financial, privacy, and compliance risks.

VoxGuard addresses this problem through a transcript-level auditing framework that evaluates conversations against configurable policies and critical safety invariants, assigns risk levels, and identifies conversations requiring human review.

## 2. Solution Approach

VoxGuard accepts structured conversation transcripts through a REST API. Each conversation passes through three evaluation components:

- **Policy Engine:** Loads configurable rules from JSON and detects explicit policy violations in agent messages.
- **Invariant Engine:** Checks for sensitive credential disclosures, including OTPs, passwords, and CVVs.
- **Risk Engine:** Aggregates detected violations, determines the highest applicable severity, and decides whether human review is required.

Evaluation results are persisted in SQLite and made available through audit retrieval and analytics endpoints.

The system is modular so that additional policies and invariant checks can be introduced independently.

## 3. Architecture and Technical Approach

The application uses Python, FastAPI, Pydantic, and SQLite.

The API validates incoming requests using Pydantic schemas. The evaluator coordinates the policy and invariant engines. The risk engine generates the final evaluation response, which is stored by the audit repository.

The REST API exposes endpoints for conversation evaluation, audit retrieval, health checks, summary analytics, and agent-level statistics.

SQLite WAL mode is enabled to improve reader/writer concurrency. Parameterized SQL statements are used for database operations. Database connections are closed reliably after use.

## 4. Safety Invariants and Edge Cases

The implementation enforces the following checks:

1. Sensitive credentials must not be requested by the agent.
2. Agents must not explicitly disclose OTPs, passwords, or CVVs.
3. Policy checks apply to agent turns, not customer statements.
4. Matching is case-insensitive and uses phrase boundaries to reduce substring false positives.
5. Sensitive credential values are not returned as violation evidence.
6. HIGH and CRITICAL violations require human review.
7. Duplicate call IDs are rejected to preserve audit-record uniqueness.

Automated tests cover clean conversations, policy violations, credential disclosures, invalid requests, duplicate records, persistence, and analytics.

## 5. Empirical Evaluation

The test suite contains 39 passing unit and integration tests.

Local benchmarks produced the following measurements:

- Evaluator-only: 10,000 evaluations, approximately 22,915 evaluations/second.
- Sequential API and SQLite benchmark: approximately 158 requests/second.
- Concurrent API benchmark: three repeated runs of 1,000 requests at concurrency 10 achieved a mean throughput of approximately 681 requests/second.

The concurrent benchmark's mean P95 latency was approximately 50.97 ms, and mean P99 latency was approximately 210.96 ms.

These measurements were obtained using local in-process execution and an ASGI test transport. They do not represent network-based production load testing. Hardware, deployment topology, payload size, and real-world traffic bursts can materially affect performance.

## 6. Scalability, Trade-offs, and Limitations

An average of 100,000 calls per day corresponds to approximately 1.16 calls per second. Actual traffic may be bursty, so average throughput alone is insufficient to establish production readiness.

The current SQLite implementation is suitable for a prototype and controlled evaluation. Larger deployments would benefit from a production database, distributed processing, durable queues, horizontal API scaling, and centralized monitoring.

The current policy engine detects explicit configured phrases. It does not claim complete semantic understanding of ambiguous language. Such cases should be routed for human assessment. Audio transcription and real-time speech processing are outside the current scope.

SQLite WAL with NORMAL synchronous mode improves concurrency but has a durability trade-off compared with FULL synchronous mode during certain system failures.

## 7. AI Assistance Audit Log

AI assistance was used during implementation and testing. One identified implementation flaw involved returning the actual OTP value in violation evidence. This could expose credentials through API responses and audit logs.

The implementation was corrected to return generic evidence: "Sensitive credential disclosure detected". Tests were added to verify that the sensitive value is not exposed.

This demonstrates the importance of reviewing generated logic against security and privacy invariants rather than accepting it without verification.
