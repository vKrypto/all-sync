# Web enrollment and consent plan

The first page explains capabilities by browser, not a misleading universal permission list. It detects support before offering choices and treats every choice as optional.

## Flow

1. Sign in; name the device; display browser/OS and a plain-language data inventory.
2. Present category cards with purpose, data examples, frequency, retention, and revoke/delete link. Default all optional categories off.
3. On submit, persist consent choices. Ask each browser permission in a separate user gesture, only when its matching feature is enabled.
4. Register the worker, optionally register push, perform a test sync, and show exactly what was accepted, queued, unavailable, or denied.
5. Provide a persistent settings page to change categories, pause, revoke push, delete device/data, and export data.

## Initial categories

MVP: device/browser metadata, app version, sync diagnostics, connectivity state, and battery only where exposed. Location is an explicit later opt-in with foreground collection and accuracy/timestamp disclosure. Camera, microphone, and media are disabled until the separate foreground-capture design is approved.

## UX requirements

Never ask for a permission merely to discover availability. Clearly distinguish browser permission from product consent. Handle denial without blocking unrelated categories. Explain that background timing is best-effort and show last successful sync instead of promising a cadence.

