# Service worker plan

## Responsibilities

- Version named cache assets with `syncmydevices-<build-id>` and remove only prior app-owned caches during `activate`.
- Receive push messages, verify their schema, persist command state in IndexedDB, show notifications only when requested, and notify open pages through `clients.matchAll()`/`postMessage`.
- Flush an IndexedDB outbox on `sync` events when supported and whenever a controlled page asks it to. Each item has `event_id`, attempt count, next-attempt timestamp, and payload hash.
- Register `periodicsync` only as progressive enhancement; surface its availability in the UI. Foreground pages schedule best-effort sync while open; offline retries use exponential backoff capped at 10 minutes.

## Explicit exclusions

- No `setInterval`/cron expectation: worker lifetime is event-driven and short.
- No location, camera, microphone, or permission prompt from the worker.
- No raw auth token stored in Cache Storage. Fetch fresh scoped credentials from a controlled page or use a secure cookie/session design.

## Command contract

`{ command_id, type: "pause"|"resume"|"notify", issued_at, expires_at, policy_revision, payload }`.

The worker stores the latest policy revision, posts it to open clients, and sends an acknowledgement when it can. Commands are idempotent by `command_id`; expired or malformed commands are ignored and reported. `pause` stops future client-initiated collection but server enforcement remains authoritative.

## Update strategy

Build embeds an immutable build ID. Deploy the worker with `Cache-Control: no-cache` (not long immutable caching); fingerprint static assets. On update, notify pages that an update is ready and offer “Update now”; use `skipWaiting()` only after explaining that an active page may reload. CI runs worker unit tests, manifest/header checks, and a real-browser smoke test for install, offline queue, push, and update.

## Acceptance tests

- Install, refresh, offline enqueue, reconnect flush, duplicate replay, and corrupt outbox recovery.
- Push pause followed by an attempted upload returns blocked from the API.
- Unsupported Background Sync/Periodic Sync leaves foreground sync usable with honest UI messaging.
- Update migrates IndexedDB state without loss and removes only obsolete owned caches.

