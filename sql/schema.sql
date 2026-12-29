-- Cross-Platform Funnel Analytics
-- SQLite-compatible schema for the period-level anonymized dataset.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS campaign_metrics;
DROP TABLE IF EXISTS paid_ads;
DROP TABLE IF EXISTS content_metrics;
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

CREATE TABLE paid_ads (
    ad_id TEXT PRIMARY KEY,
    campaign_id TEXT NOT NULL,
    reporting_window_start TEXT NOT NULL,
    reporting_window_end TEXT NOT NULL,
    duration_days INTEGER,
    platform TEXT NOT NULL,
    placements TEXT NOT NULL,
    objective TEXT NOT NULL,
    budget REAL NOT NULL,
    spend REAL NOT NULL,
    currency TEXT NOT NULL,
    views INTEGER,
    reach INTEGER,
    engagements_total INTEGER,
    likes_reactions INTEGER,
    saves INTEGER,
    shares INTEGER,
    comments INTEGER,
    profile_visits INTEGER,
    link_clicks INTEGER,
    external_link_taps INTEGER,
    follows INTEGER,
    messaging_conversations INTEGER,
    attributed_signups INTEGER,
    attributed_revenue REAL,
    attributed_revenue_currency TEXT,
    source_type TEXT NOT NULL,
    attribution_status TEXT NOT NULL,
    notes TEXT,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(campaign_id)
);

CREATE TABLE content_metrics (
    content_id TEXT PRIMARY KEY,
    campaign_id TEXT NOT NULL,
    platform TEXT NOT NULL,
    content_type TEXT NOT NULL,
    published_at TEXT NOT NULL,
    analysis_window_start TEXT NOT NULL,
    analysis_window_end TEXT NOT NULL,
    views INTEGER,
    likes INTEGER,
    comments INTEGER,
    shares INTEGER,
    saves INTEGER,
    new_followers INTEGER,
    watch_time_seconds INTEGER,
    average_photos_viewed REAL,
    traffic_for_you_pct REAL,
    traffic_other_pct REAL,
    traffic_profile_pct REAL,
    traffic_following_pct REAL,
    traffic_search_pct REAL,
    source_type TEXT NOT NULL,
    notes TEXT,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(campaign_id)
);

CREATE INDEX idx_paid_ads_campaign
    ON paid_ads (campaign_id, platform);

CREATE INDEX idx_content_metrics_campaign
    ON content_metrics (campaign_id, platform);

