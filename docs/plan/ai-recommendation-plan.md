# AI recommendation plan

AI is a later decision-support layer, never an autonomous device controller. Start only after the ingestion schema, data quality, consent, retention, and user-value metrics are stable.

## Inputs and safeguards

Use only categories the account has explicitly opted into; prefer aggregated, minimized features over raw event/media data. Maintain feature lineage, consent checks at query time, access logging, per-tenant isolation, retention propagation, and a kill switch. Do not infer sensitive traits or create surveillance scores.

## Rollout

1. Define concrete recommendations (for example, stale sync, low reported battery where supported, unexpected location only when opted in) and success/false-positive metrics.
2. Build deterministic rules as a baseline with an explanation and user feedback control.
3. Evaluate candidates offline on de-identified/consented data against the baseline, including privacy and bias review.
4. Shadow-run, then release opt-in suggestions to a small cohort with monitoring and rollback.
5. Show evidence, uncertainty, timestamp, and an easy dismissal/correction path; never claim certainty from sparse device data.

