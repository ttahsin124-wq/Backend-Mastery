"""GraphQL with FastAPI: exact fields, N+1 solved by a DataLoader, and a depth limit.

Try it in the browser:  fastapi dev example.py   then open /graphql
"""

from typing import Annotated

import strawberry
from fastapi import FastAPI
from strawberry.dataloader import DataLoader
from strawberry.extensions import QueryDepthLimiter
from strawberry.fastapi import GraphQLRouter
from strawberry.types import Info

AUTHORS = {1: "Humayun Ahmed", 2: "Rokeya Hossain", 3: "Zafar Iqbal"}
BOOKS = {1: ["Nondito Noroke", "Himu"], 2: ["Sultana's Dream"], 3: ["Dipu Number Two"]}
database_reads: list[str] = []


async def load_books(author_ids: list[int]) -> list[list[str]]:
    """Gets ALL ids at once. The answers must be in the same order as the ids."""
    database_reads.append(f"SELECT ... WHERE author_id IN {tuple(author_ids)}")
    return [BOOKS.get(author_id, []) for author_id in author_ids]


@strawberry.type
class Author:
    id: int
    name: str

    @strawberry.field
    async def books(self, info: Info) -> list["Book"]:
        titles = await info.context["books"].load(self.id)
        return [Book(title=title, author_id=self.id) for title in titles]


@strawberry.type
class Book:
    title: str
    author_id: strawberry.Private[int]  # exists in Python, invisible for clients

    @strawberry.field
    def author(self) -> Author:
        return Author(id=self.author_id, name=AUTHORS[self.author_id])


@strawberry.type
class Query:
    @strawberry.field
    def authors(
        self, first: Annotated[int, strawberry.argument(description="At most 100")] = 20
    ) -> list[Author]:
        database_reads.append("SELECT ... FROM authors")
        limit = max(0, min(first, 100))
        return [Author(id=key, name=name) for key, name in list(AUTHORS.items())[:limit]]


@strawberry.type
class Mutation:
    @strawberry.mutation
    def add_author(self, name: str) -> Author:
        new_id = max(AUTHORS) + 1
        AUTHORS[new_id] = name
        return Author(id=new_id, name=name)


def new_context() -> dict:
    # A NEW loader for each request. It also caches, so sharing one would mix users.
    return {"books": DataLoader(load_fn=load_books)}


schema = strawberry.Schema(
    query=Query, mutation=Mutation, extensions=[lambda: QueryDepthLimiter(max_depth=4)]
)
app = FastAPI()
app.include_router(GraphQLRouter(schema, context_getter=new_context), prefix="/graphql")


if __name__ == "__main__":
    from fastapi.testclient import TestClient

    client = TestClient(app)

    def ask(query: str, **variables: object) -> dict:
        return client.post("/graphql", json={"query": query, "variables": variables}).json()

    print(ask("{ authors(first: 1) { name } }"))  # only the name, nothing else

    database_reads.clear()
    answer = ask("{ authors { name books { title } } }")
    print("reads for 3 authors with books:", database_reads)
    assert len(database_reads) == 2  # without the loader: 1 + 3
    assert answer["data"]["authors"][0]["books"][1] == {"title": "Himu"}

    evil = "{ authors { books { author { books { author { books { title } } } } } } }"
    refused = ask(evil)
    print("too deep:", refused["errors"][0]["message"])
    assert "data" not in refused or refused["data"] is None

    added = ask("mutation($n: String!) { addAuthor(name: $n) { id } }", n="Selina Hossain")
    assert added["data"]["addAuthor"]["id"] == 4
