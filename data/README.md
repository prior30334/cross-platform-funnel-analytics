# Data notes

`campaign_metrics.csv` is an anonymized, period-level dataset created for portfolio analysis. It now includes X, Reddit, TikTok, Instagram, Facebook, and the external funnel.

`paid_ads.csv` stores ad-level delivery and cost data. The available paid campaign is a Meta placement running on Instagram and Facebook. Its conversion fields are intentionally blank because the source evidence does not attribute sign-ups or revenue directly to the ad.

`content_metrics.csv` stores post-level content evidence. The TikTok record is an organic post benchmark, not a paid ad.

## Column definitions

- `campaign_id`: anonymized campaign identifier.
- `period_start`, `period_end`: reporting window for the metric.
- `platform`: `x`, `reddit`, `tiktok`, `instagram`, `facebook`, or `external_funnel`.
- `stage`: funnel stage represented by the metric.
- `metric_name`: normalized metric name.
- `value`: numeric value of the metric.
- `unit`: `count`, `percent`, `USD`, or `top_percent`.
- `comparison_growth_pct`: dashboard-reported change versus the comparison period, when available.
- `source_type`: whether the value came from dashboard evidence or a public profile review.
- `notes`: interpretation and privacy context.

## Paid-media fields

`paid_ads.csv` separates investment from organic performance:

- `budget`, `spend`, `currency`: planned and actual ad cost.
- `views`, `reach`, `engagements_total`: delivery and reported engagement.
- `profile_visits`, `link_clicks`, `external_link_taps`, `follows`: profile and traffic actions.
- `attributed_signups`, `attributed_revenue`: left blank when the dashboard does not provide attribution.
- `attribution_status`: documents whether the result is directly attributed or only comparable at campaign level.

The paid ad evidence has two dashboard discrepancies: one summary displayed 967 profile visits and 5,617 reach, while the detailed ad-insights panels displayed 912 profile visits and 5,321 reach. The detailed values are used as the primary record, and the discrepancy is preserved in `notes`.

## Interpretation limits

The external funnel reports 64 new subscription sign-ups and USD 619.20 net revenue, but it does not identify which platform or ad generated each outcome. Therefore the analysis reports paid-media efficiency metrics such as CPM, cost per profile visit, and cost per link action. It does not label the total funnel revenue as ROAS.

The ad spend is in MXN and the funnel revenue is in USD. A true ROAS calculation requires both direct attribution and an explicitly chosen MXN/USD conversion rate.

The `photography_academy_anonymized` label is a confidentiality-safe scenario name. It should be described as an anonymized case study in a public portfolio.

