from datetime import datetime, timezone

from product_intel.clustering import cluster_signals
from product_intel.models import RawSignal


def signal(title: str, community: str = "onebag") -> RawSignal:
    return RawSignal(
        source_platform="reddit",
        source_community=community,
        source_url=f"https://reddit.example/{title.replace(' ', '-')}",
        title=title,
        body="",
        created_at=datetime(2026, 6, 6, tzinfo=timezone.utc),
        score=5,
        comments_count=2,
        category_key="travel_outdoor_edc",
    )


def test_cluster_signals_groups_similar_product_concepts():
    clusters = cluster_signals(
        [
            signal("Looking for compact toiletry pouch"),
            signal("Recommend lightweight toiletry pouch for onebag"),
            signal("Best camping mug"),
        ]
    )

    concepts = sorted(cluster.product_concept for cluster in clusters)

    assert concepts == ["camping mug", "compact toiletry pouch"]
    toiletry_cluster = next(
        cluster for cluster in clusters if cluster.product_concept == "compact toiletry pouch"
    )
    assert len(toiletry_cluster.signals) == 2


def test_cluster_signals_groups_chain_related_signals():
    clusters = cluster_signals(
        [
            signal("Looking for compact sink organizer"),
            signal("Recommend sink organizer shelf"),
            signal("Best organizer shelf rack"),
        ]
    )

    sink_cluster = next(
        cluster for cluster in clusters if cluster.product_concept == "compact sink organizer"
    )

    assert len(sink_cluster.signals) == 3


def test_cluster_signals_prefers_stable_product_concept_tokens():
    clusters = cluster_signals(
        [signal("Looking for compact sink organizer for tiny apartment")]
    )

    assert clusters[0].product_concept == "compact sink organizer"
