#!/usr/bin/env python3
"""Analyze the anonymized cross-platform funnel with standard-library Python and SQLite."""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = ROOT / "data" / "campaign_metrics.csv"
DEFAULT_PAID_ADS = ROOT / "data" / "paid_ads.csv"
DEFAULT_CONTENT = ROOT / "data" / "content_metrics.csv"


def nullable_int(value: str) -> int | None:
    return int(value) if value else None


def nullable_float(value: str) -> float | None:
    return float(value) if value else None


def load_metrics(
    csv_path: Path,
    paid_ads_path: Path = DEFAULT_PAID_ADS,
    content_path: Path = DEFAULT_CONTENT,
) -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE campaign_metrics (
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
            notes TEXT
        )
        """
    )

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for row in reader:
            rows.append(
                (
                    row["campaign_id"],
                    row["period_start"],
                    row["period_end"],
                    row["platform"],
                    row["stage"],
                    row["metric_name"],
                    float(row["value"]),
                    row["unit"],
                    float(row["comparison_growth_pct"])
                    if row["comparison_growth_pct"]
                    else None,
                    row["source_type"],
                    row["notes"],
                )
            )

    connection.executemany(
        """
        INSERT INTO campaign_metrics (
            campaign_id, period_start, period_end, platform, stage,
            metric_name, metric_value, unit, comparison_growth_pct,
            source_type, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )

    connection.execute(
        """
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
            notes TEXT
        )
        """
    )

    with paid_ads_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        connection.executemany(
            """
            INSERT INTO paid_ads (
                ad_id, campaign_id, reporting_window_start, reporting_window_end,
                duration_days, platform, placements, objective, budget, spend,
                currency, views, reach, engagements_total, likes_reactions,
                saves, shares, comments, profile_visits, link_clicks,
                external_link_taps, follows, messaging_conversations,
                attributed_signups, attributed_revenue,
                attributed_revenue_currency, source_type, attribution_status, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                (
                    row["ad_id"],
                    row["campaign_id"],
                    row["reporting_window_start"],
                    row["reporting_window_end"],
                    nullable_int(row["duration_days"]),
                    row["platform"],
                    row["placements"],
                    row["objective"],
                    float(row["budget"]),
                    float(row["spend"]),
                    row["currency"],
                    nullable_int(row["views"]),
                    nullable_int(row["reach"]),
                    nullable_int(row["engagements_total"]),
                    nullable_int(row["likes_reactions"]),
                    nullable_int(row["saves"]),
                    nullable_int(row["shares"]),
                    nullable_int(row["comments"]),
                    nullable_int(row["profile_visits"]),
                    nullable_int(row["link_clicks"]),
                    nullable_int(row["external_link_taps"]),
                    nullable_int(row["follows"]),
                    nullable_int(row["messaging_conversations"]),
                    nullable_int(row["attributed_signups"]),
                    nullable_float(row["attributed_revenue"]),
                    row["attributed_revenue_currency"] or None,
                    row["source_type"],
                    row["attribution_status"],
                    row["notes"],
                )
                for row in reader
            ),
        )

    connection.execute(
        """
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
            notes TEXT
        )
        """
    )

    with content_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        connection.executemany(
            """
            INSERT INTO content_metrics (
                content_id, campaign_id, platform, content_type, published_at,
                analysis_window_start, analysis_window_end, views, likes,
                comments, shares, saves, new_followers, watch_time_seconds,
                average_photos_viewed, traffic_for_you_pct, traffic_other_pct,
                traffic_profile_pct, traffic_following_pct, traffic_search_pct,
                source_type, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                (
                    row["content_id"],
                    row["campaign_id"],
                    row["platform"],
                    row["content_type"],
                    row["published_at"],
                    row["analysis_window_start"],
                    row["analysis_window_end"],
                    nullable_int(row["views"]),
                    nullable_int(row["likes"]),
                    nullable_int(row["comments"]),
                    nullable_int(row["shares"]),
                    nullable_int(row["saves"]),
                    nullable_int(row["new_followers"]),
                    nullable_int(row["watch_time_seconds"]),
                    nullable_float(row["average_photos_viewed"]),
                    nullable_float(row["traffic_for_you_pct"]),
                    nullable_float(row["traffic_other_pct"]),
                    nullable_float(row["traffic_profile_pct"]),
                    nullable_float(row["traffic_following_pct"]),
                    nullable_float(row["traffic_search_pct"]),
                    row["source_type"],
                    row["notes"],
                )
                for row in reader
            ),
        )
    connection.commit()
    return connection


def value(connection: sqlite3.Connection, platform: str, metric_name: str) -> float:
    row = connection.execute(
        """
        SELECT metric_value
        FROM campaign_metrics
        WHERE platform = ? AND metric_name = ?
        ORDER BY period_end DESC
        LIMIT 1
        """,
        (platform, metric_name),
    ).fetchone()
    if row is None:
        raise KeyError(f"Missing metric: {platform}.{metric_name}")
    return float(row["metric_value"])


def growth(
    connection: sqlite3.Connection, platform: str, metric_name: str
) -> float | None:
    row = connection.execute(
        """
        SELECT comparison_growth_pct
        FROM campaign_metrics
        WHERE platform = ? AND metric_name = ?
        ORDER BY period_end DESC
        LIMIT 1
        """,
        (platform, metric_name),
    ).fetchone()
    return float(row["comparison_growth_pct"]) if row["comparison_growth_pct"] is not None else None


def pct(numerator: float, denominator: float) -> float | None:
    return round(100.0 * numerator / denominator, 2) if denominator else None


def build_kpis(connection: sqlite3.Connection) -> dict[str, Any]:
    x_impressions = value(connection, "x", "impressions")
    x_interactions = value(connection, "x", "interactions")
    reddit_published = value(connection, "reddit", "posts_published")
    reddit_visible = value(connection, "reddit", "posts_visible")
    reddit_removed = value(connection, "reddit", "posts_removed")
    visitors = value(connection, "external_funnel", "profile_visitors")
    signups = value(connection, "external_funnel", "new_subscription_signups")
    gross = value(connection, "external_funnel", "gross_revenue")
    net = value(connection, "external_funnel", "net_revenue")
    messages_revenue = value(connection, "external_funnel", "messages_net_revenue")
    content_revenue = value(connection, "external_funnel", "content_sales_net_revenue")
    tips_revenue = value(connection, "external_funnel", "tips_net_revenue")
    paid_ad = connection.execute(
        "SELECT * FROM paid_ads ORDER BY reporting_window_end DESC LIMIT 1"
    ).fetchone()
    content_post = connection.execute(
        "SELECT * FROM content_metrics ORDER BY analysis_window_end DESC LIMIT 1"
    ).fetchone()

    paid_social_interactions = (
        paid_ad["likes_reactions"]
        + paid_ad["saves"]
        + paid_ad["shares"]
        + paid_ad["comments"]
    )
    paid_media = {
        "ad_id": paid_ad["ad_id"],
        "platform": paid_ad["platform"],
        "spend": paid_ad["spend"],
        "budget": paid_ad["budget"],
        "currency": paid_ad["currency"],
        "views": paid_ad["views"],
        "reach": paid_ad["reach"],
        "engagements_total": paid_ad["engagements_total"],
        "social_interactions": paid_social_interactions,
        "profile_visits": paid_ad["profile_visits"],
        "link_clicks": paid_ad["link_clicks"],
        "external_link_taps": paid_ad["external_link_taps"],
        "follows": paid_ad["follows"],
        "messaging_conversations": paid_ad["messaging_conversations"],
        "cpm": round(paid_ad["spend"] * 1000 / paid_ad["views"], 2),
        "cost_per_1000_reached": round(paid_ad["spend"] * 1000 / paid_ad["reach"], 2),
        "cost_per_profile_visit": round(
            paid_ad["spend"] / paid_ad["profile_visits"], 2
        ),
        "cost_per_link_click": round(paid_ad["spend"] / paid_ad["link_clicks"], 2),
        "cost_per_external_link_tap": round(
            paid_ad["spend"] / paid_ad["external_link_taps"], 2
        ),
        "cost_per_follow": round(paid_ad["spend"] / paid_ad["follows"], 2),
        "view_to_profile_visit_pct": pct(paid_ad["profile_visits"], paid_ad["views"]),
        "link_click_rate_pct": pct(paid_ad["link_clicks"], paid_ad["views"]),
        "follow_from_profile_visit_pct": pct(
            paid_ad["follows"], paid_ad["profile_visits"]
        ),
        "attribution_status": paid_ad["attribution_status"],
    }

    content_interactions = (
        content_post["likes"]
        + content_post["comments"]
        + content_post["shares"]
        + content_post["saves"]
    )
    tiktok_content = {
        "content_id": content_post["content_id"],
        "views": content_post["views"],
        "interactions": content_interactions,
        "engagement_rate_pct": pct(content_interactions, content_post["views"]),
        "new_followers": content_post["new_followers"],
        "follower_conversion_pct": pct(
            content_post["new_followers"], content_post["views"]
        ),
        "watch_time_hours": round(content_post["watch_time_seconds"] / 3600, 2),
        "for_you_pct": content_post["traffic_for_you_pct"],
    }
    facebook = {
        "content_views": int(value(connection, "facebook", "content_views")),
        "three_second_plays": int(
            value(connection, "facebook", "three_second_plays")
        ),
        "one_minute_plays": int(value(connection, "facebook", "one_minute_plays")),
        "watch_time_hours": round(
            value(connection, "facebook", "watch_time_seconds") / 3600, 2
        ),
        "views_from_non_followers_pct": value(
            connection, "facebook", "views_from_non_followers_pct"
        ),
        "reported_views_growth_pct": growth(
            connection, "facebook", "content_views"
        ),
    }

    return {
        "x": {
            "impressions": int(x_impressions),
            "interactions": int(x_interactions),
            "reported_engagement_rate_pct": value(connection, "x", "engagement_rate"),
            "calculated_engagement_rate_pct": pct(x_interactions, x_impressions),
            "profile_visits": int(value(connection, "x", "profile_visits")),
        },
        "reddit": {
            "posts_published": int(reddit_published),
            "posts_visible": int(reddit_visible),
            "posts_removed": int(reddit_removed),
            "visible_rate_pct": pct(reddit_visible, reddit_published),
            "removal_rate_pct": pct(reddit_removed, reddit_published),
            "communities_reached": int(value(connection, "reddit", "communities_reached")),
        },
        "tiktok": {
            "content_views": int(value(connection, "tiktok", "content_views")),
            "profile_visits": int(value(connection, "tiktok", "profile_visits")),
            "likes": int(value(connection, "tiktok", "likes")),
            "comments": int(value(connection, "tiktok", "comments")),
            "shares": int(value(connection, "tiktok", "shares")),
            "account_engagement_rate_pct": pct(
                value(connection, "tiktok", "likes")
                + value(connection, "tiktok", "comments")
                + value(connection, "tiktok", "shares"),
                value(connection, "tiktok", "content_views"),
            ),
        },
        "instagram": {
            "content_views": int(value(connection, "instagram", "content_views")),
            "followers": int(value(connection, "instagram", "followers")),
            "net_followers": int(value(connection, "instagram", "net_followers")),
            "reported_follower_growth_pct": growth(connection, "instagram", "followers"),
        },
        "facebook": facebook,
        "paid_media": paid_media,
        "tiktok_content": tiktok_content,
        "funnel": {
            "profile_visitors": int(visitors),
            "content_views": int(value(connection, "external_funnel", "content_views")),
            "new_subscription_signups": int(signups),
            "monetized_messages": int(value(connection, "external_funnel", "monetized_messages")),
            "visitor_to_signup_proxy_pct": pct(signups, visitors),
        },
        "revenue": {
            "gross_usd": gross,
            "net_usd": net,
            "net_margin_pct": pct(net, gross),
            "messages_share_pct": pct(messages_revenue, net),
            "content_share_pct": pct(content_revenue, net),
            "tips_share_pct": pct(tips_revenue, net),
        },
    }


def print_summary(kpis: dict[str, Any]) -> None:
    x = kpis["x"]
    reddit = kpis["reddit"]
    tiktok = kpis["tiktok"]
    instagram = kpis["instagram"]
    facebook = kpis["facebook"]
    paid_media = kpis["paid_media"]
    tiktok_content = kpis["tiktok_content"]
    funnel = kpis["funnel"]
    revenue = kpis["revenue"]

    print("Cross-Platform Funnel Analytics")
    print("=" * 31)
    print("\nX")
    print(f"  Impressions:             {x['impressions']:,}")
    print(f"  Interactions:            {x['interactions']:,}")
    print(f"  Reported engagement:     {x['reported_engagement_rate_pct']:.1f}%")
    print(f"  Calculated engagement:   {x['calculated_engagement_rate_pct']:.2f}%")
    print(f"  Profile visits:          {x['profile_visits']:,}")

    print("\nReddit")
    print(f"  Posts published:         {reddit['posts_published']}")
    print(f"  Communities reached:     {reddit['communities_reached']}")
    print(f"  Visible-post rate:       {reddit['visible_rate_pct']:.2f}%")
    print(f"  Removal rate:            {reddit['removal_rate_pct']:.2f}%")

    print("\nTikTok account")
    print(f"  Content views:           {tiktok['content_views']:,}")
    print(f"  Profile visits:          {tiktok['profile_visits']:,}")
    print(f"  Account engagement:      {tiktok['account_engagement_rate_pct']:.2f}%")

    print("\nInstagram account")
    print(f"  Content views:           {instagram['content_views']:,}")
    print(f"  Followers:               {instagram['followers']:,}")
    print(f"  Net followers:           {instagram['net_followers']:,}")
    print(
        f"  Reported follower growth: {instagram['reported_follower_growth_pct']:.1f}%"
    )

    print("\nFacebook account")
    print(f"  Content views:           {facebook['content_views']:,}")
    print(f"  Three-second plays:      {facebook['three_second_plays']:,}")
    print(f"  One-minute plays:        {facebook['one_minute_plays']:,}")
    print(f"  Watch time:              {facebook['watch_time_hours']:.2f} hours")
    print(
        f"  Non-follower views:      {facebook['views_from_non_followers_pct']:.1f}%"
    )
    print(
        f"  Reported view growth:    {facebook['reported_views_growth_pct']:.0f}%"
    )

    print("\nPaid media")
    print(f"  Spend:                   {paid_media['spend']:.2f} {paid_media['currency']}")
    print(f"  Views:                   {paid_media['views']:,}")
    print(f"  Reach:                   {paid_media['reach']:,}")
    print(f"  CPM:                     {paid_media['cpm']:.2f} MXN")
    print(
        f"  Cost per profile visit:  {paid_media['cost_per_profile_visit']:.2f} MXN"
    )
    print(
        f"  Cost per external tap:   {paid_media['cost_per_external_link_tap']:.2f} MXN"
    )
    print(f"  Cost per follow:         {paid_media['cost_per_follow']:.2f} MXN")
    print(f"  Attribution:             {paid_media['attribution_status']}")

    print("\nTikTok organic post benchmark")
    print(f"  Views:                   {tiktok_content['views']:,}")
    print(f"  Engagement rate:         {tiktok_content['engagement_rate_pct']:.2f}%")
    print(f"  New followers:           {tiktok_content['new_followers']}")
    print(f"  Watch time:              {tiktok_content['watch_time_hours']:.2f} hours")

    print("\nConversion funnel")
    print(f"  Profile visitors:        {funnel['profile_visitors']:,}")
    print(f"  Content views:           {funnel['content_views']:,}")
    print(f"  Subscription sign-ups:   {funnel['new_subscription_signups']}")
    print(f"  Monetized messages:      {funnel['monetized_messages']}")
    print(f"  Visitor-to-signup proxy: {funnel['visitor_to_signup_proxy_pct']:.2f}%")

    print("\nRevenue")
    print(f"  Gross:                   ${revenue['gross_usd']:,.2f} USD")
    print(f"  Net:                     ${revenue['net_usd']:,.2f} USD")
    print(f"  Net margin:              {revenue['net_margin_pct']:.2f}%")
    print(f"  Messages share:          {revenue['messages_share_pct']:.2f}%")
    print(f"  Content share:           {revenue['content_share_pct']:.2f}%")
    print(f"  Tips share:              {revenue['tips_share_pct']:.2f}%")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Path to the metrics CSV")
    parser.add_argument("--paid-ads", type=Path, default=DEFAULT_PAID_ADS)
    parser.add_argument("--content", type=Path, default=DEFAULT_CONTENT)
    parser.add_argument("--json", action="store_true", help="Print JSON instead of the formatted summary")
    args = parser.parse_args()

    connection = load_metrics(args.csv, args.paid_ads, args.content)
    kpis = build_kpis(connection)
    if args.json:
        print(json.dumps(kpis, indent=2))
    else:
        print_summary(kpis)


if __name__ == "__main__":
    main()

