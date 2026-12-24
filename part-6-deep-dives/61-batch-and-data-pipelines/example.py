"""Import a large CSV with flat memory and a useful report, then stream an export."""

import csv
import io
import sqlite3
import tempfile
import tracemalloc
from collections.abc import Iterable, Iterator
from itertools import islice
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field, ValidationError

db = sqlite3.connect(":memory:", check_same_thread=False)
db.execute("CREATE TABLE products (sku TEXT PRIMARY KEY, name TEXT, price INTEGER)")


class Row(BaseModel):
    sku: str = Field(pattern=r"^[A-Z]\d+$")
    name: str = Field(min_length=1, max_length=100)
    price: int = Field(gt=0)


def valid_rows(lines: Iterable[str], errors: list[str]) -> Iterator[tuple]:
    reader = csv.DictReader(lines)
    for row in reader:
        try:
            item = Row.model_validate(row)
            yield item.sku, item.name, item.price
        except ValidationError as error:
            if len(errors) < 100:  # a completely wrong file must not fill the memory
                first = error.errors()[0]
                errors.append(f"line {reader.line_num}: {first['loc'][0]}: {first['msg']}")


def import_file(path: Path) -> tuple[int, list[str]]:
    errors: list[str] = []
    count = 0
    with path.open(encoding="utf-8-sig", newline="") as file:  # utf-8-sig removes Excel's BOM
        rows = valid_rows(file, errors)
        while batch := list(islice(rows, 1000)):  # Python 3.12+ also has itertools.batched
            with db:  # one transaction for each batch
                db.executemany(
                    """INSERT INTO products VALUES (?, ?, ?)
                       ON CONFLICT (sku) DO UPDATE SET name = excluded.name, price = excluded.price""",
                    batch,
                )
            count += len(batch)
    return count, errors


def write_file(path: Path, rows: int) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["sku", "name", "price"])
        writer.writerows([f"S{n}", f"Product, number {n}", n] for n in range(1, rows + 1))


folder = Path(tempfile.mkdtemp())
small = folder / "small.csv"
small.write_text('sku,name,price\nA1,Tea,2000\nA2,"Rice, long",-5\nwrong,Oil,100\nA4,Salt,50\n')
count, errors = import_file(small)
print(f"{count} imported, problems:", *errors, sep="\n   ")
assert count == 2 and errors[0].startswith("line 3: price")

import_file(small)  # the same file again changes nothing
assert db.execute("SELECT count(*) FROM products").fetchone()[0] == 2


def peak_memory(rows: int) -> float:
    path = folder / f"{rows}.csv"
    write_file(path, rows)
    tracemalloc.start()
    imported, _errors = import_file(path)
    peak = tracemalloc.get_traced_memory()[1] / 1e6
    tracemalloc.stop()
    assert imported == rows
    return peak


ten, hundred = peak_memory(10_000), peak_memory(100_000)
print(f"memory of Python: 10,000 rows {ten:.1f} MB, 100,000 rows {hundred:.1f} MB")
assert hundred < ten * 2

# ---------- export ----------
app = FastAPI()


def safe_cell(value: object) -> object:
    """Excel would run a text that begins like this as a formula."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


def export_lines() -> Iterator[str]:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    last = ""
    writer.writerow(["sku", "name", "price"])
    while True:
        query = "SELECT sku, name, price FROM products WHERE sku > ? ORDER BY sku LIMIT 1000"
        rows = db.execute(query, (last,)).fetchall()
        writer.writerows([safe_cell(cell) for cell in row] for row in rows)
        yield buffer.getvalue()
        buffer.seek(0)
        buffer.truncate()
        if not rows:
            return
        last = rows[-1][0]


@app.get("/products.csv")
def export() -> StreamingResponse:
    headers = {"Content-Disposition": 'attachment; filename="products.csv"'}
    return StreamingResponse(export_lines(), media_type="text/csv", headers=headers)


db.execute("INSERT INTO products VALUES ('A0', '=HYPERLINK(\"http://evil\")', 1)")
with TestClient(app).stream("GET", "/products.csv") as response:
    lines = list(islice(response.iter_lines(), 3))
print("export:", lines)
assert "'=HYPERLINK" in lines[1]
db.close()
