from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from product_intel.models import CategoryConfig, RawSignal

MANUAL_SIGNALS_PATH = Path("data") / "manual-signals.csv"


class ManualFileCollector:
    def __init__(self, project_root: Path, csv_path: Path | None = None) -> None:
        self.project_root = project_root
        self.csv_path = csv_path or project_root / MANUAL_SIGNALS_PATH
        self.failures: list[str] = []

    def collect_category(self, category: CategoryConfig) -> list[RawSignal]:
        self.failures = []
        if not self.csv_path.exists():
            return []

        signals: list[RawSignal] = []
        with self.csv_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for line_number, row in enumerate(reader, start=2):
                if row.get("category_key") != category.key:
                    continue
                signal = self._map_row(row, line_number)
                if signal is not None:
                    signals.append(signal)
        return signals

    def _map_row(self, row: dict[str, str], line_number: int) -> RawSignal | None:
        source_url = (row.get("source_url") or "").strip()
        title = (row.get("title") or "").strip()
        if not source_url:
            self.failures.append(f"Manual signals row {line_number}: source_url is required.")
            return None
        if not title:
            self.failures.append(f"Manual signals row {line_number}: title is required.")
            return None

        return RawSignal(
            source_platform=(row.get("source_platform") or "manual").strip() or "manual",
            source_community=(row.get("source_community") or "manual").strip() or "manual",
            source_url=source_url,
            title=title,
            body=(row.get("body") or "").strip(),
            created_at=_parse_datetime(row.get("created_at")),
            score=_safe_int(row.get("score"), default=10),
            comments_count=_safe_int(row.get("comments_count"), default=5),
            category_key=(row.get("category_key") or "").strip(),
        )


def _parse_datetime(value: str | None) -> datetime:
    if not value:
        return datetime.now(tz=timezone.utc)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return datetime.now(tz=timezone.utc)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _safe_int(value: str | None, default: int) -> int:
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError:
        return 0
