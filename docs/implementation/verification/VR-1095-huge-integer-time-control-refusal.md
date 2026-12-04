# VR-1095 — Verification Report: A Huge Integer Time Target or Undo Count Is a 400, Not a 500 (NFR-1600, FR-4330)

> **Document ID:** VR-1095
> **Version:** 1.0
> **Status:** ✅ Final
> **Dependencies:** [IP-1095](../packages/IP-1095-huge-integer-time-control-refusal.md) v1.0
> **Referenced By:** [INDEX.md](INDEX.md), [00-master-build-plan.md](../00-master-build-plan.md), [packages/INDEX.md](../packages/INDEX.md)
> **Produces:** the `COMPLETE → VERIFIED` transition of `IP-1095`

[↑ Verification index](INDEX.md) · [Master Build Plan](../00-master-build-plan.md) · [Packages index](../packages/INDEX.md)

## Package

IP-1095 v1.0, implemented in PR #134 (squash merge `7780ace`, `BL-0457`). Tree verified: `origin/main`
at `c11d597` (2026-12-04). `spacesim/session/manager.py` and
`spacesim/tests/test_huge_integer_time_controls.py` are byte-identical between `7780ace` and `c11d597`
(the three later merges, IP-1096 to IP-1098, touch neither). Fresh session; took no part in planning
or building the package.

## Result

**VERIFIED**: 0 failed checks. 1 Low traceability correction made by this pass (F1), 2 Info notes,
and 3 adjacent-input observations outside the package's scope (A1 to A3), filed for triage.

## Definition of Done audit

| Item | Evidence | Result |
|---|---|---|
| All Tests to Add exist and pass; each seen failing first | `spacesim/tests/test_huge_integer_time_controls.py`: 31 tests (6 route cases, 6 manager cases, `set_clock`, the no-new-limit undo, 7 unchanged-rule cases, 10 accept cases) covering Tests to Add 1 to 4; 31 passed. Mutation in a scratch worktree (the `_require_finite` condition reverted to `... or not math.isfinite(value)`): 16 failed, exactly the 16 new-behaviour cases (6 routes, 6 manager, `set_clock`, huge undo, accept `huge`/`-huge`); the 15 unchanged-rule and ordinary-value cases still pass, as they should. Restored: 31 passed | pass |
| Full suite green; determinism, import guard green; baseline byte-identical | See Test run. `git diff 4bb92e3 c11d597 -- spacesim/tests/behaviour_baseline.json spacesim/engine/` is empty | pass |
| Each Objective row returns the expected status | Reproduced independently (own probe script, `TestClient(create_app(), raise_server_exceptions=False)`, started `leo-isr-denial`, White seat, raw JSON body): `advance` `t=±10**400` 400 ("beyond the exercise span" / "earlier than now"); `rewind` `t=±10**400` 400 (span reason); `undo` `n=-10**400` 400 ("undo count must be at least 1"); `undo` `n=10**400`, empty log, 400 ("nothing to undo") | pass |
| `git diff --stat` touches only `session/manager.py`, the new test file and docs | `git show 7780ace --stat`: `spacesim/session/manager.py` (+5/-2), the new test file, and nine documentation files (ROADMAP, MBP, TWB, packages INDEX, the package, backlog, journal, refactor plan, RTM) | pass |
| Documentation per Manual impact; §15.1/§15.2 in sync; status `COMPLETE` | See Documentation audit. MBP, packages INDEX and ROADMAP rows read `COMPLETE` before this pass | pass |

## Verification Checklist audit

| # | Item | Evidence | Result |
|---|---|---|---|
| 1 | `_require_finite` never calls `math.isfinite` on an `int`; message and `bool`/non-number rules unchanged | `manager.py` `_require_finite`: `isinstance(value, bool) or not isinstance(value, (int, float)) or (isinstance(value, float) and not math.isfinite(value))`; the f-string message is unchanged in the diff. `test_require_finite_still_refuses_what_it_refused_with_the_same_message` anchors the full message for `True`, `False`, `"1"`, `None`, `nan`, `±inf` | pass |
| 2 | Objective table reproduced independently: every row 400 | As DoD row 3 | pass |
| 3 | `spacesim/` diff outside the new test file is the one `_require_finite` hunk; no `engine/` diff | `git show 7780ace -- spacesim/`: one hunk in `manager.py` (docstring + condition), the new test file; nothing under `engine/` | pass |
| 4 | Determinism, import guard, behaviour baseline green; baseline JSON unchanged | Run by name (Test run); JSON unchanged since `4bb92e3` | pass |
| 5 | Each new test carries `verifies` with live IDs; RTM Test column equals the generated one | All 6 test functions carry `@pytest.mark.verifies("NFR-1600", "FR-4330")`; both are live baseline IDs; `test_test_origins.py` green. `python3 -m pytest --origin-report=rtm` reports "Test column regenerated (unchanged)" and leaves no diff; both rows name the new tests | pass |
| 6 | Manual impact `none` holds | `docs/training/08-http-api-reference.md` rows for `…/advance` and `…/rewind` · `…/undo` already promise a 400 with the reason for any target outside the span or `n` below 1; no label, message or procedure changed | pass |

## Requirements audit

| ID | Implemented | Tested | RTM | Result |
|---|---|---|---|---|
| `NFR-1600` | `SessionManager._require_finite` (`spacesim/session/manager.py`), reached by `advance_to`, `rewind_to`, `undo_last`, `set_clock` | `test_huge_integer_time_controls.py` (all 31) | Test column lists the new tests (generated); `Impl. Package` cell did not name `IP-1095`: added by this pass (F1) | pass |
| `FR-4330` | Same; the span and count refusals in `advance_to`/`rewind_to`/`undo_last` now decide for any `int` | Same; plus `test_a_huge_undo_count_with_entries_undoes_everything_like_any_count_above_the_log` for criterion 2 | As above (F1) | pass |

## Test run

All on `claude/verify-ip-1095` (code identical to `c11d597`), Python 3, the installed lock environment:

| Command | Result |
|---|---|
| `python3 -m pytest -q` (unfiltered) | exit 0: 2353 passed, 4 skipped, 0 failed (2357 collected, 42 of them `browser`, Playwright/Chromium present), run after this pass's ledger edits |
| `python3 -m pytest spacesim/tests/test_determinism.py spacesim/tests/test_import_guard.py spacesim/tests/test_behaviour_baseline.py` | exit 0: 92 passed |
| `python3 -m pytest spacesim/tests/test_doc_integrity.py spacesim/tests/test_test_origins.py` (after this pass's ledger edits) | exit 0: 44 passed, 1 skipped (the generated-column check skips on a partial collection by design; it runs in the full suite) |
| `python3 -m pytest spacesim/tests/test_vignette_tutorials.py` | exit 0: 115 passed |
| `python3 -m pytest spacesim/tests/test_huge_integer_time_controls.py` | 31 passed (16 failed with the fix reverted) |

## Documentation audit

| Item | Exists | Accurate against the shipped app | Result |
|---|---|---|---|
| Operator-visible changes in the diff | No new route, label, message or default; only a 500 became the already-documented 400 | n/a | pass |
| `08-http-api-reference.md` advance/rewind/undo rows | Yes (lines 28, 29) | Driven by the probe: every out-of-span or below-1 integer, however large, is a 400 with the reason, as written | pass |
| Refusal messages | Unchanged existing messages (span, earlier than now, at least 1, nothing to undo) | Compared verbatim in the probe | pass |
| §15.1/§15.2, Sources footers, tutorials | Package touched none; `test_vignette_tutorials.py` green | n/a | pass |

## Scope audit

The implementing commit stayed inside `Files to Create`/`Files to Modify` plus the named
documentation. No production file other than `session/manager.py`.

## Adjacent-input probe (outside this package's scope)

Probed on `c11d597` with raw JSON bodies; none of these is a defect of `IP-1095`, which named only
`/advance`, `/rewind`, `/undo` and the manager methods behind them.

| Input | Result |
|---|---|
| `/advance`, `/rewind`, `/undo` with `true`, `"1"`, a 401-digit string, `1e400`, `-1e400`, `0`, `-1`, `1.0` | 400 with a reason, every case |
| same three with `1.5e308` | 422 (`int_parsing_size`, pydantic): a client error, not a 500 |
| `/step` `dt_sim_s` `±10**400`; `/clock` `rate` `±10**400`, running and paused | 422 (pydantic `float_type`), as the package states |
| `/aar/playback/start` and `/speed` with `speed=10**400` | 400 (route guard); `/advance` `dt_s=10**400` 422 |
| `/inject` `at_sim_t=±10**400` | 200; the session then steps, undoes, saves and reloads normally (A2) |
| `/api/sessions` `seed=±10**400` | 200 (session created) |
| `GET /eventlog?since_seq`, `/aar/at?seq`, `/aar/objectives?seq`, `/activity/{cell}?past_window_s`/`future_window_s` with `10**400` | 200 |
| `POST /creator/seats` `count=10**400` (White) | **500** (A1); under no memory limit the probe process was killed by the OOM killer |
| `PlaybackSession._finite("speed", 10**400)` (direct call) | **`OverflowError`**, the same pattern as `BL-0457` (A3); unreachable over HTTP, where the guard (400) or pydantic (422) refuses first |

## Findings

| ID | Description | Severity | Owner |
|---|---|---|---|
| F1 | The RTM `Impl. Package` cells of `FR-4330` and `NFR-1600` did not name `IP-1095` (the package promised only the generated Test column). Corrected by this pass, as the skill's Output 3 allows | Low (closed here) | `09` (done) |
| N1 | The package header `Status:` still reads `COMPLETE`; package files are not edited by `09` (as VR-1093 N1) | Info | `00-pipeline-manager` |
| N2 | `CLAUDE.md` still says 94 packages; left for the owner's count update after `IP-1095`…`IP-1098` are verified, by instruction | Info | owner |
| A1 | `POST /creator/seats` builds `count` seat ids with no upper bound (`SessionManager.declare_seats`): `count=10**400` is a 500 and any large count exhausts memory, a White-seat denial of service on the LAN server. `BL-0439` covers a negative count only | Medium (new; outside scope) | `00-intake` → `07` |
| A2 | `/inject` accepts any `at_sim_t`, including ones far outside the exercise span, with 200; no crash follows (step, undo, save and reload all succeed), but a target beyond the span can never fire, and the White operator is not told so. Whether a past or out-of-span `at_sim_t` should be refused is a requirements question | Low (new; outside scope) | `00-intake` → `04`/`07` |
| A3 | `PlaybackSession._finite` (`session/aar.py`) still calls `math.isfinite` on an `int`; the non-HTTP backstop raises `OverflowError` on a huge int, the defect `IP-1095` fixed in the manager | Low (new; outside scope) | `00-intake` → `07` |
