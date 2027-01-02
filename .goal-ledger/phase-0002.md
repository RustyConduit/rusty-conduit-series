# phase-0002 — Self-wiping Secret type

- Status: done
- Owner: planner
- Depends on: phase-0001
- Goal: Every public password and passphrase field uses one `Secret` type.
- Done when: No public field holds a password or passphrase as a plain `String`, and config files parse and serialize exactly as before.
- Pattern to follow: rusty-conduit-engine/src/auth.rs (InboundAuth: wiped, redacted, constant-time)

## Context
- Design section 3 lists the fields: `MitmOptions`, `ProfileConfig`, `FileMitmConfig`, `MitmCliValues`, `MitmSettings`, `FileAuthConfig`, `AuthCliValues`.
- `Secret` is wiped on drop, redacted in `Debug`, compared in constant time, and read and written by serde as a plain string.
- `shared_cli_flags!` expands in the CLIs against their own clap, so the flag fields stay `Option<String>` unless clap can parse into `Secret` without a new engine dependency.

## Scope
- In: rusty-conduit-engine/src/**, rusty-conduit-engine/tests/**
- Out: the four app repositories; file formats and flag names

## Sub-tasks
1. [done] Add `Secret` with unit tests for redaction, equality, and serde — done when: its unit tests pass
2. [done] Use it in `MitmOptions` and `ProfileConfig` — done when: `cargo test --all-features` passes in the engine
3. [done] Use it in the `cli_support::file` types and remove `Debug` code that only hid those fields — done when: the existing redaction tests still pass
4. [done] Add a round-trip test for a config that holds each secret — done when: the serialized text equals the text from before the change

## Verify
```sh
cd rusty-conduit-engine && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo clippy --all-targets --no-default-features --locked -- -D warnings && cargo clippy --all-targets --all-features --locked -- -D warnings && cargo test --locked && cargo test --no-default-features --locked && cargo test --all-features --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --all-features --locked && python3 scripts/check-pure-rust-crypto.py
```

## Escalate when
- Serialized output would change → stop, set Status: needs-human — reason: the exact difference.

## Log
- created in the approved plan
- started
- sub-task 1: src/secret.rs added with unit tests and a doctest
- sub-task 2: MitmOptions, ProfileConfig, InboundAuth::new, both dialers use Secret
- sub-task 3: file, CLI-value, settings and flag types use Secret; hand-written Debug code removed; clap parses flags into Secret through From<&str>, no new dependency
- sub-task 4: profile_password_stays_a_plain_string added
- done

## Evidence
- secret unit tests pass (redaction, equality, serde)
- cargo test --all-features: 409 passed
- existing redaction tests pass
- the same test passes on the phase-1 code and on the new code
- engine-verify.sh exit 0: 409 all-features, 315 no-default, 330 default; clippy, rustdoc, crypto check clean
