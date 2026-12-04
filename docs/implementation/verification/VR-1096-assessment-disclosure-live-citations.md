# VR-1096 — Verification Report: The Competency Report's Disclosure Cites Live Sources, Not Retired Documents (FR-10110)

> **Document ID:** VR-1096
> **Version:** 1.0
> **Status:** ✅ Final
> **Dependencies:** [IP-1096](../packages/IP-1096-assessment-disclosure-live-citations.md) v1.0
> **Referenced By:** [INDEX.md](INDEX.md), [00-master-build-plan.md](../00-master-build-plan.md), [packages/INDEX.md](../packages/INDEX.md)
> **Produces:** the `COMPLETE → VERIFIED` transition of `IP-1096`

[↑ Verification index](INDEX.md) · [Master Build Plan](../00-master-build-plan.md) · [Packages index](../packages/INDEX.md)

## Package

IP-1096 v1.0, implemented in PR #135 (squash merge `d863499`, `BL-0453`). Tree verified: `origin/main`
at `44500c1` (2026-12-04, after PR #138). `spacesim/session/assessment.py` and
`spacesim/tests/test_assessment_disclosure.py` are byte-identical between `d863499` and `44500c1`
(the later merges, IP-1097, IP-1098 and VR-1095, touch neither). Fresh session; took no part in
planning or building the package.

## Result

**VERIFIED**: 0 failed checks. 1 Low traceability correction made by this pass (F1), 1 Low
training-manual finding that predates the package (M1, the WCM-11 paraphrase the package itself
noted), and 2 Info notes.

## Definition of Done audit

| Item | Evidence | Result |
|---|---|---|
| All Tests to Add exist and pass; each failing one seen failing first | `spacesim/tests/test_assessment_disclosure.py`: 4 tests, one per Tests to Add item (1 `test_retired_entries_are_read_from_the_docs_index`, 2 `test_disclosure_names_no_retired_document`, 3 `test_disclosure_cites_fs201_validity_checks_and_gds05_fr_a1`, 4 `test_disclosure_keeps_its_meaning_and_every_report_carries_it_verbatim`); 4 passed. Mutation in a scratch worktree of `44500c1`, `DISCLOSURE` restored to its pre-package text: tests 2 and 3 fail (retired ID named; live citations absent), tests 1 and 4 pass, as they should (the guard and the meaning are unaffected). Restored: 4 passed. Further mutations, each failing exactly the test meant to catch it: drop "Not a leaderboard score; " (test 4); Red's report given `""` (test 4); append ", DOM-002" (test 2); append "docs/domains/" (test 2) | pass |
| Full suite green; determinism, import guard green; baseline byte-identical | See Test run. `git diff d863499^ 44500c1 -- spacesim/tests/behaviour_baseline.json spacesim/engine/` is empty | pass |
| `git diff --stat` touches only `session/assessment.py` (the `DISCLOSURE` lines), the new test file, and the docs | `git show d863499 --stat`: `spacesim/session/assessment.py` (+3/-3, the one `DISCLOSURE` hunk), the new test file (+80), and nine documentation files (ROADMAP, MBP, TWB, packages INDEX, the package, backlog, journal, refactor plan, RTM) | pass |
| Documentation per Manual impact; §15.1/§15.2 in sync; status `COMPLETE` | See Documentation audit. MBP, packages INDEX and ROADMAP rows read `COMPLETE` before this pass | pass |

## Verification Checklist audit

| # | Item | Evidence | Result |
|---|---|---|---|
| 1 | The `DISCLOSURE` diff changes only the two citations; every other word is the same | Word diff of the evaluated constant before (`d863499^`) and after: `- (DOM-005 §5)` → `+ (FS-201 Validity checks)` and `- DOM-002 §5).` → `+ GDS-05 FR-A1).`; nothing else. The line breaks moved but the concatenated text is otherwise identical | pass |
| 2 | No retired ID or path from `docs/INDEX.md` appears in `DISCLOSURE`; the cited sources exist and say what the string attributes to them | `docs/INDEX.md` Retired documents lists IDs `DOM-001`…`DOM-009` and 21 former paths; none is in the string (test 2, and own regex check of the served JSON). [FS-201](../../features/FS-201-competency-assessment.md) "Validity checks" (line 113) defines face validity as check 1 and the disclosure rule "A metric that has only passed face validity (check 1) should be reported as such": supports "Face validity only". [GDS-05](../../architecture/05-functional-requirements.md) `FR-A1` (line 296): "Competency rubric tiers shall be computed automatically per dimension, never aggregated into a composite score. *(→ FR-10110; ADR-0032)*": supports "never aggregated (ADR-0032, …)". `ADR-0032-descriptive-rubric-not-automated-scoring.md` exists | pass |
| 3 | `git diff` of `spacesim/` outside the new test file is the one `DISCLOSURE` hunk; no `engine/` diff | `git show d863499 -- spacesim/`: one hunk in `session/assessment.py` lines 37 to 41; nothing under `engine/` | pass |
| 4 | Determinism, import guard, behaviour baseline green; baseline JSON unchanged | Run by name (Test run); JSON unchanged since `d863499^` | pass |
| 5 | Each new test carries `verifies` with a live ID; RTM Test column equals the generated one | All 4 carry `@pytest.mark.verifies("FR-10110")`, a live baseline ID; `test_test_origins.py` green. The `FR-10110` Test cell names all 4 tests; `python3 -m pytest --origin-report=rtm` leaves the Test column unchanged. The `Impl. Package` cell did not name `IP-1096`: added by this pass (F1) | pass |
| 6 | Manual impact `none` holds (no manual quotes the string) | `grep` of `docs/training/`, `docs/manual/`, `tools/` and `.claude/skills/` for "Face validity", "DOM-005 §5", "DOM-002 §5" and `assessment-disclosure`: no hit. The only training reference is WCM-11's own-words description (see M1) | pass |

## Requirements audit

| ID | Implemented | Tested | RTM | Result |
|---|---|---|---|---|
| `FR-10110` | `spacesim/session/assessment.py::DISCLOSURE`, carried by `assessment_report` (line 172) for `blue` and `red`; served unchanged by `InProcessSessionAPI.assessment_report` and `GET /api/sessions/{sid}/assessment`; copied as is into the research export by `tools/research_batch.py` | `test_assessment_disclosure.py` (all 4); `test_assessment.py` still green | Test column lists the 4 new tests (generated); `Impl. Package` cell named `IP-2010` and `IP-1335` only: `IP-1096` added by this pass (F1) | pass |

## Independent checks (requested for this pass)

| Check | Evidence | Result |
|---|---|---|
| Both report paths carry the string | Own probe, `TestClient(create_app())`, White creates and starts `leo-isr-denial` (`sess-1`), `GET /api/sessions/sess-1/assessment`: `blue.disclosure` and `red.disclosure` both equal `assessment.DISCLOSURE` and read "Face validity only (FS-201 Validity checks) — tier boundaries below are documented first-cut design choices, not empirically validated thresholds. Not a leaderboard score; dimensions are not commensurable and are never aggregated (ADR-0032, GDS-05 FR-A1)."; no `DOM-` token anywhere in the response. The console (`app.js` `refreshAssessment`) shows `rep.blue.disclosure`, falling back to Red's | pass |
| No retired document ID or path in `spacesim/` production code or content | `git grep -nE 'DOM-00[1-9]\|docs/domains\|docs/build-spec\|docs/design/\|docs/implementations/\|DOCUMENTATION-PLAN\|handoff-release-2\|FUTURE-WORK\|AUDIT-2026-06\|memory\.md' 44500c1 -- spacesim/ ':!spacesim/tests/'`: three hits only, all to the live successor `docs/reviews/AUDIT-2026-06-COMMANDS.md` (`engine/buscommands.py:159`, `engine/effects.py:48` by bare file name, `engine/engage.py:95`), not to the retired root-level path. No hit in `spacesim/content/` or `spacesim/tests/` | pass |
| Meaning preserved | Word diff (Checklist 1): only the two parenthetical citations changed; the four claims are word-for-word the same | pass |
| Screenshot or manual tooling quoting the old string | `tools/render_manual.py` (the manual screenshot renderer) and `.claude/skills/run-spacesim/driver.py` contain no assessment or disclosure text; the `docs/manual/` images are rendered mock-ups that do not include the Competency assessment panel (viewed `13-doctrine-and-aar.png`) | pass |
| WCM-11 paraphrase (the implementer's note) | Confirmed: see M1 | finding (predates package) |

## Test run

All on `claude/verify-ip-1096` (code identical to `44500c1`), Python 3, the installed lock environment:

| Command | Result |
|---|---|
| `python3 -m pytest -q` (unfiltered) | exit 0: 2353 passed, 4 skipped, 0 failed (42 of them `browser`, Playwright/Chromium present), run after this pass's ledger edits (an earlier run before the edits also exited 0) |
| `python3 -m pytest spacesim/tests/test_determinism.py spacesim/tests/test_import_guard.py spacesim/tests/test_behaviour_baseline.py` | exit 0: 92 passed |
| `python3 -m pytest spacesim/tests/test_doc_integrity.py spacesim/tests/test_test_origins.py` (after this pass's ledger edits) | exit 0: 44 passed, 1 skipped (the generated-column check skips on a partial collection by design; it runs in the full suite). `python3 -m pytest --origin-report=rtm`: "Test column regenerated (unchanged)" |
| `python3 -m pytest spacesim/tests/test_vignette_tutorials.py` | exit 0: 115 passed |
| `python3 -m pytest spacesim/tests/test_assessment.py spacesim/tests/test_assessment_disclosure.py` | exit 0: 17 passed (4 new; with the string reverted, 2 failed) |

## Documentation audit

| Item | Exists | Accurate against the shipped app | Result |
|---|---|---|---|
| Operator-visible changes in the diff | One: the disclosure line text under the White Competency assessment panel; no route, label, default or refusal message changed | Driven over HTTP (Independent checks): both cells carry the new text | pass |
| Manual text quoting the line | None quotes it; `12-white-cell-manual.md` WCM-11 describes it in its own words, and that description was already inaccurate before the package (M1) | n/a to this package | pass (M1 filed) |
| §15.1/§15.2 rows | `15-manual-traceability.md` line 87 (§15.1 "Competency assessment" → WCM-11) and line 171 (§15.2 WCM-11 → `session/assessment.py`, `/assessment`) agree; unchanged and still correct | Yes | pass |
| WCM-11 Sources footer | `session/assessment.py` (`score_custody_quality`/`score_window_discipline`/`score_belief_truth_divergence`/`assessment_report`), `GET /api/sessions/{sid}/assessment`, FS-201: all resolve | Yes | pass |
| Tutorials | Package touched none; `test_vignette_tutorials.py` green | n/a | pass |

## Scope audit

The implementing commit stayed inside `Files to Create`/`Files to Modify` plus the named
documentation. No production file other than `session/assessment.py`, and in it only the
`DISCLOSURE` constant.

## Findings

| ID | Description | Severity | Owner |
|---|---|---|---|
| F1 | The RTM `Impl. Package` cell of `FR-10110` did not name `IP-1096` (the package promised only the generated Test column). Corrected by this pass, as the skill's Output 3 allows (as VR-1095 F1) | Low (closed here) | `09` (done) |
| M1 | `docs/training/12-white-cell-manual.md` WCM-11 (lines 281 to 283) says: "the disclosure line beneath them states plainly that the aware/unaware split on belief-truth divergence is a design choice (reusing the engage weapons-quality threshold as the "operator-visibly-marginal" band), not a validated psychometric boundary". The string has never said that: since its introduction (`b2e1cde`, 2026-07-04) it has said only "tier boundaries below are documented first-cut design choices, not empirically validated thresholds", before and after this package, and it names neither the aware/unaware split nor the engage threshold. The underlying fact is true of the code (`assessment.py` line 157 compares against `WEAPONS_QUALITY_THRESHOLD` for the aware count, and the `score_belief_truth_divergence` docstring says so), but the manual attributes it to the on-screen line. Not introduced by `IP-1096`; the package recorded it under Manual impact. Fix is in the manual (describe what the line says) or a requirements decision to extend the string | Low (pre-existing; outside scope) | `00-intake` → `08-training-manual-authoring` |
| N1 | The package header `Status:` still reads `COMPLETE`; package files are not edited by `09` (as VR-1095 N1) | Info | `00-pipeline-manager` |
| N2 | Test 1 asserts every retired ID starts with `DOM-`. If a later retirement lists a non-`DOM-` ID in `docs/INDEX.md`, this guard fails although the disclosure is still correct; the test would then need widening, not the string | Info | `08-code-implementation` if it ever trips |
