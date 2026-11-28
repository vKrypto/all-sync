# Database plan

Use one isolated namespace: PostgreSQL schema `sync_my_devices` (or the equivalent table prefix if the selected store lacks schemas). Keep binary media in private object storage; retain only encrypted object references and metadata in the database.

## Core tables

| Table | Key columns / purpose |
| --- | --- |
| `devices` | `id`, `account_id`, `installation_id_hash`, display/browser/OS metadata, `status`, `policy_revision`, `last_seen_at` |
| `subscriptions` | `id`, `device_id`, encrypted endpoint/keys, fingerprint, status, subscribed/revoked timestamps, provider error |
| `consents` | `id`, `device_id`, data category, granted/revoked timestamps, policy/version, evidence of user action |
| `sync_events` | `event_id`, `device_id`, received/observed timestamps, category, schema version, encrypted JSON payload, payload hash |
| `commands` | `id`, `device_id`, type, state, payload, created/expiry/ack timestamps, actor ID |
| `media_assets` | `id`, `event_id`, private object key, content type/size/hash, encryption metadata, deletion timestamp |
| `audit_log` | actor, tenant, action, target, request/correlation ID, timestamp, minimally necessary metadata |

Every tenant-owned table includes `account_id` directly or is joined through a strongly indexed foreign key. Enforce unique `(device_id, event_id)` and index account/device plus descending time queries. Partition/TTL `sync_events` by time once volume warrants it.

## Data rules

- Store only approved categories and a schema-versioned envelope; unknown fields are rejected/quarantined, not silently stored.
- Encrypt sensitive payloads at application level where appropriate, plus encryption at rest/backups. Separate KMS keys and tightly control decrypt access.
- Retention defaults must be product-approved; implement scheduled deletion for events, media, invalid subscriptions, and backups, plus account deletion workflow with verifiable audit records.
- The browser never gets database credentials. The local dashboard uses API access only.

## Migration and recovery

Use reviewed, reversible migrations; seed no production personal data. Test restore into an isolated environment regularly, verify point-in-time recovery, and exercise deletion after restore. Generate a data dictionary from migrations so API and UI labels do not drift.

