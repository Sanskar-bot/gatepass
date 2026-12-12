# Working rules for AI agents in this repo

This repo is my submission for the Incubyte TDD kata. I use AI agents to help.
These rules apply to every session.

## Who writes what
- I write every business-rule test myself. The agent reviews it and suggests
  missing edge cases as plain sentences, not code.
- The agent writes a test only when I say exactly "write this test for me".
  The commit body then says so.
- The agent may write production code for a GREEN step, the smallest change
  that passes the current test, and explains it in two lines.

## Red, Green, Refactor
- RED: one new test. Run pytest. It must fail on an assertion
  (AssertionError or "DID NOT RAISE"). An ImportError, NameError,
  AttributeError or TypeError is not red: add the smallest stub
  (empty class, or method returning None) and run again.
  Commit with `test:`.
- GREEN: smallest code that passes. Run pytest and ruff; everything green.
  Commit with `feat:`.
- REFACTOR: only with all tests green. Commit with `refactor:`.
- If a new test passes before any code change, stop and tell me.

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

## Test types
- Type A (business rules, auth rules, the concurrency test): I write the test.
  The agent announces the rule, waits, reviews my test, and suggests missing
  edge cases in words. Body example: "Wrote the test myself. Antigravity
  suggested the case-insensitive code check. Fails with: DID NOT RAISE ...".
- Type B (database plumbing, HTTP wiring, response shapes): the agent drafts
  the test and shows it to me before running it. I read it, change it if
  needed, and reply "approved". Then the normal red step runs. Body example:
  "Test drafted by Antigravity; I reviewed and approved it. Fails with: ...".
- For every Type B endpoint group, I also write at least one failure-case test
  myself (for example a 401, 403 or 409).
- Both types: RED must fail on an assertion. For HTTP tests, an unexpected
  status code (for example assert 404 == 201) counts as an assertion failure.
