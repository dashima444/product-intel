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


def upsert_trends_for_date(
    csv_path: Path,
    date: str,
    opportunities: list[Opportunity],
) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    existing_rows: list[dict[str, str]] = []
    if csv_path.exists() and csv_path.stat().st_size > 0:
        with csv_path.open(newline="", encoding="utf-8") as handle:
            existing_rows = list(csv.DictReader(handle))

    replacement_rows = [_to_row(item) for item in opportunities]
    replacements_by_key = {_stable_key(row): row for row in replacement_rows}
    used_keys: set[tuple[object, ...]] = set()
    rows_to_write: list[dict[str, object]] = []

    for row in existing_rows:
        row_key = _stable_key(row)
        if row.get("date") == date and row_key in replacements_by_key:
            rows_to_write.append(replacements_by_key[row_key])
            used_keys.add(row_key)
        else:
            rows_to_write.append(row)

    for row in replacement_rows:
        row_key = _stable_key(row)
        if row_key not in used_keys:
            rows_to_write.append(row)

    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows_to_write)


def _stable_key(row: dict[str, object]) -> tuple[object, ...]:
    return (
        row.get("date", ""),
        row.get("category", ""),
        row.get("product_concept", ""),
        row.get("source_url", ""),
        row.get("status", ""),
    )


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
