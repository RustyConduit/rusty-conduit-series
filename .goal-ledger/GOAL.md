# GOAL — Medium-and-Up Security Hardening Across RustyConduit Series

## Goal
- Goal ID: 20270101-medium-plus-security-hardening
- Outcome: Resolve all remaining Medium-and-up security findings (F-01, F-02, F-03, F-04, F-05, F-16, F-17, F-18 via russh Option B + OpenSSH fallback hardening, F-20, F-21, F-23, F-24) across `rusty-conduit-engine`, `rusty-conduit`, `rusty-conduit-ssh`, `rusty-conduit-switch`, `rusty-conduit-gui`, and `rusty-conduit-series` following the workspace engine release order.
- Done when: All 6 phases pass their per-repo CI and verification suites, `rusty-conduit-engine v0.10.0` and consumer minor releases (`rusty-conduit v2.7.0`, `rusty-conduit-ssh v2.8.0`, `rusty-conduit-switch v2.7.0`, `rusty-conduit-gui v1.7.0`) are aligned, `python3 scripts/check-workspace.py` and `scripts/bootstrap.sh --check` exit 0, and `security-assessment-report.md` reflects the closed Medium+ findings.
- Goal status: completed
- Goal status meaning: drafting | approved | executing | blocked-on-human | in-review | awaiting-acceptance | completed | abandoned
- Last completed phase: phase-0006

## Execution
- Execution mode: delegated
- Planner tier: Antigravity (Gemini Neon High)
- Executor tier: herdr-subagent claude (opus, effort=high)
- Full verification: python3 scripts/check-workspace.py && scripts/bootstrap.sh --check

## Git
- Repository: yes
- Strategy: isolated-branch
- Starting branch: main
- Work branch: goal/20270101-medium-plus-security-hardening
- Baseline commit: de804fef3bbe47b23a134cd3187a4c261258186d
- Starting upstream at start: origin/main@de804fef3bbe47b23a134cd3187a4c261258186d
- Work upstream at start: none

## Phases
- [done] phase-0001 — Engine hardening, optional inbound auth, and v0.10.0 release (F-01, F-02, F-03, F-04, F-21, F-23)
- [done] phase-0002 — Direct and Switch CLI wiring for v0.10.0, inbound auth, fail-closed blocklists, and warnings (F-01, F-02, F-03, F-23)
- [done] phase-0003 — SSH CLI russh backend (Option B), OpenSSH fallback hardening, and validate/reverse fixes (F-01, F-02, F-03, F-04, F-05, F-18, F-20)
- [done] phase-0004 — GUI engine v0.10.0, inbound auth, private preset, IPC tokens, and OpenSSH fallback hardening (F-01, F-02, F-18, F-20, F-24)
- [done] phase-0005 — GUI OpenSSH extra_args tightening and untrusted import / External TOML confirmation (F-16, F-17)
- [done] phase-0006 — Workspace docs, cross-repo check-workspace validation, and security report refresh

## Handoff
- Current position: completed; accepted by the user on 2027-01-01
- Next role: planner
- Next action: none
- Last verified evidence: Gate D full verification (`python3 scripts/check-workspace.py && scripts/bootstrap.sh --check`) and `validate_goal_ledger.py` exit 0 (6 phases, 0 warnings); all 6 phases independently verified
- Blockers: none

## Review
- Reviewed by: Antigravity (Gemini Neon High)
- Verification result: PASS — `python3 scripts/check-workspace.py && scripts/bootstrap.sh --check` exit 0 (engine pin v0.10.0 across 4 consumers & 4 doc lines, shared CLI workflows e7d4070203da across 6 calls, site diagrams OK, markdown links OK); per-repo CI matrices independently re-run and passed for engine (9-command matrix, PURE_RUST_CRYPTO_OK), direct (130 tests, PURE_RUST_CRYPTO_OK), switch (205 tests, PURE_RUST_CRYPTO_OK), ssh (323 tests, PURE_RUST_CRYPTO_OK), and gui (workspace tests, secret_leak_scan 6/6, PURE_RUST_CRYPTO_OK, RELEASE_CONFIG_OK, npm test 156/156, svelte-check 0 errors, 3/3 IPC fixture tests); `validate_goal_ledger.py` exit 0 (0 warnings)
- Diff reviewed: workspace `de804fef3bbe47b23a134cd3187a4c261258186d..HEAD` read in full (15 files, all within Scope: In); nested repo diffs reviewed across engine (`53b1982..e7d4070`), direct (`3053de7..79d6c01`), switch (`bb72922..9ecab79`), ssh (`0873030..e626cee`), and gui (`236530a..a78917f`)
- Findings: none (zero scope drift, zero remaining Medium+ findings in `security-assessment-report.md`; consumer releases `v2.7.0`/`v2.8.0`/`v1.7.0` remain unpushed on local isolated goal branches pending explicit user approval)

## Log
- created ledger with 6 phases
- user approved Gates A-C: phases 1-5 assigned to executor (herdr-subagent claude opus high), phase 6 planner; excluded security-assessment-report* in .git/info/exclude; created isolated branches goal/20270101-medium-plus-security-hardening (workspace) and goal/20270101-engine-medium-plus-security (engine)
- delegated phase-0001 to herdr-subagent claude (opus, effort=high)
- phase-0001 done: rusty-conduit-engine f62d863 (v0.10.0, unpushed and untagged) verified
- phase-0001: engine branch head is a6e28e6 (DOX.md wording only, on top of f62d863)
- planner accepted phase-0001 after diff review and full 9-command Verify run on a6e28e6; closed sub-phase-0001; pausing for user approval to publish rusty-conduit-engine v0.10.0 before phase-0002
- user approved engine release option 1: merged PR #5 to main@e7d4070203dac4fc11b6cbf534b44b16267ecc62 and pushed annotated tag v0.10.0
- tightened phase-0002, created isolated branches in rusty-conduit and rusty-conduit-switch, and delegated phase-0002 to herdr-subagent claude (opus, effort=high)
- phase-0002 done: rusty-conduit 79d6c01 and rusty-conduit-switch 9ecab79 (both v2.7.0, unpushed and untagged) verified
- planner accepted phase-0002 after diff review and full Verify run on both CLIs; closed sub-phase-0002; tightened phase-0003, branched rusty-conduit-ssh, and delegated phase-0003 to herdr-subagent claude (opus, effort=high)
- phase-0003 done: rusty-conduit-ssh e626cee (v2.8.0, unpushed and untagged) verified
- planner accepted phase-0003 after diff review and full Verify run (323 tests, PURE_RUST_CRYPTO_OK); closed sub-phase-0003; tightened phase-0004, branched rusty-conduit-gui, and delegated phase-0004 to herdr-subagent claude (opus, effort=high)
- phase-0004 done: rusty-conduit-gui 139c47f (v1.7.0, unpushed and untagged) verified
- planner accepted phase-0004 after diff review and full Verify run (PURE_RUST_CRYPTO_OK, RELEASE_CONFIG_OK, 153 UI tests, 3 IPC fixture tests); closed sub-phase-0004; tightened phase-0005 and delegated to herdr-subagent claude (opus, effort=high)
- phase-0005 done: rusty-conduit-gui a78917f (v1.7.0, unpushed and untagged) verified
- planner accepted phase-0005 after diff review and full Verify run (156 UI tests, 3 IPC fixture tests, PURE_RUST_CRYPTO_OK, RELEASE_CONFIG_OK); closed sub-phase-0005; amended phase-0006 Scope: In to include README.md and site/index.html per DOX.md; began phase-0006
- phase-0006 done: updated workspace docs/site/example, verified check-workspace.py + bootstrap.sh --check, refreshed local security-assessment-report*
- Gate D planner review passed clean; set Goal status to awaiting-acceptance
- resumed solo; validator, check-workspace.py and bootstrap.sh --check re-run clean
- user accepted the result and approved squashing the workspace commits and publishing the consumer releases; squashed 21 goal commits onto the baseline
