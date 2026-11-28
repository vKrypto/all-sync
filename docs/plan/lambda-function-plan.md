# Lambda function plan

## API surface

| Endpoint/function | Action |
| --- | --- |
| `POST /v1/devices` | Create/upsert a device for the authenticated account |
| `PATCH /v1/devices/{id}` | Rename device, change selected categories, pause/resume by owner |
| `PUT /v1/devices/{id}/push-subscription` | Upsert encrypted push endpoint/keys |
| `DELETE /v1/devices/{id}/push-subscription` | Revoke push subscription |
| `POST /v1/devices/{id}/sync` | Validate and ingest an idempotent event batch |
| `POST /v1/devices/{id}/commands` | Create pause/resume/notify command and queue delivery |
| `GET /v1/devices`, `GET /v1/devices/{id}/events` | Console queries with cursor pagination |
| scheduled workers | Push delivery, retention, aggregation, dead-letter replay |

## Ingest behavior

Authenticate JWT, resolve tenant, verify device ownership/status, enforce category policy and payload schema, reject stale/oversized batches, deduplicate `event_id`, write raw immutable events, update a device health projection, and return accepted/rejected IDs. Use a shared validation library for browser contract tests and Lambda validation to stay DRY.

## Reliability and security

- API Gateway/WAF, TLS, JWT authorizer, least-privilege IAM, KMS encryption, Secrets Manager for VAPID private key.
- Async work uses SQS with DLQ; commands are persisted before sending push. Scheduled retries use exponential backoff and bounded attempts.
- Structured JSON logs carry request/correlation IDs, account/device IDs only as approved pseudonymous fields, never tokens, subscription keys, exact location, or media.
- Idempotency keys and conditional writes prevent duplicate batches and command execution.

## Tests and operations

Unit-test schema/policy/idempotency; integration-test API Gateway, auth, DB, queue, and 410 push cleanup; contract-test against browser fixtures. Alarm on auth failures, validation spikes, queue age/DLQ, Lambda errors/throttles, push failure rate, and ingest latency. Canary a new API version behind a feature flag and retain rollback infrastructure.

