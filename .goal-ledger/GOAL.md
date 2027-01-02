# GOAL — rusty-conduit-engine v1.0.0 API cleanup

## Goal
- Goal ID: 20270102-engine-v1-api
- Outcome: `rusty-conduit-engine` has a public API that can stay stable through 1.x, and all four apps run on it, ready to publish as `v1.0.0-rc.1`.
- Done when: every phase passes its checks, all four apps pass their full suites against engine 1.0.0-rc.1, and the release notes and publish plan are ready for the owner.
- Goal status: awaiting-acceptance
- Goal status meaning: drafting | approved | executing | blocked-on-human | in-review | awaiting-acceptance | completed | abandoned
- Last completed phase: phase-0007

## Execution
- Execution mode: solo
- Planner tier: Claude Opus 5.6
- Executor tier: same
- Full verification: the Verify blocks of phase-0006 and phase-0007, run from the workspace root

## Git
- Repository: yes
- Strategy: isolated-branch
- Starting branch: main
- Work branch: goal/20270102-engine-v1-api
- Baseline commit: b7c7304f11f777e7cac9744e9c17f6b0a4b0c24c
- Starting upstream at start: origin/main@b7c7304f11f777e7cac9744e9c17f6b0a4b0c24c
- Work upstream at start: none

## Phases
- [done] phase-0001 — Hide engine internals
- [done] phase-0002 — Self-wiping Secret type
- [done] phase-0003 — Constructors and non_exhaustive
- [done] phase-0004 — WARN log level
- [done] phase-0005 — Versioning promise and CI gate
- [done] phase-0006 — Port the four apps
- [done] phase-0007 — Release candidate readiness

## Handoff
- Current position: all 7 phases done; Gate D passed
- Next role: planner
- Next action: the owner approves each publish step, in this order: (1) push the engine branch, pull request, CI; (2) merge and tag engine v1.0.0-rc.1; (3) per app: move the pins, set the next minor version with -rc.1, pull request, CI, merge, tag; (4) push and merge the workspace branch; (5) use the apps for a while; (6) if stable, tag engine v1.0.0 and release the apps without the suffix. Details, notes and trial plan: phase-0007 Context
- Last verified evidence: engine suite exit 0 (415 / 321 / 336) and app suites exit 0 (131, 324, 207, 830) on the final commits; before the M-57 fix all five also passed from clean clones
- Blockers: none

## Review
- Reviewed by: planner (Claude Opus 5.6)
- Verification result: pass: engine 415 / 321 / 336 tests, clippy, rustdoc, crypto check; apps 131, 324, 207, 830 tests with clippy and rustdoc on engine 1.0.0-rc.1; GUI frontend 156 tests
- Diff reviewed: engine 2ab0020..HEAD source and the app branches against main, read by the planner; macOS only, so Linux and Windows run first in CI
- Findings: one, fixed as phase-0007 sub-task 4 (M-57)

## Log
- created ledger with 7 phases
- 2027-01-02: the owner approved the plan, the branches, and the start (Gates A to C). Pushing, pull requests, tags, and releases still need separate approval. After rc.1 the owner uses the apps for a while; if stable, v1.0.0 follows
- the nested repositories use the same branch name; their baselines (origin/main): rusty-conduit-engine@2ab0020 rusty-conduit@59da155 rusty-conduit-ssh@90b2a26 rusty-conduit-switch@7328c33 rusty-conduit-gui@04307cc
- phase-0001 done: engine dc5ddb4
- phase-0002 done: app copies need only .expose()/.into()/field-type edits (phase 6)
- phase-0003 done: app copies compile with the planned edits (kept as a patch for phase 6)
- phase-0004 done: no consumer stores levels as numbers: the GUI stores the name
- phase-0005 done: the semver job itself first runs on GitHub after a push
- phase-0006 done: app branches build only with the local patch until the tag exists
- phase-0007 done: release candidate ready; publishing needs the owner
- Gate D passed after one finding was fixed; awaiting the owner
