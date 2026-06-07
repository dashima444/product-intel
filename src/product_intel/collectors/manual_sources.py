from __future__ import annotations

from urllib.parse import quote_plus

from product_intel.models import ValidationLink, ValidationSource


class ValidationLinkError(ValueError):
    """Raised when a validation source search URL template is invalid."""


def build_validation_links(
    product_concept: str,
    validation_sources: dict[str, ValidationSource],
) -> list[ValidationLink]:
    query = quote_plus(product_concept)
    links: list[ValidationLink] = []
    for source in validation_sources.values():
        if "{query}" not in source.search_url:
            raise ValidationLinkError(
                f"Validation source {source.key} search_url must include {{query}}."
            )
        try:
            url = source.search_url.format(query=query)
        except (IndexError, KeyError, ValueError) as exc:
            raise ValidationLinkError(
                f"Validation source {source.key} has invalid search_url template: {exc}"
            ) from exc
        links.append(
            ValidationLink(
                source_key=source.key,
                label=source.label,
                url=url,
            )
        )
    return links
