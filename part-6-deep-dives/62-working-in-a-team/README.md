# 62 · Working in a team: reviews, commits, versions, documentation

> **In one minute:** Most of a backend engineer's work is reading, explaining and agreeing. Small pull requests, clear commits, kind reviews and short decision notes make you more valuable than one more framework.

<details><summary><b>বাংলায় সহজ করে</b></summary>

ভালো engineer শুধু ভালো code লেখে না, অন্যরা যেন সহজে বুঝতে পারে সেটাও দেখে। ছয় মাস পরে সেই "অন্য মানুষ" তুমি নিজেই।

**ছোট pull request:** ৫০ পাতার বই কেউ মন দিয়ে পড়ে না, ২ পাতা পড়ে।

**Code review** এ মানুষকে নয়, code কে নিয়ে কথা বলো। "তুমি ভুল করেছ" না বলে "এখানে list খালি থাকলে কী হবে?" জিজ্ঞেস করো।

**ADR** হলো ডায়েরি: কেন এই সিদ্ধান্ত নিয়েছিলাম। পরে কেউ জিজ্ঞেস করলে মনে করতে হবে না।
</details>

## Pull requests

- **One purpose.** Under about 300 changed lines. Move code in one PR, change behaviour in another.
- The description says: **what, why, how it was tested, what's risky**
- Read your own diff first. You'll find half of the problems.

## Reviewing

Look in this order: does it do the right thing? → is it safe (permission, data loss, races)? → what if it fails? → tests → readability → style (leave that to `ruff`).

| Instead of | Write |
|---|---|
| "Wrong." | "If `items` is empty, this divides by zero. Can we return early?" |
| "Why didn't you…?" | "What do you think about…?" |
| 20 small remarks | Mark them as `nit:` (optional) |

Say what is good, too. Answer within a day. As the author: thank people, don't defend; a question means the code wasn't clear.

## Commits and versions

**Conventional commits:** `feat: add refunds`, `fix: reject expired tokens`, `docs:`, `refactor:`, `test:`, `chore:`; `feat!:` for a breaking change. Tools can write the changelog from them.

**Semantic versioning** `MAJOR.MINOR.PATCH`: breaking · new and compatible · fix.

**Branches:** *trunk-based* (small branches, merged within a day or two, unfinished work behind feature flags) works well for most teams. *Git flow* suits software with several supported versions.

Useful Git: `git rebase main` (put your commits on top; not on shared branches) · `git bisect` (finds the commit that broke something) · `git blame` · `git cherry-pick` · `git reflog` (rescues "lost" commits)

## Automatic checks before the commit

[`pre-commit-config.yaml`](pre-commit-config.yaml): formatting, mistakes, and **secrets**. Copy it to your project as `.pre-commit-config.yaml`, then run `pip install pre-commit && pre-commit install`.

## Writing

| Document | Answers |
|---|---|
| **README** | What is it, and how do I start it in five minutes? |
| **ADR** | Why did we decide this? |
| **Design doc / RFC** | How will we build it? What else did we consider? (before coding) |
| **Runbook** | What do I do when it breaks? |
| **Changelog** | What's new for users? |

Comments explain **why**, not what. `# the bank counts from 1` is useful; `# add 1` isn't.

## Old code (legacy)

It earns the money, so respect it. Before changing: write **characterisation tests** that fix today's behaviour, even the strange parts. Then small steps.

**Strangler fig:** put a proxy in front of the old system and move one route after another to the new one. A complete rewrite "in six months" usually fails.

**Technical debt** is fine when it's on purpose and written down. Pay the part that slows you down every week.

## Estimating and asking

- Give a range: "two to four days; the unknown part is the bank's API"
- Say early that you're late
- Stuck for more than about an hour? Ask, and say what you've tried: *goal → what I did → what happened → what I expect*

## Open source

Begin with documentation and small bugs marked `good first issue`. Read `CONTRIBUTING`. Ask before large changes. Check the **licence** before you use code: MIT and Apache are easy; the GPL and AGPL have conditions; no licence means you may *not* simply copy it.

## Exercise

Take one of your projects: write an ADR for its database, open a pull request to yourself with a proper description, and review it the next day as if a stranger had written it.

Tried it yourself? → [Solution](../../solutions/README.md#lesson-62)

## Check yourself

1. Why is a PR with 2,000 lines often approved faster than one with 200?
2. The version goes from 2.4.1 to 3.0.0. What does that tell the users?

<details><summary>Answers</summary>

1. Nobody really reads it. That isn't a good sign.
2. Something incompatible changed. Read the changelog before updating.
</details>

**Next:** [63 · Frameworks and languages](../63-frameworks-and-languages/README.md)
