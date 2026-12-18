# Mission 11 — Read-only Scientific API research scope

Status: **reserved / research-only preparation / proposal**. Founder authorized preparation documentation and merge after verification on 2026-12-18. No implementation, activation, release, public service or license grant. [Central plan](https://github.com/AZWORXSCIENCE/science/blob/main/proposals/mission-11-plan.md) · [Pinned inventory and acceptance gates](https://github.com/AZWORXSCIENCE/science/blob/main/proposals/mission-11-preparation.json).

## Scope and proposed contract boundaries

Research a versioned local scientific read API for future web clients and internal integrations. Evaluate HTTP semantics, OpenAPI version and JSON Schema compatibility using current authoritative specifications and official framework documentation; select a minimal local implementation, not a distributed system. Pilot in-process tests or explicit loopback-only service with controlled clients; no public deployment, remote listener, auth provider, database, external service, user data collection, billing, or write operation. Evaluate actual security behavior; do not represent a local pilot as production security certification.

Proposed routes (not implemented):
- GET /v0.1/health: minimal pilot readiness/version, no secrets, infrastructure details, or unsupported scientific claims.
- GET /v0.1/graph/snapshot: exact approved snapshot metadata (snapshot ID/hash, counts, provenance/limitations, L0/NOASSERTION), not arbitrary files or full curriculum.
- GET /v0.1/graph/query: construct existing knowledge-graph.query-spec.v0.1 fields from explicit typed parameters (operation, concept_id, snapshot_sha256, max_depth, max_results, optional include_target if supported); no arbitrary expression language or URL/file fetch. Preserve original structured graph query result.
- GET /v0.1/agents/run-records/{run_id}: only a fixed allowlist of pre-generated synthetic summary projections, with source contract/version, producer status and integrity reference; no invocation, approval, rerun, cancellation, raw log disclosure, or arbitrary run storage. Treat the route identifier as an opaque validated key, not a path.
- All other routes/methods fail closed (except minimal framework/protocol-required safe behavior explicitly reviewed). Document GET semantics, query decoding, optional HEAD/OPTIONS behavior where relevant, local CORS policy, content type and error responses. No automatic redirect or outbound fetching.

Proposed contracts (v0.1, not approved): API versioned endpoint catalog/OpenAPI proposal, query parameter-to-producer mapping and typed result/error envelope, and immutable artifact/snapshot metadata projection. Keep transport status separately from the original producer outcome: propose HTTP 200 for OK/OK_EMPTY/OK_TRUNCATED; 404 for UNKNOWN_CONCEPT or unknown allowlisted resource; 400 for malformed or unsupported request/schema; 409 for required snapshot identity mismatch; sanitized 500 for an internal failure. Other conditions (unsupported method, body limits, invalid media type, timeout) must be justified against actual HTTP/framework semantics; no invented behavior. Never translate producer FAIL into PASS or erase scientific limitations. If a producer result exists, preserve its original schema and status; transport wrapper errors must not fabricate a result.

No paid services, live LLM, unrestricted execution, dataset downloads, external calls or writes. Use pinned structural metadata and synthetic fixtures only. Preserve the actual Mission 10 result status vocabulary. Proposed API/query surface is coordinated with MCP but neither repo may depend on the other's runtime; use independently testable versioned artifact contracts.

## Proposed acceptance cases (all NOT_RUN)

- API-01: Versioned OpenAPI proposal validates against the selected version and matches candidate routes.
- API-02: Local health response contains only readiness/version and safe metadata.
- API-03: Approved snapshot metadata preserves exact identity, provenance, L0 and NOASSERTION.
- API-04: Valid graph get_node query parameter mapping.
- API-05: Prerequisites/dependents/learning_order mapping preserves producer semantics.
- API-06: OK_EMPTY and UNKNOWN_CONCEPT mapped distinctly without changing producer status.
- API-07: Pagination/result/depth bounds and explicit truncation.
- API-08: Wrong snapshot identity or unsupported contract version rejected.
- API-09: Query decoding, unknown/duplicate parameters, malformed/oversize input rejected.
- API-10: Unknown route, disallowed method and mutation attempt rejected.
- API-11: Allowed synthetic run summary retains immutable reference and producer status.
- API-12: Unknown run ID and unsafe path/URL identifiers rejected.
- API-13: Content type and distinct sanitized transport/domain error handling.
- API-14: Response size/deadline/cancellation behavior and no late success.
- API-15: Local-only binding, no unintended cross-origin exposure or secret/raw trace disclosure.
- API-16: Deterministic query result parity with MCP, local contract smoke and clean shutdown.

These are future test designs, not execution evidence. Each later research case should specify fixture, independent oracle/invariant, expected status, relevant contract and execution evidence. Security review must explicitly separate local pilot threat model, actual tests and residual limitations.

## Expected research handoff

Nine separate artifacts: `RESEARCH_REPORT.md`, `REUSE_MATRIX.json`, `CONTRACT_PROPOSAL.json`, `ACCEPTANCE_CASES.json`, `RISK_REGISTER.md`, `SOURCE_REGISTRY.json`, `REFERENCES.bib`, `IMPLEMENTATION_HANDOFF.md`, `MANIFEST.json`. Use original technical explanations, authoritative source locators, exact spec/SDK version and source access evidence; show proposed valid/invalid contract examples and risks. Preserve the historical 16 disciplinary manifest pins and prior Mission 09/10 status. No independent scientific or rights review claimed. The founder will request Gemini prompts later; no prompt or research material is included in this preparation. Subsequent implementation and draft activation require separate recorded approval.
