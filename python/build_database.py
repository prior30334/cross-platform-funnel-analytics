#!/usr/bin/env python3
"""Build a reusable SQLite database from the anonymized campaign CSV."""

from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = ROOT / "data" / "campaign_metrics.csv"
DEFAULT_PAID_ADS = ROOT / "data" / "paid_ads.csv"
DEFAULT_CONTENT = ROOT / "data" / "content_metrics.csv"
DEFAULT_SCHEMA = ROOT / "sql" / "schema.sql"
DEFAULT_OUTPUT = ROOT / "outputs" / "funnel.sqlite"


def nullable_int(value: str) -> int | None:
    return int(value) if value else None


def nullable_float(value: str) -> float | None:
    return float(value) if value else None


def build_database(
    csv_path: Path,
    schema_path: Path,
    output_path: Path,
    paid_ads_path: Path = DEFAULT_PAID_ADS,
    content_path: Path = DEFAULT_CONTENT,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(output_path)

    try:
        connection.executescript(schema_path.read_text(encoding="utf-8"))
        connection.execute(
            """
            INSERT INTO campaigns (
                campaign_id, campaign_name, product_category, privacy_level, notes
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (
                "photography_academy_anonymized",
                "Photography Academy - anonymized case study",
                "subscription_based_digital_product",
                "anonymized",
                "Neutral portfolio label; original product and platform withheld.",
            ),
        )

        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            connection.executemany(
                """
                INSERT INTO campaign_metrics (
                    campaign_id, period_start, period_end, platform, stage,
                    metric_name, metric_value, unit, comparison_growth_pct,
                    source_type, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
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
                    for row in reader
                ),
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
    finally:
        connection.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--paid-ads", type=Path, default=DEFAULT_PAID_ADS)
    parser.add_argument("--content", type=Path, default=DEFAULT_CONTENT)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    build_database(
        args.csv,
        args.schema,
        args.output,
        paid_ads_path=args.paid_ads,
        content_path=args.content,
    )
    print(f"SQLite database created at {args.output}")


if __name__ == "__main__":
    main()

