# phase-0005 — Versioning promise and CI gate

- Status: ongoing
- Owner: planner
- Depends on: phase-0004
- Goal: The promise is written down and CI enforces it.
- Done when: README has a Versioning section, `rust-version` is declared, CI runs `cargo semver-checks`, and every breaking change has a ledger entry.
- Pattern to follow: rusty-conduit-engine/.github/workflows/ci.yml (audit job: tool pinned by SHA-256)

## Context
- Design section 5 holds the text and the table of change kinds. Decision 3: `rust-version` is the current stable, 1.100.
- Compared with v0.11.0 the check must fail, because this release breaks the API on purpose. It becomes a gate once `v1.0.0-rc.1` exists as the baseline.

## Scope
- In: rusty-conduit-engine/{README.md,DOX.md,Cargo.toml,Cargo.lock}, rusty-conduit-engine/docs/**, rusty-conduit-engine/.github/workflows/ci.yml
- Out: cli-ci.yml and cli-release.yml

## Sub-tasks
1. [todo] Add the README section and declare `rust-version` — done when: the section covers every row of the design table
2. [todo] Add a pinned `cargo semver-checks` job that compares with the latest 1.x tag and passes when there is none — done when: actionlint passes, and the job script works locally for both cases
3. [todo] Write divergence-ledger entries for phases 1 to 4 and update DOX — done when: every break that `cargo semver-checks` reports against v0.11.0 is covered by an entry
4. [todo] Set the version to `1.0.0-rc.1` — done when: `cargo metadata` reports 1.0.0-rc.1

## Verify
```sh
cd rusty-conduit-engine && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo clippy --all-targets --no-default-features --locked -- -D warnings && cargo clippy --all-targets --all-features --locked -- -D warnings && cargo test --locked && cargo test --no-default-features --locked && cargo test --all-features --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --all-features --locked && python3 scripts/check-pure-rust-crypto.py
```

## Escalate when
- `cargo semver-checks` reports a break that no phase planned → fix it or log why it is right.

## Log
- created in the approved plan
- started

## Evidence
- none yet
