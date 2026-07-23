MAX_TAGS = 10
MAX_TAG_LENGTH = 30


def normalize_tags(raw: list[str] | None) -> list[str]:
    if not raw:
        return []

    seen: set[str] = set()
    normalized: list[str] = []

    for item in raw:
        tag = item.strip()
        if not tag:
            raise ValueError("tag cannot be blank")
        if len(tag) > MAX_TAG_LENGTH:
            raise ValueError(f"tag exceeds {MAX_TAG_LENGTH} characters")
        key = tag.casefold()
        if key in seen:
            continue
        seen.add(key)
        normalized.append(tag)

    if len(normalized) > MAX_TAGS:
        raise ValueError(f"too many tags (max {MAX_TAGS})")

    return normalized


def require_tags(raw: list[str] | None) -> list[str]:
    tags = normalize_tags(raw)
    if not tags:
        raise ValueError("at least one tag is required")
    return tags
