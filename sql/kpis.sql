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

-- 5. Paid-media efficiency. Currency is MXN; these metrics do not require attribution.
SELECT
    ad_id,
    platform,
    placements,
    spend,
    currency,
    views,
    reach,
    profile_visits,
    link_clicks,
    external_link_taps,
    follows,
    ROUND(1000.0 * spend / NULLIF(views, 0), 2) AS cpm,
    ROUND(spend / NULLIF(profile_visits, 0), 2) AS cost_per_profile_visit,
    ROUND(spend / NULLIF(external_link_taps, 0), 2) AS cost_per_external_link_tap,
    ROUND(spend / NULLIF(follows, 0), 2) AS cost_per_follow,
    ROUND(100.0 * link_clicks / NULLIF(views, 0), 2) AS link_click_rate_pct,
    attribution_status
FROM paid_ads;

-- 6. Organic TikTok post benchmark.
SELECT
    content_id,
    views,
    likes + comments + shares + saves AS interactions,
    ROUND(
        100.0 * (likes + comments + shares + saves) / NULLIF(views, 0),
        2
    ) AS engagement_rate_pct,
    new_followers,
    ROUND(100.0 * new_followers / NULLIF(views, 0), 2) AS follower_conversion_pct,
    ROUND(watch_time_seconds / 3600.0, 2) AS watch_time_hours,
    traffic_for_you_pct
FROM content_metrics;

-- 7. Attribution guardrail: the funnel revenue is not directly tied to the ad.
SELECT
    paid_ads.ad_id,
    paid_ads.attributed_signups,
    paid_ads.attributed_revenue,
    paid_ads.attributed_revenue_currency,
    external_funnel.metric_value AS total_funnel_net_revenue,
    external_funnel.unit AS total_funnel_revenue_currency,
    'Do not calculate ROAS until attribution and currency normalization are available' AS interpretation
FROM paid_ads
JOIN campaign_metrics AS external_funnel
    ON external_funnel.campaign_id = paid_ads.campaign_id
WHERE external_funnel.platform = 'external_funnel'
  AND external_funnel.metric_name = 'net_revenue';

-- 8. Facebook organic reach and retention signals.
WITH facebook_metrics AS (
    SELECT
        MAX(CASE WHEN metric_name = 'content_views' THEN metric_value END) AS views,
        MAX(CASE WHEN metric_name = 'three_second_plays' THEN metric_value END) AS three_second_plays,
        MAX(CASE WHEN metric_name = 'one_minute_plays' THEN metric_value END) AS one_minute_plays,
        MAX(CASE WHEN metric_name = 'watch_time_seconds' THEN metric_value END) AS watch_time_seconds,
        MAX(CASE WHEN metric_name = 'views_from_non_followers_pct' THEN metric_value END) AS non_follower_views_pct,
        MAX(CASE WHEN metric_name = 'content_views' THEN comparison_growth_pct END) AS view_growth_pct
    FROM campaign_metrics
    WHERE platform = 'facebook'
)
SELECT
    views,
    three_second_plays,
    one_minute_plays,
    ROUND(watch_time_seconds / 3600.0, 2) AS watch_time_hours,
    non_follower_views_pct,
    view_growth_pct
FROM facebook_metrics;

