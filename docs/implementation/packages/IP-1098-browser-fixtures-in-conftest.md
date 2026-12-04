# IP-1098 — Browser-Test Fixtures Live in conftest.py (NFR-2840)

> **Package ID:** IP-1098
> **Version:** 1.0
> **Status:** COMPLETE 2026-12-04 (`08-code-implementation`; awaiting an independent fresh-session `09-package-verification`, the only stage that may write `VERIFIED`) — authored 2026-12-04 by `07-implementation-planning` (refactor packet C5, `BL-0455`; `READY` before that). No package dependency.
> **Authorization (MSTR-006 §3):** **given.** The project owner answered "Yes to all" to authorizing the Low defect packages on 2026-12-04 (refactor plan §6 C5; recorded in [`pipeline-journal.md`](../../pipeline/pipeline-journal.md) run #303, and for this package run #306). Authoring is not itself the authorization; that recorded decision is.
> **Dependencies:** none. ([IP-1340](IP-1340-browser-console-rule-suite.md), `VERIFIED`, created the fixtures this package moves.)
> **Referenced By:** [00-master-build-plan.md](../00-master-build-plan.md), [packages/INDEX.md](INDEX.md), [`01-technical-work-breakdown.md`](../01-technical-work-breakdown.md) ("Refactor packet C5: `BL-0455`"); source: [`backlog.md`](../../pipeline/backlog.md) `BL-0455`, [`refactor-plan.md`](../../pipeline/refactor-plan.md) §2 (C3b).
> **Produces:** the five browser fixtures in `spacesim/tests/conftest.py`; a plain helper module `spacesim/tests/browser_support.py`; two test modules without fixture imports; **no production code**.
> **Feature Mapping:** [FS-134 — Browser Console Rule Suite](../../features/FS-134-browser-console-rule-suite.md) (`NFR-2840`)
> **Related Topics:** [`spacesim/tests/conftest.py`](../../../spacesim/tests/conftest.py), [`spacesim/tests/test_browser_console_rules.py`](../../../spacesim/tests/test_browser_console_rules.py), [`spacesim/tests/test_creator_browser.py`](../../../spacesim/tests/test_creator_browser.py), [`spacesim/tests/test_vignette_tutorials.py`](../../../spacesim/tests/test_vignette_tutorials.py)

[↑ Master Build Plan](../00-master-build-plan.md) · [Packages index](INDEX.md) · [Docs index](../../INDEX.md)

*Test-structure package (one Low recommendation). Prose only; no code in this document.*

---

## Package ID

IP-1098 (remediation series after `IP-1097`).

## Title

Browser-test fixtures live in `conftest.py`.

## Objective

**As built at `21b0e1b`.** The five browser fixtures (`browser_path`, `content`, `server`,
`pw_browser` and `console`, all module scope except `console`) are defined once, in
`test_browser_console_rules.py`, and *imported* by two other test modules:
`test_creator_browser.py` (four names, `# noqa: F401`, plus `# noqa: F811` on the fixture that
takes two of them) and `test_vignette_tutorials.py` (five names, `# noqa: F401`, plus
`# noqa: F811` on its two browser tests). `BL-0455` is correct that the imports force the
suppressions; its word "duplicated" is loose, since there is one definition, not copies. Nothing
else defines a fixture of those names (searched `spacesim/tests`).

The row warns that a move "changes fixture scoping for every module". Checked: it does not.
Scopes are declared on the fixture and stay as written (`module` for four, function for
`console`); a module-scope fixture in a `conftest.py` is still instantiated once per requesting
module. What changes is only *visibility*: the names become available to every module under
`spacesim/tests`. No other module requests a fixture by these names, none defines one, and
pytest builds fixtures lazily, so nothing that does not ask for them runs them. So the move
changes no test's behaviour, and this package proceeds.

The fixtures need `resolve_browser`, the page init script, `W` and the `Console` driver, which live
in the same module as ordinary helpers. A `conftest.py` must not import a test module, so those
helpers go to a plain module beside the existing helper modules (`tle_helpers.py`,
`baseline_ids.py`): `browser_support.py`.

## Feature Reference

[FS-134](../../features/FS-134-browser-console-rule-suite.md) / `NFR-2840`: the browser suite and
its loud skip where Playwright or Chromium is absent. No change to the spec.

## Requirements Covered

| ID | How |
|---|---|
| `NFR-2840` | Unchanged: the same 42 browser tests are collected and run, and skip loudly with the same reason where Playwright or Chromium is missing. |

None added.

## Architecture Components

Tests only. **No `spacesim/` production file** changes. The import guard and determinism gate are
unaffected.

## Interfaces

None changed. The fixtures keep their names, scopes, bodies and yielded values.

### Design Decisions

1. **Fixtures to the existing `spacesim/tests/conftest.py`.** It already serves the whole test
   directory, and the three modules that use the fixtures are in it. Narrower is not possible
   (no subdirectory holds them).
2. **Helpers to `browser_support.py`, not into `conftest.py`.** `Console`, `INIT_SCRIPT`, `W`,
   `BROWSER_ROOT_DEFAULT` and `resolve_browser` move verbatim. `test_browser_console_rules.py`
   still needs `W` and `resolve_browser` (one test calls the latter directly), so it imports
   them from the helper module. Playwright and httpx are imported only inside the functions that
   use them, as before, so the module imports where Playwright is absent.
3. **Fixture bodies move verbatim.** No scope, name, argument, yield or skip call changes. The
   private `_track` helper moves with `content`, its only caller.
4. **Remove the import lines and the `noqa` comments they forced**, and nothing else in the two
   importing modules: no test body, decorator, marker or assertion is touched.
5. **Evidence is equality, not a new test.** The collected test-id list (`pytest --collect-only -q`,
   with `addopts` reduced to `--strict-markers` so node ids print) is compared before and after
   for the whole suite, for `-m browser` and for `-m "not browser"`; the browser tests are run;
   and the loud skip is compared with Playwright made unimportable.

## Files to Create

- `spacesim/tests/browser_support.py` (helpers, no fixtures, no tests).

## Files to Modify

- `spacesim/tests/conftest.py` (the five fixtures, `_track`).
- `spacesim/tests/test_browser_console_rules.py` (fixtures and helpers out; one import in).
- `spacesim/tests/test_creator_browser.py`, `spacesim/tests/test_vignette_tutorials.py` (import and `noqa` lines out).

No production file changes.

## Implementation Tasks

1. Record the collected node-id lists on `origin/main` (all, `-m browser`, `-m "not browser"`).
2. Move the definitions; remove the imports and `noqa` comments.
3. Compare the three lists (must be identical); run `python3 -m pytest -m browser`; run the browser
   marker with Playwright unimportable, before and after, and compare the skips.
4. Run the full suite, `test_determinism.py`, `test_import_guard.py`, the documentation and origin
   gates, and `python3 -m ruff check .`.
5. Documentation updates, then mark `COMPLETE`.

## Tests to Add

None. No test is added, removed, renamed, retagged or edited; this is the point of the package.

## Documentation Updates

- **Manual impact:** none — reason: test-only change; no operator-visible behaviour.
- `docs/architecture/code-map.md`: the test support-file list names `browser_support.py` and where the fixtures now live.
- `docs/requirements/03-requirements-traceability-matrix.md`: Test column regenerated with
  `python3 -m pytest --origin-report=rtm`; no change is expected (no test added, renamed or retagged).
- MBP row and tally, `packages/INDEX.md`, ROADMAP row, TWBS section, this header; backlog `BL-0455`;
  journal row; refactor plan §2.

## Definition of Done

- The five fixtures are defined only in `conftest.py`; no test module imports a fixture; the two `noqa` kinds they forced are gone.
- The collected node-id lists (all, `-m browser`, `-m "not browser"`) are identical before and after; `-m browser` still collects 42.
- `python3 -m pytest -m browser` passes (42); with Playwright unimportable the same 40 skip with the same reason as before.
- Full suite green; `test_determinism.py`, `test_import_guard.py`, doc-integrity and test-origin gates green; `behaviour_baseline.json` unchanged; `python3 -m ruff check .` clean.
- `git diff --stat` shows no file under `spacesim/` outside `spacesim/tests/`; no test body, marker, assertion or skip condition edited; no allow-list line added.
- Documentation updated per Manual impact. Status `COMPLETE`.

## Verification Checklist

1. Re-take the three collect lists on `main` and on the branch; they match.
2. Every line deleted from `test_browser_console_rules.py` (other than the import, the one section-comment line and blank lines) appears verbatim in `conftest.py` or `browser_support.py`.
3. `python3 -m pytest -m browser`: 42 passed. With Playwright unimportable: 2 passed, 40 skipped, reason "Playwright is not installed".
4. `grep` for a fixture import from `test_browser_console_rules` finds none.
5. The RTM Test column equals the generated one.

## Dependencies

None. No package depends on this one.

## Risks

Low. Fixtures in a `conftest.py` are visible to every module, so a future module that defines a
fixture of the same name overrides them locally (pytest's normal rule) and one that requests the
name without defining it now gets these instead of an error. Neither exists today.

## Rollback Considerations

Revert the commit; the fixtures return to `test_browser_console_rules.py`.
