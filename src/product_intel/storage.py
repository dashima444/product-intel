from __future__ import annotations

import csv
from pathlib import Path

from product_intel.models import Opportunity

CSV_FIELDS = [
    "date",
    "category",
    "product_concept",
    "target_markets",
    "source_platform",
    "source_community",
    "source_url",
    "signal_type",
    "evidence_summary",
    "content_breakout_score",
    "sales_validation_score",
    "competition_crowding_score",
    "beginner_fit_score",
    "risk_tags",
    "status",
    "next_action",
    "tiktok_check_keywords",
]


def append_trends(csv_path: Path, opportunities: list[Opportunity]) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not csv_path.exists() or csv_path.stat().st_size == 0
    with csv_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        if write_header:
            writer.writeheader()
        for item in opportunities:
            writer.writerow(_to_row(item))


def replace_trends_for_date(
    csv_path: Path,
    date: str,
    opportunities: list[Opportunity],
) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    kept_rows: list[dict[str, str]] = []
    if csv_path.exists() and csv_path.stat().st_size > 0:
        with csv_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            kept_rows = [row for row in reader if row.get("date") != date]

    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(kept_rows)
        for item in opportunities:
            writer.writerow(_to_row(item))


def _to_row(item: Opportunity) -> dict[str, object]:
    return {
        "date": item.date,
        "category": item.category,
        "product_concept": item.product_concept,
        "target_markets": "|".join(item.target_markets),
        "source_platform": "|".join(signal.source_platform for signal in item.signals),
        "source_community": "|".join(signal.source_community for signal in item.signals),
        "source_url": "|".join(signal.source_url for signal in item.signals),
        "signal_type": item.signal_type,
        "evidence_summary": item.evidence_summary,
        "content_breakout_score": item.score.content_breakout_score,
        "sales_validation_score": item.score.sales_validation_score,
        "competition_crowding_score": item.score.competition_crowding_score,
        "beginner_fit_score": item.score.beginner_fit_score,
        "risk_tags": "|".join(item.risk_tags),
        "status": item.status,
        "next_action": item.next_action,
        "tiktok_check_keywords": "|".join(item.tiktok_check_keywords),
    }
