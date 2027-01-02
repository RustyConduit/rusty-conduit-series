# phase-0005 — Versioning promise and CI gate

- Status: done
- Owner: planner
- Depends on: phase-0004
- Goal: The promise is written down and CI enforces it.
- Done when: README has a Versioning section, `rust-version` is declared, CI runs `cargo semver-checks`, and every breaking change has a ledger entry.
- Pattern to follow: rusty-conduit-engine/.github/workflows/ci.yml (audit job: tool pinned by SHA-256)

## Context
- Design section 5 holds the text and the table of change kinds. Decision 3: `rust-version` is the current stable, 1.100.
- Compared with v0.11.0 the check must fail, because this release breaks the API on purpose. It becomes a gate once `v1.0.0-rc.1` exists as the baseline.

## Scope
- In: rusty-conduit-engine/{README.md,DOX.md,Cargo.toml,Cargo.lock}, rusty-conduit-engine/docs/**, rusty-conduit-engine/scripts/check-semver.sh, rusty-conduit-engine/.github/workflows/{ci.yml,release.yml}
- Out: cli-ci.yml and cli-release.yml

## Sub-tasks
1. [done] Add the README section and declare `rust-version` — done when: the section covers every row of the design table
2. [done] Add a pinned `cargo semver-checks` job that compares with the latest 1.x tag and passes when there is none — done when: actionlint passes, and the job script works locally for both cases
3. [done] Write divergence-ledger entries for phases 1 to 4 and update DOX — done when: every break that `cargo semver-checks` reports against v0.11.0 is covered by an entry
4. [done] Set the version to `1.0.0-rc.1` — done when: `cargo metadata` reports 1.0.0-rc.1

## Verify
```sh
cd rusty-conduit-engine && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo clippy --all-targets --no-default-features --locked -- -D warnings && cargo clippy --all-targets --all-features --locked -- -D warnings && cargo test --locked && cargo test --no-default-features --locked && cargo test --all-features --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --all-features --locked && python3 scripts/check-pure-rust-crypto.py
```

## Escalate when
- `cargo semver-checks` reports a break that no phase planned → fix it or log why it is right.

## Log
- created in the approved plan
- started
- sub-task 1: README Versioning section; rust-version = 1.100
- sub-task 2: semver CI job: cargo-semver-checks 0.52.0 pinned by SHA-256, toolchain pinned to the minimum Rust version because the tool reads rustdoc JSON; logic in scripts/check-semver.sh
- sub-task 3: M-53 to M-56 written; DOX, ARCHITECTURE, DEVELOPMENT, TODO updated
- sub-task 4: scope widened by the planner to release.yml: without --prerelease, v1.0.0-rc.1 would have become the Latest release
- done

## Evidence
- all six rows of the design table are in the README; cargo metadata reports rust_version 1.100
- scratch clone: no 1.x tag exit 0, added function exit 0, renamed method exit 100, v1.0.0 preferred over v1.0.0-rc.1; actionlint reports only the known ubuntu-26.04 labels
- check against v0.11.0: 11 failed lints, all removals, non_exhaustive markings or the WARN level, each covered by an entry
- cargo metadata reports 1.0.0-rc.1
- engine-verify.sh exit 0: 414 all-features, 320 no-default, 335 default
