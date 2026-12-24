"""Look at your own process the way Linux sees it."""

import multiprocessing
import os
import resource
import tempfile
import threading
import tracemalloc
from pathlib import Path

numbers = []


def add_number() -> None:
    numbers.append(1)


def save_safely(path: Path, text: str) -> None:
    """Readers see the old file or the new one, never half of it."""
    temporary = path.with_suffix(".tmp")
    with temporary.open("w") as file:
        file.write(text)
        file.flush()  # Python's buffer -> Linux
        os.fsync(file.fileno())  # Linux's memory -> the disk
    temporary.replace(path)  # atomic
    # Databases also fsync the FOLDER, so that the new name survives a power failure.


if __name__ == "__main__":
    # ---------- threads share memory, processes don't ----------
    thread = threading.Thread(target=add_number)
    thread.start()
    thread.join()
    after_thread = len(numbers)
    process = multiprocessing.Process(target=add_number)
    process.start()
    process.join()
    print(f"after a thread: {after_thread} item, after a process: still {len(numbers)}")
    assert after_thread == 1 and len(numbers) == 1

    # ---------- file descriptors ----------
    soft_limit, _hard_limit = resource.getrlimit(resource.RLIMIT_NOFILE)
    first, second = open(os.devnull), open(os.devnull)
    print("descriptors:", first.fileno(), second.fileno(), "| limit:", soft_limit)
    first.close()
    third = open(os.devnull)  # the freed number is used again
    assert third.fileno() < second.fileno()
    second.close()
    third.close()

    # ---------- replace a file safely ----------
    path = Path(tempfile.mkdtemp()) / "settings.json"
    save_safely(path, '{"version": 1}')
    save_safely(path, '{"version": 2}')
    assert path.read_text() == '{"version": 2}'

    # ---------- find a memory leak ----------
    forgotten: dict[int, bytes] = {}  # a "cache" that nobody ever empties

    def handle_request(number: int) -> None:
        forgotten[number] = os.urandom(10_000)

    tracemalloc.start()
    before = tracemalloc.take_snapshot()
    for number in range(500):
        handle_request(number)
    biggest = tracemalloc.take_snapshot().compare_to(before, "lineno")[0]
    line = biggest.traceback[0].lineno
    print(f"grew by {biggest.size_diff / 1e6:.1f} MB because of line {line}:")
    print("  ", Path(__file__).read_text().splitlines()[line - 1].strip())
    assert "urandom" in Path(__file__).read_text().splitlines()[line - 1]
