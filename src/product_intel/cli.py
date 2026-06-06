from __future__ import annotations

import argparse
from pathlib import Path
from typing import Protocol

from product_intel.clustering import cluster_signals
from product_intel.collectors.manual_sources import build_validation_links
from product_intel.collectors.reddit import RedditCollector
from product_intel.config import load_config
from product_intel.filtering import filter_signals
from product_intel.models import CategoryConfig, RawSignal
from product_intel.render import render_daily_report
from product_intel.scoring import score_cluster
from product_intel.storage import append_trends


class CategoryCollector(Protocol):
    def collect_category(self, category: CategoryConfig) -> list[RawSignal]:
        ...


def run_daily(
    project_root: Path,
    date: str,
    dry_run: bool,
    collector: CategoryCollector | None = None,
) -> str:
    config = load_config(project_root / "config")
    collector = collector or RedditCollector(config.reddit)
    failed_sources: list[str] = []
    opportunities = []

    for category in config.categories.values():
        try:
            raw_signals = collector.collect_category(category)
        except Exception as exc:
            failed_sources.append(f"Reddit {category.label}: {exc}")
            continue
        filtered = filter_signals(raw_signals, config.keywords)
        for cluster in cluster_signals(filtered):
            opportunity = score_cluster(
                date=date,
                category_label=category.label,
                markets=config.markets,
                cluster=cluster,
                keywords=config.keywords,
            )
            opportunity.validation_links = build_validation_links(
                opportunity.product_concept,
                config.validation_sources,
            )
            opportunities.append(opportunity)

    report = render_daily_report(date, opportunities, failed_sources=failed_sources)
    if not dry_run:
        reports_dir = project_root / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        (reports_dir / f"{date}-daily-product-intel.md").write_text(report, encoding="utf-8")
        append_trends(project_root / "data" / "opportunity-trends.csv", opportunities)
    return report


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
