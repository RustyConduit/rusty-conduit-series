# phase-0007 — Release candidate readiness

- Status: ongoing
- Owner: planner
- Depends on: phase-0006
- Goal: Everything is ready for the owner to publish v1.0.0-rc.1.
- Done when: Engine and app suites pass from a clean checkout, and the release notes are drafted.
- Pattern to follow: the annotated message of engine tag v0.11.0

## Context
- Publishing is not part of this goal: the owner approves the push, pull requests, and tag separately.
- The app pins move to the tag only after it exists. v1.0.0 final follows after the owner has used the apps on the candidate.

## Scope
- In: docs/**, scripts/**, rusty-conduit-engine/docs/**
- Out: tags, pushes, releases

## Sub-tasks
1. [todo] Draft the v1.0.0-rc.1 notes, with a migration list for each break — done when: every ledger entry of this goal appears in the notes
2. [todo] Check the workspace docs for log levels and engine API names — done when: `python3 scripts/check-workspace.py` exits 0
3. [todo] Write down the publish order and the trial plan in Handoff — done when: Handoff lists each step and who approves it

## Verify
```sh
cd rusty-conduit-engine && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo clippy --all-targets --no-default-features --locked -- -D warnings && cargo clippy --all-targets --all-features --locked -- -D warnings && cargo test --locked && cargo test --no-default-features --locked && cargo test --all-features --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --all-features --locked && python3 scripts/check-pure-rust-crypto.py
cd .. && python3 scripts/check-workspace.py
```

## Escalate when
- Any suite fails from a clean checkout → stop, set Status: needs-human — reason: the exact difference.

## Log
- created in the approved plan
- started

## Evidence
- none yet
