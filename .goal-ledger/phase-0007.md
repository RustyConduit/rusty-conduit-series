# phase-0007 — Release candidate readiness

- Status: done
- Owner: planner
- Depends on: phase-0006
- Goal: Everything is ready for the owner to publish v1.0.0-rc.1.
- Done when: Engine and app suites pass from a clean checkout, and the release notes are drafted.
- Pattern to follow: the annotated message of engine tag v0.11.0

## Context
- Publishing is not part of this goal: the owner approves the push, pull requests, and tag separately.
- The app pins move to the tag only after it exists. v1.0.0 final follows after the owner has used the apps on the candidate.

- Publish order. Every step needs the owner's OK:
  1. Push the engine branch, open its pull request, and wait for CI. The new `semver` job runs here for the first time.
  2. Merge it, then tag `v1.0.0-rc.1` with the notes below. The release becomes a prerelease.
  3. In each app, move the pin (code, lockfile, docs, comments) to `v1.0.0-rc.1` and the three CLI workflow pins to the merge commit, set the version to the next minor with `-rc.1` (`rusty-conduit` and `-switch` 2.9.0-rc.1, `-ssh` 2.10.0-rc.1, GUI 1.9.0-rc.1), then pull request, CI, merge, and tag. All four publish as prereleases: "Latest" and the `:2` images stay as they are. The GUI release starts as a draft.
  4. Push and merge the workspace branch.
- Trial plan. The owner uses the four `-rc.1` apps for a while. A bug that needs a breaking API change leads to `v1.0.0-rc.2`; any other fix goes straight in. If the trial is stable, tag engine `v1.0.0` from the same API, re-pin the apps, and release them without the suffix.
- Notes for the engine tag message:

```text
rusty-conduit-engine v1.0.0-rc.1

Trial of the stable v1.0 API. Breaking API changes, no change in proxy behavior. How to update your code: docs/MIGRATING-TO-1.0.md. Divergence ledger entries M-53 to M-57.

- Internals are private (M-53): modules and helpers that only the engine used are no longer public, and the items that apps use moved up one level, for example `http::client_config_with_roots` and `socks::WebGuard`. `CaMaterial::key_pkcs8_der` replaces `key_pair`.
- `Secret` (M-54): every public password and passphrase is wiped from memory when dropped, hidden in `Debug`, and readable only through `expose()`. Config files do not change.
- `#[non_exhaustive]` (M-55): new fields and variants are no longer breaking changes. Build types with their constructor or `Default`, and give a `match` a catch-all arm.
- Log level `WARN` (M-56), between `ERROR` and `INFO`.
- Security fix (M-57): a `password_env` value that is not valid Unicode no longer shows up in the error message.
- The README states what semantic versioning covers from v1.0.0 on, and CI checks it with `cargo semver-checks`. Minimum Rust version: 1.100.
```

- For the app notes: startup warnings about unverified TLS and exposed secrets are logged at `WARN`. They show by default, but `--log-level ERROR` now hides the TLS ones, which it did not before. The switch and GUI notes also list the M-57 fix.

## Scope
- In: docs/**, scripts/**, rusty-conduit-engine/docs/**, rusty-conduit-engine/{README.md,DOX.md}, rusty-conduit-engine/src/{routing.rs,cli_support/file.rs} (sub-task 4)
- Out: tags, pushes, releases

## Sub-tasks
1. [done] Draft the v1.0.0-rc.1 notes, with a migration list for each break — done when: every ledger entry of this goal appears in the notes
2. [done] Check the workspace docs for log levels and engine API names — done when: `python3 scripts/check-workspace.py` exits 0
3. [done] Write down the publish order and the trial plan in Handoff — done when: Handoff lists each step and who approves it
4. [done] Fix-up from the Gate D review: an invalid `password_env` value must not appear in the error (M-57) — done when: the new engine test and the switch binary show no value

## Verify
```sh
cd rusty-conduit-engine && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo clippy --all-targets --no-default-features --locked -- -D warnings && cargo clippy --all-targets --all-features --locked -- -D warnings && cargo test --locked && cargo test --no-default-features --locked && cargo test --all-features --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --all-features --locked && python3 scripts/check-pure-rust-crypto.py
cd .. && python3 scripts/check-workspace.py
```

## Escalate when
- Any suite fails from a clean checkout → stop, set Status: needs-human — reason: the exact difference.

## Log
- created in the approved plan
- started
- sub-task 1: notes drafted in Context; migration guide in rusty-conduit-engine/docs/MIGRATING-TO-1.0.md
- sub-task 2: workspace docs name no changed log level or API; scripts/check-workspace.py now reads prerelease pins
- sub-task 3: publish order and trial plan in Context, summarized in Handoff
- sub-task 4: found in the Gate D review: VarError quoted a password_env value that is not valid Unicode; also in the released switch v2.8.0
- done

## Evidence
- M-53 to M-57 all appear in the notes
- check-workspace.py exit 0; in a copy with moved pins it accepts v1.0.0-rc.1 and flags a doc that says v1.0.0
- each step is listed, and the owner approves every one
- engine test password_env_errors_never_show_the_value passes; switch binary prints 'environment variable RC_TEST_PW is not valid Unicode'
- engine suite exit 0 (415 / 321 / 336) and app suites exit 0 (131, 324, 207, 830) on the final commits; before the M-57 fix all five also passed from clean clones
