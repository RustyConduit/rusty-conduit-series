# phase-0001 — Hide engine internals

- Status: ongoing
- Owner: planner
- Depends on: none
- Goal: Items that no app names, and that no remaining public signature needs, are no longer public.
- Done when: The engine suite passes, and a throwaway port of each app compiles without naming a hidden item.
- Pattern to follow: rusty-conduit-engine/src/router/mod.rs:36

## Context
- Design: `rusty-conduit-engine/docs/V1-API.md` section 1. A script counted 331 public module-level items, 117 of them named by no app.
- The engine's own `tests/` use only two of the 117: `routing::RoutingCounters` and `router::DEFAULT_RULE_LABEL`. Keep both public.
- Keep the extension points `RelayGuard`, `GuardVerdict`, and `BlockObserver` public.
- The CLIs re-export whole engine modules, so keep the module names even when their contents shrink.

## Scope
- In: rusty-conduit-engine/src/**, rusty-conduit-engine/tests/**
- Out: the four app repositories; any behavior change

## Sub-tasks
1. [todo] Make the unused items in `router` and `routing` `pub(crate)` — done when: `cargo test --all-features` passes in the engine
2. [todo] Do the same in `socks`, `mux`, `http`, and `upstream` — done when: `cargo test --all-features` passes in the engine
3. [todo] Do the same in `mitm`, `net`, `server`, `auth`, `logging`, `blocklist`, `import`, and `cli_support` — done when: `cargo test --all-features` passes in the engine
4. [todo] Replace `CaMaterial::key_pair` in the public API with `key_pkcs8_der()`, which returns self-wiping bytes — done when: a unit test shows that the returned DER loads again as the same key
5. [todo] Compile all four apps against the local engine in throwaway copies — done when: each app compiles, except for the planned `key_pair` call in the GUI

## Verify
```sh
cd rusty-conduit-engine && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo clippy --all-targets --no-default-features --locked -- -D warnings && cargo clippy --all-targets --all-features --locked -- -D warnings && cargo test --locked && cargo test --no-default-features --locked && cargo test --all-features --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --all-features --locked && python3 scripts/check-pure-rust-crypto.py
```

## Escalate when
- An item that looks unused is needed by an app through a re-export or a macro → keep it public and log it.

## Log
- created in the approved plan
- started

## Evidence
- none yet
