# Working rules for AI agents in this repo

This repo is my submission for the Incubyte TDD kata. I use AI agents to help.
These rules apply to every session.

## Who writes what (from the booking rule 1 green step onwards)
- Claude (Opus 5.5, Anthropic), running in the Antigravity IDE, writes tests
  and code on its own, test-first, from the kata rules. Every commit body says
  what the agent wrote.
- I review the work at milestones and steer design decisions.
- Earlier commits say who wrote what at the time; history is never rewritten.

## Red, Green, Refactor
- RED: one new test. Run pytest. It must fail on an assertion
  (AssertionError or "DID NOT RAISE"). An ImportError, NameError or
  AttributeError is not red: add the smallest stub (empty class, or method
  returning None) and run again. A TypeError raised inside the code under
  test by bad input is a fair red, because it shows the bug.
  Commit with `test:`.
- GREEN: smallest code that passes. Run pytest and ruff; everything green.
  Commit with `feat:`.
- REFACTOR: only with all tests green. Commit with `refactor:`.
- A boundary test that passes straight away is committed as `test:` with
  "passes already; locks in the rule" in the body.

## Commits
- Commit straight after the pytest run that proves the state. One step per commit.
- Never prepare code for a later step in advance.
- Never fake time: no sleep, no date env vars, no --date, no amend, no rebase,
  no reset --hard, no force push.
- Stage files by name. Never `git add .` or `git add -A`.
- Message: `<type>: <subject>` (lowercase, imperative, 60 chars max), then a
  body, then the trailer, as three paragraphs.
- The body says honestly who did what, for example:
  "Wrote the test myself. Antigravity suggested the True case.
  Fails with: DID NOT RAISE InvalidTicketCount."
  RED bodies always include the failure line from pytest.
- Trailer on every commit where an agent wrote, reviewed or suggested anything:
  `Co-authored-by: Antigravity <AI@users.noreply.github.com>`
- Never touch the prompts/ folder.

## Code style
- Plain, specific names. Comments explain why, never what.
- One-line docstrings on public service methods.
- No emoji. No filler words such as robust, seamless, leverage, utilize,
  comprehensive, delve, streamline.

## Before every commit, check and print
1. Is this exactly one step?
2. Did I just run pytest, and does it show the state this commit claims?
3. For RED: does it fail on an assertion?
4. Does the body say honestly who wrote the test and the code?
