# phase-0002 — Direct and Switch CLI wiring for v0.10.0, inbound auth, fail-closed blocklists, and warnings (F-01, F-02, F-03, F-23)

- Status: done
- Owner: executor
- Depends on: phase-0001
- Goal: Bump `rusty-conduit` (`v2.7.0`) and `rusty-conduit-switch` (`v2.7.0`) to `rusty-conduit-engine v0.10.0` and wire optional inbound auth, `--block-private`, runtime self-loop guards, startup fail-closed `--block-list` (with opt-in `--allow-missing-block-list`), and inline/`> 0o600` secret file warnings.
- Done when: Both CLIs pass `cargo fmt --check`, `clippy -D warnings`, `cargo test --locked`, `rustdoc -D warnings`, and `check-pure-rust-crypto.py` on their respective isolated goal branches with regression tests, updated `tests/cli_contract.rs`, and updated `DOX.md` / user docs.
- Pattern to follow: `rusty-conduit/src/config.rs` (`Config::notices`), `rusty-conduit/src/lib.rs` (`load_block_lists`, `build_engines_with`), `rusty-conduit-switch/src/lib.rs` (`tls_warnings`, `cmd_validate`), `rusty-conduit-switch/src/reload.rs` (`Reloader::prepare`, `pin_non_reloadable`).

## Context
- `rusty-conduit-engine v0.10.0` is published on `origin` at commit `e7d4070203dac4fc11b6cbf534b44b16267ecc62` (`tag = "v0.10.0"`).
- Both `rusty-conduit` and `rusty-conduit-switch` are separate nested Git repos. The planner has already created and checked out their isolated goal branches:
  - `rusty-conduit`: `goal/20270101-direct-medium-plus-security`
  - `rusty-conduit-switch`: `goal/20270101-switch-medium-plus-security`
  Commit changes in each repo on its checked-out goal branch (do NOT touch their internal `.goal-ledger/` directories, do NOT switch branches, and do NOT push, merge, or tag). Commit Goal Ledger begin/done commits in the workspace root (`rusty-conduit-series`).
- Locked design decisions (apply consistently to both CLIs):
  1. **Pins & versions:** Bump `Cargo.toml` version to `2.7.0` in both repos; pin `rusty-conduit-engine` `tag = "v0.10.0"` (in `rusty-conduit`, update BOTH `[dependencies]` and `[dev-dependencies]`); refresh `Cargo.lock` (no C crypto crates); update `.github/workflows/{ci,release}.yml` reusable workflow SHA to `@e7d4070203dac4fc11b6cbf534b44b16267ecc62`.
  2. **F-01 Inbound auth:** Flatten `SharedAuthFlags` (`--auth-user`, `--auth-password`, `--auth-password-file`) into `CliArgs`; add `auth: Option<FileAuthConfig>` to `FileConfig`; merge with `merge_auth`; resolve with `AuthSettings::resolve` at startup and in `validate` (unless `--settings-only`); pass `Option<InboundAuth>` to `EngineHandlers::with_auth`. Redact `auth` password in `Debug`/summary/logs. In `rusty-conduit-switch`, `[auth]` is non-reloadable (pin it in `pin_non_reloadable` and report changes in `non_reloadable_changes` so hot-reloads preserve active inbound auth).
  3. **F-02 `--block-private` & runtime self-loop guard:** Add TOML `block_private: Option<bool>` merged with `SharedConnectionFlags::block_private` (`cli || file.unwrap_or(false)`); when enabled, append `rusty_conduit_engine::filter::private_network_rules()` to the `block` rules (like `--block`, `--allow` then serves as exceptions). Wire `Server::register_self_loop_guard` on startup (in `rusty-conduit-switch`, pass one shared `Arc<SelfLoopGuard>` via `DialerOptions::self_loop_guard` on initial load AND every hot-reload so ephemeral ports stay protected across reloads).
  4. **F-23 Startup fail-closed blocklists:** By default, startup uses `BlocklistFiles::load_strict` so any missing/unreadable/non-regular/empty/oversized `--block-list` fails startup (`FATAL`, exit 1). Add opt-in `--allow-missing-block-list` (env `<PREFIX>ALLOW_MISSING_BLOCK_LIST`, TOML `allow_missing_block_list: Option<bool>`, default `false`) for cron-first setups; when enabled, use `BlocklistFiles::load` and only call `HostFilter::from_lists_with_blocklists` when `files.all_loaded()` is `true` (otherwise keep `HostFilter::from_lists(allow, block)` so `--allow` never flips to allow-all).
  5. **F-03 Secret warnings:** Use `rusty_conduit_engine::cli_support::secrets::{check_secret_file_permissions, inline_secret_warning}` at startup and in `validate` (as `WARN:` lines): warn on inline `auth.password` (CLI or TOML), inline `mitm.ca_passphrase` (CLI or TOML), and (in `switch`) inline profile `password` in TOML; on Unix, warn when `auth.password_file`, `mitm.ca_passphrase_file`, `mitm.ca_key`, `mitm.ca_p12`, any profile `password_file`, or the `--config` TOML file (when it contains inline secrets) has permissions `> 0o600`.
  6. **Contracts & docs:** Update `tests/cli_contract.rs` in both repos for `SharedAuthFlags` and `--block-private`, update `DOX.md` (and `README.md` / `docs/USER-GUIDE-ADVANCED.md` where flags/TOML keys/engine version are documented).

## Scope
- In: `rusty-conduit/{Cargo.toml,Cargo.lock,DOX.md,README.md,docs/**,.github/workflows/*,src/**,tests/**}`, `rusty-conduit-switch/{Cargo.toml,Cargo.lock,DOX.md,README.md,docs/**,.github/workflows/*,src/**,tests/**}`
- Out: `rusty-conduit-engine/**`, `rusty-conduit-ssh/**`, `rusty-conduit-switch/.goal-ledger/**`, `rusty-conduit/.goal-ledger/**`, `rusty-conduit-gui/**`, `security-assessment-report*`

## Sub-tasks
1. [done] Update `rusty-conduit` (`Cargo.toml` → `2.7.0`, engine `tag = "v0.10.0"` in deps and dev-deps, `Cargo.lock`, `.github/workflows/{ci,release}.yml` → `@e7d4070203dac4fc11b6cbf534b44b16267ecc62`, `DOX.md`, `README.md`, `docs/`) and wire optional inbound auth, `--block-private`, runtime self-loop guard, startup fail-closed `--block-list` (+ `--allow-missing-block-list`), and inline/`> 0o600` secret warnings in `src/{config,lib}.rs` and `tests/` (F-01, F-02, F-03, F-23) — done when: `rusty-conduit` unit and integration tests (including updated `tests/cli_contract.rs`) cover HTTP/SOCKS5 inbound auth, self-loop refusal, `--block-private`, startup fail-closed blocklists + `--allow-missing-block-list` `--allow` preservation, and secret warnings.
2. [done] Update `rusty-conduit-switch` (`Cargo.toml` → `2.7.0`, engine `tag = "v0.10.0"`, `Cargo.lock`, `.github/workflows/{ci,release}.yml` → `@e7d4070203dac4fc11b6cbf534b44b16267ecc62`, `DOX.md`, `README.md`, `docs/`) and wire optional inbound auth (preserved across hot-reloads), `--block-private`, shared `SelfLoopGuard` across hot-reloads, startup fail-closed `--block-list` (+ `--allow-missing-block-list`), and inline/`> 0o600` secret warnings in `src/{config,lib,reload}.rs` and `tests/` (F-01, F-02, F-03, F-23) — done when: `rusty-conduit-switch` unit and integration tests (including updated `tests/cli_contract.rs`) cover inbound auth + hot-reload preservation, self-loop refusal, `--block-private`, startup fail-closed blocklists + `--allow-missing-block-list`, and secret warnings.
3. [done] Run full CI verification across both `rusty-conduit` and `rusty-conduit-switch`, and commit all changes cleanly on each repo's checked-out goal branch (do NOT push, merge, or tag) — done when: the `## Verify` block exits 0 and both repos have clean `git status --porcelain` on their goal branches.

## Verify
```sh
(cd rusty-conduit && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo test --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --locked && python3 scripts/check-pure-rust-crypto.py) && (cd rusty-conduit-switch && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo test --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --locked && python3 scripts/check-pure-rust-crypto.py)
```

## Escalate when
- `rusty-conduit-engine v0.10.0` fails to resolve or `Cargo.lock` pulls a C crypto dependency → stop, set Status: needs-human — reason: report exact error or `check-pure-rust-crypto.py` output.
- Any existing test in `rusty-conduit` or `rusty-conduit-switch` requires a design decision that contradicts the locked decisions above → stop, set Status: needs-human — reason: list the conflicting test and trade-off.

## Log
- (append-only, one line per event)
- sub-task 1: wired auth, --block-private, self-loop guard, fail-closed blocklists, and secret warnings into rusty-conduit v2.7.0; new tests/inbound_security.rs runs the built binary
- sub-task 2: same for rusty-conduit-switch v2.7.0, plus [auth] pinned on reload, shared SelfLoopGuard in DialerOptions, and allow_missing_block_list honoured on reload
- sub-task 3: verified both repos and committed on their goal branches (rusty-conduit 79d6c01, rusty-conduit-switch 9ecab79); nothing pushed, merged, or tagged

## Evidence
- (append-only: command → observed result)
- sub-task 1: `cargo test --locked` in rusty-conduit → 130 passed, 0 failed; mutations (lenient load, ignoring all_loaded, no with_auth) each fail a test in tests/inbound_security.rs
- sub-task 2: `cargo test --locked` in rusty-conduit-switch → 205 passed, 0 failed; mutations (no auth pin, no refresh before the filter is built) each fail a test in src/reload.rs
- sub-task 3: `## Verify` block, its two independent halves run at the same time → rusty-conduit exit 0, rusty-conduit-switch exit 0, both PURE_RUST_CRYPTO_OK; `git status --porcelain` empty in both
