# phase-0003 — SSH CLI russh backend (Option B), OpenSSH fallback hardening, and validate/reverse fixes (F-01, F-02, F-03, F-04, F-05, F-18, F-20)

- Status: done
- Owner: executor
- Depends on: phase-0001
- Goal: Bump `rusty-conduit-ssh` to `v2.8.0` on `rusty-conduit-engine v0.10.0`, add a pure-Rust built-in `russh` tunnel backend (F-18 Option B), harden the OpenSSH fallback backend (socket-PID verification, private `0o600` askpass file, `KbdInteractiveAuthentication=no` default + `--ssh-allow-kbd-interactive`, safe offline `validate` default + `--check-ssh` + `StrictHostKeyChecking=no` warning), and wire inbound auth, `--block-private`, fail-closed blocklists, `--reverse-block-list`, reverse bounce guards, and secret warnings.
- Done when: `rusty-conduit-ssh` passes `cargo fmt --check`, `cargo clippy --all-targets --locked -- -D warnings`, `cargo test --locked`, `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --locked`, and `python3 scripts/check-pure-rust-crypto.py` (`PURE_RUST_CRYPTO_OK`) on `goal/20270101-ssh-medium-plus-security`, with updated `tests/cli_contract.rs`, `tests/validate_cmd.rs`, `DOX.md`, and user docs.
- Pattern to follow: `rusty-conduit-gui/Cargo.toml:55` (pure-Rust `russh = "0.67"` feature set), `rusty-conduit-gui/crates/conduit-ssh/src/{chain,handler,host_key,agent,dialer,reverse}.rs`, `rusty-conduit-ssh/src/{ssh,askpass,config,lib,reverse}.rs`, `rusty-conduit/src/{config,lib}.rs` (for `v0.10.0` `auth`/`block-private`/`load_strict`/secret-warnings wiring).

## Context
- `rusty-conduit-engine v0.10.0` is published on `origin` at `e7d4070203dac4fc11b6cbf534b44b16267ecc62` (`tag = "v0.10.0"`).
- `rusty-conduit-ssh` is a separate nested Git repo. The planner has already created and checked out `goal/20270101-ssh-medium-plus-security` in `rusty-conduit-ssh`. Commit all SSH CLI changes on that branch inside `rusty-conduit-ssh` (do NOT touch `rusty-conduit-ssh/.goal-ledger/`, do NOT switch branches, and do NOT push, merge, or tag). Commit Goal Ledger begin/done commits in the workspace root (`rusty-conduit-series`).
- Locked design decisions:
  1. **Pins & version:** Bump `rusty-conduit-ssh/Cargo.toml` to `2.8.0`; pin `rusty-conduit-engine` `tag = "v0.10.0"` in BOTH `[dependencies]` and `[dev-dependencies]`; update `.github/workflows/{ci,release}.yml` reusable workflow SHA to `@e7d4070203dac4fc11b6cbf534b44b16267ecc62`.
  2. **Engine v0.10.0 wiring (F-01, F-02, F-03, F-04, F-23):**
     - Flatten `SharedAuthFlags` into `CliArgs`, add `[auth]` (`FileAuthConfig`) to `FileConfig`, merge via `merge_auth`, resolve at startup and in `validate` (unless `--settings-only`), pass `Option<InboundAuth>` to `EngineHandlers::with_auth` on forward (and reverse) engines.
     - Wire `SharedConnectionFlags::block_private` + TOML `block_private` (and `--reverse-block-private` / `reverse.block_private`) using `private_network_rules()`.
     - Startup blocklist loading uses `BlocklistFiles::load_strict` by default; add `--allow-missing-block-list` / `allow_missing_block_list` opt-in using `BlocklistFiles::load` + `all_loaded()` guard (matching `rusty-conduit`).
     - Add `--reverse-block-list` (`RUSTY_CONDUIT_SSH_REVERSE_BLOCK_LIST`, TOML `reverse.block_lists`) wired into `ReverseProxyOptions::blocklists`, and populate `ReverseProxyOptions::extra_blocked_addrs` with the forward proxy's bound listener addresses (plus the fixed `ssh -D` listener address when applicable). Also call `server.register_self_loop_guard` on the forward server.
     - Emit `WARN:` secret-hygiene warnings via `cli_support::secrets::{check_secret_file_permissions, inline_secret_warning}` for inline `auth.password`, inline `mitm.ca_passphrase`, and Unix `> 0o600` modes on `auth.password_file`, `mitm.ca_passphrase_file`, `mitm.ca_key`, `mitm.ca_p12`, `--ssh-identity`, `--ssh-password-file`, `--ssh-jump-password-file`, and `--config` (when holding inline secrets).
  3. **F-18 Option B — Built-in `russh` backend (`--ssh-backend auto|russh|openssh`, default `auto`):**
     - Add `russh = "0.67"` with the exact pure-Rust feature list from `rusty-conduit-gui/Cargo.toml:55` (`default-features = false`, `["ring", "cipher-aes-cbc", "cipher-aes-ctr", "cipher-aes-gcm", "kex-dh", "kex-ecdh", "kex-mlkem", "key-ecdsa", "key-rsa", "key-encryption", "hash-sha1"]`). Verify `python3 scripts/check-pure-rust-crypto.py` prints `PURE_RUST_CRYPTO_OK`.
     - Backend selection (`--ssh-backend`, env `RUSTY_CONDUIT_SSH_SSH_BACKEND`, TOML `ssh.backend`):
       - `russh`: always use built-in `russh` (reject OpenSSH-only options `--ssh-bin`, `--ssh-config`, `--ssh-extra-arg`, `--ssh-socks-bind`, `--ssh-socks-port` with a clear config error).
       - `openssh`: always use system OpenSSH.
       - `auto` (default): choose `openssh` if ANY OpenSSH-only option is set (`--ssh-bin`, `--ssh-config`, `--ssh-extra-arg`, `--ssh-socks-bind`, `--ssh-socks-port`); otherwise choose `russh`. (This preserves all existing `--ssh-bin <mock>` tests while giving normal invocations the zero-port `russh` backend by default!)
     - Implement `src/russh_tunnel/` (modeled on `rusty-conduit-gui/crates/conduit-ssh`): single- and multi-hop jump chains (`-J` / `jump_hosts`), strict `known_hosts` verification (`--ssh-known-hosts` / `ssh.known_hosts`, defaulting to `~/.ssh/known_hosts` + `/etc/ssh/ssh_known_hosts`; reject unknown/mismatched keys), key/agent/password-file auth, in-memory `direct-tcpip` `UpstreamDialer` registered as `TUNNEL_PROFILE` (zero `ssh -D` TCP port), `tcpip-forward` reverse mode forwarding into `ReverseProxy`, reconnect backoff, and graceful shutdown.
  4. **F-18 & F-20 — OpenSSH fallback hardening:**
     - **Socket-PID ownership check (F-18):** Before publishing `TunnelState::Ready(socks_addr)` in OpenSSH mode, verify the listening socket on `socks_addr` is owned by our spawned `ssh` child PID (Linux: parse `/proc/<pid>/fd` + `/proc/net/tcp{,6}` with zero `unsafe`; macOS: `/usr/sbin/lsof -nP -F p -a -p <pid> -iTCP:<port> -sTCP:LISTEN` with zero `unsafe`; Windows: `netstat -ano` or `GetExtendedTcpTable`). If a foreign PID owns the port (or our child does not own it), kill the child, log a security error, and refuse to publish `Ready`.
     - **Askpass hardening (F-20):** Move the login map off `RUSTY_CONDUIT_SSH_ASKPASS_LOGINS` env into a per-attempt `0o600` file inside a `0o700` temp dir (cleaned up on drop), passing only the file path (`RUSTY_CONDUIT_SSH_ASKPASS_FILE`) and `RUSTY_CONDUIT_SSH_ASKPASS_NONCE`; validate regular-file + `0o600` in `answer_if_askpass`. Pass `-o KbdInteractiveAuthentication=no` by default when password files are configured, with opt-in `--ssh-allow-kbd-interactive` (`RUSTY_CONDUIT_SSH_SSH_ALLOW_KBD_INTERACTIVE`, TOML `ssh.allow_kbd_interactive`, default `false`). Pass `-o PasswordAuthentication=no` when no password file is configured.
  5. **F-05 — `validate` hardening:**
     - Default `rusty-conduit-ssh validate` to NEVER execute `cfg.ssh_bin` (`ssh -V`/`ssh -G`/`Match exec`); check settings and local files only.
     - Add `validate --check-ssh` to explicitly run `ssh -V` / `ssh -G` for the OpenSSH backend.
     - When `ssh -G` runs (under `validate --check-ssh` or OpenSSH startup), inspect resolved `stricthostkeychecking` and emit a `WARN:` line whenever it resolves to `no` or `off`.

## Scope
- In: `rusty-conduit-ssh/{Cargo.toml,Cargo.lock,DOX.md,README.md,docs/**,.github/workflows/*,src/**,tests/**}`
- Out: `rusty-conduit-engine/**`, `rusty-conduit/**`, `rusty-conduit-switch/**`, `rusty-conduit-gui/**`, `rusty-conduit-ssh/.goal-ledger/**`, `security-assessment-report*`

## Sub-tasks
1. [done] Pin `rusty-conduit-engine v0.10.0` (deps + dev-deps), bump `Cargo.toml` to `2.8.0`, update `.github/workflows/{ci,release}.yml` to `@e7d4070203dac4fc11b6cbf534b44b16267ecc62`, and wire optional inbound HTTP/SOCKS5 auth (F-01), `--block-private` / `--reverse-block-private` (F-02), fail-closed `--block-list` (+ `--allow-missing-block-list`, F-23), `--reverse-block-list` + reverse self-loop/bounce guard `extra_blocked_addrs` (F-04), and inline/`> 0o600` secret warnings (F-03), updating `tests/cli_contract.rs` — done when: unit and integration tests verify inbound auth, `--block-private`, fail-closed blocklists, reverse blocklists, bounce refusal against forward/reverse listeners, and secret warnings.
2. [done] Implement the built-in pure-Rust `russh` backend (`src/russh_tunnel/`, modeled on `rusty-conduit-gui/crates/conduit-ssh`) with `--ssh-backend auto|russh|openssh` and `--ssh-known-hosts`, supporting single- and multi-hop jump chains, strict `known_hosts` verification, key/agent/password-file auth, in-memory `direct-tcpip` dialing (no `ssh -D` port), and `tcpip-forward` reverse mode (F-18 Option B) — done when: loopback E2E tests (spinning up an in-process `russh` test server) pass for forward HTTP/SOCKS proxy, jump hop, unknown/mismatched host-key rejection, and reverse mode over `russh`, with `check-pure-rust-crypto.py` printing `PURE_RUST_CRYPTO_OK`.
3. [done] Harden the OpenSSH fallback backend: verify the listening `-D` socket's owning PID matches our spawned `ssh` child PID before publishing `Ready` (F-18); move askpass login map off env into a per-attempt `0o600` file in a `0o700` dir (`RUSTY_CONDUIT_SSH_ASKPASS_FILE`, cleaned on drop) and default to `-o KbdInteractiveAuthentication=no` for password-file logins with opt-in `--ssh-allow-kbd-interactive`, plus `-o PasswordAuthentication=no` when no password file is configured (F-20) — done when: tests verify foreign listener PID rejection, askpass file/env isolation, and `KbdInteractiveAuthentication`/`PasswordAuthentication` default and opt-in behavior.
4. [done] Harden `validate`: default `rusty-conduit-ssh validate` to offline settings/file checks (never executing `cfg.ssh_bin` unless `--check-ssh` is passed), and emit a `WARN:` whenever `ssh -G` resolves `stricthostkeychecking no`/`off` (F-05) — done when: `tests/validate_cmd.rs` confirms default `validate` never executes `ssh.bin` (even if `ssh.bin` is a probe script) and `--check-ssh` runs `ssh -G` and warns on `StrictHostKeyChecking=no`.
5. [done] Update `rusty-conduit-ssh/DOX.md`, `README.md`, and `docs/`, run the full verification suite, and commit all changes cleanly on `goal/20270101-ssh-medium-plus-security` (do NOT push, merge, or tag) — done when: the `## Verify` block exits 0 and `git -C rusty-conduit-ssh status --porcelain` is clean.

## Verify
```sh
cd rusty-conduit-ssh && cargo fmt --check && cargo clippy --all-targets --locked -- -D warnings && cargo test --locked && RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --locked && python3 scripts/check-pure-rust-crypto.py
```

## Escalate when
- Pulling `russh` introduces any C crypto dependency flagged by `check-pure-rust-crypto.py` → stop, set Status: needs-human — reason: show the offending dependency tree.
- Platform-specific socket-PID inspection for the OpenSSH fallback cannot be implemented cleanly without risky `unsafe` code → stop, set Status: needs-human — reason: present the minimal platform options and ask for direction.

## Log
- (append-only, one line per event)
- sub-task 1: pinned engine v0.10.0 and the workflow SHA, v2.8.0; wired [auth], --block-private, fail-closed blocklists, --reverse-block-list, --reverse-block-private, own-listener refusal, and secret warnings; shared test App moved to tests/common
- sub-task 2: added the built-in russh backend (src/russh_tunnel/), --ssh-backend, --ssh-known-hosts, --ssh-allow-kbd-interactive; auto picks OpenSSH when an OpenSSH-only option is set
- sub-task 3: OpenSSH backend: src/listener_owner.rs checks the -D listener's PID before Ready (no unsafe; /proc, lsof, netstat), ControlPath=none, per-attempt 0600 login file, KbdInteractiveAuthentication=no / PasswordAuthentication=no, askpass helper refuses server prompts without --ssh-allow-kbd-interactive
- sub-task 4: validate starts no program by default; validate --check-ssh runs ssh -V/-G; WARN when ssh -G resolves StrictHostKeyChecking to no/off (validate --check-ssh and startup, jump hosts too)
- sub-task 5: updated DOX.md, README.md and docs/, fixed four rustdoc links to private items, and committed rusty-conduit-ssh e626cee on goal/20270101-ssh-medium-plus-security (not pushed, merged, or tagged)

## Evidence
- (append-only: command → observed result)
- sub-task 1: `cargo test` (every target) → 252 passed, 0 failed; new tests/inbound_security.rs (6 tests); mutation: dropping extra_blocked_addrs fails reverse_proxy_refuses_to_bounce_off_our_own_listeners
- sub-task 2: `cargo test` (every target) → 288 passed, 0 failed; tests/russh_tunnel.rs runs the binary against in-process russh servers (15 tests: HTTP/SOCKS, two jump hosts, unknown/mismatched/revoked host keys, logins, reverse mode, reconnect, SIGTERM); `python3 scripts/check-pure-rust-crypto.py` → PURE_RUST_CRYPTO_OK
- sub-task 3: `cargo test` (every target) → 315 passed, 0 failed, incl. foreign-listener refusal, login file modes/cleanup/env, login options, and the real `ssh` against the in-process server; mutation: accepting a foreign listener fails a_listener_of_another_process_is_never_ready; `cargo clippy --all-targets` for x86_64-pc-windows-gnu and x86_64-unknown-linux-gnu (type check only) → clean
- sub-task 4: `cargo test` (every target) → 323 passed, 0 failed, incl. validate_runs_no_program_without_check_ssh (probe script as ssh.bin), validate_runs_no_match_exec_without_check_ssh, check_ssh_warns_when_host_keys_are_not_checked (real ssh prints `false` for no/off)
- sub-task 5: the `## Verify` block → exit 0 (323 tests passed, 0 failed; PURE_RUST_CRYPTO_OK); its first run failed only in `cargo doc` on those links; `git -C rusty-conduit-ssh status --porcelain` → empty
