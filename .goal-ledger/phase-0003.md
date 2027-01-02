# phase-0003 — Constructors and non_exhaustive

- Status: ongoing
- Owner: planner
- Depends on: phase-0002
- Goal: Adding a field or variant is no longer a breaking change.
- Done when: Every remaining public enum and every public struct with public fields is `#[non_exhaustive]`, or is listed in `docs/V1-API.md` as deliberately closed.
- Pattern to follow: rusty-conduit-engine/src/server.rs (ServerOptions: non_exhaustive with Default)

## Context
- Design section 2, and decision 1: the config enums are marked too.
- The apps build these with struct literals today, so each needs a constructor first: `RoutingState`, `RoutingConfig`, `RuleConfig`, `SocksLogRecord`, `KeepaliveSettings`, `RouteRequest`, `ReverseForward`.

## Scope
- In: rusty-conduit-engine/src/**, rusty-conduit-engine/tests/**, rusty-conduit-engine/docs/V1-API.md
- Out: the four app repositories

## Sub-tasks
1. [todo] Add constructors or `Default` for the seven structs, and `RoutingState::with_router` — done when: each has a doc example or unit test
2. [todo] Mark the error enums and the structs the engine returns — done when: `cargo test --all-features` passes in the engine
3. [todo] Mark the config enums and config structs — done when: `cargo test --all-features` passes in the engine
4. [todo] List every type left open on purpose, with the reason, in `docs/V1-API.md` — done when: a script finds no unmarked public type that is missing from the list

## Verify
```sh
cd rusty-conduit-engine && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo clippy --all-targets --no-default-features --locked -- -D warnings && cargo clippy --all-targets --all-features --locked -- -D warnings && cargo test --locked && cargo test --no-default-features --locked && cargo test --all-features --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --all-features --locked && python3 scripts/check-pure-rust-crypto.py
```

## Escalate when
- An app needs to build a type that has no sensible constructor → report the options.

## Log
- created in the approved plan
- started

## Evidence
- none yet
