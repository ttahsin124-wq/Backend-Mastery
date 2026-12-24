"""Lesson 49: authors -> books -> reviews in exactly three reads."""

import asyncio

import strawberry
from strawberry.dataloader import DataLoader
from strawberry.types import Info

BOOKS = {1: [(10, "Himu"), (11, "Deyal")], 2: [(20, "Sultana's Dream")]}
REVIEWS = {10: ["Great!", "Read it twice"], 20: ["Ahead of its time"]}
reads: list[str] = []


async def load_books(author_ids: list[int]) -> list[list[tuple[int, str]]]:
    reads.append("books")
    return [BOOKS.get(author_id, []) for author_id in author_ids]


async def load_reviews(book_ids: list[int]) -> list[list[str]]:
    reads.append("reviews")
    return [REVIEWS.get(book_id, []) for book_id in book_ids]  # no reviews -> empty list


@strawberry.type
class Book:
    id: int
    title: str

    @strawberry.field
    async def reviews(self, info: Info) -> list[str]:
        return await info.context["reviews"].load(self.id)


@strawberry.type
class Author:
    id: int

    @strawberry.field
    async def books(self, info: Info) -> list[Book]:
        rows = await info.context["books"].load(self.id)
        return [Book(id=book_id, title=title) for book_id, title in rows]


@strawberry.type
class Query:
    @strawberry.field
    def authors(self) -> list[Author]:
        reads.append("authors")
        return [Author(id=1), Author(id=2)]


async def main() -> None:
    context = {"books": DataLoader(load_books), "reviews": DataLoader(load_reviews)}
    result = await strawberry.Schema(Query).execute(
        "{ authors { books { title reviews } } }", context_value=context
    )
    assert result.errors is None
    print(reads)
    assert reads == ["authors", "books", "reviews"]
    assert result.data["authors"][0]["books"][1] == {"title": "Deyal", "reviews": []}


asyncio.run(main())
