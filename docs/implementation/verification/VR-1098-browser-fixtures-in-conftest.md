# VR-1098 — Verification Report: Browser-Test Fixtures Live in conftest.py (NFR-2840)

> **Document ID:** VR-1098
> **Version:** 1.0
> **Status:** ✅ Final
> **Dependencies:** [IP-1098](../packages/IP-1098-browser-fixtures-in-conftest.md) v1.0
> **Referenced By:** [INDEX.md](INDEX.md), [00-master-build-plan.md](../00-master-build-plan.md), [packages/INDEX.md](../packages/INDEX.md)
> **Produces:** the `COMPLETE → VERIFIED` transition of `IP-1098`

[↑ Verification index](INDEX.md) · [Master Build Plan](../00-master-build-plan.md) · [Packages index](../packages/INDEX.md)

## Package

IP-1098 v1.0, implemented in PR #137 (squash merge `c11d597`, `BL-0455`). Tree verified: `origin/main`
at `982e60c` (2026-12-04, after PR #140). `git diff c11d597 origin/main -- spacesim/` is empty: no later
merge touched any file under `spacesim/`, so the shipped code is exactly the PR's. Fresh session; took no
part in planning or building the package.

## Result

**VERIFIED**: 0 failed checks. 1 Low traceability correction made by this pass (F1) and 3 Info
observations (N1 to N3), none blocking.

## Definition of Done audit

| Item | Evidence | Result |
|---|---|---|
| The five fixtures are defined only in `conftest.py`; no test module imports a fixture; the two `noqa` kinds are gone | `grep -rnE "def (server\|content\|console\|browser_path\|pw_browser)\(" spacesim/tests` lists only `conftest.py:76,90,128,156,165`. An AST scan of every test module for parameters named like a fixture finds only the `console`/`creator`/`_role_console` users in the three browser modules, plus a plain helper `_ids_by_bucket(content)` in `test_save_load_robustness.py` (not a test, not a fixture request). No `from test_browser_console_rules import` anywhere. `ruff check .` clean with the F401/F811 `noqa`s gone | pass |
| Collected node-id lists identical (all, `-m browser`, `-m "not browser"`); `-m browser` collects 42 | Independent check C-1 below: byte-identical sorted lists, 2357 / 42 / 2315 | pass |
| `-m browser` passes (42); with Playwright unimportable the same 40 skip with the same reason | `python3 -m pytest -m browser`: 42 passed (55 s). Independent check C-2: 2 passed, 40 skipped on both trees, identical reason text | pass |
| Full suite green; determinism, import guard, doc-integrity, test-origin gates green; `behaviour_baseline.json` unchanged; ruff clean | See Test run | pass |
| No file under `spacesim/` outside `spacesim/tests/`; no test body, marker, assertion or skip condition edited; no allow-list line added | `git diff c11d597^ c11d597 --stat -- spacesim/`: five files, all `spacesim/tests/`. No `*allow*.txt` and no `behaviour_baseline.json` in the diff. Independent check C-3 | pass |
| Documentation per Manual impact (`none`); status `COMPLETE` | Test-only change; see Documentation audit. MBP, packages INDEX and ROADMAP rows read `COMPLETE` before this pass | pass |

## Verification Checklist audit

| # | Item | Evidence | Result |
|---|---|---|---|
| 1 | Re-take the three collect lists on `main` and on the branch; they match | C-1 below, from scratch worktrees of `c11d597^` and `origin/main` | pass |
| 2 | Every line deleted from `test_browser_console_rules.py` (other than the import, the one section-comment line and blank lines) appears verbatim in `conftest.py` or `browser_support.py` | C-4 below: all non-blank deleted lines found; the fixture group and the helper group each equal their new block line for line (blank lines ignored). The one line not found is the deleted section comment `# -- server + content fixtures ---...` | pass |
| 3 | `-m browser`: 42 passed. Playwright unimportable: 2 passed, 40 skipped, reason "Playwright is not installed" | C-2 below; run here: 42 passed, 2315 deselected | pass |
| 4 | `grep` for a fixture import from `test_browser_console_rules` finds none | `grep -rn "test_browser_console_rules" .` outside frozen history: only `test_origin_retag.py` (a pinned-row filename string, not an import), the new `conftest.py` comment, and prose. No `import`/`from` line | pass |
| 5 | The RTM Test column equals the generated one | `python3 -m pytest --origin-report=rtm` reports unchanged; the generated-column check runs inside the full suite (green) | pass |

## Requirements audit

| ID | Implemented | Tested | RTM | Result |
|---|---|---|---|---|
| `NFR-2840` | Unchanged behaviour: `conftest.py` (fixtures), `browser_support.py` (Chromium lookup, init script, `Console`) | The same 42 browser tests (`test_browser_console_rules.py` 37 incl. the lookup test, `test_creator_browser.py` 3, `test_vignette_tutorials.py` 2, by `NFR-2840`/`FR-5110`/`FR-11420` origin tags), all still collected and passing | Test column unchanged and generated-correct; `Impl. Package` cell now also names `IP-1098` (F1) | pass |

## Independent checks (requested for this pass)

Scratch worktrees (outside the repository tree, removed afterwards): `c11d597^` ("before") and
`origin/main` ("after"). `-o addopts=--strict-markers` so node ids print.

**C-1. Collected ids.** `pytest --collect-only -q spacesim/tests`, sorted, node-id lines only:

| Selection | Before | After | `cmp` |
|---|---|---|---|
| all | 2357 | 2357 | identical |
| `-m browser` | 42 | 42 | identical |
| `-m "not browser"` | 2315 | 2315 | identical |

**C-2. Loud skip.** `playwright` made unimportable in both trees (a stub package on `PYTHONPATH`
whose `__init__` raises `ImportError`), `-m browser -rs`: both trees report `2 passed, 40 skipped,
2315 deselected`. Every skip line in both is `Playwright is not installed (pip install playwright)`.
The outputs are identical after replacing the skip-site line numbers and the timing (the skip sites
moved with the code: 266 to 38, and so on). The 2 passes are the lookup test and one test that does
not use the fixtures.

**C-3. Test files.** `git diff c11d597^ c11d597 -- spacesim/tests/test_browser_console_rules.py
test_creator_browser.py test_vignette_tutorials.py`, read in full. Differences, all of them:

1. `test_browser_console_rules.py`: deleted the fixtures, `Console`, `W`, `BROWSER_ROOT_DEFAULT`,
   `INIT_SCRIPT`, `resolve_browser`, `_track` and the section comments (moved, see C-4); deleted the now
   unused imports `glob`, `os`, `socket`, `threading`, `Path`, `yaml`; added `from browser_support
   import W, resolve_browser`. `json`, `re` and `time` remain and are still used (ruff clean). No test
   function, decorator, marker, assertion or skip call is in the diff.
2. `test_creator_browser.py`: deleted the `from test_browser_console_rules import ... # noqa: F401`
   line; removed `# noqa: F811` from `def creator(server, pw_browser):`; the module docstring phrase
   "same fixtures as `test_browser_console_rules.py`" became "the browser fixtures live in
   `conftest.py`" (docstring text only; the package did not list this edit, N1).
3. `test_vignette_tutorials.py`: deleted the 7-line parenthesised import block (five names,
   `# noqa: F401`); removed `# noqa: F811` from the signatures of
   `test_console_offers_the_verbs_and_menus_the_tutorial_steps_name` and
   `test_console_shows_the_blocked_previews_the_steps_describe`. The section comment above the block
   and one blank line remain.
4. Markers, `verifies` tags, `@pytest.mark.browser` and every test body are untouched in all three.

**C-4. Verbatim move.** The old `test_browser_console_rules.py` at `c11d597^` against the new
`conftest.py` and `browser_support.py`, compared as sequences with blank lines ignored:

* fixture group (`browser_path`, `_track`, `content`, `server`, `pw_browser`, `console`, with their
  decorators and docstrings): equal to `conftest.py` from `@pytest.fixture` of `browser_path` to the
  end of the file, line for line. Scopes (`module` x4, function for `console`), names, arguments,
  yields, `pytest.skip` call and the one `# noqa: BLE001` are unchanged.
* helper group (`W`, `BROWSER_ROOT_DEFAULT`, `INIT_SCRIPT`, `resolve_browser` with its
  `# -- browser discovery` comment, `Console` class): equal to `browser_support.py` from `W = ` to the
  end, line for line.
* Differences from verbatim: (a) the deleted section comment `# -- server + content fixtures ---`
  (a comment, covered by the checklist's allowance); (b) the order of the pieces: the old file
  interleaved `Console` between `pw_browser` and `console`, the new layout puts the helpers in one
  module and the fixtures in another; (c) added: module docstrings, a one-line header comment in
  `conftest.py`, `from __future__ import annotations` and the imports (`os`, `socket`, `threading`,
  `time`, `yaml`, `from browser_support import Console, resolve_browser` in `conftest.py`; `glob`,
  `os`, `Path` in `browser_support.py`); (d) `conftest.py`'s module docstring gained two lines. Blank
  line counts differ (the exact-including-blanks comparison is not equal), which is cosmetic.
  Playwright and httpx remain function-local imports, so both new modules import without them
  (confirmed by C-2).

**C-5. Fixture visibility.** The move widens the names to every module under `spacesim/tests`. No
other module defines a fixture named `browser_path`, `content`, `server`, `pw_browser` or `console`,
and no other test requests one (AST scan above). Pytest builds fixtures lazily, and the node-id lists
and the full suite agree.

## Test run

On `claude/verify-ip-1098` (code identical to `origin/main` `982e60c`), Python 3.13, the installed lock
environment, Chromium present:

| Command | Result |
|---|---|
| `python3 -m pytest -o addopts="-q --strict-markers" -rs` (unfiltered) | exit 0: 2353 passed, 4 skipped, 0 failed (327.7 s; 42 of them `browser`); repeated after the ledger edits: 2353 passed, 4 skipped. The 4 skips are the data-reason skips CLAUDE.md names |
| `python3 -m pytest -m browser` | 42 passed, 2315 deselected |
| `python3 -m pytest spacesim/tests/test_determinism.py spacesim/tests/test_import_guard.py spacesim/tests/test_behaviour_baseline.py` | exit 0: 92 passed |
| `python3 -m pytest spacesim/tests/test_doc_integrity.py spacesim/tests/test_test_origins.py` (after the ledger edits) | exit 0: 44 passed, 1 skipped (the generated-column check skips on a partial collection by design; it runs in the full suite). `python3 -m pytest --origin-report=rtm` leaves the Test column unchanged |
| `python3 -m ruff check .` | All checks passed |

## Documentation audit

| Item | Exists | Accurate against the shipped app | Result |
|---|---|---|---|
| Operator-visible changes in the diff | None: five files under `spacesim/tests/`; no route, label, default, refusal message or vignette field | n/a | pass |
| `Manual impact: none` | Holds: no production file in the diff; `docs/training/` untouched | n/a | pass |
| Code map | `docs/architecture/code-map.md` lines 365 to 370 name `browser_support.py` and say the fixtures live in `conftest.py`; true of the tree | yes | pass |
| Stale references | None that mislead: no skill, tool or `run-spacesim` file imports or names the fixtures (`.claude/skills/run-spacesim/driver.py` does not reference tests). Historical mentions that say the fixtures were in `test_browser_console_rules.py` remain in frozen records (`IP-1073`, `IP-1340`, `VR-1340`, refactor-plan §2 row C3 lint triage `:152`) | n/a | pass (N2, N3) |

## Scope audit

The implementing commit stayed inside `Files to Create` (`browser_support.py`) and `Files to Modify`
(`conftest.py` and the three test modules) plus the named documentation (ROADMAP, MBP, TWBS, packages
INDEX, the package, backlog `BL-0455`, journal #306, refactor plan §2, code map). The one unlisted
edit is the `test_creator_browser.py` docstring phrase (N1). No production file touched.

## Findings

| ID | Description | Severity | Owner |
|---|---|---|---|
| F1 | The RTM `Impl. Package` cell of `NFR-2840` did not name `IP-1098` (the package promised only the generated Test column). Corrected by this pass, as the skill's Output 3 allows (as VR-1095/VR-1096/VR-1097 F1) | Low (closed here) | `09` (done) |
| N1 | `test_creator_browser.py` module docstring was reworded (a pointer sentence); not listed in the package's file tasks. Docstring only, no code | Info | none |
| N2 | `docs/pipeline/refactor-plan.md` line 1885 (C3 lint triage row 23) cites the `BLE001` noqa at `test_browser_console_rules.py:152`; it is now `conftest.py:146`. A dated triage record, outside this pass's remit to edit | Info | none (historical record) |
| N3 | `docs/architecture/code-map.md` still describes `test_browser_console_rules.py` as the module that "starts the real server on loopback"; the `server` fixture that does so now lives in `conftest.py`. Read as a description of what the suite does, it remains true | Info | `08-code-implementation` if the code map is next revised |
| N4 | The package header `Status:` still reads `COMPLETE`; package files are not edited by `09` (as VR-1095/6/7 N1) | Info | `00-pipeline-manager` |
