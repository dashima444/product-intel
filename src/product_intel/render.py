from __future__ import annotations

from product_intel.models import Opportunity


def render_daily_report(
    date: str,
    opportunities: list[Opportunity],
    failed_sources: list[str] | None = None,
) -> str:
    failed_sources = failed_sources or []
    top = [item for item in opportunities if item.status in {"deep_dive", "sample_candidate"}]
    watchlist = [item for item in opportunities if item.status == "observe"]
    rejected = [item for item in opportunities if item.status == "reject"]

    lines = [
        f"# Daily Product Intelligence - {date}",
        "",
    ]
    if failed_sources:
        lines.extend(["## Source Failures", "", *[f"- {source}" for source in failed_sources], ""])

    lines.extend(["## Top Opportunities", ""])
    lines.extend(_render_items(top) if top else ["No top opportunities today.", ""])

    lines.extend(["## Watchlist", ""])
    lines.extend([_stored_summary(len(watchlist), "watchlist item"), ""] if watchlist else ["No watchlist items today.", ""])

    lines.extend(["## Rejected Signals", ""])
    lines.extend([_stored_summary(len(rejected), "rejected signal"), ""] if rejected else ["No rejected signals today.", ""])

    keywords = sorted({kw for item in opportunities for kw in item.tiktok_check_keywords})
    lines.extend(["## TikTok Manual Check Keywords", ""])
    lines.extend([f"- {keyword}" for keyword in keywords] if keywords else ["No TikTok checks today."])
    lines.append("")

    lines.extend(["## Tomorrow's Search Focus", ""])
    lines.append(_tomorrow_focus(opportunities))
    lines.append("")
    return "\n".join(lines)


def _render_items(items: list[Opportunity]) -> list[str]:
    lines: list[str] = []
    for index, item in enumerate(items, start=1):
        lines.extend(
            [
                f"### {index}. {item.product_concept}",
                f"- Category: {item.category}",
                f"- Market signal: {', '.join(item.target_markets)}",
                f"- Why it may rise: {item.evidence_summary}",
                f"- Evidence: {_evidence_links(item)}",
                f"- Content breakout score: {item.score.content_breakout_score}",
                f"- Sales validation score: {item.score.sales_validation_score}",
                f"- Competition crowding: {item.score.competition_crowding_score}",
                f"- Beginner fit: {item.score.beginner_fit_score}",
                f"- Risk tags: {', '.join(item.risk_tags) if item.risk_tags else 'none'}",
                f"- Recommended action: {item.next_action}",
                f"- Validation links: {_validation_links(item)}",
                "",
            ]
        )
    return lines


def _stored_summary(count: int, label: str) -> str:
    noun = label if count == 1 else f"{label}s"
    return f"{count} {noun} stored in CSV."


def _evidence_links(item: Opportunity) -> str:
    return "; ".join(f"{signal.source_community}: {signal.source_url}" for signal in item.signals)


def _validation_links(item: Opportunity) -> str:
    if not item.validation_links:
        return "none"
    return "; ".join(f"{link.label}: {link.url}" for link in item.validation_links)


def _tomorrow_focus(opportunities: list[Opportunity]) -> str:
    deep_dive_categories = sorted(
        {item.category for item in opportunities if item.status in {"deep_dive", "sample_candidate"}}
    )
    if deep_dive_categories:
        return f"Re-check: {', '.join(deep_dive_categories)}."
    return "Keep scanning home organization, cleaning tools, travel gear, outdoor gear, and EDC."
