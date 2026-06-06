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
    assert len(clusters[1].signals) >= 1
