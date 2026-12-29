#!/usr/bin/env python3
"""Build a reusable SQLite database from the anonymized campaign CSV."""

from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = ROOT / "data" / "campaign_metrics.csv"
DEFAULT_SCHEMA = ROOT / "sql" / "schema.sql"
DEFAULT_OUTPUT = ROOT / "outputs" / "funnel.sqlite"


def build_database(csv_path: Path, schema_path: Path, output_path: Path) -> None:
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
        connection.commit()
    finally:
        connection.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    build_database(args.csv, args.schema, args.output)
    print(f"SQLite database created at {args.output}")


if __name__ == "__main__":
    main()

