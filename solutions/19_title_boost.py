"""Lesson 19: a word in the title counts three times as much as in the body."""

from collections import Counter, defaultdict

TITLE_WEIGHT = 3
index: dict[str, dict[int, float]] = defaultdict(dict)
titles: dict[int, str] = {}


def words(text: str) -> list[str]:
    return text.lower().split()


def add(doc_id: int, title: str, body: str) -> None:
    titles[doc_id] = title
    count: Counter[str] = Counter()
    for word in words(title):
        count[word] += TITLE_WEIGHT  # the only change: more weight while saving
    for word in words(body):
        count[word] += 1
    for word, weight in count.items():
        index[word][doc_id] = weight


def search(query: str) -> list[str]:
    scores: Counter[int] = Counter()
    for word in words(query):
        for doc_id, weight in index[word].items():
            scores[doc_id] += weight
    return [titles[doc_id] for doc_id, _score in scores.most_common()]


add(1, "Kitchen rules", "never put hot tea near the tea machine")  # "tea" twice in the body
add(2, "Tea guide", "how to choose good leaves")  # once, but in the title

print(search("tea"))
assert search("tea") == ["Tea guide", "Kitchen rules"]
# In your BM25 engine, use this weighted count in place of `count`.
# In PostgreSQL: setweight(to_tsvector(title), 'A') || setweight(to_tsvector(body), 'D')
