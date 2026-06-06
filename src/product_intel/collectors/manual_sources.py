from __future__ import annotations

from urllib.parse import quote_plus

from product_intel.models import ValidationLink, ValidationSource


def build_validation_links(
    product_concept: str,
    validation_sources: dict[str, ValidationSource],
) -> list[ValidationLink]:
    query = quote_plus(product_concept)
    return [
        ValidationLink(
            source_key=source.key,
            label=source.label,
            url=source.search_url.format(query=query),
        )
        for source in validation_sources.values()
    ]
