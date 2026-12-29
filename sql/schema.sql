-- Cross-Platform Funnel Analytics
-- SQLite-compatible schema for the period-level anonymized dataset.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS campaign_metrics;
DROP TABLE IF EXISTS campaigns;

CREATE TABLE campaigns (
    campaign_id TEXT PRIMARY KEY,
    campaign_name TEXT NOT NULL,
    product_category TEXT NOT NULL,
    privacy_level TEXT NOT NULL,
    notes TEXT
);

CREATE TABLE campaign_metrics (
    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
    campaign_id TEXT NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT NOT NULL,
    platform TEXT NOT NULL,
    stage TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    metric_value REAL NOT NULL,
    unit TEXT NOT NULL,
    comparison_growth_pct REAL,
    source_type TEXT NOT NULL,
    notes TEXT,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(campaign_id),
    UNIQUE (campaign_id, period_start, period_end, platform, metric_name)
);

CREATE INDEX idx_campaign_metrics_platform
    ON campaign_metrics (campaign_id, platform, stage);

CREATE INDEX idx_campaign_metrics_metric_name
    ON campaign_metrics (metric_name);

