"""Lesson 47: compaction keeps only the newest value of each key."""

import json
import os
import tempfile
from pathlib import Path


def read_all(path: Path) -> dict[str, str]:
    data: dict[str, str | None] = {}
    for line in path.read_text().splitlines():
        key, value = json.loads(line)
        data[key] = value  # later lines win
    return {key: value for key, value in data.items() if value is not None}  # None = deleted


def append(path: Path, key: str, value: str | None) -> None:
    with path.open("a") as file:
        file.write(json.dumps([key, value]) + "\n")


def compact(path: Path) -> None:
    newest = read_all(path)
    temporary = path.with_suffix(".compact")
    with temporary.open("w") as file:
        for key, value in newest.items():
            file.write(json.dumps([key, value]) + "\n")
        file.flush()
        os.fsync(file.fileno())
    # Until this line the old log is untouched. A crash before it loses nothing.
    temporary.replace(path)
    # A real database keeps accepting writes meanwhile, in a second log.


path = Path(tempfile.mkdtemp()) / "data.log"
for number in range(1000):
    append(path, "counter", str(number))
append(path, "tea", "20")
append(path, "old", "x")
append(path, "old", None)

before, size_before = read_all(path), path.stat().st_size
compact(path)
print(f"{size_before} bytes -> {path.stat().st_size} bytes, same data: {read_all(path)}")
assert read_all(path) == before == {"counter": "999", "tea": "20"}
assert path.stat().st_size < size_before / 100
