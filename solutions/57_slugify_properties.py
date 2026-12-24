"""Lesson 57: test slugify with properties. "Hello, World!" -> "hello-world" """

import re
import unicodedata

from hypothesis import example, given, settings
from hypothesis import strategies as st


def slugify(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()  # é -> e
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")


@settings(max_examples=500, database=None)
@given(st.text())
@example("--Hello--")  # always try these two as well
@example("Kelvin \u212a")  # a letter that turns into K only after normalising
def test_slug(text: str) -> None:
    slug = slugify(text)
    assert re.fullmatch(r"[a-z0-9-]*", slug)
    assert not slug.startswith("-") and not slug.endswith("-")
    assert slugify(slug) == slug  # twice = once


test_slug()
assert slugify("Hello, World!") == "hello-world"
assert slugify("চা") == ""  # correct for the rule, but is it what you want?
print("all properties hold")
# That last line is a real finding: a Bangla title gives an EMPTY address.
# Decide what should happen, for example use the id: /posts/42
