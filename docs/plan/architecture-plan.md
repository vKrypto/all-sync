# Architecture plan

## Goal and actors

SyncMyDevices lets an account owner enroll browser-capable devices, choose data categories, see recent device state in one console, and pause/resume each device. The account owner is the only initial operator; multi-user administration is a future role-based feature.

## Components and responsibility

| Component | Responsibility | Must not do |
| --- | --- | --- |
| Enrollment web app | Sign-in, consent, permission prompts, foreground collection, queueing | Grant permissions or record media without a gesture |
| Service worker | Offline cache, retry queued uploads, receive push, show notifications | Act as a dependable cron process or access camera/mic |
| API Gateway + Lambda | Authenticate, validate, authorize, ingest, command, query | Trust a push subscription as identity |
| Database/object store | Persist tenant-scoped records and encrypted media | Expose raw records across accounts |
| Local server | Read-only-by-default dashboard and command creator | Connect directly to browser devices |
| Push provider | Deliver encrypted Web Push payloads | Be relied on for enforcement |

## End-to-end contracts

1. Browser signs in and creates a stable random `installation_id` in IndexedDB.
2. Browser creates/updates a server `device_id`, selected data policy, and (if granted) PushSubscription.
3. Browser sends versioned batches to `POST /v1/devices/{device_id}/sync` using a short-lived bearer token and idempotency key.
4. API rejects inactive devices, validates the allow-listed payload categories, records events, and returns an acknowledgement plus server policy revision.
5. Console sends a command. API saves it first, applies pause server-side immediately, then attempts Web Push. Browser acknowledges on its next opportunity.
6. Console reads tenant-scoped device state, sync history, and command status from the API.

## Delivery phases and exit criteria

| Phase | Deliverable | Exit criterion |
| --- | --- | --- |
| 0 | Threat model, data inventory, UX copy, architecture decision records | Privacy/security review approves MVP categories |
| 1 | Auth, schemas, enrollment, metadata sync, console list | Two browsers can enroll and appear only to their owner |
| 2 | Offline queue, retry, pause/resume, Web Push notification | Server rejects paused uploads even when client ignores push |
| 3 | Health history, alerts, production monitoring, retention jobs | Load, restore, abuse, and browser compatibility tests pass |
| 4 | Optional location and approved foreground media flows | Separate explicit consent and deletion controls verified |
| 5 | Recommendation engine | Offline evaluation and human-readable explanations meet threshold |

## Decisions to make before Phase 1

- Identity provider and account model.
- AWS region, data residency, retention period, and deletion SLA.
- Exact MVP signal allow-list (recommend browser/device capability, app version, battery only where supported, connectivity, and user-submitted location).
- Whether “local server” is localhost-only development tooling or a deployable private dashboard. This plan assumes the latter uses the same API and never direct database credentials.

