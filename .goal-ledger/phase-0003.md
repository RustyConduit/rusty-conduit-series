# phase-0003 — Constructors and non_exhaustive

- Status: done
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
1. [done] Add constructors or `Default` for the seven structs, and `RoutingState::with_router` — done when: each has a doc example or unit test
2. [done] Mark the error enums and the structs the engine returns — done when: `cargo test --all-features` passes in the engine
3. [done] Mark the config enums and config structs — done when: `cargo test --all-features` passes in the engine
4. [done] List every type left open on purpose, with the reason, in `docs/V1-API.md` — done when: a script finds no unmarked public type that is missing from the list

## Verify
```sh
cd rusty-conduit-engine && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo clippy --all-targets --no-default-features --locked -- -D warnings && cargo clippy --all-targets --all-features --locked -- -D warnings && cargo test --locked && cargo test --no-default-features --locked && cargo test --all-features --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --all-features --locked && python3 scripts/check-pure-rust-crypto.py
```

## Escalate when
- An app needs to build a type that has no sensible constructor → report the options.

## Log
- created in the approved plan
- started
- sub-task 1: constructors added, also for PassphraseError, RouteBlocked, AccessDenied, HostLevels (found while porting the app copies)
- sub-task 2: error enums and returned structs marked
- sub-task 3: config enums and structs marked; UpstreamTlsVerification kept closed so that no app can hide an unsafe mode behind a catch-all arm
- sub-task 4: closed types listed in docs/V1-API.md; Clippy exhaustive_enums/exhaustive_structs replace the one-off script and run in CI
- done

## Evidence
- tests/public_api.rs: 5 passed
- cargo test --all-features: 414 passed
- cargo test --all-features: 414 passed
- clippy -D warnings with both lints on: exit 0
- engine-verify.sh exit 0: 414 all-features, 320 no-default, 335 default
