"""Runs every lesson's example.py and tells you which ones work.

python scripts/run_examples.py           all of them
python scripts/run_examples.py 18 22     only lessons 18 and 22
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
wanted = sys.argv[1:]
failed = []

for example in sorted(ROOT.glob("part-*/*/example.py")):
    lesson = example.parent.name
    if wanted and lesson.split("-")[0] not in wanted:
        continue
    result = subprocess.run(
        [sys.executable, "-X", "utf8", str(example)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )
    print("OK    " if result.returncode == 0 else "FAILED", lesson)
    if result.returncode != 0:
        failed.append(lesson)
        print(result.stdout[-1000:], result.stderr[-2000:])

if failed:
    sys.exit(f"{len(failed)} example(s) failed: {', '.join(failed)}")
print("All examples work.")
