# IP-1096 — The Competency Report's Disclosure Cites Live Sources, Not Retired Documents (FR-10110)

> **Package ID:** IP-1096
> **Version:** 1.0
> **Status:** COMPLETE 2026-12-04 (`08-code-implementation`; awaiting an independent fresh-session `09-package-verification`, the only stage that may write `VERIFIED`) — authored 2026-12-04 by `07-implementation-planning` (refactor packet C5, `BL-0453`; `READY` before that). Every dependency is `VERIFIED`.
> **Authorization (MSTR-006 §3):** **given.** The project owner answered "Yes to all" to authorizing the Low defect packages on 2026-12-04 (refactor plan §6 C5; recorded in [`pipeline-journal.md`](../../pipeline/pipeline-journal.md) run #303, and for this package run #304). Authoring is not itself the authorization; that recorded decision is.
> **Dependencies:** [IP-2010](IP-2010-competency-assessment.md) (`VERIFIED`).
> **Referenced By:** [00-master-build-plan.md](../00-master-build-plan.md), [packages/INDEX.md](INDEX.md), [`01-technical-work-breakdown.md`](../01-technical-work-breakdown.md) ("Refactor packet C5: `BL-0453`"); source: [`backlog.md`](../../pipeline/backlog.md) `BL-0453`, [`refactor-plan.md`](../../pipeline/refactor-plan.md) §11.6 finding 5 and §2 (C4).
> **Produces:** a `DISCLOSURE` string that cites FS-201 "Validity checks" and GDS-05 `FR-A1` where it cited the retired validation and assessment domain documents, with its meaning unchanged.
> **Feature Mapping:** [FS-201 — Competency Assessment](../../features/FS-201-competency-assessment.md) (System Behaviour "Validation discipline", "Validity checks")
> **Related Topics:** [`spacesim/session/assessment.py`](../../../spacesim/session/assessment.py) (`DISCLOSURE`, `assessment_report`), [`spacesim/ui_web/static/app.js`](../../../spacesim/ui_web/static/app.js) (the Competency assessment panel's disclosure line)

[↑ Master Build Plan](../00-master-build-plan.md) · [Packages index](INDEX.md) · [Docs index](../../INDEX.md)

*Bug-fix package (one Low defect). Prose only; no code in this document.*

---

## Package ID

IP-1096 (remediation series after `IP-1095`; the report it corrects was built by `IP-2010`).

## Title

The competency report's disclosure cites live sources, not retired documents.

## Objective

**As built at `7780ace`.** `session/assessment.py::DISCLOSURE` is embedded verbatim in every
cell's `assessment_report` entry (`"disclosure"`), served by `GET /api/sessions/{sid}/assessment`
and shown under the White Cell Competency assessment panel. It cites two documents by ID: the
retired validation domain document (§5, "Face validity only (…§5)") and the retired assessment
domain document (§5, "(ADR-0032, …§5)"). Both were retired on 2026-11-28 (`docs/INDEX.md`
Retired documents). Their §5 content now lives in [FS-201](../../features/FS-201-competency-assessment.md)
"Validity checks" (moved there from the validation document's §5 and §7) and in
[GDS-05](../../architecture/05-functional-requirements.md) `FR-A1` (rubric tiers per dimension,
never aggregated into a composite score). An operator reading the disclosure is pointed at a
document that no longer exists.

C4 (refactor plan §2) repointed the comments and docstrings in `assessment.py` and
`tools/research_batch.py` and left this string alone, because it is runtime text.

## Feature Reference

[FS-201](../../features/FS-201-competency-assessment.md) — System Behaviour "Validation
discipline" and "Validity checks" (the disclosure rule), Acceptance Criteria (no composite score,
per GDS-05 `FR-A1`). No change to the spec.

## Requirements Covered

| ID | How |
|---|---|
| `FR-10110` | The non-aggregating rubric report still carries its face-validity disclosure on every dimension; the disclosure now cites the live sources of its two claims. |

Already cited by `IP-2010`; none added.

## Architecture Components

- **C2 Session Layer** (`session/assessment.py::DISCLOSURE`): the only change, one string constant.
- **C4 Operator Console** (`static/app.js`): unchanged; it shows whatever `disclosure` the report carries.
- The engine is untouched; the import guard is unaffected.

## Interfaces

- **INT-0002** (`GET …/assessment`): response shape unchanged; the `disclosure` value of each cell
  changes text only.

### Design Decisions

1. **Minimal rewording.** Replace the two retired citations only: "(validation document §5)" becomes
   "(FS-201 Validity checks)", and "(ADR-0032, assessment document §5)" becomes
   "(ADR-0032, GDS-05 FR-A1)". Every other word stays, so the meaning (face validity only; first-cut
   tier boundaries; not a leaderboard score; dimensions not commensurable and never aggregated) is
   unchanged.
2. **Cite by section name, not number.** FS-201's "Validity checks" is a named subsection with no
   number; GDS-05 `FR-A1` is a stable requirement ID.
3. **Determinism.** A constant string read by a read-only reporter; no engine, RNG or clock
   involvement. The behaviour baseline does not record the assessment report.

## Files to Create

- `spacesim/tests/test_assessment_disclosure.py`.

## Files to Modify

Checked against the tree at `7780ace`:

- `spacesim/session/assessment.py`: `DISCLOSURE` (lines 37 to 41).

No other production file changes. No comment changes: the comments that cite the retired documents
were repointed by C4; stale comments elsewhere are `BL-0464`.

## Implementation Tasks

1. Write the tests below and see them fail first because the string names a retired document and
   lacks the live citations.
2. Implement Design Decision 1.
3. Run the full suite plus `test_determinism.py`, `test_import_guard.py` and the behaviour baseline
   (byte-identical). Fix only defects this package introduced.
4. Do the documentation updates, then mark `COMPLETE`.

## Tests to Add

`spacesim/tests/test_assessment_disclosure.py`, every test `@pytest.mark.verifies("FR-10110")`:

1. **The retired list is read, not hard-coded.** The `## Retired documents` table of `docs/INDEX.md`
   parses and yields the retired domain document IDs (guards test 2 against passing vacuously).
2. **No retired document named.** `DISCLOSURE` contains no retired ID (as a whole token), no retired
   file name and no retired folder path.
3. **Live citations.** `DISCLOSURE` contains "FS-201 Validity checks", "GDS-05 FR-A1" and still
   "ADR-0032".
4. **Meaning kept, carried verbatim.** The four claims ("Face validity only", "first-cut design
   choices, not empirically validated thresholds", "Not a leaderboard score", "dimensions are not
   commensurable and are never aggregated") are present, and `assessment_report` on a started
   `leo-isr-denial` session carries the string verbatim for Blue and Red.

## Documentation Updates

- **Manual impact:** none — reason: no manual quotes the string. `docs/training/12-white-cell-manual.md`
  WCM-11 describes the disclosure line in its own words and names no document; `15-manual-traceability.md`
  §15.1 row "Competency assessment" (WCM-11) is unchanged. (Noted for the training author, not changed
  here: WCM-11 says the disclosure "states plainly" that the aware/unaware divergence split reuses the
  engage threshold; the string as built, before and after this package, says only that tier boundaries
  are first-cut design choices. That paraphrase predates this package.)
- `docs/requirements/03-requirements-traceability-matrix.md`: Test column regenerated with
  `python3 -m pytest --origin-report=rtm` (the suite fails on a stale column).
- MBP row and tally, `packages/INDEX.md`, ROADMAP row, this header; backlog `BL-0453`; journal row;
  refactor plan §2.
- `docs/architecture/code-map.md`: no change (the assessment bullet does not quote the string).

## Definition of Done

- All Tests to Add exist and pass; each failing one was seen failing first for the stated reason.
- Full suite green, no previously passing test now failing; `test_determinism.py`,
  `test_import_guard.py` green; `behaviour_baseline.json` byte-identical.
- `git diff --stat` touches only `session/assessment.py` (the `DISCLOSURE` lines), the new test
  file, and the docs.
- Documentation created/updated per Manual impact, and §15.1/§15.2 rows in sync with the shipped
  change. Status `COMPLETE`.

## Verification Checklist

1. The `DISCLOSURE` diff changes only the two citations; every other word is the same (read the diff).
2. No retired ID or path from `docs/INDEX.md` appears in `DISCLOSURE`; FS-201 "Validity checks" and
   GDS-05 `FR-A1` exist and say what the string attributes to them.
3. `git diff` of `spacesim/` outside the new test file is the one `DISCLOSURE` hunk; no `engine/` diff.
4. `test_determinism.py`, `test_import_guard.py`, `test_behaviour_baseline.py` green, baseline JSON
   unchanged.
5. Each new test carries `@pytest.mark.verifies` with a live ID; the RTM Test column equals the
   generated one.
6. Documentation in sync: Manual impact `none` holds (no manual quotes the string).

## Dependencies

`IP-2010`, `VERIFIED`. No package depends on this one.

## Risks

Low. Text only; no consumer parses the string (the console shows it as text, `research_batch.py`
and the research export copy the report as is).

## Rollback Considerations

Revert the commit; the fix is one string constant and the tests are a new file.
