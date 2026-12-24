"""A tiny database with a write-ahead log and MVCC snapshots."""

import json
import os
import tempfile
import zlib
from pathlib import Path


class TinyDatabase:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.versions: dict[str, list[tuple[int, str | None]]] = {}  # key -> [(tx, value)]
        self.last_tx = 0
        self._recover()
        self.log = path.open("ab")

    def _recover(self) -> None:
        """After a restart, replay the log. Stop at the first broken line."""
        if not self.path.exists():
            return
        good = 0
        with self.path.open("rb") as file:
            for line in file:
                checksum, _, body = line.rstrip(b"\n").partition(b" ")
                if not line.endswith(b"\n") or checksum != b"%08x" % zlib.crc32(body):
                    print("   recovery: the last write was incomplete, ignored")
                    break
                self._apply(*json.loads(body))
                good += len(line)
        os.truncate(self.path, good)

    def _apply(self, tx: int, changes: dict[str, str | None]) -> None:
        for key, value in changes.items():
            self.versions.setdefault(key, []).append((tx, value))
        self.last_tx = tx

    def commit(self, changes: dict[str, str | None]) -> None:
        tx = self.last_tx + 1
        body = json.dumps([tx, changes]).encode()
        self.log.write(b"%08x %s\n" % (zlib.crc32(body), body))  # 1. the log first
        self.log.flush()
        os.fsync(self.log.fileno())  # 2. now it survives a power failure
        self._apply(tx, changes)  # 3. then the real data

    def get(self, key: str, snapshot: int | None = None) -> str | None:
        """Reads the newest version that this snapshot is allowed to see."""
        limit = self.last_tx if snapshot is None else snapshot
        visible = [value for tx, value in self.versions.get(key, []) if tx <= limit]
        return visible[-1] if visible else None

    def vacuum(self, oldest_snapshot: int) -> int:
        """Removes versions that nobody can see any more."""
        removed = 0
        for key, history in self.versions.items():
            old = [entry for entry in history if entry[0] <= oldest_snapshot]
            new = [entry for entry in history if entry[0] > oldest_snapshot]
            self.versions[key] = old[-1:] + new
            removed += max(len(old) - 1, 0)
        return removed


path = Path(tempfile.mkdtemp()) / "data.log"
db = TinyDatabase(path)
db.commit({"rahim": "500", "karim": "100"})

report_snapshot = db.last_tx  # a long report starts now
db.commit({"rahim": "0", "karim": "600"})  # meanwhile money moves
print("report sees:", db.get("rahim", report_snapshot), db.get("karim", report_snapshot))
print("others see: ", db.get("rahim"), db.get("karim"))
assert db.get("rahim", report_snapshot) == "500" and db.get("rahim") == "0"

assert db.vacuum(oldest_snapshot=report_snapshot) == 0  # the open report blocks the cleaning
assert db.vacuum(oldest_snapshot=db.last_tx) == 2
print("vacuum works only after the report has finished")
db.log.close()

with path.open("ab") as file:  # the power fails in the middle of a write
    file.write(b'deadbeef [3, {"rahim": "99')
db = TinyDatabase(path)
print("after the crash:", db.get("rahim"), db.get("karim"))
assert db.get("rahim") == "0" and db.get("karim") == "600"
db.commit({"nadia": "50"})
db.log.close()
db = TinyDatabase(path)
assert db.get("nadia") == "50"
db.log.close()
