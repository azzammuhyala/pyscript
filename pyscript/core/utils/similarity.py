from difflib import get_close_matches
from typing import Iterable

def get_closest(elements: Iterable[str], target: str, cutoff: float = 0.6) -> str | None:
    closest = get_close_matches(target, elements, 1, cutoff)
    return closest[0] if closest else None