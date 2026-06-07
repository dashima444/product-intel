from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from typing import Protocol

from product_intel.clustering import cluster_signals
from product_intel.collectors.manual_file import ManualFileCollector
from product_intel.collectors.manual_sources import ValidationLinkError, build_validation_links
from product_intel.collectors.reddit import RedditCollector
from product_intel.config import load_config
from product_intel.filtering import filter_signals
from product_intel.models import CategoryConfig, RawSignal
from product_intel.render import render_daily_report
from product_intel.scoring import score_cluster
from product_intel.storage import upsert_trends_for_date


class CategoryCollector(Protocol):
    def collect_category(self, category: CategoryConfig) -> list[RawSignal]:
        ...


def run_daily(
    project_root: Path,
    date: str,
    dry_run: bool,
    collector: CategoryCollector | None = None,
) -> str:
    date = _validate_date(date)
    config = load_config(project_root / "config")
    collector = collector or RedditCollector(config.reddit)
    manual_collector = ManualFileCollector(project_root)
    failed_sources: list[str] = []
    opportunities = []

    for category in config.categories.values():
        raw_signals: list[RawSignal] = []
        try:
            raw_signals.extend(collector.collect_category(category))
        except Exception as exc:
            failed_sources.append(f"Reddit {category.label}: {exc}")
        failed_sources.extend(getattr(collector, "failures", []))
        raw_signals.extend(manual_collector.collect_category(category))
        failed_sources.extend(manual_collector.failures)
        filtered = filter_signals(raw_signals, config.keywords)
        for cluster in cluster_signals(filtered):
            opportunity = score_cluster(
                date=date,
                category_label=category.label,
                markets=config.markets,
                cluster=cluster,
                keywords=config.keywords,
            )
            try:
                opportunity.validation_links = build_validation_links(
                    opportunity.product_concept,
                    config.validation_sources,
                )
            except ValidationLinkError as exc:
                failed_sources.append(
                    f"Validation links for {opportunity.product_concept}: {exc}"
                )
                opportunity.validation_links = []
            opportunities.append(opportunity)

    report = render_daily_report(date, opportunities, failed_sources=failed_sources)
    if not dry_run:
        reports_dir = project_root / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        (reports_dir / f"{date}-daily-product-intel.md").write_text(report, encoding="utf-8")
        upsert_trends_for_date(
            project_root / "data" / "opportunity-trends.csv",
            date,
            opportunities,
        )
    return report


def _validate_date(date: str) -> str:
    try:
        parsed = datetime.strptime(date, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError("Date must be a real calendar date in YYYY-MM-DD format.") from exc
    if parsed.strftime("%Y-%m-%d") != date:
        raise ValueError("Date must be a real calendar date in YYYY-MM-DD format.")
    return date


def main() -> None:
    parser = argparse.ArgumentParser(prog="product-intel")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--date", required=True)
    run_parser.add_argument("--project-root", default=".")
    run_parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.command == "run":
        report = run_daily(
            project_root=Path(args.project_root).resolve(),
            date=args.date,
            dry_run=args.dry_run,
        )
        print(report)
