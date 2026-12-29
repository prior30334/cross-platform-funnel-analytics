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


def load_metrics(csv_path: Path) -> sqlite3.Connection:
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
    parser.add_argument("--json", action="store_true", help="Print JSON instead of the formatted summary")
    args = parser.parse_args()

    connection = load_metrics(args.csv)
    kpis = build_kpis(connection)
    if args.json:
        print(json.dumps(kpis, indent=2))
    else:
        print_summary(kpis)


if __name__ == "__main__":
    main()

