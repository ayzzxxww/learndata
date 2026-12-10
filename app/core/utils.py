from datetime import datetime, timezone
from typing import Callable, Optional, Sequence


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def paginate(
    items: Sequence,
    skip: int,
    limit: int,
    transform: Optional[Callable] = None,
) -> dict:
    """Slice `items` and wrap them in the standard page envelope."""
    page = list(items[skip : skip + limit])
    if transform is not None:
        page = [transform(item) for item in page]
    return {"items": page, "total": len(items), "skip": skip, "limit": limit}
