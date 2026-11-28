# Subscription plan

## Purpose

Manage the lifecycle of a browser PushSubscription separately from device identity and collection consent. A person can revoke push without deleting the device, and can pause collection without revoking push.

## Enrollment flow

1. Authenticate user; generate/reuse `installation_id` from IndexedDB.
2. Create or upsert device metadata and policy selection.
3. In a user gesture, request notification permission; only after `granted`, call `pushManager.subscribe` with the public VAPID key.
4. Send the subscription endpoint and keys over authenticated TLS to `PUT /v1/devices/{device_id}/push-subscription`.
5. API encrypts keys at rest, stores a fingerprint (never log endpoint/keys), and returns `subscription_id` and revision.
6. Send a test notification only after the UI explains its purpose and the user requests it.

## Lifecycle states

| State | Meaning | Transition |
| --- | --- | --- |
| active | Push endpoint is usable | successful registration/refresh |
| invalid | Provider returned gone/invalid | automatic provider result |
| revoked | Browser/user removed subscription | explicit unsubscribe |
| device_paused | Push retained but collection blocked | console or user action |
| deleted | Retention/deletion completed | account/device deletion |

Refresh the server record on each app launch and whenever `pushsubscriptionchange` fires. On 404/410 from a provider, mark invalid and ask the next foreground session to resubscribe. Never automatically re-prompt a denied permission.

## Authorization and abuse controls

Only the device's signed-in owner may register/replace a subscription. The server associates it with `account_id` and `device_id`; VAPID authenticates the application to the push service, while API access tokens authenticate the caller. Rate-limit registration and notification sends, cap payload size, encrypt sensitive command payloads, and audit every state change.

