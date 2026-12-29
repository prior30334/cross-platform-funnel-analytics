-- Run after loading campaign_metrics.csv into campaign_metrics.

-- 1. X performance and dashboard consistency check.
WITH x_metrics AS (
    SELECT
        MAX(CASE WHEN metric_name = 'impressions' THEN metric_value END) AS impressions,
        MAX(CASE WHEN metric_name = 'interactions' THEN metric_value END) AS interactions,
        MAX(CASE WHEN metric_name = 'engagement_rate' THEN metric_value END) AS reported_engagement_rate,
        MAX(CASE WHEN metric_name = 'profile_visits' THEN metric_value END) AS profile_visits
    FROM campaign_metrics
    WHERE platform = 'x'
)
SELECT
    impressions,
    interactions,
    reported_engagement_rate,
    ROUND(100.0 * interactions / NULLIF(impressions, 0), 2) AS calculated_engagement_rate,
    profile_visits
FROM x_metrics;

-- 2. Reddit publication visibility and moderation rate.
WITH reddit_metrics AS (
    SELECT
        MAX(CASE WHEN metric_name = 'posts_published' THEN metric_value END) AS posts_published,
        MAX(CASE WHEN metric_name = 'posts_visible' THEN metric_value END) AS posts_visible,
        MAX(CASE WHEN metric_name = 'posts_removed' THEN metric_value END) AS posts_removed
    FROM campaign_metrics
    WHERE platform = 'reddit'
)
SELECT
    posts_published,
    posts_visible,
    posts_removed,
    ROUND(100.0 * posts_visible / NULLIF(posts_published, 0), 2) AS visible_rate_pct,
    ROUND(100.0 * posts_removed / NULLIF(posts_published, 0), 2) AS removal_rate_pct
FROM reddit_metrics;

-- 3. Profile-visitor-to-subscription conversion proxy.
WITH funnel_metrics AS (
    SELECT
        MAX(CASE WHEN metric_name = 'profile_visitors' THEN metric_value END) AS profile_visitors,
        MAX(CASE WHEN metric_name = 'new_subscription_signups' THEN metric_value END) AS signups,
        MAX(CASE WHEN metric_name = 'content_views' THEN metric_value END) AS content_views
    FROM campaign_metrics
    WHERE platform = 'external_funnel'
)
SELECT
    profile_visitors,
    content_views,
    signups,
    ROUND(100.0 * signups / NULLIF(profile_visitors, 0), 2) AS visitor_to_signup_proxy_pct
FROM funnel_metrics;

-- 4. Revenue mix by monetization source.
WITH revenue AS (
    SELECT
        MAX(CASE WHEN metric_name = 'net_revenue' THEN metric_value END) AS net_revenue,
        MAX(CASE WHEN metric_name = 'messages_net_revenue' THEN metric_value END) AS message_revenue,
        MAX(CASE WHEN metric_name = 'content_sales_net_revenue' THEN metric_value END) AS content_revenue,
        MAX(CASE WHEN metric_name = 'tips_net_revenue' THEN metric_value END) AS tip_revenue
    FROM campaign_metrics
    WHERE platform = 'external_funnel'
)
SELECT
    net_revenue,
    ROUND(100.0 * message_revenue / NULLIF(net_revenue, 0), 2) AS messages_share_pct,
    ROUND(100.0 * content_revenue / NULLIF(net_revenue, 0), 2) AS content_share_pct,
    ROUND(100.0 * tip_revenue / NULLIF(net_revenue, 0), 2) AS tips_share_pct
FROM revenue;

