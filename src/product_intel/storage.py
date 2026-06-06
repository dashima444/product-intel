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
    write_header = not csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        if write_header:
            writer.writeheader()
        for item in opportunities:
            writer.writerow(_to_row(item))


def _to_row(item: Opportunity) -> dict[str, object]:
    first_signal = item.signals[0] if item.signals else None
    return {
        "date": item.date,
        "category": item.category,
        "product_concept": item.product_concept,
        "target_markets": "|".join(item.target_markets),
        "source_platform": first_signal.source_platform if first_signal else "",
        "source_community": first_signal.source_community if first_signal else "",
        "source_url": first_signal.source_url if first_signal else "",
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
