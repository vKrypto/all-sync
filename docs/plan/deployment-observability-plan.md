# Deployment and observability plan

## Infrastructure as code

Define environments (dev, staging, production) in versioned IaC: DNS/CDN, static web hosting, API Gateway, Lambdas, queues/DLQs, database, object storage, KMS, IAM, secrets, monitoring, and backup/retention rules. Production gets separate accounts or strong environment isolation; no shared production credentials.

## CI/CD

On pull request: format/lint, unit and contract tests, dependency/security scans, IaC policy checks, and browser smoke tests. On protected release: deploy to staging, run end-to-end enrollment/offline/pause tests, require approval, deploy with canary/feature flags, verify health, and automatically roll back on alarm. GitHub Actions deploys the service-worker build alongside the web app; it cannot force an immediate browser update.

## Observability

Dashboards show enrollment conversion, active devices, last successful sync distribution, batch rejection reasons, queue depth/age, command lifecycle, push delivery failures, errors, latency, storage growth, and deletion-job success. Alert on SLO breach, DLQ messages, auth anomaly, unexpected data-category volume, budget threshold, and backup/retention failure. Use correlation IDs across browser, API, queue, and database records.

