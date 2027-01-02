# phase-0006 — Port the four apps

- Status: done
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
1. [done] Port `rusty-conduit`, and log unverified TLS with `Logger::warn` — done when: its CI commands pass against the local engine
2. [done] Port `rusty-conduit-switch` the same way — done when: its CI commands pass against the local engine
3. [done] Port `rusty-conduit-ssh` the same way — done when: its CI commands pass against the local engine
4. [done] Port the GUI, including the `WARN` choice in its log-level list — done when: its CI commands pass against the local engine
5. [done] Document `WARN` in the three CLI guides — done when: each guide's log-level row lists it
6. [done] Compare `--help`, `validate`, and `test-route` output with the released binaries — done when: only the `WARN` help text and the new warning level differ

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
- sub-task 1: ported; warnings logged at WARN without the text prefix, validate keeps it
- sub-task 2: ported the same way, hot-reload warnings included; unknown engine routing errors map to ConfigError::OtherRouting
- sub-task 3: ported; SSH setup warnings also at WARN. Its Config keeps a hand-written Debug, because that also hides ssh_extra_args: the first draft derived it, and the existing test caught it
- sub-task 4: ported; WARN in the log-level list, dist rebuilt; access records of an unknown kind are skipped
- sub-task 5: guides list WARN and say the warnings are hidden at --log-level ERROR
- sub-task 6: 89 commands compared with the released v2.8.0/v2.9.0/v2.8.0 binaries
- done

## Evidence
- fmt, clippy, doc exit 0; 131 tests passed on engine 1.0.0-rc.1
- fmt, clippy, doc exit 0; 207 tests passed on engine 1.0.0-rc.1
- fmt, clippy, doc exit 0; 324 tests passed on engine 1.0.0-rc.1
- clippy, doc, tray check exit 0; 830 Rust and 156 frontend tests passed; IPC fixtures, release config and crypto checks ok
- all three log-level rows list WARN
- only the WARN help and error text, the level and prefix of warning lines, and the -dev version suffix differ
- all four suites exit 0 with cargo tree showing engine 1.0.0-rc.1
