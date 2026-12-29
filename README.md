# Cross-Platform Funnel Analytics

An anonymized analytics case study showing how X, Reddit, TikTok, Instagram, Facebook, and paid media can be connected to profile traffic, subscription sign-ups, monetized interactions, and revenue.

The public-facing scenario uses **Photography Academy** as a neutral product label. It is an anonymized case-study name used for confidentiality; it is not intended to disclose the original product or platform.

## Business question

How effectively did a cross-platform content funnel move an audience from awareness to engagement, profile visits, subscription sign-ups, and monetization during December 2026?

## Executive summary

| Funnel stage | KPI | Result |
|---|---|---:|
| X awareness | Impressions | 43,800 |
| X engagement | Interactions | 2,900 |
| X engagement | Engagement rate | 6.6% |
| Reddit distribution | Posts published | 29 |
| Reddit distribution | Communities reached | 24 |
| TikTok organic | Account content views | 45,600 |
| Instagram organic | Account content views | 42,673 |
| Facebook organic | Account content views | 68,750 |
| Facebook organic | Views from non-followers | 96.9% |
| Paid media | Meta spend | MX$275.11 |
| Paid media | Ad views | 8,934 |
| Paid media | Profile visits | 912 |
| Paid media | External link taps | 24 |
| External funnel | Profile visitors | 4,627 |
| External funnel | Content views | 4,292 |
| External funnel | New subscription sign-ups | 64 |
| External funnel | Monetized messages | 67 |
| Revenue | Gross revenue | $774.00 USD |
| Revenue | Net revenue | $619.20 USD |
| Account benchmark | Creator ranking | Top 17% |

Selected period-over-period changes reported by the dashboards:

- X impressions: **+787%**
- X engagement rate: **+162%**
- X interactions: **+2,000%**
- TikTok profile visits: **+17.1%**
- Instagram follower growth: **+13.7%**
- Facebook views: **+1,857%**
- External profile visitors: **+7,485.2%**
- External content views: **+14,206.7%**

## Calculated KPIs

The code calculates additional metrics rather than presenting them as raw dashboard values:

- X engagement-rate check: `2,900 / 43,800 = 6.62%`, consistent with the reported 6.6%.
- Profile-visitor-to-subscription conversion proxy: `64 / 4,627 = 1.38%`.
- Net revenue margin: `$619.20 / $774.00 = 80.0%`.
- Net revenue mix: messages **81.0%**, content sales **15.0%**, tips **4.0%**.
- Reddit visible-post rate: `22 / 29 = 75.9%`; removal rate: **24.1%**.
- TikTok account engagement estimate: `(3,100 + 147 + 88) / 45,600 = 7.31%`.
- TikTok highlighted-post engagement: `(1,117 + 10 + 21 + 80) / 18,500 = 6.64%`.
- Facebook views: **68,750**, including **4,711** three-second plays, **17** one-minute plays and **14.38 hours** of watch time.
- Facebook discovery signal: **96.9%** of views came from non-followers.
- Meta paid-media CPM: `MX$275.11 / 8,934 × 1,000 = MX$30.79`.
- Meta cost per profile visit: `MX$275.11 / 912 = MX$0.30`.
- Meta cost per external link tap: `MX$275.11 / 24 = MX$11.46`.

The subscription conversion figure is a proxy. The available dashboard does not prove that any specific subscription or dollar of revenue was attributed to X, Reddit, TikTok, Instagram, or the paid ad. The project therefore reports paid-media efficiency, but does not claim an attributed ROAS.

## Reporting windows and privacy

The source dashboards do not use exactly the same date window:

- X: four-week view ending December 29, 2026.
- TikTok account: November 30–December 27, 2026.
- Instagram account: November 29–December 28, 2026.
- Facebook account: December 1–28, 2026.
- Paid Meta campaign: two-day campaign; dashboard reporting window November 29–December 28, 2026.
- External funnel: November 29–December 29, 2026.
- Reddit: public activity reviewed for December 1–29, 2026.

The dataset contains no usernames, URLs, customer identifiers, messages, or private content. Metrics were manually transcribed from dashboard evidence and public profile information, then normalized into an anonymized dataset. If this repository is published, keep the product and platform generic and do not add screenshots that reveal the original account.

## Repository structure

```text
cross-platform-funnel-analytics/
├── data/
│   ├── README.md
│   ├── campaign_metrics.csv
│   ├── paid_ads.csv
│   └── content_metrics.csv
├── python/
│   └── analyze_funnel.py
├── notebooks/
│   └── cross_platform_funnel_analytics.ipynb
├── sql/
│   ├── schema.sql
│   └── kpis.sql
├── reports/
└── README.md
```

## Run the analysis

Requires Python 3.9+.

```bash
python3 python/analyze_funnel.py
python3 python/analyze_funnel.py --json
python3 python/build_database.py --output /tmp/funnel.sqlite
```

The script loads the period metrics, paid-ad data, and post-level content data into an in-memory SQLite database, then prints the KPI summary and calculated funnel metrics.

`build_database.py` creates a reusable SQLite database with campaign, period-metric, paid-ad, and content-performance tables. After creating it, the KPI queries can be run with the SQLite CLI:

```bash
sqlite3 /tmp/funnel.sqlite < sql/kpis.sql
```

The SQL files are also readable independently as examples of schema design, CTEs, conditional aggregation, and KPI calculation.

The Colab notebook in `notebooks/` reproduces the exploratory analysis, SQLite queries, visualizations, and KPI export workflow. Paid-media results remain separate from funnel revenue unless direct attribution and an MXN/USD conversion rate are supplied.

## Resume-ready summary

> Designed and analyzed a confidential cross-platform acquisition funnel for an anonymized subscription-based digital product, connecting X, Reddit, TikTok, Instagram, and paid media to profile traffic, subscription sign-ups, monetized interactions, and revenue. Evaluated MX$275.11 in Meta ad spend, generating 8.9K views, 912 profile visits, and 24 external link taps, while reporting 64 funnel sign-ups and $619.20 net revenue without overstating attribution.

