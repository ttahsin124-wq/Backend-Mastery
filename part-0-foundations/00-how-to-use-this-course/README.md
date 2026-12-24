# 00 · How to use this course

<details><summary><b>বাংলায় সহজ করে</b></summary>

প্রতিটি lesson শুধু পড়লে মনে থাকবে না। আগে পড়ো, তারপর `example.py` চালাও, তারপর ফাইল বন্ধ করে **নিজে আবার লেখো**। এই তৃতীয় ধাপটাই আসল শেখা। কিছু ভুলে গেলে ভয় নেই: শব্দের জন্য GLOSSARY, command এর জন্য CHEATSHEET, আর ধারণার জন্য lesson এর শুরুর ছোট box টা দেখো।
</details>

## Set up your computer

You need **Python 3.11 or newer** (FastAPI requires it), **Git**, and an editor such as VS Code.

```bash
git clone <your-repo-url>
cd backend-mastery

python -m venv .venv              # a private box for this project's packages
source .venv/bin/activate         # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Check that everything works:

```bash
python scripts/run_examples.py    # runs every lesson's example
pytest capstone                   # runs the final project's tests
```

You don't need a database server, Redis, Docker or any paid account to run the examples. Where a real service is needed later, the lesson says so.

## How to study one lesson

1. **Watch** the matching video (each lesson names it).
2. **Read** the lesson.
3. **Run** `example.py`. Then break it on purpose: change a value, delete a line, predict what happens, and run it again.
4. **Close the file and rebuild it from memory.** It will feel slow. This is the step that makes you learn.
5. **Do the exercise.** Try for at least 30 minutes before you open the [solution](../../solutions/README.md).
6. **Answer "Check yourself" out loud** before opening the answers.
7. Write two or three lines in `my-notes.md` in the same folder, in your own words, then commit.

## When you forget something

You will. Everybody does.

- Forgot a **word**? → [GLOSSARY.md](../../GLOSSARY.md)
- Forgot a **command or syntax**? → [CHEATSHEET.md](../../CHEATSHEET.md)
- Forgot an **idea**? → read only the "In one minute" box of that lesson.

Review a lesson after 1 day, 1 week and 1 month. Ten minutes each is enough.

## Three traps for beginners

- **Watching without typing.** After 35 hours of video you can feel fluent and still be unable to build a login page.
- **Learning ten tools at once.** Learn one of each: one language (Python), one framework (FastAPI), one database (PostgreSQL). The ideas move to other tools later.
- **Letting AI write your exercises.** Ask it to explain or review. Write the first version yourself, because you can't debug what you never understood.
