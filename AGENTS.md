# Agent instructions

## Merging — 2026-12-04

Brett authorizes agents to create and merge pull requests in this repository without asking him first.

- Open a pull request on first push so CI runs. Merge only when CI passes on the head, pinned to the head SHA, without an administrative override.
- Changes to skill behaviour, adapters or code get a review from a model family other than the author's before merge. Documentation and version-pin changes need only CI.
- Release tags need Brett.
- Never add an agent or model attribution trailer to a commit. Never mention a person or request a person's review.
