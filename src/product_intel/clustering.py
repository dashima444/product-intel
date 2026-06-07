from __future__ import annotations

from dataclasses import dataclass, field
import re

from product_intel.models import RawSignal

STOPWORDS = {
    "a",
    "an",
    "and",
    "any",
    "best",
    "for",
    "good",
    "looking",
    "need",
    "onebag",
    "recommend",
    "recommendation",
    "the",
    "to",
    "with",
}

CONTEXT_WORDS = {
    "apartment",
    "tiny",
}


@dataclass
class SignalCluster:
    product_concept: str
    signals: list[RawSignal]
    tokens: set[str] = field(default_factory=set)


def cluster_signals(signals: list[RawSignal]) -> list[SignalCluster]:
    clusters: list[SignalCluster] = []
    for signal in signals:
        concept = _extract_concept(signal.title)
        existing = _find_similar_cluster(concept, clusters)
        if existing is None:
            clusters.append(
                SignalCluster(
                    product_concept=concept,
                    signals=[signal],
                    tokens=set(concept.split()),
                )
            )
        else:
            existing.signals.append(signal)
            existing.tokens.update(concept.split())
    return clusters


def _find_similar_cluster(concept: str, clusters: list[SignalCluster]) -> SignalCluster | None:
    concept_tokens = set(concept.split())
    for cluster in clusters:
        cluster_tokens = cluster.tokens or set(cluster.product_concept.split())
        if concept_tokens & cluster_tokens and len(concept_tokens & cluster_tokens) >= 2:
            return cluster
    return None


def _extract_concept(title: str) -> str:
    tokens = [
        token
        for token in re.findall(r"[a-z0-9]+", title.lower())
        if token not in STOPWORDS and token not in CONTEXT_WORDS and len(token) > 2
    ]
    if not tokens:
        return title.lower().strip()
    return " ".join(tokens[:3]) if len(tokens) >= 3 else " ".join(tokens)
