"""Token-budgeted context packing with lost-in-the-middle mitigation."""

from __future__ import annotations

import re
from dataclasses import dataclass

_TOKEN = re.compile(r"\w+|[^\w\s]")


def estimate_tokens(text):
    return len(_TOKEN.findall(text or ""))


@dataclass(frozen=True, slots=True)
class PackableChunk:
    id: str
    text: str
    score: float = 0.0


@dataclass(frozen=True, slots=True)
class PackedContext:
    text: str
    included: tuple[str, ...]
    omitted: tuple[str, ...]
    tokens: int
    budget: int

    def to_dict(self):
        return {
            "text": self.text,
            "included": list(self.included),
            "omitted": list(self.omitted),
            "tokens": self.tokens,
            "budget": self.budget,
        }


def pack_context(chunks, budget_tokens=4000, separator="\n\n"):
    if budget_tokens < 0:
        raise ValueError("budget_tokens must not be negative")
    ordered = sorted(chunks, key=lambda c: -float(c.score))
    selected: list[PackableChunk] = []
    used = 0
    for chunk in ordered:
        cost = estimate_tokens(chunk.text) + (estimate_tokens(separator) if selected else 0)
        if used + cost <= budget_tokens:
            selected.append(chunk)
            used += cost
    omitted = [c.id for c in ordered if c not in selected]
    # Edge-weighted order: best first, second-best last, then alternating inward.
    edge_ordered: list[PackableChunk | None] = [None] * len(selected)
    left = 0
    right = len(selected) - 1
    for rank, chunk in enumerate(selected):
        if rank % 2 == 0 and left <= right:
            edge_ordered[left] = chunk
            left += 1
        elif right >= left:
            edge_ordered[right] = chunk
            right -= 1
    edge_ordered = [chunk for chunk in edge_ordered if chunk is not None]
    text = separator.join(c.text for c in edge_ordered)
    return PackedContext(
        text, tuple(c.id for c in edge_ordered), tuple(omitted), used, int(budget_tokens)
    )


def pack_texts(texts_with_scores, budget_tokens=4000):
    chunks = [
        PackableChunk(str(i), text, float(score))
        for i, (text, score) in enumerate(texts_with_scores)
    ]
    return pack_context(chunks, budget_tokens)
