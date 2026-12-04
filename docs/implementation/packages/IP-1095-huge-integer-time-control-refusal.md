# IP-1095 — A Huge Integer Time Target or Undo Count Is a 400, Not a 500 (NFR-1600, FR-4330)

> **Package ID:** IP-1095
> **Version:** 1.0
> **Status:** COMPLETE 2026-12-04 (`08-code-implementation`; awaiting an independent fresh-session `09-package-verification`, the only stage that may write `VERIFIED`) — authored 2026-12-04 by `07-implementation-planning` (refactor packet C5, `BL-0457`; `READY` before that). Every dependency is `VERIFIED`.
> **Authorization (MSTR-006 §3):** **given.** The project owner answered "Yes to all" to authorizing the Low defect packages on 2026-12-04 (refactor plan §6 C5; recorded in [`pipeline-journal.md`](../../pipeline/pipeline-journal.md) run #303). Authoring is not itself the authorization; that recorded decision is.
> **Dependencies:** [IP-1074](IP-1074-white-control-correctness.md), [IP-1075](IP-1075-undo-clock-floor.md), [IP-1076](IP-1076-time-bound-and-console-refusals.md), [IP-1082](IP-1082-white-control-nonfinite-input-and-toolbar-refusal.md) (all `VERIFIED`).
> **Referenced By:** [00-master-build-plan.md](../00-master-build-plan.md), [packages/INDEX.md](INDEX.md), [`01-technical-work-breakdown.md`](../01-technical-work-breakdown.md) ("Refactor packet C5: `BL-0457`"); source: [`backlog.md`](../../pipeline/backlog.md) `BL-0457`, [`refactor-plan.md`](../../pipeline/refactor-plan.md) §12.2 (C3l).
> **Produces:** a manager-level finite check that treats every `int` as finite, so a time target or undo count too large for a float reaches the existing span or count refusal (`ValueError`, HTTP 400) instead of escaping as `OverflowError` (HTTP 500).
> **Feature Mapping:** [FS-106 — White Cell Dashboard](../../features/FS-106-white-cell-dashboard.md) v2.4 (advance, rewind, undo)
> **Related Topics:** [`spacesim/session/manager.py`](../../../spacesim/session/manager.py) (`_require_finite`), [`spacesim/session/inprocess.py`](../../../spacesim/session/inprocess.py), [`spacesim/ui_web/server.py`](../../../spacesim/ui_web/server.py)

[↑ Master Build Plan](../00-master-build-plan.md) · [Packages index](INDEX.md) · [Docs index](../../INDEX.md)

*Bug-fix package (one Low defect). Prose only; no code in this document.*

---

## Package ID

IP-1095 (remediation series after `IP-1094`; the White time controls it fixes were built by `IP-1074`–`IP-1076` and `IP-1082`).

## Title

A huge integer time target or undo count is refused with 400, not a 500.

## Objective

**Reproduction at `4bb92e3`** (`TestClient(create_app(), raise_server_exceptions=False)`, a started
`leo-isr-denial` session, White seat, body posted as text):

| Request | Expected | As built |
|---|---|---|
| `POST …/advance` `{"t": 10**400}` / `{"t": -10**400}` | 400, span reason (`FR-4330` criterion 3) | **500** |
| `POST …/rewind` `{"t": 10**400}` / `{"t": -10**400}` | 400, span reason (criterion 1) | **500** |
| `POST …/undo` `{"n": -10**400}` | 400, "undo count must be at least 1" | **500** |
| `POST …/undo` `{"n": 10**400}`, empty event log | 400, "nothing to undo" (criterion 2) | **500** |

**Cause.** `SessionManager._require_finite` calls `math.isfinite(value)` on an `int`. Python converts
the `int` to a `float` first, and above about 1.8e308 that raises `OverflowError`, not `ValueError`.
`InProcessSession` maps only `ValueError` to a refused `Ack`, so the error escapes as a 500. JSON
decoding keeps a 309-digit integer as an `int`, and the pydantic `int` fields of `TimeRequest` and
`UndoRequest` accept it. `step` has its own check that avoids `math.isfinite` (C3l, §12.2) and is
already safe; the `/clock` route's `rate` is a pydantic `float`, which refuses such a value with 422.

After this package an `int` is finite by definition, so the existing span and count checks decide,
with their existing messages.

## Feature Reference

[FS-106](../../features/FS-106-white-cell-dashboard.md) v2.4 — the White time controls (advance,
rewind, undo) and their refusals. No change to the spec.

## Requirements Covered

| ID | How |
|---|---|
| `NFR-1600` | A malformed or absurd request is a client error with a reason, never a server error. |
| `FR-4330` | The out-of-span target or the nothing-to-undo case is refused and the clock is unchanged, however large the integer. |

Both are already cited by `IP-1076`/`IP-1082`; none added.

## Architecture Components

- **C2 Session Layer** (`session/manager.py::SessionManager._require_finite`): the only behaviour change.
- **C4 Operator Console** (`ui_web/server.py`): unchanged; the routes already map a refused `Ack` to 400.
- The engine is untouched; the import guard is unaffected.

## Interfaces

- **INT-0001** (HTTP): `POST …/advance`, `…/rewind`, `…/undo` return 400 with the existing reason for
  any integer outside the span or below 1, never 500. Response shapes unchanged.
- `SessionManager.advance_to`, `rewind_to`, `undo_last`, `set_clock`: raise `ValueError`, never
  `OverflowError`, for any `int` argument.

### Design Decisions

1. **Fix at the shared check, not per caller.** `_require_finite` treats an `int` (not a `bool`) as
   finite and calls `math.isfinite` only on a `float`. The refusal message and the rule for `bool`,
   non-numbers, `NaN` and infinities are unchanged.
2. **No new limit.** A huge positive undo count on a session that has entries behaves like any
   count above the number of entries: it undoes everything and lands on the start epoch
   (`FR-4330` criterion 2, `Simulation.undo_last` already clamps). A huge rate passed to
   `set_clock` directly is refused by the existing `(0, MAX_CLOCK_RATE]` rule when running, and is
   ignored when pausing, like any finite rate (the rule `IP-1082` pinned).
3. **Determinism.** Session layer only; no engine, RNG or clock involvement. Valid inputs take the
   same path as before.

## Files to Create

- `spacesim/tests/test_huge_integer_time_controls.py`.

## Files to Modify

Checked against the tree at `4bb92e3`:

- `spacesim/session/manager.py`: `_require_finite` (line 462, the `math.isfinite` test at line 466).

No other production file changes.

## Implementation Tasks

1. Mark the package `IN PROGRESS` (header, MBP row, `packages/INDEX.md`, ROADMAP) before editing.
2. Write the tests below and see them fail first with `OverflowError` / 500.
3. Implement Design Decision 1.
4. Run the full suite plus `test_determinism.py`, `test_import_guard.py` and the behaviour baseline
   (byte-identical). Fix only defects this package introduced.
5. Do the documentation updates, then mark `COMPLETE`.

## Tests to Add

`spacesim/tests/test_huge_integer_time_controls.py`, every test `@pytest.mark.verifies("NFR-1600", "FR-4330")`:

1. **Routes.** For `advance` (`t`), `rewind` (`t`) with `±10**400`, and `undo` (`n`) with
   `-10**400` and, on a session with an empty event log, `10**400`: HTTP 400 with a non-empty
   reason naming the span or count, and the session state (clock, anchors, event-log length)
   unchanged; the session still reads 200.
2. **Manager.** `advance_to`, `rewind_to`, `undo_last` with the same values raise `ValueError`
   (not `OverflowError`), state unchanged; `set_clock(True, 10**400)` raises `ValueError`.
3. **No new limit.** On a session with event-log entries, `undo_last(10**400)` lands on the start
   epoch, the same result as `undo_last(len(entries) + 1)` on a twin session.
4. **Unchanged rules.** `_require_finite` still refuses `True`, `"1"`, `NaN`, `±inf` with the same
   message, and accepts ordinary `int` and `float` values.

## Documentation Updates

- **Manual impact:** none — reason: `docs/training/08-http-api-reference.md` (advance, rewind, undo
  rows) already says anything outside the span or below 1 "is a 400 with the reason"; this package
  makes that true for very large integers. No label, message or procedure changes; §15.1 rows
  unchanged.
- `docs/requirements/03-requirements-traceability-matrix.md`: Test column regenerated with
  `python3 -m pytest --origin-report=rtm` (the suite fails on a stale column).
- MBP row and tally, `packages/INDEX.md`, ROADMAP row, this header; backlog `BL-0457`; journal row.
- `docs/architecture/code-map.md`: no change (the manager bullet does not describe the check).

## Definition of Done

- All Tests to Add exist and pass; each was seen failing first for the stated reason.
- Full suite green, no previously passing test now failing; `test_determinism.py`,
  `test_import_guard.py` green; `behaviour_baseline.json` byte-identical.
- Each row of the Objective's table returns the expected status.
- `git diff --stat` touches only `session/manager.py`, the new test file, and the docs.
- Documentation created/updated per Manual impact, and §15.1/§15.2 rows in sync with the shipped
  change (or each hand-off recorded as a Manual-impact item). Status `COMPLETE`.

## Verification Checklist

1. `_require_finite` never calls `math.isfinite` on an `int`; its message and its `bool`/non-number
   rules are unchanged (read the diff).
2. Reproduce the Objective's table independently at the package head: every row 400.
3. `git diff` of `spacesim/` outside the new test file is the one `_require_finite` hunk; no
   `engine/` diff.
4. `test_determinism.py`, `test_import_guard.py`, `test_behaviour_baseline.py` green, baseline JSON
   unchanged.
5. Each new test carries `@pytest.mark.verifies` with live IDs; the RTM Test column equals the
   generated one.
6. Documentation in sync: Manual impact `none` holds (the HTTP reference rows already promise 400).

## Dependencies

`IP-1074`, `IP-1075`, `IP-1076`, `IP-1082`, all `VERIFIED`. No package depends on this one.

## Risks

Low. The only widened path is an `int` that previously crashed; every such value now reaches a
check that already existed. Nothing that worked before changes. `session/manager.py` is also the
target of the planned A5a split (refactor plan §9.1); land this first or rebase it.

## Rollback Considerations

Revert the commit; the fix is one expression in one function and the tests are a new file.
