# phase-0004 — WARN log level

- Status: done
- Owner: planner
- Depends on: phase-0003
- Goal: Warnings have their own level between ERROR and INFO.
- Done when: `WARN` parses, sorts between `ERROR` and `INFO`, and `Logger::warn` writes it.
- Pattern to follow: rusty-conduit-engine/src/logging.rs:50

## Context
- Decision 2. The apps log unverified TLS as `ERROR   WARN: ...` today. They switch to `Logger::warn` in phase-0006.
- At `--log-level ERROR` these warnings are then hidden again. They must show at `WARN` and at every more verbose level, including the default `INFO`.

## Scope
- In: rusty-conduit-engine/src/logging.rs, rusty-conduit-engine/src/cli_support/**, rusty-conduit-engine/tests/cli_flags.rs
- Out: access-log record formats

## Sub-tasks
1. [done] Add `LogLevel::Warn`, `Logger::warn`, and the macro arm if the crate's log macros need one — done when: the level-order and parsing tests cover `WARN`
2. [done] Add `WARN` to the `--log-level` help text and its contract test — done when: `cargo test --all-features --test cli_flags` passes

## Verify
```sh
cd rusty-conduit-engine && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo clippy --all-targets --no-default-features --locked -- -D warnings && cargo clippy --all-targets --all-features --locked -- -D warnings && cargo test --locked && cargo test --no-default-features --locked && cargo test --all-features --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --all-features --locked && python3 scripts/check-pure-rust-crypto.py
```

## Escalate when
- A consumer stores levels as numbers, so a new level would shift them → stop, set Status: needs-human — reason: the exact difference.

## Log
- created in the approved plan
- started
- sub-task 1: LogLevel::Warn and Logger::warn added; the log macros are crate-private and nothing in the engine logs a warning, so no macro was added; ALL constants became slices
- sub-task 2: WARN in the --log-level help
- done

## Evidence
- level order, parsing, filtering and line-shape tests cover WARN
- cli_flags contract tests pass
- engine-verify.sh exit 0: 414 all-features, 320 no-default, 335 default
