# IP-1097 — The Queue Test Asserts That Cancel Releases the Per-Order Pass Key (FR-3110)

> **Package ID:** IP-1097
> **Version:** 1.0
> **Status:** COMPLETE 2026-12-04 (`08-code-implementation`; awaiting an independent fresh-session `09-package-verification`, the only stage that may write `VERIFIED`) — authored 2026-12-04 by `07-implementation-planning` (refactor packet C5, `BL-0454`; `READY` before that). Every dependency is `VERIFIED`.
> **Authorization (MSTR-006 §3):** **given.** The project owner answered "Yes to all" to authorizing the Low defect packages on 2026-12-04 (refactor plan §6 C5; recorded in [`pipeline-journal.md`](../../pipeline/pipeline-journal.md) run #303, and for this package run #305). Authoring is not itself the authorization; that recorded decision is.
> **Dependencies:** [IP-1052](IP-1052-order-param-hardening.md) (`VERIFIED`; it hardened the plan step that books `_pass_bookings`/`_order_pass`, which the test exercises).
> **Referenced By:** [00-master-build-plan.md](../00-master-build-plan.md), [packages/INDEX.md](INDEX.md), [`01-technical-work-breakdown.md`](../01-technical-work-breakdown.md) ("Refactor packet C5: `BL-0454`"); source: [`backlog.md`](../../pipeline/backlog.md) `BL-0454`, [`refactor-plan.md`](../../pipeline/refactor-plan.md) §2 (C3b).
> **Produces:** one added assertion (plus a precondition assertion) in `test_pass_capacity_limits_commands_per_window`; **no production code**.
> **Feature Mapping:** [FS-101 — Mission Planning](../../features/FS-101-mission-planning.md) (`FR-3110`/`FR-3120`, cancel before uplink)
> **Related Topics:** [`spacesim/engine/orders.py`](../../../spacesim/engine/orders.py) (`OrderSystem.cancel`, `_order_pass`, `_pass_bookings`), [`spacesim/tests/test_queue.py`](../../../spacesim/tests/test_queue.py)

[↑ Master Build Plan](../00-master-build-plan.md) · [Packages index](INDEX.md) · [Docs index](../../INDEX.md)

*Test-strength package (one Low finding). Prose only; no code in this document.*

---

## Package ID

IP-1097 (remediation series after `IP-1096`).

## Title

The queue test asserts that cancel releases the per-order pass key.

## Objective

**As built at `d863499`.** `test_pass_capacity_limits_commands_per_window` ends with a cancel
step. After `mgr.cancel_order("blue", accepted[0].id)` it computes
`_ = (mgr.osys.orders[accepted[0].id].cell, wins[0][0])` under the comment "won't be in
`_order_pass` anymore", and never asserts it. The claim of `BL-0454` is correct: the tuple is
discarded and nothing checks that the cancelled order's key left `OrderSystem._order_pass`.

Production does release it: `OrderSystem.cancel` pops `_order_pass[order_id]` and decrements the
pass booking. The one existing assertion on the cancel step, the decremented
`_pass_bookings` count, does not depend on the pop (a `.get` in its place leaves it green), so
a regression that leaves a stale `_order_pass` entry (an unbounded leak across a long session,
and a wrong key if the order id were reused) passes today. This package makes the test catch it.

## Feature Reference

[FS-101](../../features/FS-101-mission-planning.md) `FR-3110`: a planned command stays
cancellable until uplink, and cancelling frees its slot. No change to the spec.

## Requirements Covered

| ID | How |
|---|---|
| `FR-3110` | The test already carries `@pytest.mark.verifies("FR-3110")`; it now also checks the bookkeeping that makes "cancel frees the slot" true. |

None added.

## Architecture Components

- **C1 Engine** (`engine/orders.py`): read only, **not changed**.
- Tests only (`spacesim/tests/test_queue.py`). The import guard and determinism gate are unaffected.

## Interfaces

None changed.

### Design Decisions

1. **Assert the key's absence, as the comment says.** After the cancel: `accepted[0].id not in
   mgr.osys._order_pass`. The existing `_pass_bookings` assertion is kept unchanged.
2. **Add a precondition so the new assertion cannot pass vacuously.** Before the cancel:
   `accepted[0].id in mgr.osys._order_pass`. Without it, an order that never entered the dict
   would satisfy the new assertion.
3. **Replace only the no-op line.** The discarded `_ = (...)` tuple is the unfinished stub the
   backlog row names and is not an assertion; it is replaced by the new assertion. No existing
   assertion is weakened or removed.
4. **Evidence is a mutation check, not a failing-first run.** Production is correct, so the new
   assertion passes on the first run; the proof it has teeth is a temporary break of
   `OrderSystem.cancel` (the pop becomes a `.get`), which the old test survives and the new test
   fails. The production tree is restored byte-identical (same blob hash).

## Files to Create

None.

## Files to Modify

- `spacesim/tests/test_queue.py`: the cancel step of `test_pass_capacity_limits_commands_per_window`.

No production file changes.

## Implementation Tasks

1. Add the two assertions; confirm they pass against current production.
2. Mutation check: in `OrderSystem.cancel`, temporarily replace `self._order_pass.pop(order_id, None)`
   with `self._order_pass.get(order_id)`; run the previous version of the test (passes) and the new
   one (fails at the new assertion); restore `engine/orders.py` and confirm the blob hash is unchanged.
3. Run the full suite plus `test_determinism.py`, `test_import_guard.py` and the behaviour baseline.
4. Do the documentation updates, then mark `COMPLETE`.

## Tests to Add

None new. One test strengthened: `test_pass_capacity_limits_commands_per_window`
(`@pytest.mark.verifies("FR-3110")`, unchanged tag), with the two assertions of Design Decisions 1 and 2.

## Documentation Updates

- **Manual impact:** none — reason: test-only change; no operator-visible behaviour.
- `docs/requirements/03-requirements-traceability-matrix.md`: Test column regenerated with
  `python3 -m pytest --origin-report=rtm`; no change is expected (no test added, renamed or retagged).
- MBP row and tally, `packages/INDEX.md`, ROADMAP row, TWBS section, this header; backlog `BL-0454`;
  journal row; refactor plan §2.

## Definition of Done

- Both assertions exist and pass on current production code.
- The mutation check is recorded: old test green, new test red, production restored byte-identical.
- Full suite green; `test_determinism.py`, `test_import_guard.py` green; `behaviour_baseline.json` unchanged.
- `git diff --stat` touches only `spacesim/tests/test_queue.py` under `spacesim/`, plus the docs; no `engine/` diff.
- Documentation updated per Manual impact. Status `COMPLETE`.

## Verification Checklist

1. `git diff` of `spacesim/` is the one hunk in `test_queue.py`; no existing assertion removed or weakened.
2. Repeat the mutation check: the new assertion fails, the pre-change test passes; restore.
3. `engine/orders.py` is byte-identical to `main`.
4. `test_determinism.py`, `test_import_guard.py`, `test_behaviour_baseline.py` green.
5. The RTM Test column equals the generated one; the test keeps a live `verifies` ID.

## Dependencies

`IP-1052`, `VERIFIED`. No package depends on this one.

## Risks

Low. The assertions read a private dict (`_order_pass`) of the engine; the test already reads the
sibling `_pass_bookings`, so no new coupling class. If the booking structure is refactored (refactor
plan §9.2 splits `engine/orders.py`), the assertion moves with it.

## Rollback Considerations

Revert the commit; it is two lines in one test.
