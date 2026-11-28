# SyncMyDevices delivery plan

This folder converts `plan.log` into an implementable, consent-first web architecture. Read plans in this order:

1. `architecture-plan.md` — system boundaries, contracts, and release phases.
2. `web-enrollment-plan.md` — the browser page where a person authenticates, consents, and enrolls a device.
3. `subscription-plan-plan.md` and `service-worker-plan.md` — push registration and browser execution.
4. `lambda-function-plan.md`, `database-plan.md`, and `local-server-plan.md` — cloud ingest, storage, and operator UI.
5. `security-privacy-plan.md` and `deployment-observability-plan.md` — mandatory controls and operations.
6. `ai-recommendation-plan.md` — a later, opt-in insight layer.

## Non-negotiable browser constraints

- A service worker has no reliable cron timer. Browsers may stop it at any time; use page activity, Background Sync where available, push events, and a best-effort periodic-sync enhancement. Do not promise one-minute collection.
- Geolocation, camera, microphone, and screen capture require foreground-page permission and user interaction. A service worker cannot silently record audio/video or take webcam photos after receiving a push.
- A PushSubscription identifies a push delivery endpoint; it is not an authentication credential. API calls require a user/device access token.
- Push is best-effort and may be delayed. Pause/resume must be enforced by the server on every ingest request, not only by a push command.

## MVP scope

Ship authenticated enrollment, device metadata, user-selected low-risk signals, queued/foreground sync, server-side pause, device list, audit trail, and a notification test. Treat background location, periodic collection, camera, audio, and AI recommendations as separately gated follow-on features.

## Local v0.1 implementation

The repository now includes a FastAPI + SQLite local implementation. Run `./deploy.sh` to install dependencies and start the local server; it prints the enrollment link and runs until stopped with Ctrl+C. Set `PORT` to change the default port 8000. The worker posts to `POST /api/devices/{device_id}/sync`, and the backend stores accepted records in `backend/syncmydevices.db` in the `sync_events` table. SQLite removes telemetry older than 30 days on server start. The browser page collects only while open; the service worker owns a small IndexedDB outbox and performs delivery/retry when the browser dispatches an event.

The GitHub Pages workflow stamps the page and worker with `run-id.attempt-commit` on every triggered run and disables application console logging. Local source builds identify themselves as `dev` and retain logs. With `BACKEND_URL` unset, the deployed app collects into browser storage only; records collected in this mode are not automatically uploaded if a backend is configured later. GitHub Pages does not deploy the FastAPI/SQLite backend. To enable future uploads, set the GitHub Actions repository variable `BACKEND_URL` to the HTTPS origin of a separately deployed backend, and configure that backend's `SYNCMYDEVICES_CORS_ORIGINS` to include the Pages origin. The current anonymous API is intended for localhost and must be protected before exposing it publicly.

