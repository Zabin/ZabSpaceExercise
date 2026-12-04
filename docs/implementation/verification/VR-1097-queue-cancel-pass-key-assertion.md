# VR-1097 — Verification Report: The Queue Test Asserts That Cancel Releases the Per-Order Pass Key (FR-3110)

> **Document ID:** VR-1097
> **Version:** 1.0
> **Status:** ✅ Final
> **Dependencies:** [IP-1097](../packages/IP-1097-queue-cancel-pass-key-assertion.md) v1.0
> **Referenced By:** [INDEX.md](INDEX.md), [00-master-build-plan.md](../00-master-build-plan.md), [packages/INDEX.md](../packages/INDEX.md)
> **Produces:** the `COMPLETE → VERIFIED` transition of `IP-1097`

[↑ Verification index](INDEX.md) · [Master Build Plan](../00-master-build-plan.md) · [Packages index](../packages/INDEX.md)

## Package

IP-1097 v1.0, implemented in PR #136 (squash merge `21b0e1b`, `BL-0454`). Tree verified: `origin/main`
at `8331cc1` (2026-12-04, after PR #139). `spacesim/tests/test_queue.py` and
`spacesim/engine/orders.py` are unchanged by every later merge (`git log 21b0e1b^..origin/main --
spacesim/tests/test_queue.py spacesim/engine/orders.py` lists only `21b0e1b`). Fresh session; took no
part in planning or building the package.

## Result

**VERIFIED**: 0 failed checks. 1 Low traceability correction made by this pass (F1) and 2 Low
observations about release paths of `_order_pass` that no test guards (O1, O2), both outside this
package's scope and for the backlog.

## Definition of Done audit

| Item | Evidence | Result |
|---|---|---|
| Both assertions exist and pass on current production code | `spacesim/tests/test_queue.py` lines 103 and 105: `assert accepted[0].id in mgr.osys._order_pass` before `mgr.cancel_order(...)`, `assert accepted[0].id not in mgr.osys._order_pass` after. `python3 -m pytest spacesim/tests/test_queue.py` green | pass |
| Mutation check recorded: old test green, new test red, production restored byte-identical | Own mutation (Independent checks, M-A): old test green, new test red at line 105; production blob unchanged (`c5ba62ec194c`) | pass |
| Full suite green; determinism, import guard green; `behaviour_baseline.json` unchanged | See Test run. `git diff 21b0e1b^ origin/main -- spacesim/tests/behaviour_baseline.json spacesim/engine/` is empty | pass |
| `git diff --stat` touches only `spacesim/tests/test_queue.py` under `spacesim/`, plus the docs; no `engine/` diff | `git show 21b0e1b --stat`: `spacesim/tests/test_queue.py` (+2/-1) and eight documentation files (ROADMAP, MBP, TWBS, packages INDEX, the package, backlog, journal, refactor plan); nothing under `engine/` | pass |
| Documentation per Manual impact (`none`); status `COMPLETE` | Test-only change, no operator-visible behaviour (see Documentation audit). MBP, packages INDEX and ROADMAP rows read `COMPLETE` before this pass | pass |

## Verification Checklist audit

| # | Item | Evidence | Result |
|---|---|---|---|
| 1 | `git diff` of `spacesim/` is the one hunk in `test_queue.py`; no existing assertion removed or weakened | `git show 21b0e1b -- spacesim/`: one hunk. Removed lines: exactly one, `_ = (mgr.osys.orders[accepted[0].id].cell, wins[0][0])  # won't be in _order_pass anymore`, a discarded tuple (no assertion, no call). Added: the two asserts. Every other assertion in the test (all-queued status, same-window check, overflow rejected-or-later-window, and the `_pass_bookings == MAX_COMMANDS_PER_PASS - 1` count) is byte-identical. `git diff 21b0e1b^ origin/main -- spacesim/tests/test_queue.py` has one removed line in the whole file | pass |
| 2 | Repeat the mutation check: new assertion fails, pre-change test passes; restore | Own mutation M-A below | pass |
| 3 | `engine/orders.py` byte-identical to `main` | `git hash-object` of the tree file, of `origin/main:spacesim/engine/orders.py` and of the pre-package version (`21b0e1b^`) are all `c5ba62ec194cef6eac5850bc2153baeebdb91708` | pass |
| 4 | `test_determinism.py`, `test_import_guard.py`, `test_behaviour_baseline.py` green | Run by name (Test run) | pass |
| 5 | RTM Test column equals the generated one; the test keeps a live `verifies` ID | The test keeps `@pytest.mark.verifies("FR-3110")`, a live baseline ID; `test_test_origins.py` green; `python3 -m pytest --origin-report=rtm` leaves the Test column unchanged. The `Impl. Package` cell of `FR-3110` did not name `IP-1097`: added by this pass (F1) | pass |

## Requirements audit

| ID | Implemented | Tested | RTM | Result |
|---|---|---|---|---|
| `FR-3110` | `engine/orders.py::OrderSystem.cancel` (pops `_order_pass[order_id]`, decrements the pass booking); unchanged by this package | `test_queue.py::test_pass_capacity_limits_commands_per_window` (strengthened) | Test column already lists the test (generated, unchanged); `Impl. Package` cell now also names `IP-1097` (F1) | pass |

## Independent checks (requested for this pass)

Scratch worktree of `origin/main` (`8331cc1`), outside the repository tree, removed afterwards. Each
mutant is a one-line change reverted with `git checkout` before the next. "Old test" is
`git show 21b0e1b^:spacesim/tests/test_queue.py` copied to a temporary module in the worktree.
Non-browser suite = `python3 -m pytest -m "not browser" spacesim/tests`; each mutant ran it in full (2317 passed, 5 skipped, 0 failed, identical for M-B1, M-B1b, M-B2, M-B3).

| ID | Mutant | Result |
|---|---|---|
| M-A | `OrderSystem.cancel`: `self._order_pass.pop(order_id, None)` becomes `.get(order_id)` (the stale key stays, the booking count still falls) | **Old test: green (exit 0). New test: red**, `test_queue.py:105` `AssertionError` on `accepted[0].id not in mgr.osys._order_pass`. The new assertion has teeth and the old test could not see this regression |
| M-B1 | `_release_bookings_on_execute`: `_order_pass.pop(...)` becomes `.get(...)` (key leaks after execute) | **Survives**: non-browser suite exit 0 (2317 passed, 5 skipped, 42 browser deselected; the count includes the 7 tests of the temporary old-test module) |
| M-B1b | `_release_bookings_on_execute`: the pass-booking decrement removed (booking count leaks after execute) | **Survives**: non-browser suite exit 0 |
| M-B2 | `_h_command`: the `_release_bookings_on_execute(...)` call removed (executed `command` orders keep key and booking) | **Survives**: non-browser suite exit 0 |
| M-B3 | `SessionManager._rebind` (rewind/undo): `self.osys._order_pass.clear()` removed | **Survives**: non-browser suite exit 0 |

Why M-B1 to M-B3 survive: the one test that targets the execute path,
`test_defensive_audit_2026.py::test_executed_command_releases_pass_booking`, skips on this tree
(`vignette didn't accept maneuver order (no_command_station)`), so it asserts nothing; the other
`_order_pass` readers (`test_order_param_hardening.py`, a snapshot comparison) do not run an order to
execution. `_h_maneuver` and `_h_command` share the same `_release_bookings_on_execute` helper, so the
helper is unguarded rather than one handler. Rejection and expiry: planners write `_order_pass` only
after the order is `queued` (`orders.py` line 549, after the status write), so a rejected order never
holds a key; there is no expiry path in `orders.py` (no `expire`/`ttl` symbol). Neither needs a guard.

## Test run

On `claude/verify-ip-1097` (code identical to `8331cc1`), Python 3.13, the installed lock environment:

| Command | Result |
|---|---|
| `python3 -m pytest -o addopts="-q --strict-markers" -rs` (unfiltered, after this pass's ledger edits) | exit 0: 2353 passed, 4 skipped, 0 failed (42 of them `browser`, Playwright/Chromium present). The 4 skips are the data-reason skips CLAUDE.md names, among them `test_defensive_audit_2026.py:122` (see O1) |
| `python3 -m pytest spacesim/tests/test_determinism.py spacesim/tests/test_import_guard.py spacesim/tests/test_behaviour_baseline.py` | exit 0: 92 passed |
| `python3 -m pytest spacesim/tests/test_doc_integrity.py spacesim/tests/test_test_origins.py` (after the ledger edits) | exit 0: 44 passed, 1 skipped (the generated-column check skips on a partial collection by design; it runs in the full suite). `python3 -m pytest --origin-report=rtm` leaves the Test column unchanged |
| `python3 -m pytest spacesim/tests/test_queue.py` | exit 0: 7 passed |
| Production tree | `git status --short spacesim/` empty; `git hash-object spacesim/engine/orders.py` = `c5ba62ec194cef6eac5850bc2153baeebdb91708`, the same as `origin/main` |

## Documentation audit

| Item | Exists | Accurate against the shipped app | Result |
|---|---|---|---|
| Operator-visible changes in the diff | None: one test file; no route, label, default, refusal message or vignette field changed | n/a | pass |
| `Manual impact: none` | Holds: the diff contains no production file. `docs/training/` untouched | n/a | pass |
| §15.1/§15.2 rows, Sources footers, tutorials | Package touched none; `test_vignette_tutorials.py` is part of the green full suite | n/a | pass |

## Scope audit

The implementing commit stayed inside `Files to Modify` (`spacesim/tests/test_queue.py`) plus the
named documentation (MBP, packages INDEX, ROADMAP, TWBS, the package header, backlog `BL-0454`,
journal #305, refactor plan §2). No production file touched.

## Findings

| ID | Description | Severity | Owner |
|---|---|---|---|
| F1 | The RTM `Impl. Package` cell of `FR-3110` did not name `IP-1097` (the package promised only the generated Test column). Corrected by this pass, as the skill's Output 3 allows (as VR-1095 F1, VR-1096 F1) | Low (closed here) | `09` (done) |
| O1 | Execute-time release of `_order_pass` and `_pass_bookings` is unguarded: M-B1, M-B1b and M-B2 all pass the non-browser suite. The only test written for it (`test_executed_command_releases_pass_booking`) skips on the seeded session. A regression would leak one dict entry per executed command over a long session, and a stale booking would eventually refuse commands with `pass_capacity_full` for a pass that is no longer queued. Outside `IP-1097` (which was scoped to the cancel step) | Low | `00-intake` → `07-implementation-planning` (test-only package: a non-skipping execute-path test, e.g. a `command` order with `via` ground station run through `advance_to` past its window, asserting the key and booking are gone) |
| O2 | The rewind/undo reset of `_order_pass` and `_pass_bookings` (`SessionManager._rebind`) is unguarded: M-B3 passes the non-browser suite. Stale keys after a rewind would count against pass capacity for orders that no longer exist | Low | same package as O1 |
| N1 | The package header `Status:` still reads `COMPLETE`; package files are not edited by `09` (as VR-1095 N1, VR-1096 N1) | Info | `00-pipeline-manager` |
| N2 | The new assertions read a private dict (`_order_pass`), as the package's Risks section notes; they move with the booking structure if `engine/orders.py` is split (refactor plan §9.2) | Info | `08-code-implementation` if it ever trips |
