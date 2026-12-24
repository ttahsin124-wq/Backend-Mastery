"""A tiny search engine: inverted index + BM25 ranking."""

import math
import re
from collections import Counter, defaultdict

STOP_WORDS = {"the", "a", "an", "and", "of", "for", "is", "in", "with", "to"}


def analyze(text: str) -> list[str]:
    """The SAME steps must be used when saving and when searching."""
    words = re.findall(r"\w+", text.lower())
    return [word.removesuffix("s") for word in words if word not in STOP_WORDS]


class SearchEngine:
    def __init__(self) -> None:
        self.index: dict[str, dict[int, int]] = defaultdict(dict)  # word -> {doc: count}
        self.lengths: dict[int, int] = {}
        self.documents: dict[int, str] = {}

    def add(self, doc_id: int, text: str) -> None:
        words = analyze(text)
        self.documents[doc_id] = text
        self.lengths[doc_id] = len(words)
        for word, count in Counter(words).items():
            self.index[word][doc_id] = count

    def search(self, query: str, k1: float = 1.2, b: float = 0.75) -> list[tuple[float, str]]:
        scores: dict[int, float] = defaultdict(float)
        total = len(self.documents)
        average_length = sum(self.lengths.values()) / total
        for word in analyze(query):
            found = self.index.get(word, {})
            # Rare words are worth more
            rarity = math.log(1 + (total - len(found) + 0.5) / (len(found) + 0.5))
            for doc_id, count in found.items():
                length_factor = 1 - b + b * self.lengths[doc_id] / average_length
                scores[doc_id] += rarity * count * (k1 + 1) / (count + k1 * length_factor)
        ranked = sorted(scores.items(), key=lambda item: -item[1])
        return [(round(score, 2), self.documents[doc_id]) for doc_id, score in ranked]


engine = SearchEngine()
engine.add(1, "Green tea from Sylhet")
engine.add(2, "Tea cup with a gold line, a cup for guests")
engine.add(3, "Black tea and green cardamom, strong tea for the morning")
engine.add(4, "Cotton shirt")

for query in ("green teas", "cup"):
    print(f"\nsearch: {query}")
    for score, text in engine.search(query):
        print(f"   {score:5}  {text}")

results = engine.search("green teas")
assert results[0][1] == "Green tea from Sylhet"  # short and exact wins
assert all("shirt" not in text for _score, text in results)
