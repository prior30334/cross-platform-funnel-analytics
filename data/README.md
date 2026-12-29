# Data notes

`campaign_metrics.csv` is an anonymized, period-level dataset created for portfolio analysis.

## Column definitions

- `campaign_id`: anonymized campaign identifier.
- `period_start`, `period_end`: reporting window for the metric.
- `platform`: `x`, `reddit`, or `external_funnel`.
- `stage`: funnel stage represented by the metric.
- `metric_name`: normalized metric name.
- `value`: numeric value of the metric.
- `unit`: `count`, `percent`, `USD`, or `top_percent`.
- `comparison_growth_pct`: dashboard-reported change versus the comparison period, when available.
- `source_type`: whether the value came from dashboard evidence or a public profile review.
- `notes`: interpretation and privacy context.

The `photography_academy_anonymized` label is a confidentiality-safe scenario name. It should be described as an anonymized case study in a public portfolio.

