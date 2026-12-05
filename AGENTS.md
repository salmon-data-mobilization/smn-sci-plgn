# Agent instructions

## Merging — 2026-12-04

Brett authorizes agents to create and merge pull requests in this repository without asking him first.

Repository safeguards for using that authorization:

- Open a pull request on first push so CI runs. Merge only when CI passes on the head, pinned to the head SHA, without an administrative override.
- Changes to skill behaviour, adapters or code get a review from a model family other than the author's before merge. Documentation and version-pin changes need only CI.
- A release tag needs Brett's explicit approval. This authority does not cover creating or pushing a release tag, or merging a pull request that would trigger one, without that approval.
- Never add an agent or model attribution trailer to a commit. Never mention a person, or request a person's or a team's review.
