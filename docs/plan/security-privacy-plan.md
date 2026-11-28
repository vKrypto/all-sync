# Security and privacy plan

## Baseline controls

- Complete a threat model and data protection assessment before collecting personal, location, or media data.
- Require authenticated account ownership for every read/write; enforce tenant isolation in authorization and tests.
- Use HTTPS, secure headers/CSP, CSRF protection where applicable, WAF/rate limits, KMS-managed encryption, secret rotation, least-privilege IAM, and immutable audit logging.
- Minimize collection, make consent granular and revocable, establish retention/deletion/export workflows, and document incident response and breach notification ownership.

## Sensitive-data gates

Location requires a documented use case, precision minimization, short retention, access audit, and foreground disclosure. Media requires a separate approval: visible foreground capture, user gesture, duration/preview, encrypted private storage, malware scanning, strict access controls, and accelerated deletion. Never build hidden or remotely initiated recording.

## Abuse and verification

Test IDOR/tenant escape, token replay, command injection, XSS/CSRF, push payload tampering, upload/content-type abuse, rate-limit bypass, deletion completeness, log redaction, and lost-device scenarios. Commission independent review before public launch and repeat after any sensitive-category expansion.

