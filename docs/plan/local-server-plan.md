# Local server plan

## Definition

Implement the local server as a small authenticated representation/API layer over the cloud API, not as a direct database client. It can run on localhost for development and as a private internal dashboard in production with the same code path.

## Views

- Device inventory: name, browser/OS, selected categories, status, last seen, subscription health.
- Device detail: consent history, latest approved state, event timeline, sync errors, and commands.
- Command composer: choose owned devices, template, expiry, and preview; supports pause, resume, and notification. Bulk selection requires an explicit count/confirmation.
- Privacy controls: revoke category, delete device, export account data, and retention status.

## Command behavior

Console calls the command API and shows `queued`, `sent`, `acknowledged`, `expired`, or `failed`; it never says a device has paused solely because push was sent. A pause changes server authorization immediately. Resume requires the device's valid consent and an eligible foreground/client process before collection resumes.

Camera/audio are intentionally not command types. If introduced later, replace them with a foreground “capture request” that users accept in the web page, shows an active indicator, states duration/purpose, and uploads only after review/consent.

## Local development

Provide `.env.example`, one command to run the server and mocked API, no embedded credentials, CSRF protection for cookie sessions, and strict CORS. Test rendering, auth redirects, tenant isolation, empty/error/loading states, pagination, and command status polling. Keep the UI’s shared API client/types generated from the same API schema used by Lambdas.

