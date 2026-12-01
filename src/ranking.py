"""Evidence-aware semantic ranking. Cosine similarities are *not* probabilities."""
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Any, Protocol
import numpy as np
from .pipeline import Person

TARGET_PROFILE = (
    "K12 education school ecosystem consultant adviser school director principal "
    "former principal trustee school owner founder multi-school network "
    "education entrepreneur school institutional partnerships B2B sales "
    "school leadership decision maker education services"
)


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> Any: ...


class FastEmbedder:
    """CPU-friendly, local semantic embedding model (downloaded on first use)."""
    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5"):
        try:
            from fastembed import TextEmbedding
        except ImportError as err:
            raise RuntimeError("Install the required fastembed dependency before running semantic ranking") from err
        self._model = TextEmbedding(model_name=model_name)
        self.model_name = model_name

    def embed(self, texts: list[str]) -> list[np.ndarray]:
        return [np.asarray(vec, dtype=np.float32) for vec in self._model.embed(texts)]


@dataclass(frozen=True)
class RankedPerson:
    person: Person
    score: float
    semantic_similarity: float
    role_signal: float
    engagement_signal: float
    explanation: str


ROLE_SIGNALS = [
    (r"\b(former\s+principal|principal|head\s+of\s+school|headmaster)\b", "school leadership"),
    (r"\b(school\s+director|director\s+of\s+school|school\s+owner|trustee)\b", "school ownership or governance"),
    (r"\b(education\s+consultant|school\s+consultant|education\s+adviser|school\s+advisor)\b", "school consulting"),
    (r"\b(education\s+entrepreneur|school\s+network|institutional\s+partnership)\b", "education or school networks"),
]


def _role_indicator(person: Person) -> tuple[float, str | None]:
    evidence = " ".join((person.role, person.organization, person.profile_summary)).lower()
    for pattern, name in ROLE_SIGNALS:
        if re.search(pattern, evidence, re.IGNORECASE):
            return 1.0, name
    if re.search(r"\b(school|k-12|k12|education|institution)\b", evidence):
        return 0.5, "education-related supplied context"
    return 0.0, None


def _sim(a: np.ndarray, b: np.ndarray) -> float:
    den = float(np.linalg.norm(a) * np.linalg.norm(b))
    return float(np.dot(a, b) / den) if den > 1e-12 else 0.0


def rank_people(people: list[Person], phrase: str, selected_post_count: int, embedder: Embedder) -> list[RankedPerson]:
    if not people:
        return []
    if selected_post_count < 1:
        raise ValueError("selected_post_count must be positive")
    target = TARGET_PROFILE + ". Topical search phrase: " + phrase
    texts = [target]
    for p in people:
        supplied_comments = " ".join(c["comment"] for c in p.comments if c["comment"])[:1200]
        texts.append(f"Role: {p.role}. Organization: {p.organization}. Supplied profile summary: {p.profile_summary}. Comments: {supplied_comments}")
    vectors = [np.asarray(v, dtype=np.float32) for v in embedder.embed(texts)]
    if len(vectors) != len(texts):
        raise RuntimeError("Embedding model returned an unexpected number of vectors")
    out = []
    for p, vec in zip(people, vectors[1:]):
        similarity = max(0.0, min(1.0, _sim(vectors[0], vec)))
        role_score, role_label = _role_indicator(p)
        engagement = min(1.0, len(p.post_urls) / selected_post_count)
        score = round(75 * similarity + 20 * role_score + 5 * engagement, 1)
        explanation = (f"Embedding similarity: {similarity:.2f}; "
                       + (f"supplied role/context indicates {role_label}; " if role_label else "no explicit school-related role signal in supplied fields; ")
                       + f"commented on {len(p.post_urls)} of {selected_post_count} selected posts.")
        if p.conflict_flags:
            explanation += " Caution: conflicting supplied details require review."
        out.append(RankedPerson(p, score, round(similarity, 3), role_score, round(engagement, 3), explanation))
    return sorted(out, key=lambda p: (-p.score, p.person.name.casefold()))


def results_as_dicts(rows: list[RankedPerson], mode: str) -> list[dict]:
    return [{
        "rank": i, "name": r.person.name, "profile_url": r.person.profile_url,
        "role": r.person.role or "Not provided", "organization": r.person.organization or "Not provided",
        "location": r.person.location or "Not provided", "profile_summary": r.person.profile_summary,
        "relevance_score": r.score, "semantic_similarity": r.semantic_similarity,
        "role_signal": r.role_signal, "engagement_signal": r.engagement_signal,
        "post_count": len(r.person.post_urls), "post_urls": r.person.post_urls,
        "comment_evidence": r.person.comments, "reason": r.explanation,
        "source_mode": mode, "conflicts": r.person.conflict_flags,
    } for i, r in enumerate(rows, 1)]
