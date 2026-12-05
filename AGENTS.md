# Agent instructions

## Merging and releases — 2026-12-04, 2026-12-05

Brett authorizes agents to create and merge pull requests in this repository without asking him first.

Repository safeguards for using that authorization:

- Open a pull request on first push so CI runs. Merge only when CI passes on the head, pinned to the head SHA, without an administrative override.
- Changes to skill behaviour, adapters or code get a review from a model family other than the author's before merge. Documentation and version-pin changes need only CI.
- Brett authorizes agents to create release tags (2026-12-05); he does not tag. Tag only a commit on `main` whose CI passed, after every change since the previous tag merged under these rules, with a version number that matches the changes and release notes that list them.
- Never add an agent or model attribution trailer to a commit. Never mention a person, or request a person's or a team's review.
