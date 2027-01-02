# phase-0001 — Hide engine internals

- Status: done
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
1. [done] Make the unused items in `router` and `routing` `pub(crate)` — done when: `cargo test --all-features` passes in the engine
2. [done] Do the same in `socks`, `mux`, `http`, and `upstream` — done when: `cargo test --all-features` passes in the engine
3. [done] Do the same in `mitm`, `net`, `server`, `auth`, `logging`, `blocklist`, `import`, and `cli_support` — done when: `cargo test --all-features` passes in the engine
4. [done] Replace `CaMaterial::key_pair` in the public API with `key_pkcs8_der()`, which returns self-wiping bytes — done when: a unit test shows that the returned DER loads again as the same key
5. [done] Compile all four apps against the local engine in throwaway copies — done when: each app compiles, except for the planned `key_pair` call in the GUI

## Verify
```sh
cd rusty-conduit-engine && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo clippy --all-targets --no-default-features --locked -- -D warnings && cargo clippy --all-targets --all-features --locked -- -D warnings && cargo test --locked && cargo test --no-default-features --locked && cargo test --all-features --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --all-features --locked && python3 scripts/check-pure-rust-crypto.py
```

## Escalate when
- An item that looks unused is needed by an app through a re-export or a macro → keep it public and log it.

## Log
- created in the approved plan
- started
- sub-task 1: closed router::condition and router::validate; Clock, ConditionError, and the time types re-exported from router
- sub-task 2: closed mux, the socks parsers, http internals, and the dialer submodules; WebGuard, MitmInterceptor, and client_config_with_roots re-exported from their parents
- sub-task 3: trimmed the rest; import::airswitch closed with parse_options re-exported; TrafficTracker stays public because -switch uses it; the unnameable_types lint now guards public signatures
- sub-task 4: added key_pkcs8_der, made key_pair crate-private
- sub-task 5: compiled throwaway copies; planned app edits: http::client_config_with_roots, socks::WebGuard, import::parse_options, key_pkcs8_der, and dropping the mux re-export
- done

## Evidence
- cargo test --all-features → 404 passed
- cargo test --all-features → 404 passed
- cargo clippy, three feature sets → no warnings
- exported_key_loads_again_as_the_same_key → ok
- cargo check --workspace --all-targets in all four copies → no errors
- engine verify script (fmt, 3 test runs, 3 clippy runs, rustdoc, crypto check) → exit 0
