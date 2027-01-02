# phase-0006 — Port the four apps

- Status: ongoing
- Owner: planner
- Depends on: phase-0005
- Goal: All four apps build and pass on the new API.
- Done when: Each app passes its full suite against the local engine, and `cargo tree` shows engine 1.0.0-rc.1 in each run.
- Pattern to follow: the patch-and-update method in Context

## Context
- Use the local engine with `--config 'patch."https://github.com/RustyConduit/rusty-conduit-engine".rusty-conduit-engine.path="../rusty-conduit-engine"'` and run `cargo update -p rusty-conduit-engine` first. Otherwise the lockfile silently keeps the published engine. Restore `Cargo.lock` afterwards and never commit the patch.
- The GUI lists the log levels in `src-tauri/ui/src/lib/validate.ts:83`, and its `dist` is tracked: rebuild it.
- Do not run `cargo fmt` in the GUI repository.

## Scope
- In: rusty-conduit/**, rusty-conduit-ssh/**, rusty-conduit-switch/**, rusty-conduit-gui/**
- Out: engine code, except for a fix that a port proves necessary; app version bumps and pins

## Sub-tasks
1. [todo] Port `rusty-conduit`, and log unverified TLS with `Logger::warn` — done when: its CI commands pass against the local engine
2. [todo] Port `rusty-conduit-switch` the same way — done when: its CI commands pass against the local engine
3. [todo] Port `rusty-conduit-ssh` the same way — done when: its CI commands pass against the local engine
4. [todo] Port the GUI, including the `WARN` choice in its log-level list — done when: its CI commands pass against the local engine
5. [todo] Document `WARN` in the three CLI guides — done when: each guide's log-level row lists it
6. [todo] Compare `--help`, `validate`, and `test-route` output with the released binaries — done when: only the `WARN` help text and the new warning level differ

## Verify
```sh
P='patch."https://github.com/RustyConduit/rusty-conduit-engine".rusty-conduit-engine.path="../rusty-conduit-engine"'
for r in rusty-conduit rusty-conduit-switch rusty-conduit-ssh rusty-conduit-gui; do
  (cd $r && cp Cargo.lock /tmp/$r.lock && cargo update --config "$P" -p rusty-conduit-engine \
    && cargo tree --config "$P" --workspace -i rusty-conduit-engine | head -1 | grep -q 1.0.0-rc.1 \
    && cargo clippy --config "$P" --workspace --all-targets -- -D warnings && cargo test --config "$P" --workspace; \
    s=$?; cp /tmp/$r.lock Cargo.lock; exit $s) || exit 1
done
```

## Escalate when
- An app needs something that phase-0001 hid → make it public again in the engine and log it.

## Log
- created in the approved plan
- started

## Evidence
- none yet
