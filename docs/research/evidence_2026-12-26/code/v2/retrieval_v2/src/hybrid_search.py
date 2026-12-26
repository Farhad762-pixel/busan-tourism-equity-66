"""A cautious, explainable search supplement for Busan official attraction metadata.

Does not replace the archived RQ1/RQ2/RQ3 TF-IDF model. Only uses locally supplied
attraction metadata. No inferred tourist clicks, no generated place descriptions.
"""
from __future__ import annotations

import csv
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Keyword families are manually inspectable, not trained or externally validated.
# All terms matching an item are drawn from the public official record text.
CONCEPTS = {
    "coast": r"\b(beach|beaches|coast|coastal|shore|shoreline|seaside|ocean|sea|maritime|waterfront|waterside|harbor|harbour)\b",
    "beach": r"\b(beach|beaches|sandy|swimming|shoreline)\b",
    "walk": r"\b(walk|walking|trail|hiking|hike|stroll|promenade|footpath|path|trek|pedestrian|alleys|alley|staircase|stairway)\b",
    "nature": r"\b(forest|wooded|woods|mountain|hill|hillside|park|nature|ecological|eco|valley|island|bamboo)\b",
    "garden": r"\b(garden|gardens|arboretum|botanic|botanical|flowers|flower|wildflower|rose)\b",
    "museum": r"\b(museum|exhibition|exhibits|exhibit|gallery|galleries|memorial hall|heritage hall|science center|science centre)\b",
    "history": r"\b(history|historical|historic|heritage|traditional|traditions|fortress|memorial|past|war|old|culture)\b",
    "temple": r"\b(temple|monastery|buddhist|buddhism|shrine|sacred|pilgrimage)\b",
    "church": r"\b(church|catholic|cathedral|christian)\b",
    "market": r"\b(market|markets|shopping|vendors|stalls|street food|fish stall|produce)\b",
    "food": r"\b(food|snack|snacks|seafood|fish|eat|restaurant|brunch|bakery|dessert|market)\b",
    "cafe": r"\b(cafe|caf[eé]|coffee|tea house|teahouse|bakery|brunch)\b",
    "village": r"\b(village|neighborhood|neighbourhood|alley|community|hamlet)\b",
    "art": r"\b(art|arts|artist|artists|mural|murals|paint|painting|gallery|galleries|creative|culture village)\b",
    "scenic": r"\b(view|viewing|scenic|scenery|panorama|observatory|observation|overlook|lookout|skywalk|sunset|sunrise|skyline|photography|landscape)\b",
    "bridge": r"\b(bridge|suspension bridge)\b",
    "night": r"\b(night|nighttime|night view|evening|starlight|stars|city lights|illuminat|after dark)\b",
    "family": r"\b(family|children|kids|child|playground|theme park|amusement|interactive)\b",
    "science": r"\b(science|scientific|mathematics|discovery|interactive|natural history)\b",
}
PATTERNS = {key: re.compile(p, re.I) for key, p in CONCEPTS.items()}
# Explicit user requests that should not be satisfied by unrelated places.
# Text-only inference is limited and reviewable; this is not a ground-truth place taxonomy.
HARD_INTENTS = ("beach", "garden", "temple", "church", "market", "cafe", "museum", "bridge")
# High-risk false positive: "coffee museum" is not a cafe, "art museum" is not a mural village.
BOILERPLATE = re.compile(r"\b(photographed by|photography by|written and photographed by|written and illustrated by)\b.*", re.I)


def clean(s: str | None) -> str:
    return re.sub(r"\s+", " ", (s or "").casefold()).strip()


def concepts(text: str) -> set[str]:
    return {name for name, pat in PATTERNS.items() if pat.search(text)}


def tag_text(row: dict) -> tuple[str, set[str]]:
    # Use actual attraction attributes, never travel directions (which mention other POIs).
    parts = [str(row.get("place") or ""), str(row.get("subtitle") or ""),
             str(row.get("main_title") or "")]
    core = clean(" ".join(BOILERPLATE.sub("", p) for p in parts))
    tags = concepts(core)
    # A coffee museum is a museum, not necessarily a place serving coffee.
    if "museum" in tags and "cafe" in tags and not re.search(r"\b(caf[eé]|cafe tour|coffee shop|teahouse|tea house|bakery)\b", core):
        tags.discard("cafe")
    return core, tags


def required_intents(query: str) -> set[str]:
    q = clean(query)
    seen = concepts(q)
    # 'flower garden' requires garden; 'coastal promenade' requires coast & walk
    req = {tag for tag in seen if tag in HARD_INTENTS}
    # "fish stalls" implies a market rather than the fish museum.
    if re.search(r"\b(vendors?|stalls|street snacks?|produce shopping)\b", q):
        req.add("market")
    if re.search(r"\b(murals?|painted houses)\b", q):
        req.add("art")
    # If a requested specific concept is in query, don't recommend a place unrelated to it.
    return req


@dataclass(frozen=True)
class Hit:
    attraction_id: str
    place: str
    district: str
    score: float
    concept_matches: tuple[str, ...]
    record_evidence: str


class HybridRetriever:
    def __init__(self, rows: Iterable[dict]):
        self.rows = list(rows)
        self.cores = []
        self.tags = []
        for row in self.rows:
            core, tags = tag_text(row)
            self.cores.append(core)
            self.tags.append(tags)
        self.word = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True,
                                    strip_accents="unicode")
        self.char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5),
                                    sublinear_tf=True)
        # Encode only documented semantic tags from attraction records.
        self.documents = [f"{doc} {' '.join(sorted(tags))}" for doc, tags in zip(self.cores, self.tags)]
        self.word_vectors = self.word.fit_transform(self.documents)
        self.char_vectors = self.char.fit_transform(self.documents)

    def search(self, query: str, limit: int = 10, min_score: float = 0.045) -> list[Hit]:
        """Strict matches: all explicit semantic requirements supported by item text."""
        return self.search_with_alternatives(query, limit, min_score)["supported"]

    def search_with_alternatives(self, query: str, limit: int = 10,
                                 min_score: float = 0.045) -> dict:
        if not query or not query.strip():
            raise ValueError("Search query cannot be blank")
        if limit <= 0:
            raise ValueError("limit must be positive")
        q = clean(query)
        qtags = concepts(q)
        requirements = query_requirements(q)
        enriched = q + (" " + " ".join(sorted(qtags)) if qtags else "")
        ws = cosine_similarity(self.word.transform([enriched]), self.word_vectors)[0]
        cs = cosine_similarity(self.char.transform([enriched]), self.char_vectors)[0]
        supported, related = [], []
        for i, row in enumerate(self.rows):
            overlap = sorted(qtags & self.tags[i])
            if not overlap and ws[i] < 0.065:
                continue
            score = 0.65 * float(ws[i]) + 0.25 * float(cs[i]) + 0.10 * (len(overlap) / max(1, len(qtags)))
            if score < min_score:
                continue
            unmet = [label for label, pat in requirements if not pat.search(self.cores[i])]
            h = Hit(
                attraction_id=str(row.get("uc_seq") or row.get("id") or i),
                place=str(row.get("place") or row.get("main_title") or ""),
                district=str(row.get("district") or ""),
                score=round(score, 7),
                concept_matches=tuple(overlap),
                record_evidence=self.cores[i][:180],
            )
            if unmet:
                # Related alternatives are clearly marked, never counted as verified matches.
                if overlap:
                    related.append((len(unmet), -h.score, h, unmet))
            else:
                supported.append(h)
        supported.sort(key=lambda h: (-h.score, h.attraction_id))
        related.sort(key=lambda x: (x[0], x[1], x[2].attraction_id))
        return {
            "query": query,
            "requested_evidence": [label for label, _ in requirements],
            "supported": supported[:limit],
            "related_unverified": [{"hit": h, "missing_evidence": missing}
                                   for _, _, h, missing in related[:limit]],
            "note": "Matches are supported by short source metadata, not verified tourist quality. "
                    "Related results do NOT establish all requested details.",
        }


def query_requirements(q: str) -> list[tuple[str, re.Pattern]]:
    """Explicit tourist requirements are never invented to increase coverage.

    Only recorded English titles/subtitles/place labels can satisfy these checks.
    Flags can be incomplete because some place fields are Korean-only.
    """
    rules = [
        ("beach", r"\b(beach|beaches|sandy)\b", r"\b(beach|beaches|sandy)\b"),
        ("coast/waterfront", r"\b(coast|coastal|sea|seaside|ocean|shore|shoreline|waterfront|waterside|marine|harbor|harbour)\b", r"\b(coast|coastal|sea|seaside|ocean|shore|shoreline|waterfront|waterside|maritime|harbor|harbour|beach|beaches)\b"),
        ("walking route", r"\b(walk|walking|trail|trails|stroll|promenade|pedestrian|paths?|staircase|stairway)\b", r"\b(walk|walking|trail|trails|stroll|promenade|pedestrian|paths?|alley|alleys|staircase|stairway)\b"),
        ("village", r"\b(village|neighborhood|neighbourhood)\b", r"\b(village|neighborhood|neighbourhood|hamlet)\b"),
        ("forest", r"\b(forest|wooded|woods)\b", r"\b(forest|woods|wooded|bamboo)\b"),
        ("mountain", r"\b(mountain|hillside|hilltop)\b", r"\b(mountain|hill|hillside|peak)\b"),
        ("garden", r"\b(garden|gardens|botanical|botanic|flowers|wildflowers)\b", r"\b(garden|gardens|arboretum|botanical|botanic|flowers|wildflower|flower|rose)\b"),
        ("museum/exhibition", r"\b(museum|exhibits|exhibit|exhibition|exhibitions|gallery|galleries)\b", r"\b(museum|exhibit|exhibition|gallery|galleries|memorial hall|science center)\b"),
        ("history/heritage", r"\b(history|historical|historic|heritage|fortress|monument|ancient|old korean)\b", r"\b(history|historical|historic|heritage|fortress|monument|memorial|past|war|traditional|old)\b"),
        ("temple/sacred site", r"\b(buddhist|monastery|temple|shrine|sacred)\b", r"\b(temple|monastery|buddhist|shrine|sacred|pilgrimage)\b"),
        ("market/shopping", r"\b(market|stalls?|vendors?|street snacks|produce shopping|shopping lanes)\b", r"\b(market|markets|shopping|stalls|vendors)\b"),
        ("cafe", r"\b(cafe|caf[eé]|coffee|teahouse|tea house|bakery|brunch)\b", r"\b(cafe|caf[eé]|coffee shop|book caf[eé]|tea house|teahouse|bakery|brunch)\b"),
        ("bridge", r"\b(bridge|suspension bridge)\b", r"\b(bridge|suspension bridge)\b"),
        ("street art", r"\b(murals?|painted houses)\b", r"\b(mural|murals|painted houses|street art)\b"),
        ("nighttime scenery", r"\b(night|nighttime|evening|after dark|illuminated|city lights)\b", r"\b(night|nighttime|evening|starlight|stars|illuminated|city lights)\b"),
        ("science", r"\b(science|scientific|discovery gallery)\b", r"\b(science|scientific|mathematics|science museum)\b"),
        ("naval/maritime", r"\b(naval|maritime)\b", r"\b(naval|maritime|marine|ship|fisheries)\b"),
        ("family/kids", r"\b(kids?|children|child friendly|family friendly)\b", r"\b(children|kids|child|family|playground|amusement|theme park)\b"),
        # Nontrivial user requirements; saying "related" is safer than inventing them.
        ("cliffs", r"\bcliffs?\b", r"\bcliffs?\b"),
        ("swimming permitted", r"\bswimming?\b", r"\bswimming?\b"),
        ("fortress", r"\bfortress\b", r"\bfortress\b"),
        ("art studio", r"\bstudios?\b", r"\bstudios?\b"),
        ("painted houses", r"\bpainted houses\b", r"\bpainted houses\b"),
        ("marine wildlife", r"\b(wildlife|animals?)\b", r"\b(wildlife|animals?|aquarium|marine life)\b"),
        ("fish/seafood stalls", r"\b(fish stalls?|seafood)\b", r"\b(fish stalls?|seafood|fish market)\b"),
        ("street snacks", r"\b(street snacks?|vendors?)\b", r"\b(street snacks?|vendors?|food stalls?)\b"),
        ("produce", r"\bproduce\b", r"\bproduce\b"),
        ("meditation", r"\bmeditation\b", r"\bmeditation\b"),
        ("tea house", r"\btea house\b", r"\btea house\b"),
        ("bakery/brunch", r"\b(bakery|brunch)\b", r"\b(bakery|brunch)\b"),
        ("illuminated", r"\billuminat", r"\billuminat"),
        ("staircase", r"\b(staircase|stairway)\b", r"\b(staircase|stairway)\b"),
        ("harbor", r"\b(harbor|harbour)\b", r"\b(harbor|harbour|port)\b"),
        ("sunset", r"\bsunset\b", r"\bsunset\b"),
        ("alley", r"\b(alleys|alley)\b", r"\b(alleys|alley)\b"),
    ]
    result=[]
    for label, condition, evidence in rules:
        if re.search(condition, q):
            result.append((label, re.compile(evidence, re.I)))
    return result


def read_attractions(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
