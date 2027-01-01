# phase-0006 — Workspace docs, cross-repo check-workspace validation, and security report refresh

- Status: done
- Owner: planner
- Depends on: phase-0002, phase-0003, phase-0005
- Goal: Update workspace docs and examples for the new security features (inbound auth, `--block-private`, `rusty-conduit-ssh` `russh` backend, `--reverse-block-list`, fail-closed blocklists), verify cross-repo consistency (`check-workspace.py` and `bootstrap.sh --check`), and update `security-assessment-report.md` to close all resolved Medium+ items.
- Done when: `python3 scripts/check-workspace.py` and `scripts/bootstrap.sh --check` exit 0 across all 6 repos, workspace docs reflect the new flags/defaults, and `security-assessment-report.md` + `security-assessment-report/*.md` contain zero remaining resolved Medium+ findings.
- Pattern to follow: `docs/USE-CASES-ADVANCED.md`, `docs/DOCKER-ADVANCED.md`, `examples/DOX.md`, `scripts/check-workspace.py`.

## Context
- This phase owns the workspace repository (`rusty-conduit-series`) changes and final cross-repo integration checks.
- Do not stage or commit `security-assessment-report.md` or `security-assessment-report/` (excluded locally in `.git/info/exclude` as local assessment artifacts).
- Never push, open PRs, merge, or tag consumer releases (`direct v2.7.0`, `ssh v2.8.0`, `switch v2.7.0`, `gui v1.7.0`) without explicit user authorization.
- Planner amended Scope: In to include `README.md` and `site/index.html` so the root "no inbound authentication" notices and website stay in step per `DOX.md`.

## Scope
- In: `README.md`, `site/index.html`, `docs/**`, `examples/**`, `DOX.md`, `security-assessment-report.md`, `security-assessment-report/**`
- Out: `rusty-conduit-engine/**`, `rusty-conduit/**`, `rusty-conduit-ssh/**`, `rusty-conduit-switch/**`, `rusty-conduit-gui/**`

## Sub-tasks
1. [done] Update `README.md`, `site/index.html`, `docs/{BLOCKLISTS,USE-CASES-BASIC,USE-CASES-ADVANCED,DOCKER-BASIC,DOCKER-ADVANCED}.md`, and `examples/ssh-tunnel/compose.yaml` to document optional inbound proxy authentication (`F-01`), `--block-private` / `--reverse-block-private` (`F-02`), fail-closed startup `--block-list` (`F-23`), `rusty-conduit-ssh --ssh-backend` built-in `russh` (`F-18`), and `--reverse-block-list` (`F-04`) — done when: `python3 scripts/check-workspace.py` exits 0 with all markdown links and engine/workflow pins valid.
2. [done] Run `python3 scripts/check-workspace.py` and `scripts/bootstrap.sh --check` across all 6 repositories to verify `v0.10.0` engine pins, shared workflow SHAs, diagrams, links, and repo status — done when: both commands exit 0.
3. [done] Refresh `security-assessment-report.md` and `security-assessment-report/*.md` to remove every resolved Medium+ finding and record the new release versions (`engine v0.10.0`, `direct v2.7.0`, `ssh v2.8.0`, `switch v2.7.0`, `gui v1.7.0`) — done when: no resolved Medium+ IDs remain in open-findings tables and all version references match the released tags.

## Verify
```sh
python3 scripts/check-workspace.py && scripts/bootstrap.sh --check
```

## Escalate when
- `scripts/check-workspace.py` reports a consumer engine pin or workflow SHA mismatch → stop, set Status: needs-human — reason: cite the exact mismatch and which consumer repo needs syncing.
- Ready to push branches, open PRs, merge, or publish consumer releases → stop, set Status: needs-human — reason: request explicit user approval before publishing.

## Log
- (append-only, one line per event)
- sub-task 1: updated README.md, site/index.html, docs/{BLOCKLISTS,USE-CASES-BASIC,USE-CASES-ADVANCED,DOCKER-BASIC,DOCKER-ADVANCED}.md, and examples/ssh-tunnel/compose.yaml for optional inbound auth, --block-private/--reverse-block-private, fail-closed blocklists, built-in russh backend, and --reverse-block-list
- sub-task 2: ran python3 scripts/check-workspace.py, scripts/bootstrap.sh --check, and bash -n examples/smoke-test.sh — all exit 0 across all 6 repos (engine v0.10.0 pin + workflow SHA e7d4070203da aligned)
- sub-task 3: refreshed local excluded security-assessment-report.md and security-assessment-report/{engine,direct,ssh,switch,gui,supply-chain}.md closing all Medium+ findings (0 open Medium+ findings remain)

## Evidence
- (append-only: command → observed result)
- `python3 scripts/check-workspace.py && scripts/bootstrap.sh --check && bash -n examples/smoke-test.sh` → exit 0: OK engine pin v0.10.0 (4 consumers, 4 doc lines); OK shared CLI workflows e7d4070203da (6 calls); OK site diagrams; OK markdown links (9 files); all 5 member repos clean on main / goal branches
- `security-assessment-report.md` + `security-assessment-report/*.md` → verified 0 open Critical/High/Medium findings; all version refs aligned to engine v0.10.0, direct v2.7.0, ssh v2.8.0, switch v2.7.0, gui v1.7.0; excluded via .git/info/exclude (never staged)
