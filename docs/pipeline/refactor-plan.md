# Repository refactor — plan, progress and work packets

[↑ Docs index](../INDEX.md) · [Process and security review](../reviews/process-and-security-review-2026-11.md) · [Whole-release review](../reviews/integration-review-release-1.0-whole-release.md) · [Backlog](backlog.md)

> **What this is.** The working plan for the repository refactor the owner ordered on 2026-11-09,
> and the instructions for whoever picks up each piece. **The refactor is paused** (owner,
> 2026-11-10) after step 4b. Nothing below starts until the owner assigns it.
> Update the progress table in the same pull request as each packet.

## 1. Owner decisions

1. The restructuring is **behaviour-preserving**. The 13 open product and security defects from the two
   reviews (`BL-0431`–`BL-0443`) are fixed as their own packages, never inside a move.
2. **Code** goes through pipeline packages and independent verification. **Records, documents and
   skills** are owner-authorized maintenance changes.
3. Superseded records and documents **may leave the working tree**; Git history and
   `archive/release-1.0` keep them.
4. A GitHub Actions workflow may be added (done).
5. Refactor pull requests **merge on green**.
6. **One open pull request at a time.** Merge it, let its branch be deleted, then open the next.
7. **Work is assigned by capability tier** (2026-11-10). Tier A is the most capable model the owner
   has; Tier B the next; Tier C the routine one. The owner says which model fills each tier. A
   lower tier never does a higher tier's packet.

## 2. Progress

| # | Step | State |
|---|---|---|
| 1 | CI (full suite on the locked dependencies, dependency audit); session hook installs from the lock; branch-cleanup workflow; 120 stale branches removed; `release-1.0` tag created | Done (PR #94) |
| 2 | `CLAUDE.md` cut to the durable guidance; code map moved to `docs/architecture/code-map.md` | Done (PR #95) |
| 3 | Short backlog and journal rows, full text kept in the archive files; 14 review findings harvested | Done (PR #96) |
| 4a | Retired: the earlier `IMP-xxxA` package folder, the earlier documentation plan (now MSTR-005 §1a), the root decision log | Done (PR #97) |
| 4b | The three June audit files moved into `docs/reviews/` | Done (PR #98) |
| 4d (B2) | `FUTURE-WORK.md` retired: open items not already in the Release 2.0 plan filed as `BL-0445`–`BL-0450`; 59 documents reworded | Done (PR #99) |
| A1 | Successor map for `build-spec/` and `design/` (§8): 45 cited sections mapped, the two open decisions made, 26 code files listed for C4 | Done (this pull request) |
| A4 | Behaviour baseline: `spacesim/tests/test_behaviour_baseline.py` pins a scripted two-hour run of each of the 19 vignettes (world, event log, pending queue, cell views, acknowledgements) plus save, reload and replay equality; re-bless and float rules added to §3 | Done (this pull request) |
| A5a | Split plan for `session/manager.py` (§9.1): inventory, six target modules, handler rules, nine ordered moves with tier and check, do-not-move list. `orders.py`, `server.py`, `app.js` (A5b to A5d) not planned yet | Done (this pull request) |
| A5b | Split plan for `engine/orders.py` (§9.2): inventory, five target modules, handler rules, seven ordered moves with tier and check, do-not-move list. `server.py`, `app.js` (A5c, A5d) not planned yet | Done (this pull request) |
| A2 | Successor map for the domain documents (§11): 75 sections of nine documents mapped (38 confirmed, 22 partial, 6 not absorbed, 9 navigation), 116 citing live documents counted by folder, six migrate-first items, lessons from B1, 11 findings | Done (this pull request) |
| B1a | Glossary migration (§8.2 item 1: eight terms into MSTR-004 §2) and the Interface Control Document moved to `docs/architecture/interface-control-document.md` (§8.3 decision 1); live links repointed, old path declared retired; move half of `BL-0294` done | Done (this pull request) |
| B1b | Requirement documents: every build-spec/design citation in a *Source documents* line or candidate source repointed to its §8.1 successor or removed where the successor was already there; 16 mis-numbered GDS-04 citations corrected (1 left: `FR-2310`); `CNFR-05` reworded and `BL-0451` filed; out-of-permission Rationale citations listed in the PR for `04` | Done (PR #106) |
| B1c-1 | Citations of `build-spec/` and `design/` in `docs/architecture/` (not `adr/`), `docs/features/` and `docs/implementation/` (not `verification/`) repointed to the §8.1 successors or named as the retired v1 build specification or design corpus (rule (b)); three commits | Done (PR #107) |
| B1c-2 | Remaining live citations repointed to the §8.1 successors or reworded as the retired v1 specification or design corpus: `docs/master/`, `docs/research/`, training, vignettes, domains, feature-planning, three skill files, `CLAUDE.md`, `README.md`, `ROADMAP.md`, docs index, backlog; one stale link allow-list line removed. Left for B1d: ROADMAP legacy-theme tables, docs index theme rows, release-plan retirement narratives | Done (PR #108) |
| B1d | `build-spec/` (9 files) and `design/` (15 files) deleted and declared in `docs/INDEX.md`; live leftovers cleaned first (ROADMAP BS/DS theme tables, architecture provenance lines, release-plan D-07/D-08, docs index theme rows, skill and MSTR nits); `BL-0288` closed and archived; no allow-list line added or changed. Left open: requirement Rationale/Metric/Why-excluded mentions (for `04`), `BL-0294` re-issue, `spacesim/` comment citations (C4, §8.4) | Done (this pull request) |
| C1 | Amended (owner): nothing removed. The README embeds `walkthrough.gif` and links `walkthrough.webm`, and the training pages embed 56 of the 57 screenshots, so all media stays; `15-globe-zoomto.png` (38 KB, embedded nowhere) left because `render_manual.py` regenerates it and its `INDEX.md` line. Regeneration note added to the index and its generator; `tmp_walkthrough/` scratch folder ignored. Media still in Git: 8.3 MB | Done (this pull request) |
| B3 | Domain documents retired: six migrate-first items moved (FS-201 "Validity checks" and "Deferred dimensions", MSTR-003 §2a, vignette framework x2, MSTR-006 §3a/§6a); live citations in requirements, architecture, features, research, master, skills and the rest repointed to the §11 successors; folder and the nine domain IDs declared in `docs/INDEX.md`; no allow-list line added. `BL-0453` filed for the code string; two code files listed for C4 | Done (this pull request) |
| C2 | `ruff` configuration, report-only: `ruff==0.17.6` in the `dev` extra (pinned exactly, since it is not in `requirements.lock` and NFR-1510 ties floors to lock pins), `[tool.ruff]` with the default rule set and `target-version = "py311"`, and a CI step running `ruff check --exit-zero --statistics` that cannot fail the job. No file fixed or reformatted. Baseline: 757 violations in 42 rules (173 in `spacesim/engine/`, 584 elsewhere), per-rule table in PR #115 | Done (PR #115) |
| C3a | Lint fixes, F401 (unused imports): 28 removed with `ruff check --select F401 --fix` (safe fixes only, ruff 0.17.6), each reviewed by hand: 2 in `spacesim/engine/`, 25 in 16 test files, 1 in `tools/`. No re-export or side-effect import found, none kept. CI now fails on F401 (blocking step; F401 in `extend-select`); the report-only step is unchanged. Determinism, import guard, baseline and the non-browser suite unchanged and green | Done (PR #116) |
| C3b | Lint fixes, F841 (unused local variable, 8) and F811 (redefinition of unused name, 2), by hand (ruff 0.17.6, no `--unsafe-fixes`): pure right-hand sides deleted (1 in `spacesim/engine/access.py`, an unused tuple element reading a dataclass field; 1 in `session/manager.py`; 3 in tests), calls kept with only the binding dropped (2), one lookup kept as `_`. Both F811 are the pytest fixture-import idiom (a test parameter named like the imported `console` fixture), not shadowed tests: `# noqa: F811` on the two test lines, as `test_creator_browser.py` already does. Collected tests unchanged (2322). CI now fails on F401, F841 and F811; report-only step unchanged. Determinism, import guard, baseline and the non-browser suite unchanged and green | Done (PR #117) |
| C3c | Lint fixes, F541 (f-string without placeholders, 1) and UP037 (quoted annotation, 18), safe fixes only (`--select F541,UP037 --fix`, ruff 0.17.6, no `--unsafe-fixes`), each reviewed by hand: 12 UP037 in `spacesim/engine/` (`bus`, `clock`, `effects` x6, `entities` x3, `world`), 6 in `session/` (`ephemeris` x4, `manager` x2), 1 F541 in a browser test. Every touched module has `from __future__ import annotations`, so annotations were already strings and no removal changes runtime or pydantic behaviour; none kept quoted. Collected tests unchanged (2322). CI now fails on F401, F841, F811, F541 and UP037; report-only step unchanged. `BL-0454` to `BL-0456` filed from C3b findings. Determinism, import guard, baseline and the non-browser suite unchanged and green | Done (PR #118) |
| C3d | Lint fixes, RUF100 (unused `# noqa` directive, 72), `ruff check --extend-select RUF100 --fixable RUF100 --fix` (safe fixes only, ruff 0.17.6, no `--unsafe-fixes`; scoped so no other rule was fixed), each reviewed by hand: 3 in `spacesim/engine/propagator.py` (`D102`), 3 in `session/manager.py` (`BLE001`), 65 `E402` and 1 `E731` in tests. The `E402,F401` line was trimmed to `F401` (still needed). The explanatory text after 10 noqa comments (`IP-1086`, `KVN SEMI_MAJOR_AXIS`) was kept as a plain comment. No other rule moved (696 to 624, exactly the RUF100 count). CI now fails on F401, F841, F811, F541, UP037 and RUF100; report-only step unchanged. Determinism, import guard, baseline and the non-browser suite unchanged and green | Done (PR #119) |
| C3e | Lint fixes, RUF059 (unused unpacked variable, 100), by hand with a scratchpad script that only prefixes the unused target with an underscore (ruff 0.17.6, no `--unsafe-fixes`), each changed line reviewed: 3 in `spacesim/engine/orders.py` (the unused second element of `_jam_mod`, `_cyb_vec` and `_cyb_pl`; the call, the unpacking and its length check kept), the rest in 30 test files (renamed locals only). Two names already ended in `_` (`_order_`, not recognised as a dummy by ruff) and became `_order_unused`; two renames that would shadow a module helper (`_sim`, `_mgr`) became `_unused_sim` and `_unused_mgr`. Unpacking an already-unused name exposed 2 more findings in a second pass (rebinding), fixed the same way. `ruff check --statistics`: 624 to 525 (the 100 RUF059 plus none other moving; the rule list shows only that row gone). CI now fails on F401, F841, F811, F541, UP037, RUF100 and RUF059; report-only step unchanged. Collected tests unchanged (2322). Determinism, import guard, baseline and the non-browser suite unchanged and green | Done (PR #120) |
| C3f | Lint fixes, nine small mechanical rules (38 findings), whole rules so each is enforced: FURB167 (regex flag alias, 12), UP007 (`Union`/`Optional` to `X | Y`, 7), C408 (`dict()` call to literal, 7), UP017 (`timezone.utc` to `datetime.UTC`, 4), UP035 (`typing` to `collections.abc`, 3), PIE808 (`range(0, n)`, 2), UP033, PIE807, PLR0402 (1 each). Safe `--fix` only (ruff 0.17.6, no `--unsafe-fixes`) except C408, by hand; every line reviewed. Every touched module with an annotation change has `from __future__ import annotations`. In `spacesim/engine/`: `simtime.py` (2 UP017: `datetime.UTC` is the same object as `timezone.utc`) and `access.py` (UP035: `Callable` now from `collections.abc`, annotation only). Imports left sorted so I001 did not move (132). `ruff check --statistics`: 524 to 486, exactly the 38 fixed, no other rule moved. CI now fails on F401, F841, F811, F541, UP037, RUF100, RUF059 and the nine new codes; report-only step unchanged. Collected tests unchanged (2322). Determinism, import guard, baseline and the non-browser suite unchanged and green | Done (PR #121) |
| C3g | Lint fixes, UP045 (`Optional[X]` to `X \| None`) outside `spacesim/engine/`: 163 of 282 fixed with `ruff check --select UP045 --fix --exclude spacesim/engine .` (safe fixes only, ruff 0.17.6), then 13 now-unused `Optional` imports removed with `--select F401 --fix`; 12 files in `session/` (7), `ui_web/server.py`, `content/` (3), `tools/` (1), `config.py`; no test file used `Optional`. Every touched module has `from __future__ import annotations`, no quoted `Optional["X"]` existed, so none was kept. The 119 engine findings are left to C3h: `[tool.ruff.lint.per-file-ignores]` `"spacesim/engine/**" = ["UP045"]` is TEMPORARY and C3h removes it. I001 stays 132 (one blank line left by an import removal tidied by hand). CI now also fails on UP045. Collected tests unchanged (2322). Determinism, import guard, baseline and the non-browser suite unchanged and green | Done (PR #122) |
| C3h | Lint fixes, UP045 (`Optional[X]` to `X \| None`) in `spacesim/engine/`: the temporary `"spacesim/engine/**" = ["UP045"]` per-file-ignore (and the then-empty `[tool.ruff.lint.per-file-ignores]` table) removed so the 119 hidden findings reappeared, fixed with `ruff check --select UP045 --fix spacesim/engine` (safe fixes only, ruff 0.17.6), then 15 now-unused `Optional` imports removed with `--select F401 --fix`; one blank line left in `custody.py` tidied (I001 stays 132). 15 engine files, none changed beyond the annotation spelling and imports; largest `orders.py` (20), `entities.py` (16), `bus.py` (13), `ssn.py` (12). Every touched module has `from __future__ import annotations` and no quoted `Optional["X"]` existed, so none was kept and no ignore remains. `ruff check --statistics`: UP045 119 to 0, total 204 (unchanged: the 119 were already counted in 323 once exposed, 204 after). CI now covers the engine for UP045. Collected tests unchanged (2322). Determinism, import guard, baseline (JSON unchanged) and the non-browser suite unchanged and green | Done (PR #123) |
| C3i | Lint fixes, I001 (unsorted import block) outside `spacesim/engine/`: 111 of 132 fixed with `ruff check --select I001 --fix --exclude spacesim/engine .` (safe fix, ruff 0.17.6), every changed file reviewed by hand: 68 test files (import order only; `tle_helpers`, `baseline_ids` and `test_browser_console_rules` are classed third party by ruff's default, so they sort with the third-party block, and no isort config was added), `session/` (2), `content/` (2), `ui_web/server.py`, `config.py`, `tools/` (2), `.claude/skills/run-spacesim/driver.py`. No file reverted: no import crossed a `sys.path` edit, `importorskip`, `try/except` or `TYPE_CHECKING`; function-local imports stay inside their function. `noqa` blocks kept. The 21 engine findings are left to C3j: `[tool.ruff.lint.per-file-ignores]` `"spacesim/engine/**" = ["I001"]` is TEMPORARY and C3j removes it. `ruff check --statistics`: 204 to 93 (exactly the 111), I001 = 21 (engine only) before the ignore, 72 total with it. CI now also fails on I001. Collected tests unchanged (2322). Determinism, import guard, baseline (JSON unchanged) and the suite unchanged and green | Done (PR #124) |
| C3j | Lint fixes, I001 (unsorted import block) in `spacesim/engine/`: the temporary `"spacesim/engine/**" = ["I001"]` per-file-ignore (and the then-empty `[tool.ruff.lint.per-file-ignores]` table) removed so the 21 hidden findings reappeared, fixed with `ruff check --select I001 --fix spacesim/engine` (safe fix only, ruff 0.17.6), every changed file reviewed by hand: 15 engine files (`__init__`, `access`, `buscommands`, `cyber`, `isr`, `jam`, `maneuver`, `orbit`, `orders`, `perturbations`, `propagator`, `recovery`, `sigint`, `ssn`, `tle_export`), only import lines and blank lines inside the top import block (or inside one function-local import group) touched: names sorted within `from` lists (constants first, then classes, then functions), `from x import a, b` lines split or re-wrapped, stray blank lines before the first non-import statement removed. No import moved across code, `try/except`, `TYPE_CHECKING` or a conditional; function-local imports stay in their functions (the deliberate lazy import in `maneuver.py` kept inside its function, its `avoids circular` comment kept on the name). No file reverted and no ignore remains. Clean-interpreter import (`python3 -I`) of `spacesim.engine` and all 31 engine modules succeeds. `ruff check --statistics`: 93 to 72 (exactly the 21), I001 = 0. CI now covers the engine for I001. Collected tests unchanged (2322). Determinism, import guard, baseline (JSON unchanged) and the suite unchanged and green | Done (PR #125) |
| C3k | Lint fixes, eleven low-risk style rules (26 findings), each by hand (ruff 0.17.6, no `--unsafe-fixes`; the only mechanical fix is the RUF022 `__all__` reorder), each change checked for identical behaviour: RUF022 (2, `__all__` in `spacesim/engine/__init__.py` and `spacesim/session/__init__.py` sorted; same 54 and 10 names, no duplicates, checked by script), RUF019 (1, `"region" in params and params["region"]` to `params.get("region")`; `params` is a `dict`), RET501 (1, redundant `return None` after the docstring of the no-op `_handler_error`), PLR1730 (1, `n = max(n, 2)` in `telemetry.series`), UP031 (1, `f"j{len(marker_args)}.xml"`), EXE001 (1, `.claude/skills/run-spacesim/driver.py` made executable in the index and tree: it is a command-line harness with a shebang and usage text, so the bit is what the shebang promises; no content change), FLY002 (6, `"\n".join([...])` of string values to f-strings, output identical), SIM102 (6, nested `if` merged with `and`, same order and short-circuit), SIM114 (2, three identical arms of one `if/elif` chain merged with `or`, same order), SIM103 (2, `return not (...)`; one was a ruff finding, the other appeared when the SIM102 in `access.py` was merged, and was fixed too), SIM401 (4, `CELL_ACCENT[k] if k in CELL_ACCENT else d` to `.get(k, d)` in `tools/render_manual.py`: a plain dict whose values are colour tuples, never `None`, and the default is a module constant). Engine changes (5 files) are itemised in the pull request. `ruff check --statistics`: 72 to 46 (exactly the 26 fixed, no other rule moved). CI now fails on the eleven new codes (all in `extend-select`); report-only step unchanged. Collected tests unchanged (2322). Determinism, import guard, baseline (JSON unchanged) and the suite unchanged and green | Done (PR #126) |
| C3l | Lint audit, read-only (no code changed): each of the last 46 ruff findings (13 rules) read in context and given a verdict in §12. 0 defects, 28 deliberate (BLE001 14, TRY004 7, B023 4, PLR0124, S102, S110), 18 style (RUF007 5, FURB192 4, PLW1510 4, RUF015 2, SIM115, RUF012, B017). No broad `except` in the engine among them. One defect found next to a finding: `_require_finite` raises `OverflowError` on a huge `int`, so White `/advance`, `/rewind` and `/undo` return 500 (`BL-0457`). Style packet C3m filed (`BL-0458`). Recommended end state: `ignore = ["TRY004"]`, 17 inline reasoned `noqa`, then one blocking `ruff check .` in CI (checked in a throwaway worktree: all checks pass, determinism and baseline green) | Done (PR #127) |
| C3m | Lint fixes, the last 46 findings, as §12 dispositions them: 18 style rewrites by hand (RUF007 5 to `itertools.pairwise`, 3 of them in `engine/perturbations.py`, `engine/simulation.py` and `session/aar.py`; FURB192 4 to `min()`; PLW1510 4 `check=False`; RUF015 2 to `next(...)`; SIM115 `read_text`; RUF012 list to tuple; B017 narrowed to `FileNotFoundError`), each equivalent in ties, NaN, falsy values and evaluation order (itemised in the pull request); `test_inject_rewind_rearm.py:270` narrowed to `ValueError`; the redundant `ValueError` dropped from `inprocess.py:607`; 17 inline `# noqa: <code> — <reason>` (BLE001, B023, S102, S110, PLR0124), no per-file ignores; `ignore = ["TRY004"]` (ValueError is the refusal contract, mapped to 400). The only engine changes are the two `pairwise` rewrites. `BL-0457` not touched. CI: the report-only step and the enforced-codes grep step replaced by one blocking plain `ruff check .` (the report-only step no longer adds value: it would print nothing); `extend-select` comment cleaned, enabled rule set unchanged except TRY004 now ignored. `ruff check .`: 46 to 0. **C3 is complete.** Collected tests unchanged (2322); determinism, import guard, baseline (JSON unchanged) and the suite green | Done (PR #128) |
| C4 | Comment corrections, comments and docstrings only (behaviour-preserving): 49 files (41 `.py`, 8 `.js`/`.css`/`.html`/`.svg`/`.yaml`). Pre-split basenames repointed to their GDS successors by §8.1 (`03-simulation-engine.md` to GDS-03 §2.1 or GDS-07 §3/§6, `04-data-model.md` to GDS-04 §1.x or GDS-07 §2, `05-cell-interfaces.md` and `10-sda-3d-viewer.md` to GDS-08, `07-api-and-networking.md` to GDS-09, `12-safe-mode-loop.md` to GDS-05 `FR-B5`, §16.9 to GDS-08 §6, `SSN-DESIGN.md` to GDS-03 §2.3 and GDS-04 §1.13); the `13-operator-command-catalog.md` citations now say the catalog is `engine/buscommands.py`; the retired domain-document citations in `session/assessment.py` and `tools/research_batch.py` repointed per §11 (FS-201, IP-2010, ADR-0032, GDS-06 NFR-3); `build-spec/04` M6 and M8 and the safe-mode §6 formulas, which have no verified successor, now name the retired source generically; every `FUTURE-WORK §n` and `FW §n` comment now reads `former future-work list §n`; the retired root decision log and the `docs/AUDIT-2026-06-*.md` paths corrected (the latter to `docs/reviews/`). Untouched by design: the `DISCLOSURE` string in `session/assessment.py` (`BL-0453`), two runtime tooltip strings in `app.js`. Proof: all 41 changed `.py` files have an identical `ast.dump` before and after with docstrings stripped; 58 docstrings changed and are listed in the pull request. `ruff check .`, the five gates and `pytest -m "not browser"` (2275 passed, 5 skipped) green; collected tests 2322 unchanged; baseline JSON unchanged | Done (PR #129) |
| A5c | Split plan for `ui_web/server.py` (§9.3): inventory of the 92 API routes (42 mutating), the eight seat and session closures and how each seat rule is applied; twelve target modules (`validation.py`, `models.py`, `guards.py`, nine route modules under `routes/`) each exposing a per-app function so every handler moves byte-identical (the function is `register(app, api, g)`, not a router factory: see the A6 plan amendment row); nine handler rules; eleven ordered moves with tier and check; four pins to add first (route table, order, OpenAPI, seat matrix); do-not-move list, risks and eight findings (F1 fog filter in the `conjunctions` route, F2 engine import, F5 GDS-09 one route short, F7 B6 order rule amended). `app.js` (A5d) not planned yet. No code changed | Done (this pull request) |
| A5d | Split plan for `static/app.js` (§9.4): inventory of its 198 globals and 25 load-time statements, how the nine classic scripts share one global scope, the seat and polling contract; classic scripts kept (ES modules rejected: hidden globals, deferred order), eleven declaration-only modules before `app.js`, which keeps every listener in order; ten rules; twelve ordered moves with tier and check, an inventory-diff script and five pins first (globals, listener order, seats and requests, pop-outs, click paths); do-not-move list, risks and eleven findings (F1 jam footprint never drawn, F2 Creator 2D preview, F3 White and Observer viewers, F4 ground truth in a player tab, F10 cache headers, F11 B7 amended). No code changed | Done (this pull request) |
| C5 (`BL-0457`) | `IP-1095`, test first: `SessionManager._require_finite` treats every `int` as finite, so a time target or undo count too large for a float reaches the existing span or count refusal (400) instead of `OverflowError` (500) on White `/advance`, `/rewind`, `/undo`. One expression in `session/manager.py`; 31 tests in `test_huge_integer_time_controls.py`; baseline byte-identical. `VERIFIED` (VR-1095) | Done (PR #134) |
| C5 (`BL-0453`) | `IP-1096`, test first: the competency report's `DISCLOSURE` string in `session/assessment.py` cites FS-201 "Validity checks" and GDS-05 `FR-A1` instead of the retired validation and assessment domain documents (§11.6 finding 5); every other word unchanged. One string constant; 4 tests in `test_assessment_disclosure.py`; baseline byte-identical. `VERIFIED` (VR-1096) | Done (PR #135) |
| C5 (`BL-0454`) | `IP-1097`, test only: `test_pass_capacity_limits_commands_per_window` in `test_queue.py` asserts the cancelled order's id is absent from `OrderSystem._order_pass` (it computed a tuple and never asserted it), with a presence precondition. Passes on current code; mutation check against `OrderSystem.cancel` fails the new assertion while the old test passes; production byte-identical. `VERIFIED` (VR-1097) | Done (PR #136) |
| C5 (`BL-0455`) | `IP-1098`, test structure only: the five browser fixtures move from `test_browser_console_rules.py` to `conftest.py`, their helpers (`Console`, `resolve_browser`, init script) to `browser_support.py`; the two importing modules drop the imports and `noqa`s. Collect-lists (all, `-m browser`, `-m "not browser"`) identical before and after, 42 browser tests pass, loud skip unchanged; no test body touched; production byte-identical. `VERIFIED` (VR-1098) | Done (PR #137) |
| A6 `server.py` move 0 | §9.3.4 move 0, tests and their baseline files only: `spacesim/tests/test_server_route_pins.py` (14 tests, about 3 s) with `baseline/route_table.json` and `baseline/openapi.json`. P1 route table (sorted; guards and every parameter, the guards' own included; counts re-verified on the live app: 92 API routes, 50 `GET`, 42 mutating, 97 entries, as §9.3.1 says), P2 order (the two overlapping pairs, by index and by served behaviour; mount last), P3 OpenAPI (operation descriptions removed, sorted keys), P4 seat matrix (a policy entry per mutating route; the status of each seat on all 42 pinned; 403 only where the policy says, with its wording; `controller_view`, `roles/scope`, `aar/playback/state`; unknown session 404 first on all 84 `{sid}` routes, `brief` 500 named as `BL-0436`; per-app `api` capture), plus P5 (beyond §9.3.5): the `ui_web` import surface (engine and content imports named as `BL-0460`) and no `ui_web` module importing `server`. Re-bless with `SPACESIM_REBLESS_SERVER_PINS=1`. 20 deliberate mutations in a scratch worktree each failed at least one pin; production byte-identical. `BL-0475` rejected (owner) | Done (this pull request) |
| A6 `server.py` move 1 | §9.3.4 move 1: `spacesim/ui_web/validation.py` holds lines 38–118 and 395–411 of `server.py` verbatim (`_ID_RE`, `_validate_id`, `_SEAT_RE`, `_validate_seat`, `_first_nonfinite`, `_NUMBER_ONLY`, `_body_problem`, `_body_refusal`, `_refuse_nonfinite`, `_vignette_load_errors` with its local import), in the same order, comments included, under a new module docstring and its own imports; `server.py` imports the five names it uses under the same names and drops `math`, `re` and `contextmanager` (1,276 to 1,179 lines). Scratchpad check: `ast.dump`, source text and `inspect.getsource` of each moved name identical, the rest of `server.py` `ast`-identical. `validation.py` imports nothing from `ui_web`; both modules import first in a fresh interpreter. Pins and both baseline files unchanged (P5 needed no update: it ignores `ui_web`-internal imports); no test changed. Code map updated; the four citations of `_vignette_load_errors` by symbol (training `06`, `09` and `15` Sources, the RTM `FR-5310` code cell) repointed to `validation.py`, since `test_training_sources.py` resolves footer symbols per file (file-level `server.py` citations left, §9.3.6 risk 7) | Done (this pull request) |
| A6 `server.py` move 2 | §9.3.4 move 2: `spacesim/ui_web/models.py` holds the 34 request models of `server.py` (`LoadRequest` … `SeatDeclarationRequest`, lines 43–314 at `e3cf5bd`, the `# -- request bodies` comment included) verbatim, in the same order, under a new module docstring and the imports the annotations and validators need (`Any`, `Literal`, `BaseModel`, `field_validator`, `_validate_id`, `_validate_seat`; `from __future__ import annotations` kept, so pydantic resolves them from `models.py`); `server.py` imports the 34 names under the same names and drops `typing`, `pydantic` and `_validate_id` (1,179 to 938 lines). Scratchpad check: `ast.dump`, source text and `inspect.getsource` of each class identical; JSON schema, field order, annotations, defaults and validators identical at runtime; `server.py` binds the same class objects; no class left in `server.py`, nothing else in `models.py`; the rest of `server.py` `ast`-identical. `models.py` imports only `validation` from `ui_web`; all three modules import first in a fresh interpreter. Pins and both baseline files unchanged (OpenAPI component names unchanged; `__module__` is not in the document; P5 needed no update); no test changed. Code map updated; the RTM `FR-3510`/`FR-3520` code cells repointed for `OrderRequest.seat`. Left: ADS-3500 Decision Log row 1 names `OrderRequest` in `server.py` (a decision record) | Done (this pull request) |
| A6 `server.py` move 3 | §9.3.4 move 3: `spacesim/ui_web/guards.py` holds the eight closures of `create_app` (`_require`, `_reject_observer`, `_require_white`, `_finite_json_guard`, `_finite_json_guard_open`, `_inject_finite_guard`, `_playback_finite_guard`, `_refuse_player_seat_on_create`; lines 79–163 at `1f449b8`) verbatim, same names, signatures, order and indentation, inside `make_guards(api) -> Guards` (a frozen dataclass whose fields drop the underscore, §9.3.3 rule 2); `routes/__init__.py` added empty. `create_app` replaces the block with `g = make_guards(api)` and four lines binding the same eight names, so every route body and `Depends(...)` is unchanged; `server.py` drops `json`, `Request`, `PlaybackSession`, `playback_seat_decision`, `_body_refusal`, `_refuse_nonfinite` (938 to 854 lines). Scratchpad check: each guard's `ast.dump` and source text identical (only the enclosing function changed: `create_app.<locals>` to `make_guards.<locals>`, same free variables, `api` cell is the injected session); the rest of `create_app` and of `server.py` `ast`-identical; two apps share no guard object. `guards.py` imports only `validation` from `ui_web`; every module imports first in a fresh interpreter. Pins and both baseline files unchanged (P4 seat matrix and P5 unchanged); no test changed. 17 mutations of `guards.py` in a scratch worktree (White check dropped, Observer refusal dropped, 404/403 and 403/400 swapped, closures over another `api`, a renamed guard, a changed signature, and more): 16 failed the pins or the move's tests; one survived (`_playback_finite_guard` reading `_playback_current` from another session: no test sends a bad playback body from a player seat while a playback runs at that seat's viewpoint), a test gap for the owner; production byte-identical. Code map updated; guard-name citations (training `08`, `09a`, `10`, `12d`, `15`, RTM `FR-4320` package cell) repointed to `guards.py` | Done (this pull request) |
| A6 plan amendment | §9.3 amended (records only, no code, no test): the plan assumed `APIRouter` plus `include_router` copies each route into `app.routes`; under the locked `fastapi==0.162.0` / `starlette==1.10.0` it adds one internal `_IncludedRouter` entry instead (the move-4 attempt: 97 entries became 84; move 0's route-table pins, P1 and P4 and `test_white_control_nonfinite.py`'s walk, then fail with `AttributeError: '_IncludedRouter' object has no attribute 'path'` and counts 38 vs 42, 70 vs 84, while P3 OpenAPI stayed byte-identical and behaviour was unchanged). Owner decision (option c; the standing rule forbids changing test logic, which excludes making the pins router-aware): each `routes/<name>.py` exposes `register(app, api, g)`, with the handlers moved verbatim under their `@app.get/@app.post/...` decorators, defined inside `register`, and `create_app` calls it where the module's first route was. Changed: §9.3.2, §9.3.3 rules 1, 3, 5, 6, 7, 8, §9.3.4 (intro, source check, new route-entry check, registration notes), §9.3.6 risks 2 and 5, this row's A5c entry, code map. Experiment output in the PR and the journal | Done (this pull request) |
| A6 `server.py` move 4 | §9.3.4 move 4, the first route module, in the amended form: `spacesim/ui_web/routes/aar.py` exposes `register(app, api, g)`, which binds `_require` and `_playback_finite_guard` from `g` and defines the 14 routes of the §9.3.1 `routes/aar.py` row (`GET /godview`, `/eventlog`, `/objectives`, `/aar`, `/aar/objectives`, `/aar/at`, `/aar/export.csv`, `/aar/export.json`, `POST /aar/playback/start`, `/advance`, `GET /aar/playback/state`, `POST /aar/playback/viewpoint`, `/speed`, `GET /assessment`) and `_playback_ack`, verbatim under their unchanged `@app.get/@app.post` decorators, in their original relative order. `create_app` calls `aar.register(app, api, g)` where `/godview` was (rule 5: the interleaved `/controller_view` stays in `create_app` and now follows the 14); no `APIRouter`, no `include_router`. `server.py` drops the unused `_playback_finite_guard` binding and the imports `PLAYBACK_REFUSED`, `PlaybackSeatRefused` and the four `Playback*Request` models (854 to 743 lines). Scratchpad check: each of the 15 moved definitions `ast.dump`- and text-identical, decorator included (only the enclosing function changed); the rest of `create_app` `ast`-identical except the removed definitions, the call and that one binding line; the rest of `server.py` `ast`-identical. Live app: 97 entries (92 `APIRoute`, 4 `Route`, the `Mount` last), no `_IncludedRouter`, 92 / 42 routes; the 14 endpoints close over the injected `api`. `routes/aar.py` imports only `guards` and `models` from `ui_web`; every module imports first in a fresh interpreter. Pins and both baseline files unchanged; no test changed. 20 mutations in a scratch worktree (playback 403 mapping dropped or widened, `PlaybackSeatRefused` unmapped, a playback guard swapped or dropped, a fixed seat, `/godview` bound to a cell by parameter and by body, `/assessment` bound to a cell, a route dropped, `_require` dropped, `register` over another session, `PlainTextResponse` dropped, the call dropped, doubled, after the mount, `include_router`, the overflow 400 dropped): 19 failed the pins or the move's tests; the survivor moves the call to the top of `create_app`, an order change rule 5 says decides nothing (no `routes/aar.py` path overlaps another route). Code map updated; `server.py` citations of moved routes (training `10b` and `15`, RTM `FR-7340` and `FR-7350`) repointed to `routes/aar.py` | Done (this pull request) |
| A6 `server.py` move 5 | §9.3.4 move 5, two route modules in one pull request: `spacesim/ui_web/routes/exports.py` and `spacesim/ui_web/routes/telemetry.py` each expose `register(app, api, g)`, which binds `_require` from `g` and defines, verbatim under their unchanged `@app.get` decorators and in their original relative order, the routes of the §9.3.1 rows (they agree with `server.py`): `exports` the 3 of `GET /tle/{cell}`, `/ephemeris/truth`, `/ephemeris/{cell}`; `telemetry` the 5 of `GET /telemetry/{cell}/{asset}`, `…/export.csv`, `…/{param}`, `/maneuver_ledger/{cell}/{asset}`, `…/export.csv` (with the `IP-1260` comment above `…/export.csv`). Each overlap pair sits in one module in its original order. `create_app` calls `exports.register(app, api, g)` where `/tle/{cell}` was and `telemetry.register(app, api, g)` where `/telemetry/{cell}/{asset}` was (adjacent: `/tle` directly preceded `/telemetry`), both after `/ric_view/{cell}` and before `aar.register`; no `APIRouter`, no `include_router`. `server.py` drops the imports `Query` and `spacesim.session.ephemeris` (743 to 613 lines). Scratchpad check: each of the 8 moved handlers `ast.dump`- and text-identical, decorator and comments included (only the enclosing function changed); the rest of `create_app` `ast`-identical except the removed definitions and the two calls; the rest of `server.py` `ast`-identical but for those two import lines. Live app: 97 entries (92 `APIRoute`, 4 `Route`, the `Mount` last), no `_IncludedRouter`, 92 / 42 routes; the 8 endpoints close over the injected `api`. Both modules import only `guards` from `ui_web` and import first in a fresh interpreter. Pins and both baseline files unchanged; no test changed. 28 mutations in a scratch worktree: 21 failed the pins or the move's tests (each pair swapped, each span 400 dropped or made 404, the `interval_s` and `n` bounds, `/ephemeris/truth` bound to a cell by parameter and by a cell read, `/telemetry` fog dropped, the telemetry CSV header, the ephemeris writer, the TLE 404, `_require` dropped, a call after the mount, dropped, doubled, over another session, `include_router`). 7 survived: three call-order moves (swapped, top of `create_app`, just before the mount), which rule 5 says decide nothing; a call made conditional inside `if STATIC_DIR.exists()` (forbidden by rule 5, seen only by this PR's source check, since the test app always has the static directory); and three behaviour gaps the tests do not cover, recorded as findings, not fixed: `/ephemeris/{cell}` reading truth, the `maneuver_ledger/…/export.csv` cross-cell denial, and its CSV header. Code map updated; `server.py` citations of moved routes (training `08`, `10b`, `13a`, `14a` Sources footers) repointed to the route modules, and `08`'s `aar_export_*`, left on `server.py` by move 4 (the training-sources gate cannot see a starred symbol), repointed to `routes/aar.py` | Done (this pull request) |
| A6 `server.py` move 6 | §9.3.4 move 6: `spacesim/ui_web/routes/views.py` exposes `register(app, api, g)`, which binds `_require` from `g` and defines, verbatim under their unchanged `@app.get` decorators and in their original relative order, the 10 routes of the §9.3.1 `routes/views.py` row (it agrees with `server.py`): `GET /brief/{cell}` (still without `_require(sid)`, `BL-0436`), `/activity/{cell}`, `/coaching/{cell}`, `/conjunctions/{cell}` (its owner filter under `api._locked_read` moved unchanged, §9.3.6 F1), `/windows/{cell}/{asset}`, `/next_contacts/{cell}`, `/view/{cell}`, `/scene/{cell}`, `/ric_view/{cell}`, `/alarms/{cell}`. None overlaps another route. `create_app` calls `views.register(app, api, g)` where `/brief/{cell}` was (after `/api/vignettes/{vid}/tutorial`, before `POST /api/sessions`); no `APIRouter`, no `include_router`. `server.py` drops the imports `CellView` and `spacesim.session.scene.SceneView` (613 to 525 lines; `views.py` 116). Scratchpad check: each of the 10 moved handlers `ast.dump`- and text-identical, decorator included (only the enclosing function changed); none left in `create_app`; the rest of `create_app` `ast`-identical except the removed definitions and the call; the rest of `server.py` `ast`-identical but for the two import lines. Live app: 97 entries (92 `APIRoute`, 4 `Route`, the `Mount` last), no `_IncludedRouter`, 92 / 42 routes; the 10 endpoints close over the injected `api`, and two apps share none. `views.py` imports only `guards` from `ui_web` and imports first in a fresh interpreter. Pins and both baseline files unchanged; no test changed. 30 mutations in a scratch worktree: 18 failed the pins or the move's tests (view, scene, activity, next_contacts, ric_view, alarms and brief read as White; the activity 400 and ric_view 404 changed; a parameter default; a response model; `_require` dropped from `/view`, and added to `/brief`; the call dropped, doubled, after the mount, over another session, `include_router`). 12 survived: five order or call-position changes (two in-module swaps, the call at the top of `create_app`, just before the mount, and made conditional inside `if STATIC_DIR.exists()`, forbidden by rule 5 and seen only by this PR's source check), which rule 5 says decide nothing; and seven behaviour gaps the tests do not cover, recorded as findings, not fixed: the `conjunctions` owner filter dropped or widened to the Observer, its lock dropped and its `now` key dropped (no test vignette produces a conjunction over HTTP); `coaching` read as White; `windows` read as White and its 404 made 400. Code map updated; `server.py` citations of moved routes (training `08`, `10`, `10b` Sources footers, `15` mission-brief row, RTM `FR-6230` package cell and the `ui_web/server.py` code row) repointed to `routes/views.py` | Done (this pull request) |
| A6 `server.py` move 7 | §9.3.4 move 7: `spacesim/ui_web/routes/creator.py` exposes `register(app, api, g)`, which binds `_require`, `_require_white` and `_finite_json_guard` from `g` and defines, verbatim under their unchanged `@app.post/@app.get/@app.put/@app.patch/@app.delete` decorators and in their original relative order, the 11 routes of the §9.3.1 `routes/creator.py` row (it agrees with `server.py`): `POST /force/tle`, `/force/bulk_import`, `/force/ground` (with the `# -- Vignette Creator UI surfaces (IP-1174)` comment above it), `GET /api/ground_sites` (its local `load_ground_sites` import kept), `GET`/`PUT /creator/state`, `PATCH`/`DELETE /creator/asset/{asset_id}`, `GET /creator/scene`, `POST`/`GET /creator/seats`. They were one contiguous block and none overlaps another route. `create_app` calls `creator.register(app, api, g)` where `/force/tle` was (after `/inject_library`, before `/red_step`); no `APIRouter`, no `include_router`. `server.py` drops the six model imports `BulkImportRequest`, `CreatorAssetPatchRequest`, `CreatorStateRequest`, `GroundAssetRequest`, `SeatDeclarationRequest`, `TleRequest` (525 to 441 lines; `creator.py` 117). Scratchpad check: each of the 11 moved handlers `ast.dump`- and text-identical, decorator included, and the whole block text-identical, comment included (only the enclosing function changed); none left in `create_app`; the rest of `create_app` `ast`-identical except the removed definitions and the call; the rest of `server.py` `ast`-identical but for the two import statements. Live app: 97 entries (92 `APIRoute`, 4 `Route`, the `Mount` last), no `_IncludedRouter`, 92 / 42 routes; the endpoints close over the injected `api`, and two apps share none. `creator.py` imports only `guards` and `models` from `ui_web` and imports first in a fresh interpreter. Pins and both baseline files unchanged; no test changed. 29 mutations in a scratch worktree: 21 failed the pins or the move's tests (a guard dropped or swapped, `_require` dropped from three reads, a status code, a response model, a method, a White-only read, lat/lon swapped, a forced owner, the scene, the seat target, the edit patch, the site list, `_require_white` bound to `_require`, the call dropped, doubled, after the mount, over another session, `include_router`). 8 survived: the body `_require_white(cell)` dropped from `add_tle` and from `declare_seats` (the `_finite_json_guard` dependency answers 403 first, so the defence-in-depth repeat is not observable over HTTP); `bulk_import`'s 400 made 422 and its `try`/`except` removed (no test posts an unrecognised file over HTTP); an in-module swap of the two `creator/seats` routes, the call at the top of `create_app` and made conditional inside `if STATIC_DIR.exists()` (rule 5: order decides nothing here; the conditional is forbidden and seen only by this PR's source check); and a docstring change (P3 strips descriptions). The source check sees all eight. Recorded as findings, not fixed. Code map updated; `server.py` citations of moved routes (training `12b`, `12d` Sources footers, `15` TLE force-add row, RTM `FR-4320` package cell) repointed to `routes/creator.py` | Done (this pull request) |
| 4c, 4e, 4f, 5, 6, 7 | See the packets below | Paused |

## 3. Rules for every session, whatever its tier

1. **Read first:** `CLAUDE.md`, this file, the Position block of `pipeline-journal.md`.
2. **One open pull request at a time.** Branch from `main`; one packet per pull request; CI green;
   squash-merge; confirm the branch was deleted; only then start the next packet.
3. **Before pushing:** `python3 -m pytest spacesim/tests/test_doc_integrity.py spacesim/tests/test_test_origins.py`
   for a documentation packet; the whole suite (`python3 -m pytest`, about 5 minutes) for anything
   under `spacesim/` or `tools/`.
4. **Never** edit a frozen record: `docs/reviews/`, `docs/implementation/verification/`,
   `docs/architecture/adr/`, the two `*-archive.md` files (append-only), the journal's run log.
5. **Never** add a line to an allow-list under `spacesim/tests/` (they only shrink), skip or delete
   a test to get green, or change a test in a packet labelled behaviour-preserving.
6. **Cloud sessions cannot push tags or delete branches.** Run the `Branch cleanup` workflow.
7. **Scripts** used to make bulk edits live in the scratchpad, not the repository, and must be
   re-runnable from a clean checkout (reset, then run once).
8. **Record the packet:** update §2 here, add one short journal row, close or update the backlog
   rows the packet names. Short rows only (see the backlog header).
9. **Stop and hand back to Tier A** (leave the branch unpushed, write what happened in the chat)
   if any of these occurs:
   - `test_determinism.py`, `test_import_guard.py` or the behaviour baseline (packet A4) fails;
   - a test must change for a "behaviour-preserving" packet to pass;
   - a requirement's meaning, an invariant in `CLAUDE.md`, or the trust model would change;
   - the retired-documents check cannot be satisfied without rewording a requirement's Description
     or Acceptance Criteria (rewording its *Source documents* line is expected and fine);
   - the packet turns out to need a file outside its stated write scope;
   - a save written before the change no longer loads after it.

### The behaviour baseline (packet A4)

`spacesim/tests/baseline/behaviour_baseline.json` is generated by `test_behaviour_baseline.py`
and never hand-edited. It pins simulator behaviour only; the suite's test counts are not in it.

- A **behaviour-preserving** packet must leave the file byte-identical.
- A **defect-fix package** may re-bless it (`SPACESIM_REBLESS_BASELINE=1 python3 -m pytest
  spacesim/tests/test_behaviour_baseline.py`), but only for the vignettes its fix explains. Its
  pull request lists the old and new hashes per vignette, and its verifier approves them.
- **Float rule.** Floats differ in their last bits between CPUs (OpenBLAS picks a kernel per CPU
  model), so each document is pinned as an exact hash of everything except its floats, plus the
  floats themselves, compared within 1e-8 relative. Nothing is rounded. Replay, save and reload
  stay bit-exact.

### The retirement loop (used by every step-4 packet)

1. Delete or move the files with `git rm` / `git mv`.
2. Add one row per retired path to "Retired documents" in `docs/INDEX.md`
   (`| path | former ID or blank | date | successor path or none |`). Leave the ID column blank
   unless the packet says otherwise: a blank ID means only the path is policed.
3. Run the documentation-integrity test. It lists every live reference (`file:line`) and every
   broken link. Fix each one: point it at the successor, or reword it to name the successor.
   Never fix a reference by deleting a requirement's source without giving its successor.
4. Also search for short-form mentions the check does not police (`git grep -n '<folder>/'`) and
   correct those too.
5. Code comments that cite a retired path are **not** touched in a documentation packet; add them
   to packet C4's list.
6. Repeat until the test passes with every allow-list unchanged or shorter.

## 4. Tier A only — highest risk

These either decide something the rest depends on, or can break determinism, replay, saves or fog
of war in ways the suite will not catch. Nobody else starts them.

| ID | Work | Why it is Tier A |
|---|---|---|
| **A1** | **Successor map for `build-spec/` and `design/`.** For every section that a live document cites, name the GDS section (or other live document) that now carries it, or say "no successor: migrate first". Decide the new home of the Interface Control Document (`design/05-interface-control-document.md`, backlog `BL-0294`) and of the phase plan in `build-spec/04` §10. Output: a table added to this file. | A wrong row silently misattributes a requirement's source. About 110 documents will be rewritten from it. |
| **A2** | **Successor map for the domains folder (`domain 001`…`domain 008`).** Same shape; 117 documents cite them, many as requirement sources. Confirm for each DOM section that the GDS ladder really absorbed it (journal runs #197–#204 say most was; `BL-0303` records one gap). | Same risk, larger. |
| **A3** | **Ledger design (step 5).** Decide the single source of truth for package status and document status, what is generated from it, and how `test_doc_integrity.py` (ledger agreement) and `baseline_ids.py` (which reads `packages/INDEX.md` and `feature-index.md`) change. Output: a short design in this file plus the package specification for the test change. | It changes what the suite's own integrity checks mean. |
| **A4** | **Behaviour baseline.** Design and build, as the first code package, a test that pins current behaviour: the suite's counts, and for each of the 19 vignettes a hash of the world after a fixed scripted run (orders from both cells, an immediate and a future-dated inject, about two simulated hours), plus save → reload → continue equality. **Trap:** `SessionManager.start()` arms the wall-clock anchor and `set_clock(False)` folds elapsed wall time into the simulation, so a naive script hashes a different world every run. The baseline must never let wall time reach the engine. | Every later code packet is judged against it; if it is unsound, they all are. |
| **A5** | **Split plan for `session/manager.py`, `engine/orders.py`, `ui_web/server.py` and `static/app.js`.** Name the target modules, what moves where, the order of the moves, and for each move the invariant it could break. Output: one package specification per move. | Module boundaries decide whether determinism, the session lock and the fog boundary stay intact. |
| **A6** | **Carry out the `manager.py` and `orders.py` moves** from A5. | These files hold the replay handlers, save and resume, rewind re-arming and the lazy clock. A mistake here corrupts saves or replay without failing a test. |
| **A7** | **Design the two defect fixes that touch invariants.** `BL-0431` (order previews return ground truth: decide belief-based preview or refusal) and `BL-0432` (bus ticks stop at the horizon: decide tick-to-ceiling or stop-the-clock; either changes every event log and therefore saved exercises). Output: requirement text for `04` and a package specification each. | One is the fog-of-war invariant, the other the determinism and save contract. |
| **A8** | **Gate inventory for the pipeline skills (step 6).** List every gate, independence rule and write-scope rule the 21 skills enforce today, with the skill and line that states it. Output: a checklist in this file. Then review every rewritten skill against it. | A rewrite that drops a gate (authorization, fresh-session verification, release archive) goes unnoticed until it matters. |
| **A9** | **Final review** of the whole refactor before Release 2.0 work resumes: rerun the baseline, the full suite and a live probe pass like the November whole-release review. | Independent confirmation that behaviour did not move. |

## 5. Tier B — judgement within a written decision

Each packet has a Tier A input. Do not start one whose input does not exist yet.

### B1 — Retire `build-spec/` and `design/` (step 4c). Input: A1.

1. Read A1's table. If a row says "migrate first", do that migration as its own commit in the
   same pull request: move the text into the named successor, keeping its wording.
2. Run the retirement loop (§3). Declare `build-spec/` and `design/`.
3. Requirements cite these as sources. Change only the **Source documents** line, to the successor
   from A1. Do not touch Description, Rationale or Acceptance Criteria.
4. `CLAUDE.md` names `build-spec/`; update it. Update
   `README.md`'s tree and `MSTR-005`'s tree.
5. Seven source files cite build-spec sections in comments: list them for C4, do not edit them.
6. Backlog: close `BL-0288`, `BL-0292`'s remainder, `BL-0294`, `BL-0301`'s remainder as they are met.
7. Done when: both folders are gone, the integrity test passes, the link allow-list is shorter
   (most of its lines are research-primer links into build-spec), and no live document names
   either folder.

### B2 — Retire the former future-work list (step 4d). No Tier A input.

1. Read all of the former future-work list (about 1,400 lines). For each item decide: already built
   (cite the package or code), already in the backlog (cite the row), in the Release 2.0 plan
   (cite the plan row), or still open.
2. File each still-open item as one short backlog row (`00-intake` shape, Status `DEFERRED`,
   Next = "owner decision or a later release"). Expect a few dozen at most; group near-duplicates.
3. Put the disposition table (item → where it went) in the pull request description, not in the
   repository.
4. Run the retirement loop. 55 documents and 22 code files name it. The code files are comments
   of the form `former future-work list §n`: list them for C4.
5. Backlog: close `BL-0296`, `BL-0306` if answered by the plan's symbology decision.
6. Done when: the file is gone, every open idea in it has a backlog row, the test passes.

### B3 — Retire the domains folder (step 4e). Input: A2.

1. As B1, driven by A2's table. Declare the folder **and** the IDs `domain 001`…`domain 008` (this is
   the one packet that fills the ID column), so no live document may name a retired domain ID.
2. This is the largest rewrite (117 documents). Work one target folder per commit:
   `requirements/`, `architecture/`, `features/`, `research/`, `master/`, the rest.
3. In requirements, again change only **Source documents**.
4. Done when: the folder is gone, no live document names a `DOM-` ID, the test passes.

### B4 — Apply the ledger design (step 5). Input: A3.

Follow A3's design exactly. The documentation half (cutting `ROADMAP.md` and the Master Build Plan
to what is current) is a maintenance pull request. The test half is a code package: it goes through
`07` → `08` → `09` with a verifier from a different session.

### B5 — Rewrite the pipeline skills (step 6). Input: A8.

1. State the shared rules once in `.claude/skills/README.md`; each skill links to them.
2. Rewrite one skill per commit. Keep its procedure and its quality gate; remove dated history,
   incident narratives and rules now stated in the README.
3. After each skill, tick A8's checklist: every gate that skill held is still stated, in the
   skill or the README.
4. Add to `09-package-verification` and `10-integration-review` the seam check the process review
   asked for (finding P-4): tests generated from the live route table for fog and for refusals.
   The test itself is a code package.
5. Done when: A8's checklist is fully ticked and Tier A has reviewed the diff.

### B6 — Split `ui_web/server.py` into routers. Input: A5 (§9.3).

Behaviour-preserving code package, one §9.3.4 move per pull request. Route order matters only
where two routes can match one URL (`export.csv` is declared before the `{param}` route so it is
not captured; `ephemeris/truth` before `ephemeris/{cell}`), and the guard dependencies are pinned by
a route-table test. The live route table before and after must be identical in path, method, name,
guards and parameters as a sorted table, with the overlapping pairs and the static mount in their
order (§9.3.5 P1, P2; this replaces "identical order", §9.3.6 F7). Dump it before, dump it after,
diff. The baseline (A4) must be unchanged.

### B7 — Split `static/app.js`. Input: A5 (§9.4).

Behaviour-preserving code package, one §9.4.4 move per pull request (this replaces "one extracted
file per commit", §9.4.6 F11). There is no module system and B7 adds none: the files stay classic
scripts that share one global scope and load in the order `index.html` lists them; new files hold
declarations only, and `app.js` keeps every load-time statement in its order (§9.4.3). Each move
must pass the inventory diff and move 0's pins (§9.4.5) besides the 42 browser tests, then drive
the console by hand with the `run-spacesim` skill: load a vignette, start, issue an order as Blue,
fire an inject as White, open the AAR, open the Creator, open a pop-out window, switch through the
four seats. Report what was driven. Stop at the first console error.

### B8 — Defect packages that need care. Inputs: A7 for the first two.

Each through `07` → `08` → `09`, test first, one package each:
`BL-0431` and `BL-0432` (to A7's design), `BL-0433` (parameter change discards setup),
`BL-0435` (order with a bad cell poisons the save), `BL-0440` (script injection: escape at every
HTML sink in `app.js`, validate inject `a`/`b` as ids, add a browser test that an HTML payload
renders as text), `BL-0434` with `BL-0418` (save-as-scenario).

### B9 — Verify Tier C's code packages

Every code package is verified (`09-package-verification`) by a session that did not write it and
is at least one tier above its author. Tier B's packages are verified by Tier A or by a fresh
Tier B session; Tier A's by a fresh Tier B session.

## 6. Tier C — mechanical, with a check that proves it

### C1 — Generated media out of Git (step 4f)

`docs/manual/` holds 57 screenshots, a 1.3 MB GIF and a 4.1 MB video, all produced by
`tools/render_manual.py` and `tools/record_walkthrough.py`. First check which training documents
embed them (`git grep -n 'manual/' docs/training`). Keep every image a manual embeds. Remove the
video and GIF and any image nothing embeds, add them to `.gitignore`, and say in
`docs/manual/`'s index how to regenerate them. Done when the integrity test passes and no
training page shows a broken image.

### C2 — Linter and formatter configuration

Add `ruff` to the `dev` extra and a `[tool.ruff]` section in `pyproject.toml`. Start with the
default rule set and **no automatic fixes**: the first pull request only adds the configuration,
records the current violation count per rule in its description, and adds a CI step that runs
`ruff check` in report-only mode (`--exit-zero`). Do not reformat any file in this packet.

### C3 — Lint fixes, one rule family per pull request

After C2 merges. Apply fixes for one rule family at a time, never in `spacesim/engine/` without
running `test_determinism.py` and the baseline, never `--unsafe-fixes`. The full suite and the
baseline must pass unchanged. When a rule is clean, make CI enforce that rule.

### C4 — Comment corrections (code package, comments only)

One package, through `07` → `08` → `09`. Change comments and docstrings only; the diff must
contain no executable line (the verifier checks this with `python -m compileall` plus an AST
comparison of every touched file before and after). Scope:
- citations of moved or retired documents: the retired root decision log in `engine/effects.py`
  (find it with `git grep -n 'memory' spacesim/engine/effects.py`); the June audit
  paths in `engine/buscommands.py`, `engine/engage.py`, `tests/test_bus_commands.py`,
  `tests/test_defensive_audit_2026.py`; build-spec citations listed by B1; future-work-list citations (`FUTURE-WORK §n` comments) in: `spacesim/engine/access.py`, `spacesim/engine/bus.py`, `spacesim/engine/buscommands.py`, `spacesim/engine/conjunction.py`, `spacesim/engine/effects.py`, `spacesim/engine/entities.py`, `spacesim/engine/orders.py`, `spacesim/engine/propagator.py`, `spacesim/engine/recovery.py`, `spacesim/engine/ssn.py`, `spacesim/engine/telemetry.py`, `spacesim/engine/world.py`, `spacesim/session/aar.py`, `spacesim/session/manager.py`, `spacesim/tests/test_future_work.py`, `spacesim/tests/test_future_work_batch11.py`, `spacesim/ui_web/server.py`, `spacesim/ui_web/static/app.js`, `spacesim/ui_web/static/graph.js`, `spacesim/ui_web/static/logo.svg`, `spacesim/ui_web/static/style.css`, `spacesim/ui_web/static/symbology.js`;
- nothing else. Package history in comments (`IP-xxxx`, `BL-xxxx`) is left for A5 to rule on.

### C5 — Low-severity defect packages

Each through `07` → `08` → `09`, test first, one package per backlog row, verified by Tier B:
`BL-0436` (seven requests return 500), `BL-0437` (force-add over an existing id),
`BL-0438` (session cap evicts the running exercise), `BL-0439` (unknown cell names accepted),
`BL-0441` (`Host` check), `BL-0442` (size limits), and the rows marked Low among `BL-0394`–`BL-0412`
(read the Sev column; the Medium ones are Tier B).
A fix that needs a design choice not written in the row goes back to Tier B.

### C6 — Hashed dependency lock (`BL-0443`)

Regenerate `requirements.lock` with file hashes (`pip-compile --generate-hashes`, or
`pip download` plus `pip hash`), keeping the same versions. Change the CI install and the session
hook to `pip install --require-hashes -r requirements.lock`. Done when CI is green on the hashed
lock and the versions are byte-for-byte the ones in the current lock.

### C7 — Upkeep after each merged packet

Regenerate the RTM Test column when tests change (`python3 -m pytest --origin-report=rtm`), move
closed backlog rows to the archive, keep `docs/architecture/code-map.md` current when a module
moves.

## 7. Order

```
A1 ─▶ B1 ─┐
B2 ───────┼─▶ B3 (needs A2) ─▶ A3 ─▶ B4 ─▶ A8 ─▶ B5
C1, C6 (any time, documentation and tooling only)
A4 ─▶ C2 ─▶ C3
A4 ─▶ A5 ─▶ B6, B7, A6 ─▶ C4
A7 ─▶ B8;  C5 (after A4)
everything ─▶ A9 ─▶ Release 2.0 resumes at the M0 requirements pass
```

Documentation packets (A1, A2, B1–B3, C1) and the baseline (A4) do not depend on each other, but
the one-open-pull-request rule still serialises them.

## 8. A1 output — successor map for build-spec and design

Made 2026-11-12 at `d14882f`. Input to B1. Short forms are used throughout (`build-spec/04`,
`design/09`); GDS-NN means `docs/architecture/NN-*.md`.

**Method.** Every live file was scanned for a folder path, a file basename, `ICD`, or "build spec",
with the section or tag that follows it: 116 live documents and 26 code files cite one or both
folders (about 850 mentions; `ICD` or an `INT-` ID appears in 128 documents). Frozen records were
excluded. **Confirmed** means the cited text and the successor section were both read and the
successor carries the content. **Partial** means the successor carries the requirement-level
content but not all the detail, or was checked only against its own merge-gate statement.

**How B1 uses the table.** (a) In a requirement's *Source documents* line, replace the legacy
citation with the successor in the same row; where the successor is already on that line, just
remove the legacy citation. (b) A GDS level's own "Related Topics", "Merges from", "Departures"
and "Merge gate" text is provenance, not a citation: keep the sentence, and name the source as
"the retired v1 build specification" or "the retired design corpus" plus its section number,
without a path or link. (c) Everywhere else, point at the successor.

### 8.1 The map

| Cited section | Successor (path §section) | Confidence | Citing live documents (count; requirement IDs whose Source documents line cites it) |
|---|---|---|---|
| `build-spec/01` §1 (problem, purpose, objectives, non-goals) | GDS-01 §1; GDS-00 §4, §6; GDS-02 §1 | confirmed | 11 for the whole file (GDS-00, -01, -02, -03, -04, -10, architecture index, ROADMAP, MSTR-001, docs index, `requirements/02`); none |
| `build-spec/01` §2 (stakeholders, users) | GDS-01 §2–§3; GDS-02 §2, §5 | confirmed | GDS-01, GDS-02, GDS-03, GDS-00, MSTR-001; none |
| `build-spec/01` §3.1 (in scope); MSTR-001's "§2–3" (bounded scope) | GDS-01 §1, §4, §10; GDS-00 §6 | confirmed | GDS-00, GDS-01, GDS-02, MSTR-001; none |
| `build-spec/01` §3.2 (deferred list) | none, and none wanted: five of its eight rows have since shipped | no successor (see §8.5 finding 4) | `requirements/02`; `CNFR-05` (an excluded candidate, cited as "decision log") |
| `build-spec/01` §3.3 (round-4 assumptions) | GDS-01 §11 (RIC origin, help, theme); GDS-06 NFR-6 (error handling); GDS-06 NFR-2 (hardware floor) | confirmed | GDS-01; `NFR-1600` (written as "§3.3" after the `build-spec/04` path: GDS-06 NFR-6 is already on that line) |
| `build-spec/01` §4 (decisions D1–D10) | `docs/architecture/adr/INDEX.md` (the ADRs restate or supersede D1–D10); D2 = ADR-0018 | partial (D2 confirmed; no per-decision table exists) | GDS-01, GDS-02, `requirements/03`; none |
| `build-spec/02` §5.1 `FR-E1`–`E8` | GDS-05 §1, same tag | confirmed | `requirements/01`; `FR-1120`, `FR-1210`, `FR-1220`, `FR-1310`, `FR-1410`, `FR-1420`, `FR-1510` |
| `build-spec/02` §5.2 `FR-B1`–`B5` | GDS-05 §2, same tag | confirmed | `requirements/01`; `FR-2110`, `FR-2210`, `FR-2310`, `FR-2410`, `FR-2510` |
| `build-spec/02` §5.3 `FR-P1`–`P5` | GDS-05 §3, same tag | confirmed | `requirements/01`; `FR-3110`, `FR-3210`, `FR-3310`, `FR-3410`, `FR-3510` |
| `build-spec/02` §5.4 `FR-W1`–`W7`, and the file cited bare | GDS-05 §4, same tag (`FR-4710` and `FR-4720`: `FR-W7`) | confirmed | `requirements/01`; `FR-4110`, `FR-4210`, `FR-4310`, `FR-4410`, `FR-4510`, `FR-4610`, `FR-4710`, `FR-4720` |
| `build-spec/02` §5.5 `FR-S1`–`S3` | GDS-05 §5, same tag | confirmed | `requirements/01`; `FR-5310` |
| `build-spec/02` §5.6 `FR-L1`–`L2` | GDS-05 §6, same tag | confirmed | `requirements/01`; `FR-7110` |
| `build-spec/02` §6 `OR-1`–`OR-6` | GDS-05 §7, same tag | confirmed | `requirements/01`, GDS-05; `FR-3520`, `FR-6510`, `FR-6610` |
| `build-spec/02` §5–6 as a whole | GDS-05 (its "Relationship to other requirement artifacts" table needs rule (b)) | confirmed | 7 for the whole file (GDS-05, GDS-10, architecture index, ROADMAP, FS-135, `requirements/01`, `requirements/02`) |
| `build-spec/03` §7 (architecture, technology choices, 2D views, time) | GDS-03 §1–§4; ADR-0020 for §7.2 | confirmed (GDS-03 merge gate; its Open Question 1 records the stale PyQt text) | GDS-00, GDS-03, architecture index, ROADMAP; none |
| `build-spec/03` §8.1–§8.3 (vignette file, template libraries, action log) | GDS-07 §5 (vignette file), §3 (event log); templates were not built (GDS-07 "Departures", ADR-0036) | partial (GDS-07's merge gate names `design/04` only) | `docs/vignettes/00-LIBRARY-ARCHITECTURE.md` (file cited bare); none |
| `build-spec/03` §8.4 (TLE and Space-Track) | GDS-02 §4; GDS-05 `FR-S2`; ADR-0018 | confirmed | GDS-03; none |
| `build-spec/04` §9 `NFR-1`–`NFR-10` | GDS-06, same tag number (already first on each leaf's line: remove the legacy citation) | confirmed | `requirements/02`, GDS-06, GDS-10, architecture index, ROADMAP; `NFR-1100`, `NFR-1200`, `NFR-1500`, `NFR-1600`, `NFR-1900`, `NFR-2100`, `NFR-2200`, `NFR-2400`, `NFR-2900`, `NFR-3000`, `NFR-3100`; candidates `CNFR-02`, `CNFR-03` |
| `build-spec/04` §10 (phase plan M0–M8, demo and v1 definitions of done) | see decision §8.3(2): no migration; `M7` content = GDS-06 NFR-12 + GDS-05 `FR-L1`/`FR-L2`; `P6`/`M6` TLE force-add = GDS-05 `FR-S2` | confirmed for the cited rows | GDS-05, `requirements/02`, R133; `NFR-2500` (both successors are already on its line) |
| `build-spec/04` §11 (risks) | GDS-01 §12 | confirmed for the rows cited (UI stall, Space-Track, orbit credibility); the scope-creep and single-maintainer rows are not carried and nothing cites them | GDS-01, GDS-02, architecture index, ROADMAP; `NFR-1100` |
| `build-spec/04` §12 (glossary) | `docs/master/MSTR-004-glossary.md` §2, after migration §8.2(1) | partial: 8 of 15 terms are missing | MSTR-004; none |
| `build-spec/05` §13 (workflows) | GDS-01 §5 (13.1–13.2), §6 (13.3–13.5); GDS-08 §7 | confirmed | GDS-01, architecture index, ROADMAP; none |
| `build-spec/05` §14 (state machines) | GDS-01 §7 (verbatim); as-built order statuses in GDS-07 "Departures" | confirmed | GDS-01; none |
| `build-spec/06` §15 (test plan; file cited bare) | GDS-06 NFR-7 (already on the line); GDS-10 §3 (permanent gates) | confirmed for the leaf's content; the per-layer test list is not carried and nothing cites it | `requirements/02`, ROADMAP; `NFR-2800` |
| `build-spec/07` §16.1–§16.8, §16.12–§16.14 (console) | GDS-08 §1–§8 (section map in its merge gate); for operators, `docs/training/10-ui-reference.md` | confirmed | 12 for the whole file (GDS-08, GDS-10, architecture index, code map, ROADMAP, domain 003, domain 007, `research/04`, `training/10`, `10a`, `10b`, training index); none |
| `build-spec/07` §16.9 (button-state contract) | GDS-08 §6 | confirmed | code only (3 files) |
| `build-spec/07` §16.10 (catalog verbs) | as `design/13` below | partial | GDS-08 |
| `build-spec/07` §16.11 (data and API binding) | GDS-09 §3 | confirmed | GDS-08 |
| `build-spec/08` §17 (mock SSN) | GDS-03 §2.3; GDS-04 §1.13; `FR-3210`, `FR-3220`; FS-104 | partial: the preset table (§17.3), processing delays (§17.6) and capacity rule (§17.8) exist only in `spacesim/engine/ssn.py` | GDS-02, GDS-03, GDS-04, code map, strategic assumptions register, ROADMAP; none |
| `design/01` | GDS-03 §1–§4 | confirmed (merge gate) | GDS-03, GDS-10, architecture index, ROADMAP, MSTR-002, MSTR-005; none |
| `design/02` (tech stack) | ADR-0020; GDS-03 §2 "Likely implementation technologies" | partial | GDS-03, ROADMAP; none |
| `design/03` §1–§7 (engine) | GDS-03 §2.1, §4; §7 (save and replay) = GDS-07 §3, §6 | partial | ROADMAP; code only otherwise (5 files) |
| `design/04` §1–§9 | schema: GDS-07 (§1→§1; §2–§5→§2; §6→§5; §6.5→§2 and "Departures"; §7→§3, §6; §8→§9; §9→§10). Concept: GDS-04 (§2→§1.3; §3→§1.2, §1.4, §1.5; §4→§1.8; §5→§1.9; §6→§1.1, §1.12; §6.5→§1.7; §7→§1.14; §8→§1.11; §9→each entity's "Constraints") | confirmed | 11 (GDS-04, GDS-07, GDS-10, architecture index, ROADMAP, MSTR-005, `research/05`, `requirements/01`, IP-1151, IP-1171, IP-1172); `FR-1460`, `FR-5311`, `FR-5312` (all §9 → GDS-07 §10) |
| `design/05-cell-interfaces` | GDS-08 §4–§7 (fog and attribution §5; White view §7.6) | confirmed (merge gate) | GDS-08, architecture index, ROADMAP; none |
| `design/05-interface-control-document` (`INT-0001`…`INT-0016`, §4, §7 issues 4–14) | the same file, moved: decision §8.3(1) | confirmed | 75 name it or "ICD"; 128 use an `INT-` ID; `FR-3220`, `FR-5110`, `FR-6110`, `FR-6210`, `FR-6510`, `FR-7210`, `FR-7220`, `FR-7310`, `FR-8110`, `FR-9110`; candidate `CNFR-07` |
| `design/06` §1–§5 (White Cell controls) | GDS-08 §7.1, §7.6 and "Departures"; dials for operators: `docs/training/12-white-cell-manual.md` | partial (§2–§5 per the merge gate; §1 dials not checked line by line) | GDS-08, GDS-10, architecture index, ROADMAP; none |
| `design/07` §1–§6 | GDS-09 (§1–§2→§1–§2; §3→§5; §4→§1, §4; §5→§6; §6→§7) | confirmed | GDS-09, GDS-10, architecture index, ROADMAP, `requirements/01` (candidate `CR-03` text), work breakdown, IP-1072; none |
| `design/09` §1–§7 (GUI principles) | GDS-08 (§1→§1; §2→§2; §3→§5; §4→§6–§7; §5→§8, §4; §6→§2; §7 dropped as history); GDS-06 NFR-9 | confirmed | GDS-08, GDS-10, architecture index, ROADMAP, domain 007, `requirements/02`; `NFR-3000` (GDS-06 NFR-9 is already on its line; add GDS-08 §2, §8) |
| `design/10` §1–§8 (3D viewer) | GDS-08 §5 (§7→§3) | confirmed (merge gate) | GDS-08, architecture index, ROADMAP; none |
| `design/11` (planning and tasking) | GDS-04 §1.7 (Part A), §1.5 and §1.13 (Part B); GDS-08 §7.2, §7.5 | confirmed for Part A, partial for Part B | GDS-04, ROADMAP; none |
| `design/12` (safe-mode loop); also the broken link `build-spec/03-safe-mode-loop.md` in `research/03` | GDS-05 `FR-B5`; GDS-01 §7 (bus-mode state machine); leaf `FR-2510`; dials: `docs/training/12-white-cell-manual.md` | partial: the §6 formulas exist only in `spacesim/engine/effects.py` and `recovery.py` | GDS-05, `requirements/01`, `research/03`, ROADMAP; `FR-2510` (GDS-05 `FR-B5` replaces both legacy citations on its line) |
| `design/13` (command catalog) | no document; the as-built catalog is `spacesim/engine/buscommands.py` (code map), with verb scope in ADS-3500 and parameters in R137 | partial; no requirement cites it | GDS-08 (its merge gate says the catalog "stays with `design/13` and the code": reword to "the code"), ROADMAP |
| `design/14` (delta-v economy) | GDS-05 `FR-E5`; leaves `FR-1310`, `FR-1320`; reference numbers in R112 | partial | GDS-05, feature review, `requirements/01` (`FR-1310` Rationale names the title: see §8.5 finding 5), ROADMAP |
| `design/15` (worked asset templates) | none wanted: templates were not built (ADR-0036; GDS-07 "Departures") | confirmed | ROADMAP only |
| either folder cited as a whole (index files, "the build spec", `design/`) | `docs/architecture/INDEX.md` | confirmed | 45 (build-spec) and 55 (design), among them `CLAUDE.md`, `README.md`, ROADMAP, the docs index, MSTR-001, -002, -004, -005, -006, four skill files, the research index, R313, R314, domain 009 |

45 cited sections: 33 confirmed, 11 partial (one of them, the glossary, needs a migration first),
1 with no successor (none wanted). The Interface Control Document moves rather than migrates.

### 8.2 Migrate first

1. **Glossary.** From `build-spec/04` §12 into `docs/master/MSTR-004-glossary.md` §2, wording kept,
   the eight terms that have no row there: Bus, ECI / RIC, Hot seat, ISL, PlannedActivity, Payload,
   SDA, TLE. Add "(as built: `engine/orders.py::Order`; GDS-07 Departures)" to PlannedActivity.
   Then reword MSTR-004 §1, which says the build-spec glossary "remains authoritative".
2. Nothing else. The partial rows lose design detail that no live document relies on and that the
   code states as built; migrating it would restate text nobody has checked against the code.

### 8.3 The two decisions

1. **Interface Control Document: `git mv` to `docs/architecture/interface-control-document.md`,
   unnumbered, listed in the architecture index beside the code map.** It is not merged into GDS-07
   or GDS-09. Reasons: its sixteen `INT-` IDs are cited by 128 live documents (99 "Related
   Interfaces" fields in `requirements/01`, every FS, 60 packages), and GDS-09 carries only
   `INT-0001`–`INT-0006` while GDS-07 carries none; GDS-09's merge gate already decided "companion
   inventory, moved under `docs/architecture/`"; and it says of itself that it is "a leaf reference,
   not a ladder rung", so it takes no GDS number. B1 does the move and repoints the file's own
   links (its eight mentions of `design/04` and `design/07` become GDS-07 and GDS-09; its
   `../architecture/` links become siblings). The fuller re-issue against GDS-07/09 stays open as
   `03` work: B1 closes only the "move" half of `BL-0294`. Declare the old path as its own row in
   "Retired documents" with the new path as successor.
2. **Phase plan (`build-spec/04` §10): not migrated; it retires with the folder.** Reasons: every
   milestone M0–M8 is done and the plan steers nothing; current release state lives in
   `docs/feature-planning/01-release-plan.md` ("Release state") and `docs/releases/release-1.0.md`,
   package state in the Master Build Plan, and the one unfinished item (the high-fidelity
   propagator of M7) is row F-38 of the Release 2.0 plan; only one requirement cites it
   (`NFR-2500`, "§10 M7") and that line already names the two sections that carry the content.
   Copying a finished plan into a live document would create a second status ledger just before A3
   reduces them to one. Git history and `archive/release-1.0` keep the text (owner decision 3).

### 8.4 Code files that cite either folder (for C4; not edited by B1)

26 files, not the seven the B1 text expects; `tools/` has none.
`spacesim/content/vignette.py`; `spacesim/engine/`: `access.py`, `buscommands.py`, `clock.py`,
`custody.py`, `effects.py`, `entities.py`, `eventlog.py`, `orbit.py`, `orders.py`, `propagator.py`,
`recovery.py`, `world.py`; `spacesim/session/`: `__init__.py`, `api.py`, `cells.py`,
`inprocess.py`, `manager.py`, `redai.py`, `scene.py`; `spacesim/ui_web/__init__.py`;
`spacesim/ui_web/static/app.js` (lines 81 and 195; the second uses the pre-split name
`00-BUILD-SPECIFICATION.md`); `spacesim/tests/`: `test_bus_commands.py`, `test_import_guard.py`,
`test_validate_order.py`, `test_ssn.py` (uses the pre-split name `docs/SSN-DESIGN.md`).

**Done in C4 (§2): every citation on this list is repointed.** **B1d recount (2026-11-16, after the deletion).** 38 comment lines in 28 files still cite either folder
or a retired basename (`tools/` has none). The two files not in the list above are `spacesim/engine/bus.py`
(line 1, `12-safe-mode-loop.md` §8: use GDS-05 `FR-B5`) and `spacesim/engine/ssn.py` (three lines, the
pre-split `docs/SSN-DESIGN.md`: use GDS-03 §2.3 and GDS-04 §1.13; the preset table, delays and capacity rule
exist only in this file). C4 uses both lists. The earlier estimate of about 41 lines in 7 files could not be
reproduced; the six-file figure in the release plan and the seven in B1 item 5 are likewise superseded by this count. Most are
bare basenames in module docstrings (`04-data-model.md` §3), which a search for the folder name
misses. C4 uses the table above: for example `07-operator-console.md` §16.9 becomes GDS-08 §6.

### 8.5 Findings that affect B1

1. **No requirement is left without a source.** Every baseline leaf that cites either folder has a
   confirmed successor, and for all but `FR-1460`, `FR-5311`, `FR-5312` (→ GDS-07 §10) and the ICD
   citations (path change only) the successor is already on the same line.
2. **Hidden dependency on `design/04`: 28 citations written "GDS-04 §3", "§6.5", "§7", "§8", "§9"
   or "§10" in `requirements/01` use `design/04`'s section numbers.** GDS-04 has no such sections
   (its §3 is the forward-looking list). In *Source documents* lines: `FR-1310`, `FR-2110`,
   `FR-2210`, `FR-2310`, `FR-2510` (§3); `FR-3110`, `FR-3120`, `FR-3310`, `FR-3410` (§6.5);
   `FR-7110` (§7); `FR-4610`, `FR-6210` (§8); the rest are in Rationale text and the candidate
   list. A search for the folder names does not find them, and once `design/04` is gone nothing
   resolves them. B1 corrects the Source-line ones with the `design/04` row above (GDS-04 column:
   §3→§1.2, §6.5→§1.7, §7→§1.14, §8→§1.11, §9→the entity's "Constraints"; "GDS-04 §10 Open
   Question n" → GDS-04 "Open Questions" n). The Rationale ones are outside B1's permitted edit
   (stop condition 4 does not apply, since the check does not police them): list them for the `04`
   owner in the pull request.
3. **B1's "done when" is wrong about the link allow-list.** Only one of its 36 lines is a link into
   either folder (line 11, `research/03` → `build-spec/03-safe-mode-loop.md`, a file that never
   existed; repoint it per the `design/12` row and delete the line). The other 35 are broken links
   inside the research primers, tagged with the same note; they are `BL-0422` and stay.
4. **`CNFR-05` (excluded candidate) has no successor for its source and its reason is stale:** it
   cites the v1 deferral of save and resume, which has since shipped (FS-110). B1 rewords the
   Source line to "the retired v1 build specification §3.2 (deferred list)" and files a backlog row
   for `04` to re-examine the candidate; it does not reword the "Why excluded" text.
5. **Two requirement texts outside the Source line name a retired file:** `FR-1310` Rationale
   (the title `14-delta-v-economy.md`) and `requirements/01`'s `CR-03` (`design/07-api-and-networking.md`).
   Both are short forms the retired-documents check does not police (it matches the declared
   `docs/…` path), so they do not block B1; list them for `04` with finding 2.
6. **The check polices only the full `docs/…` form.** Most citations are short forms (`build-spec/04`
   §9), so the retirement loop's step 4 search is where nearly all of B1's work is found, not the
   test output. Search for both folder names, all 23 file basenames, and `ICD`.
7. **Frozen records link to the ICD's old path** (9 files under `docs/reviews/`,
   `docs/implementation/verification/` and the ADRs, including the ADR index's link to
   `build-spec/01` §4). They are not edited; if the link check reports them, hand back to Tier A
   rather than adding allow-list lines.
8. **Packages that record edits to the retired files** (IP-1151, IP-1171, IP-1172 on `design/04` §6;
   IP-1160, IP-1173, IP-1180, IP-1210, IP-1280 on the ICD): the content they added is carried
   (`roles_needed`, the payload sub-models and `roe` are in GDS-07 §5). Repoint the ICD ones to the
   new path; reword the `design/04` ones under rule (b).

## 9. A5 split plans

One subsection per file. A5a is `session/manager.py`, A5b is `engine/orders.py`, A5c is
`ui_web/server.py` and A5d is `ui_web/static/app.js`. Line numbers are `main` at `f49f710` (§9.1),
`a6c085c` (§9.2), `106cf11` (§9.3) and `ac02206` (§9.4).

### 9.1 `session/manager.py` (1,917 lines)

#### 9.1.1 Responsibility inventory

| Lines | What | Owns |
|---|---|---|
| 34 | `BUS_TICK_PERIOD_S` | Tick period of the bus, condition-check and anomaly grids. Imported from here by `session/ephemeris.py` and 6 test files. |
| 36–46 | `ROLE_SCOPE_BY_VERB` | Verb → `bus` / `payload` role table (imported by 2 test files). |
| 48–142 | `INJECT_EFFECT_TYPES`, `_INJECT_REQUIRED_KEYS`, `_MANEUVER_MODES`, `_inject_effect_problem`, `validate_inject_effects` | Inject validation. Pure; called at the White boundary and inside the replayed handler. |
| 145–194 | `_is_int`, `_row_problem`, `SUPPORTED_SAVE_FORMATS`, `SAVE_FORMAT` | Save row checks and the format gate. |
| 198–203, 1270 | `MAX_EVENTLOG_REPLAY_ENTRIES`, `MAX_CLOCK_RATE`, `MAX_SAVE_SPAN_US` | Class constants, read as `SessionManager.X` by tests, `session/aar.py` and `inprocess.py`. |
| 205–303 | `__init__` | Builds the world, `Simulation`, `OrderSystem`, `BusSystem`, `RecoverySystem`, `SSNSystem`; **registers the four session handlers**; lock and lazy-clock fields. |
| 306–387 | `assign_role`, `_role_covers`, `_entry_covers`, `_roles_needed_covers`, `role_scope_check`, `role_scope_for`, `_role_refusal`, `staffing_report` | Seat-to-role bindings and the role gate (`FR-3510`/`FR-3520`/`FR-4210`). Reads only. |
| 390–453 | `start`, `_arm_schedule` | Lifecycle; queues bus ticks, condition and anomaly checks, scripted injects; re-arms after a rewind from the retained log. |
| 456–503 | `_span_ceiling`, `_require_finite`, `step`, `_span_message`, `advance_to` | Manual time control and its bounds; re-anchors the lazy clock. |
| 505–603 | `set_clock`, `_catch_up_locked`, `_record_catch_up_lag`, `catch_up`, `clock_state` | The server-side lazy clock (the only wall-clock reads in the file) and the lag watchdog. |
| 605–665 | `rewind_to`, `undo_last`, `_rebind` | Rewind and undo; repoints `world`, clears order and SSN registries, rebuilds sensor bookings. |
| 668–698 | `issue_order`, `validate_order`, `_order_ack` | Order intents: role gate, then `OrderSystem`. |
| 700–853, 875–953 | `_authoring_problems`, `add_tle`, `_force_add_tle_object`, `_force_add_omm_object`, `bulk_import`, `save_as_scenario`, `add_ground_asset`, `creator_state`, `creator_set_state`, `creator_edit_asset`, `creator_delete_asset`, `creator_scene`, `declare_seats` | White force edits and the Vignette Creator. Each write re-baselines `sim._initial_state`. |
| 855–873, 956–1025 | `maneuver_ledger`, `list_orders`, `cancel_order`, `decide_gated_order`, `issue_roe_change`, `windows_ahead`, `next_contacts` | Queue reads (fog by owner) and three thin `OrderSystem` wrappers. |
| 1028–1086 | `_RECOVERY_STEPS`, `recovery_status`, `begin_recovery`, four `*ssn*` methods | Recovery strip and SSN wrappers. |
| 1088–1212 | `list_injects`, `_inject_overrides`, `_inject_applied`, `pending_injects`, `cancel_inject`, `edit_inject`, `_pending_row`, `_log_inject_admin`, `_h_inject_admin` | Pending-inject queue (`FR-4450`): state folded from `inject_admin` log entries; cancel and edit are logged events. |
| 1215–1440 | `save_state`, `_check_final_time_span`, `_eventlog_entry_count`, `validate_save`, `from_state` | Save, save validation, resume. |
| 1443–1500 | `alarms`, `fire_inject`, `_inject_effects` | Alarm rollup; the White inject entry point (immediate or future-dated). |
| 1503–1632 | `get_view`, `get_scene`, `get_ric_view`, `get_tle`, `_owns`, `get_telemetry`, `get_series`, `telemetry_export`, `get_godview`, `controller_view`, `get_eventlog`, `objectives` | Reads. `_owns` is the fog check for every per-asset read. |
| 1635–1917 | `_h_inject`, `_apply_inject_effects` (12 effect types), `_h_env_anomaly_check`, `_notice_by_owner`, `_skip_inject_effect`, `_fired_condition_inject_ids`, `_condition_inject_already_fired`, `_h_condition_check` | The replayed handlers and the effect dispatch. |

**Who reaches in** (`git grep`, outside `manager.py`):

- `inprocess.py` calls 60 public methods and reads `world`, `sim`, `osys`, `ctx`, `vignette`,
  `classification`, `started`, `seats_declared`, `load_warnings`, plus the private `_lock`,
  `_catch_up_locked()` and `_clock_running`. `server.py` never touches the manager directly.
- `aar.py`, `ephemeris.py` and `assessment.py` take the manager as an argument and read `sim`,
  `ctx`, `osys`, `world`, `vignette`, `objectives()`, `MAX_SAVE_SPAN_US`; `aar.py` replays with
  `mgr.sim.handlers()`, so the registered callables run against worlds that are not `mgr.world`.
- Tests read or set `_clock_running`, `_wall_anchor`, `_sim_anchor`, `_rate`,
  `_catch_up_lag_history`; call `_record_catch_up_lag`, `_apply_inject_effects` (3 files),
  `_h_inject`, `_force_add_omm_object`; write `sim._initial_state`; patch
  `SessionManager.validate_save` and `manager._time.time`. `tools/render_manual.py` calls `_h_inject`.
- Imported from the module: `SessionManager`, `BUS_TICK_PERIOD_S`, `ROLE_SCOPE_BY_VERB`,
  `INJECT_EFFECT_TYPES`, `validate_inject_effects`.

#### 9.1.2 Target modules

All six are new files under `spacesim/session/`. `SessionManager` keeps every method name it has
today; a moved method becomes a one-line delegate (`return reads.get_series(self, …)`).

| Module | Moves in | Stays on `SessionManager` |
|---|---|---|
| `role_scope.py` | `ROLE_SCOPE_BY_VERB`; bodies of `_role_covers`, `_entry_covers`, `_roles_needed_covers`, `role_scope_check`, `role_scope_for`, `staffing_report` | The delegates; `assign_role`, `_role_refusal`; the `role_assignments` and `seats_declared` attributes. |
| `inject_effects.py` | Lines 48–142 whole; `_apply_inject_effects` as `apply_inject_effects(world, effects, rng, prop)`; `_notice_by_owner`; `_skip_inject_effect` | `_apply_inject_effects(world, effects, rng)`, which passes `self.osys.prop` (read at call time). The two static helpers have no outside caller and are not kept. |
| `inject_queue.py` | `list_injects`, `_inject_overrides`, `_inject_applied`, `pending_injects`, `cancel_inject`, `edit_inject`, `_pending_row`, `_log_inject_admin`, `fire_inject`, `_inject_effects`, `_fired_condition_inject_ids`, `_condition_inject_already_fired`; the bodies of the four handlers (§9.1.3) | The delegates for the five public methods; the four `_h_*` methods; the `_white_inject_seq` attribute. |
| `saves.py` | `_is_int`, `_row_problem`, `SAVE_FORMAT`, `SUPPORTED_SAVE_FORMATS`; bodies of `validate_save`, `_check_final_time_span`, `_eventlog_entry_count`, `save_state` | `validate_save` as a `staticmethod` delegate (a test patches it on the class; `inprocess.py` calls it on the class); `save_state`; **`from_state` whole**; the three class constants, which the delegate passes in as arguments. |
| `force_edit.py` | Bodies of the 13 force-edit and Creator methods (lines 700–853, 875–953) | The delegates for the 10 public methods and `_force_add_omm_object` (a test calls it). |
| `reads.py` | `_owns`; bodies of `get_telemetry`, `get_series`, `telemetry_export`, `alarms`, `windows_ahead`, `next_contacts`, `maneuver_ledger`, `list_orders`, `recovery_status`, `get_ric_view`, `get_tle`, `controller_view`; `_RECOVERY_STEPS` | The delegates. `get_view`, `get_scene`, `get_godview`, `get_eventlog`, `objectives` are one line each and do not move. |

After the six moves `manager.py` is about 800 lines: `__init__`, lifecycle, time control, the lazy
clock, rewind and undo, order intents, `from_state`, the SSN and recovery wrappers, and delegates.

Rules for every move:

1. **Functions that take the manager, not helper objects.** Each moved body becomes a module-level
   function whose first parameter is the manager (`aar.worlds_at_times(mgr, …)` is the existing
   pattern). Nothing is captured at construction: `from_state` replaces `sim.eventlog`, and
   `Simulation._rebuild` replaces `sim.world`, `sim.rng` and `sim.scheduler`, so a cached reference
   goes stale without failing.
2. **Copy each read exactly.** `self.world`, `self.sim.world` and a handler's `world` argument are
   different objects during replay. Do not tidy one into another.
3. **No new module imports `spacesim.session.manager` at run time** (`TYPE_CHECKING` only).
   `ephemeris.py` already imports `BUS_TICK_PERIOD_S` from it, and the manager imports `aar` and
   `ephemeris` inside functions; every function-local import stays function-local.
4. **Names imported from the module stay importable from it:** the manager re-imports
   `ROLE_SCOPE_BY_VERB`, `INJECT_EFFECT_TYPES` and `validate_inject_effects`. `BUS_TICK_PERIOD_S`
   and `manager._time` do not move.
5. **Bodies move verbatim,** comments included; error strings are asserted by tests.
   Package-history comments move with their code (§9.1.6).

#### 9.1.3 Registered handlers

`Simulation` holds one callable per kind and calls it live, in `_rebuild` (rewind, undo, resume),
in `_record_failed_event`, and in every `replay(…, handlers=sim.handlers())` (`aar.py`, tests).

- **What is registered does not change.** `__init__` keeps its four `register_handler` lines where
  they are: `inject`, `condition_check`, `inject_admin`, then `OrderSystem` and `BusSystem`, then
  `env_anomaly_check`, then `RecoverySystem` and `SSNSystem`. The callables stay the bound methods
  `self._h_inject`, `self._h_condition_check`, `self._h_inject_admin`,
  `self._h_env_anomaly_check`. Registering a module function or a `partial` is rejected: it
  changes `sim.handlers()` and breaks the callers of `mgr._h_inject`.
- **Only the bodies move.** Each method becomes
  `inject_queue.h_inject(self, world, payload, rng)` and so on. The moved body:
  - mutates the **same** `payload` dict it was handed (`payload["skipped"]`, `payload["fired"]`);
    `Simulation.advance_to` appends that object to the log after the handler returns. No copy, no
    rebuilt dict, no changed key order inside `fired` rows (`inject_id`, `value`; `asset`, `p`);
  - reads `mgr.sim.eventlog`, `mgr.vignette`, `mgr.ctx` and `mgr.osys.prop` at call time, and
    state only from its `world` argument, never `mgr.world`;
  - applies effects through `mgr._apply_inject_effects(world, …, rng)`, as now;
  - in `h_env_anomaly_check`, draws `rng.random()` once per listed asset **before** any skip, and
    receives the tick period as an argument (`BUS_TICK_PERIOD_S` stays in `manager.py`).
- **`_h_inject_admin`** is nine lines and need not move; it goes with the others only to keep the
  four together.
- **`apply_inject_effects`** keeps the branch order of the 12 effect types, each
  `world.messages.append` in place, and the `continue` inside the `scripted_manoeuvre` `except`.

#### 9.1.4 The moves, in order: invariant, check and tier

One move per pull request, smallest and safest first. **Every move** runs the whole suite, and:
the baseline file is byte-identical (`git diff --exit-code spacesim/tests/baseline/`);
`test_determinism.py` and `test_import_guard.py` pass; no test file is in the diff;
`sorted(dir(SessionManager))` and the module's public names are the same before and after;
`git diff --color-moved=dimmed-zebra` shows moved lines plus delegates and nothing else; a save
written on `main` before the move loads after it and continues to the same world. "Opus" below
means the tier under Tier A can do it against these checks; A6 still assigns it.

| # | Move | Could break | Tests that judge it (beyond the baseline) | Tier |
|---|---|---|---|---|
| 0 | **Tests first** (tests only): the three pins in §9.1.5 | Nothing; it makes moves 5, 7 and 8 judgeable | Itself | Tier A: it defines what the later moves are judged by |
| 1 | `role_scope.py` | Role gate order (ownership before role; a missing seat skips the gate); fog in `role_scope_for` | `test_role_scope_enforcement.py` (29), `test_session_setup.py`, `test_role_scope_console_static.py` | Opus: pure reads, no log, no clock |
| 2 | `reads.py` | Fog: `_owns` must stay the first statement of each per-asset read; White reads through `get_godview()`; `get_series` must keep replaying, not back-dating | `test_telemetry.py` (26), `test_queue.py`, `test_recovery_session.py`, `test_session_features.py`, `test_ephemeris.py`, `test_controller_view.py`, `test_defensive_audit_2026.py` (fog endpoint matrix), `test_web.py` | Opus: read-only and mechanical |
| 3 | `force_edit.py` | The `started` guard; the re-baseline of `sim._initial_state` straight after each write (rewind and the save's content portion depend on it); all-or-nothing `creator_set_state` | `test_vignette_creator_session.py`, `test_vignette_creator_ui.py`, `test_authoring_boundary_validation.py` (27), `test_bulk_import_session.py`, `test_self_contained_save.py` | Opus: mechanical; the baseline is blind here, the named tests are not |
| 4 | `saves.py`, validation half (`validate_save` and its helpers) | Which refusal wins (check order); the class constants; the class-level patch point | `test_save_load_robustness.py` (22), `test_save_format_gate.py`, `test_save_eventlog_cap.py`, `test_undo_clock_floor.py`, `test_defensive_audit_2026.py` | Opus: one pure function |
| 5 | `saves.py`, `save_state` body | The save's keys and content (pre-start edits, force-added assets); old saves | Baseline save → reload → continue; `test_self_contained_save.py` (12); move 0's key pin | Opus, after move 0 |
| 6 | `inject_effects.py` | Replay: branch order, message order, `prop` read at call time, `rng` handed through; validation shared by the boundary and the handler | `test_inject_effects_v2.py` (20), `test_inject_library.py`, `test_inject_notice_fog.py`, `test_space_weather_index.py` | Opus with Tier A reading the diff: verbatim, but it runs inside replay and the baseline fires only some of the 12 types |
| 7 | `inject_queue.py`, queue half (everything but the handler bodies) | Event-log contents: `rev` numbering, `white-<n>` handles, schedule-then-`advance_to(now)` order, `self.world` reassigned after it; `_arm_schedule` re-arms from these folds | `test_pending_inject_queue.py` (19), `test_inject_rewind_rearm.py` (22), `test_activity_fog_matrix.py` | **Tier A only:** it writes the log, and a wrong `rev` or handle passes the baseline |
| 8 | `inject_queue.py`, the four handler bodies | Everything in §9.1.3 | `test_condition_triggered_injects.py`, `test_space_weather_index.py`, `test_failure_atomic_events.py`, `test_aar.py`; move 0's registry pin | **Tier A only:** the baseline never runs two of the four handlers |

Moves 1 to 5 are genuinely mechanical. Move 6 is mechanical in a dangerous place. Moves 7 and 8
are the risky ones; if the owner wants the smallest safe refactor, stop after move 6
(`manager.py` is then about 1,000 lines).

#### 9.1.5 What the baseline does not cover

The baseline loads, starts, orders, cancels an order, submits an SSN request, fires one immediate
and one future-dated inject, changes ROE, steps, saves, reloads and replays. It does **not** run:

| Not in the baseline | Covered by |
|---|---|
| `_h_condition_check` and `_h_env_anomaly_check` (no library vignette declares either) | `test_condition_triggered_injects.py`, `test_space_weather_index.py` (both assert `fired` and replay equality) |
| A skipped inject (`payload["skipped"]`), edit and cancel of a pending inject | `test_pending_inject_queue.py` |
| Rewind and undo, and the re-arm after them | `test_inject_rewind_rearm.py`, `test_undo_clock_floor.py`, `test_time_advance_bound.py`, `test_condition_triggered_injects.py` |
| The role gate (the script names no operator seat) | `test_role_scope_enforcement.py` |
| Force edits and the Creator | Move 3's tests |
| Save refusals, legacy saves | Move 4's tests, `test_self_contained_save.py` |
| Per-asset reads (telemetry, series, export, windows, ledger, recovery) | Move 2's tests |
| The FR-4430 effect types, `reveal_asset`, `conjunction_warning`, `spawn_debris` unless a vignette fires them in two hours | Move 6's tests |
| The lazy clock (frozen by design) | `test_web.py`, `test_white_control_correctness.py`, `test_clock_lag_watchdog.py`; nothing moves |
| **The handler registry:** kinds, order, owning object and method name of every `sim.handlers()` entry | **Uncovered: needs a test first** (move 0) |
| **The save's top-level keys and their order** | **Uncovered: needs a test first** (move 0) |
| **`get_series` for another cell's asset returns `None`** at the manager | **Uncovered: needs a test first** (move 0); the other per-asset reads each have one |

#### 9.1.6 Do not move

| Stays in `manager.py` | Reason |
|---|---|
| `__init__` | Construction order is registration order, and `OrderSystem`, `RecoverySystem` and `SSNSystem` share `osys.access_config`. |
| `start`, `_arm_schedule` | The tick grids' anchor, the `>=` / `>` asymmetry between first arm and re-arm, and the no-double-fire rule live in one place; the baseline only sees the first arm. |
| `set_clock`, `_catch_up_locked`, `_record_catch_up_lag`, `catch_up`, `clock_state`, the anchor fields, `_lock`, `import time as _time` | The only wall-clock reads. Tests set the five fields and patch `manager._time.time`; `inprocess.py` takes `_lock` and calls `_catch_up_locked`. A clock object would need a property shim per field and buys nothing. |
| `step`, `advance_to`, `rewind_to`, `undo_last`, `_span_ceiling`, `_span_message`, `_require_finite` | Each re-anchors the lazy clock after moving time; refusal must come before any state change. |
| `_rebind` | It reaches into private registries of `OrderSystem` and `SSNSystem`; it belongs with their owner until A5b decides `orders.py`. |
| `from_state` | Its order is the resume contract: install the log, `_rebuild`, `_rebind`, pending events, orders and counters, SSN, the inject handle counter. It calls `cls(…)`. |
| `issue_order`, `validate_order`, `_order_ack`, the `OrderSystem`, SSN and recovery wrappers, `begin_recovery` | Already thin; `issue_order` is where the role gate meets the engine. |
| `BUS_TICK_PERIOD_S`, the three class constants | Imported or read from here by `ephemeris.py`, `aar.py`, `inprocess.py` and tests. |

**Ruling for C4:** package-history comments (`IP-xxxx`, `BL-xxxx`) stay and move with their code;
no move edits a comment.

### 9.2 `engine/orders.py` (1,285 lines)

#### 9.2.1 Responsibility inventory

| Lines | What | Owns |
|---|---|---|
| 43–57 | `ACTION_CHANNEL`, `MAX_COMMANDS_PER_PASS` | Action → access channel (`None` = cyber, not window-gated); the per-pass uplink cap (imported by `test_queue.py`). |
| 59–163 | `OBSERVE_NUMERIC_PARAMS`, `_requested_beam_mode`, `_observe_params_ok`, `ORDER_PARAM_RULES`, `_finite_float_ok`, `_param_value_ok`, `_order_params_ok`, `_engage_rounds` | Pure param checks. The two `*_params_ok` functions **delete `None` keys from the order's own `params` dict**, for `dry_run` and `issue` alike. |
| 166–175 | `BAR_DURATION_S` | Gantt bar widths: display data, imported inside a function by `inprocess.py`. |
| 178–190 | `Order` | The order record. Imported by 37 files; a save restores it with `Order(**row)`. |
| 193–203 | `scene_from_world` | World → access `Scene`, dropping degraded sites and sensors. Imported at module level by `ssn.py`, `recovery.py`, `manager.py`, `engine/__init__.py` and 3 test files. |
| 207–256 | `OrderSystem.__init__` | The state (`roe`, `_static_roe`, `resolver`, `prop`, `access_config`, `horizon`, `wq_threshold`, `auto_cue_ssn`, four booking dicts, `orders`, `_order_counter`, `gating_rules`, `_pending`) and **eight handler registrations**. |
| 259–301, 425–452 | `issue`, `dry_run`, `_plan`, `_continue_plan` | The pipeline: mint the id, validate, hold a gated order (appends `effect_gate_request`), dispatch by action, plan jam, engage and downlink inline. `commit` is the only difference between preview and issue. |
| 303–393 | `_order_classification`, `_matching_gate`, `rebuild_pending`, `decide_gated_order`, `_h_noop` | Effect gating (`FR-3430`): appends `effect_gate_decision`; rebuilds `_pending` from the log on resume. |
| 395–423 | `_effective_roe`, `_h_roe_change`, `issue_roe_change` | ROE (`FR-3440`): point-in-time value folded from `_static_roe` and the log's `roe_change` entries; the `self.roe` cache; appends `roe_change`. |
| 454–498 | `_release_bookings_on_execute`, `cancel` | Booking release on execute (from three handlers) and on cancel. The two are **not** symmetric: cancel leaves a zero count in `_pass_bookings`, execute removes the key. |
| 500–559, 752–763 | `_ap`, `_plan_command`, `_best_isl_window`, `_window_endpoints`, `_next_window` | Window search; the three delivery paths (stored program, ground uplink, ISL relay), earliest wins; the per-pass cap. |
| 561–662 | `_plan_collection`, `_candidate_sensors`, `_observe_payload_type`, `_observe_modes`, `_auto_blocked_by_cue`, `_contended`, `_resolve_sensor_id` | Sensor tasking: candidate choice, contention, bookings; adds `sensor_id` and `window_end` to the payload (`_rebind` rebuilds bookings from them). Sets `order.actor`, in preview too. |
| 665–750 | `_validate` | Refusal order: action, params, then observe rules or ownership, then per-action (ROE as of `issued_at`, ammo, weapons-quality track, Δv, verb, station). |
| 766–830 | `_observation_phase_angle_deg`, `_delivery_keys`, `_delivery_jammed`, `_jammed_record` | Phase-angle geometry; delivery-path keys written at plan time and read at execute time. |
| 832–1064 | `_exec_payload` | Builds the `(kind, payload)` the handler will receive, per action. Reads three different clocks: `order.issued_at` (custody confidence), `win.start` (phase angle), `self.world.now` (footprint). Called only when `commit`. |
| 1066–1120 | `_mark_cyber_queued`, `_plan_cyber` | Cyber: no window; builds the effect and schedules it at `clock.now`. |
| 1123–1285 | `_h_effect`, `_h_maneuver`, `_h_downlink`, `_h_command`, `_h_observe` | The replayed execute handlers. |

**Who reaches in** (`git grep`, outside `orders.py`):

- `manager.py` calls `issue`, `dry_run`, `cancel`, `decide_gated_order`, `issue_roe_change`,
  `rebuild_pending`; reads `orders`, `prop`, `access_config`; **writes** `world`, `auto_cue_ssn`,
  `_order_counter`; `_rebind` clears `orders`, `_pending` and the four booking dicts and refills
  `_sensor_bookings`. `inprocess.py` and `assessment.py` read `orders` and `prop`.
- `ssn.py` and `recovery.py` import only `scene_from_world`. `tools/render_manual.py` calls `_ap()`.
- Tests read or set `_pending`, the four booking dicts, `_order_counter`, `_static_roe`, `roe`,
  `prop`, `sim`, `world`, `auto_cue_ssn`; call `_effective_roe`, `_exec_payload`, `_ap`,
  `_h_maneuver`, `_h_command`; and one **patches `OrderSystem._exec_payload` on the class**
  (`test_order_param_hardening.py`). The string `_contended` in the baseline is the refusal reason
  `sensor_contended`, not the method.
- Imported from the module: `Order`, `OrderSystem`, `scene_from_world`, `MAX_COMMANDS_PER_PASS`,
  `BAR_DURATION_S`.

#### 9.2.2 Target modules

All five are new files under `spacesim/engine/`. `OrderSystem` keeps **every** method name it has
today, private ones included; a moved method becomes a one-line delegate
(`return order_planning.plan_command(self, order, commit)`).

| Module | Moves in | Stays in `orders.py` |
|---|---|---|
| `order_params.py` | Lines 43–163 whole: `ACTION_CHANNEL`, `MAX_COMMANDS_PER_PASS`, and the eight param names of §9.2.1. Imports `math`, `typing` and the channel constants from `access.py`; nothing else | A re-import of all ten names, so `orders.ACTION_CHANNEL` and `orders.MAX_COMMANDS_PER_PASS` still resolve. |
| `order_validation.py` | Bodies of `_validate`, `_resolve_sensor_id`, `_observe_payload_type`, `_observe_modes` (read-only; shared by validation, sensor choice and the observe payload) | The four delegates. |
| `order_payloads.py` | Bodies of `_exec_payload`, `_observation_phase_angle_deg`, `_delivery_keys` | The delegates; `_delivery_keys` stays a `staticmethod`. `_exec_payload` **must** stay a method: a test patches it on the class. |
| `order_planning.py` | Bodies of `_plan_command`, `_best_isl_window`, `_plan_collection`, `_candidate_sensors`, `_auto_blocked_by_cue`, `_contended`, `_window_endpoints`, `_next_window`, `_plan_cyber`, `_mark_cyber_queued` | The delegates; `_ap`; the four booking dicts (the moved planners write them through `osys`). |
| `order_handlers.py` | Bodies of the five execute handlers (§9.2.3); `_delivery_jammed`, `_jammed_record` | The five bound `_h_*` methods; the two `staticmethod` delegates. |

`order_params.py` is the leaf that validation, payloads and planning share; `order_handlers.py`
imports none of the other four. After the moves `orders.py` is about 480 lines: the re-import,
`BAR_DURATION_S`, `Order`, `scene_from_world`, `__init__`, `issue`, `dry_run`, `_plan`,
`_continue_plan`, gating, ROE, bookings release, `cancel`, `_ap` and the delegates.

Rules for every move:

1. **Functions that take the order system.** Each moved body becomes a module-level function whose
   first parameter is `osys`. The only edits to a body are `self` → `osys` and the dedent. The
   check is mechanical: dedent the new body, replace `osys` with `self`, and diff it against the
   old method; the diff must be empty.
2. **Every call to another `OrderSystem` method still goes through `osys.<name>(…)`,** never
   straight to the sibling module function. That keeps the class-level patch of `_exec_payload`
   working, and keeps each delegate the single way in.
3. **Read at call time; cache nothing.** `_rebind` replaces `osys.world`; `from_state` replaces
   `osys.sim.eventlog`; `Simulation._rebuild` replaces `sim.world`, `sim.rng`, `sim.scheduler`;
   the manager sets `osys.auto_cue_ssn` after construction. No helper object holds a reference.
4. **Copy each clock read exactly.** `osys.sim.clock.now`, `osys.world.now`, a handler's
   `world.now`, `order.issued_at` and `win.start` are five different things; `_exec_payload` uses
   three of them on purpose.
5. **Import boundary.** A new module imports only the standard library, NumPy and
   `spacesim.engine.*`; never `random`, `time`, `datetime`, `session`, `ui_web` or `content`
   (`test_import_guard.py` scans `engine/` recursively, so new files are covered without an edit).
   **No new module imports `spacesim.engine.orders` at run time** (`Order` and `OrderSystem` under
   `TYPE_CHECKING` only): `orders.py` imports them, and `ssn.py` and `recovery.py` import
   `orders.py` at module level.
6. **Function-local imports stay function-local,** each in the function it is in now. The
   `engine.ssn` import inside `_h_observe` is a real cycle (`ssn` → `orders` → handlers → `ssn`);
   the others (`jam`, `engage`, `cyber`, `isr`, `geometry`, `sun`, `orbit`, `bus`) are not, but
   hoisting them changes what loads when and is not a move. The unused `classify_regime` import in
   the engage branch moves too; packet C3 removes it, not a move.
7. **`commit` branches move whole.** No planner is split into a "compute" half and a "write" half:
   the order *payload → status → booking → schedule* inside each planner is what makes a failed
   payload leave nothing behind (`IP-1052` Design Decision 3).
8. **Bodies move verbatim,** comments included; refusal strings are asserted by tests and pinned in
   the baseline's acknowledgements. `engine/__init__.py` does not change. Each move adds its new
   module to `docs/architecture/code-map.md` in the same pull request.

#### 9.2.3 Registered handlers

`Simulation` holds one callable per kind and calls it live, in `_rebuild` (rewind, undo, resume),
in `_record_failed_event`, and in every `replay(…, handlers=sim.handlers())`. So a handler runs
against worlds that are not `osys.world`, with the session's own `OrderSystem` as `self`.

- **What is registered does not change.** `__init__` keeps its eight `register_handler` lines, in
  this order: `execute_effect`, `execute_maneuver`, `execute_observe`, `execute_downlink`,
  `effect_gate_request`, `effect_gate_decision`, `roe_change`, `execute_command`. The callables
  stay the bound methods `self._h_effect` and so on. A module function or a `partial` is rejected:
  it changes `sim.handlers()`, breaks the tests that call `osys._h_maneuver` and
  `osys._h_command`, and loses the instance state the handlers use.
- **`_h_noop` and `_h_roe_change` do not move** (§9.2.6).
- **Only the bodies of the five execute handlers move,** each to
  `order_handlers.h_effect(osys, world, payload, rng)` and so on. Every moved body:
  - takes world state only from its `world` argument, never `osys.world`; from `osys` it reads
    only `resolver`, `prop`, `auto_cue_ssn` and the three methods below, at call time;
  - keeps every `payload[...]` and `payload.get(...)` as written. `payload["actor"]` raises on a
    missing key and `payload.get("delivery_path") or "ground_uplink"` does not: that difference is
    how a payload saved before `IP-1085` or `IP-1320` still replays (no `delivery_path`, a stray
    `consume.power_w`);
  - passes the `rng` it was handed, untouched.
- **RNG.** Planning draws nothing. The only draws in the file happen inside
  `osys.resolver.resolve(effect, world, rng)` in `h_effect`. Its early return (ammo re-check
  failed) comes **before** that call and must stay before it: no resolution, no draw, nothing
  charged. The ammo charge stays **after** resolution. `issue_roe_change` hands `sim.rng` to
  `_h_roe_change`, which draws nothing; do not add a draw anywhere.
- **Payloads mutated in place.** `h_maneuver` writes `payload["applied"]`, then
  `payload["remaining_delta_v_ms"]`, on the **same** dict it was handed; `Simulation.advance_to`
  appends that object to the log after the handler returns, and the manoeuvre ledger reads it. No
  copy, no rebuilt dict. The other four do not write to `payload`; keep it so.
- **Bookings.** `h_maneuver`, `h_command` and `h_observe` call
  `osys._release_bookings_on_execute(payload.get("__order_id"))` as their **first** statement,
  before any early return. `h_effect` and `h_downlink` do not call it (jam, engage and downlink
  take no booking); do not add it. The call changes the live booking dicts even when the handler
  is replaying; that is today's behaviour.
- **`h_observe`'s auto-cue** calls `osys.auto_cue_ssn.submit_request(…)` from inside a handler:
  it mints an SSN request id and schedules events, live and in replay alike
  (`_record_failed_event` swaps in a scratch scheduler for this reason). Keep the call, its guard
  (`0.3 < confidence < 0.85`, not characterised, no open request) and its place at the end.
- **Plan-time payload keys are log content.** `__order_id`, `sensor_id`, `window_end`,
  `delivery_path`, `relay` and `custody_confidence_at_decision` are written by the planners and by
  `_exec_payload`, logged, and read back (`_rebind`, `assessment.py`, the handlers). Their names
  and the order they are added in do not change.

#### 9.2.4 The moves, in order: invariant, check and tier

One move per pull request, smallest and safest first. **Every move** runs the whole suite, and:
the baseline file is byte-identical (`git diff --exit-code spacesim/tests/baseline/`);
`test_determinism.py` and `test_import_guard.py` pass; no test file is in the diff;
`sorted(dir(OrderSystem))` is unchanged and every name in `dir(spacesim.engine.orders)` is still
there; rule 1's body diff is empty for every moved function; `import spacesim.engine.ssn`,
`import spacesim.engine.recovery` and `import spacesim.engine.orders` each succeed as the first
import of a fresh interpreter (the cycle check); a save written on `main` before the move loads
after it and continues to the same world. "Opus-safe" means the tier under Tier A can do it against
these checks; "Fable-only" means Tier A only. A6 still assigns each one.

| # | Move | Could break | Tests that judge it (beyond the baseline) | Tier |
|---|---|---|---|---|
| 0 | **Tests first** (tests only): the three pins in §9.2.5 | Nothing; it makes moves 2 to 6 judgeable | Itself | Fable-only: it defines what the later moves are judged by |
| 1 | `order_params.py` | The in-place `None` drop; names read as `orders.X` | `test_order_param_hardening.py` (12), `test_observe_order_remediation.py` (9), `test_effect_resource_bounds.py` (13), `test_queue.py` | Opus-safe: pure functions and two constants, no state |
| 2 | `order_validation.py` | Which refusal wins (check order); ROE read as of `order.issued_at` through `osys._effective_roe`; the weapons-quality check at `clock.now` | The baseline's 952 acknowledgements (nine refusal reasons); `test_orders.py` (26), `test_validate_order.py`, `test_beam_mode_modality.py`, `test_sensor_modality_wiring.py`, `test_bus_commands.py` (62), `test_content.py` | Opus-safe: read-only, and the baseline sees every refusal string |
| 3 | `order_payloads.py` | Derived probabilities and gain; the three clocks (rule 4); payload keys; the class-level patch point | `test_derived_probabilities.py` (13), `test_isr.py` (42), `test_phase_angle_gain.py` (14), `test_orders.py` (custody confidence, engage replay), `test_jam_delivery_paths.py`, `test_order_param_hardening.py` (the patch); move 0's key pin | Opus-safe with Tier A reading the diff: verbatim, but 230 lines of numbers and the baseline never builds an engage payload |
| 4 | `order_planning.py`, command half: `_plan_command`, `_best_isl_window`, `_window_endpoints`, `_next_window` | Earliest-wins and its tie-break (`min` keeps the first of stored, ground, ISL); the per-pass cap; no booking for a stored program; preview books nothing | Baseline paths and windows; `test_queue.py`, `test_planning.py`, `test_jam_delivery_paths.py`, `test_bus_commands.py`; move 0's preview pin | Opus-safe, after move 0: mechanical; it writes bookings, which the preview pin watches |
| 5 | `order_planning.py`, sensor and cyber half: the other six | `order.actor` set before the payload is built; `sensor_id` and `window_end` in the payload (`_rebind` rebuilds bookings from them); contended versus no window; cyber effect built before the queued mark, scheduled at `clock.now` | `test_observe_order_remediation.py`, `test_planning.py` (rewind rebuild), `test_queue.py`, `test_orders.py`, `test_derived_probabilities.py`; move 0's preview pin | Opus-safe with Tier A reading the diff: mechanical, but it writes log content that rewind depends on |
| 6 | `order_handlers.py` | Everything in §9.2.3 | `test_orders.py`, `test_effect_resource_bounds.py` (two replay tests), `test_jam_delivery_paths.py` (replay per path), `test_future_work.py` (auto-cue), `test_session.py` (blocked downlink), `test_failure_atomic_events.py`, `test_aar.py`; move 0's execute pin and the registry pin | **Fable-only:** it runs inside replay; the baseline never runs a kinetic engagement, a jammed delivery, a failed re-check or an auto-cue |

Moves 1, 2 and 4 are genuinely mechanical. Moves 3 and 5 are mechanical in places the baseline
sees only in part. Move 6 is the risky one and buys the least (about 190 lines); if the owner wants
the smallest safe refactor, stop after move 5 (`orders.py` is then about 670 lines).

#### 9.2.5 What the baseline does not cover

The baseline issues 952 orders: all seven actions, the three delivery paths, the sensor path and
cyber; every action is queued at least once **except `engage`** (refused all 114 times). It
cancels one order per cell and changes one ROE flag. It does **not** run:

| Not in the baseline | Covered by |
|---|---|
| `dry_run` at all (the script only issues) | `test_validate_order.py` (5, one downlink order), `test_orders.py`, `test_effect_resource_bounds.py`, `test_jam_delivery_paths.py`, `test_order_param_hardening.py`, each for one case |
| **`dry_run` as a mirror:** same status, reason, path, window and actor as `issue` for all seven actions, and no change to the log, RNG state, scheduler, `orders`, `_order_counter`, `_pending` or the four booking dicts | **Uncovered: needs a test first** (move 0, preview pin: the baseline's own order list, previewed then issued, on a few vignettes) |
| Gating and the pending-approval resume (no library vignette declares gating rules) | `test_orders.py` (4), `test_gated_order_resume.py` (14); nothing here moves |
| The ROE point-in-time derivation (the baseline shows it only as a refusal string) | `test_orders.py` (change affects later orders, not earlier ones), `test_content.py`, `test_ssn.py`; it stays in `orders.py` |
| A queued `engage`: its payload, kinetic resolution, the ammo charge, the execute-time re-check | `test_orders.py`, `test_effect_resource_bounds.py`, `test_derived_probabilities.py` |
| Jam and cyber execution: queued 38 and 42 times, but whether a jam window opens inside two hours is not asserted | `test_derived_probabilities.py`, `test_jam_delivery_paths.py` (10), `test_safe_mode.py`, `test_orders.py` |
| Sensor bookings beyond the refusal string: release on execute, on cancel, rebuild after rewind | `test_observe_order_remediation.py`, `test_queue.py`, `test_planning.py`, `test_defensive_audit_2026.py` |
| The per-pass cap (`pass_capacity_full` never occurs) | `test_queue.py` |
| Jammed delivery, blocked downlink, auto-cue, phase angle, beam modes, `requires_cue` | `test_jam_delivery_paths.py`, `test_session.py`, `test_future_work.py`, `test_phase_angle_gain.py`, `test_beam_mode_modality.py`, `test_orders.py` |
| **A manoeuvre that fails at execute** (`payload["applied"]` is `False`: jammed, or Δv gone) and its replay | **Uncovered: needs a test first** (move 0, execute pin: one scripted session that runs all five execute kinds including this and a queued engage, then asserts replay equality) |
| **Payload key names and order** (the baseline hashes with sorted keys) | **Uncovered: needs a test first** (move 0, key pin: the key list of each of the five execute payloads) |
| The handler registry | Uncovered; §9.1 move 0's registry pin covers these eight kinds too and must merge before move 6 |

#### 9.2.6 Do not move

| Stays in `orders.py` | Reason |
|---|---|
| `Order`, `scene_from_world`, `BAR_DURATION_S` | Imported from here by 37 files, by `ssn.py` and `recovery.py` at module level, and by `inprocess.py`. Moving `scene_from_world` would end the `ssn` → `orders` cycle, but that is a design change, not a move. |
| `__init__` | Registration order, and every attribute the manager and the tests read or write. |
| `issue`, `dry_run`, `_plan`, `_continue_plan` | The mirror is only checkable while both entry points and the single `commit` flag sit together. `issue` registers the order **after** planning returns; `dry_run` mints no id. |
| `_order_classification`, `_matching_gate`, `rebuild_pending`, `decide_gated_order`, `_effective_roe`, `issue_roe_change`, `_h_roe_change`, `_h_noop` | They append to the log directly (handler applied, then append; pending entry deleted, decision appended, then planning resumed). The baseline is blind to gating. 130 lines; not worth the risk. |
| `cancel`, `_release_bookings_on_execute`, the four booking dicts, `orders`, `_pending`, `_order_counter` | `_rebind`, `from_state` and nine test files reach them by name. The two release paths differ (§9.2.1); do not unify them. |
| `_ap` | Called by a test and by `tools/render_manual.py`. `_next_window` builds the same provider inline; do not fold one into the other in a move. |

**Not part of any move:** splitting `_exec_payload` per action, hoisting imports, removing the
unused import, unifying the two release paths, or renaming a private method. Each is a separate
package with its own tests.

### 9.3 `ui_web/server.py` (1,276 lines)

> **Amendment, 2026-12-05 (owner decision, option c): `register(app, api, g)`, not `APIRouter`.**
> This section first planned one `build_router(api, g) -> APIRouter` per route module, joined with
> `app.include_router(...)`, on the belief that `include_router` copies each route into `app.routes`.
> It does not, under the locked `fastapi==0.162.0` / `starlette==1.10.0`. A scratch app
> (`include_router` of a router holding `/b` and `/c`, between `/a` and `/d`) lists
> `[Route /openapi.json, Route /docs, Route /docs/oauth2-redirect, Route /redoc, APIRoute /a,
> _IncludedRouter, APIRoute /d]`: the router's routes are not in `app.routes`; one `_IncludedRouter`
> (no `.path`) stands for all of them, though `app.openapi()` still lists `/a /b /c /d`. The move-4
> attempt on the real app went from 97 entries to 84 (78 API routes, the `_IncludedRouter`, the
> mount), and move 0's pins, which walk `app.routes`, could no longer see the moved routes (P1, P4
> and `test_white_control_nonfinite.py`: `AttributeError`, counts 38 vs 42 and 70 vs 84), although P3
> OpenAPI was byte-identical and behaviour unchanged. The owner's standing rule forbids changing test
> logic, so the pins cannot be made router-aware; the plan changes instead. The same scratch app
> with a module-level `register(app, api, g)` that defines `@app.get("/b")` and `@app.post("/c")`
> inside it lists `APIRoute /a, /b, /c, /d` flat: the same entries a handler defined in
> `create_app` gives, with the same OpenAPI. Rules 1, 3, 5, 6, 7, 8, the move checks and risks 2 and 5
> below are amended accordingly; nothing else in the plan changes.

#### 9.3.1 Responsibility inventory

`server.py` is one module-level prelude and one factory. **92 API routes** (50 `GET`, 42 mutating:
39 `POST`, 1 `PUT`, 1 `PATCH`, 1 `DELETE`; counted from the live table, `app.routes`), plus
FastAPI's own `/openapi.json`, `/docs`, `/docs/oauth2-redirect` and `/redoc`, plus the static
mount: 97 entries. Route names are unique.

| Lines | What | Owns |
|---|---|---|
| 10–34 | Imports | FastAPI, pydantic; `spacesim.engine.orders.Order` (an engine import, §9.3.6 F2); `session.ephemeris`, `session.aar.PlaybackSession`, `session.api` (`Ack`, `CellView`, `OrderAck`), `session.inprocess` (`PLAYBACK_REFUSED`, `InProcessSession`, `PlaybackSeatRefused`, `playback_seat_decision`), `session.scene.SceneView`. |
| 36 | `STATIC_DIR` | The console's directory, next to `server.py`. |
| 38–56 | `_ID_RE`, `_validate_id`, `_SEAT_RE`, `_validate_seat` | Identifier and operator-seat charset checks, used by seven validators in five models and by the `roles/scope` route body. |
| 59–118 | `_first_nonfinite`, `_NUMBER_ONLY`, `_body_problem`, `_body_refusal`, `_refuse_nonfinite` | The non-finite and boolean-as-number body policy (`IP-1082`). `_NUMBER_ONLY` is keyed by **path suffix** (`path.endswith("/advance")`, `"/edit"`, …). |
| 121–392 | 34 request models (`LoadRequest` … `SeatDeclarationRequest`) | Request bodies and their validators. Class names are the OpenAPI component names; validator messages (`"TleRequest.id must match …"`) are asserted by tests. |
| 395–411 | `_vignette_load_errors` | Maps a refused vignette load to 400 `invalid_vignette` / 404 / 400 (`IP-1310`); imports `VignetteValidationError` inside the function. |
| 414–416 | `create_app(api=None)` head | `api = api or InProcessSession()`; `FastAPI(title=…)`. Tests pass their own `InProcessSession` (15 call sites). |
| 418–502 | Eight closures over `api` | `_require` (404; reads `api._sessions`), `_reject_observer`, `_require_white`, the four guard dependencies `_finite_json_guard`, `_finite_json_guard_open`, `_inject_finite_guard`, `_playback_finite_guard` (calls `api._playback_current`), `_refuse_player_seat_on_create`. |
| 504–1267 | The 92 handlers, plus `_playback_ack` (1145–1149) | Each a closure over `api` and the guards; grouped by target module below. |
| 1269–1270 | Static mount | `StaticFiles(html=True)` at `/`, only if `STATIC_DIR` exists, registered **last**. |
| 1272–1273 | `app.state.api = api`; `return app` | Eight test files read `app.state.api`. |
| 1276 | `app = create_app()` | Built at import: the `uvicorn spacesim.ui_web.server:app` target. |

The handlers by target module (lines, then count):

| Target | Lines in `create_app` | Routes |
|---|---|---|
| `routes/lifecycle.py` | 555–573, 582–614, 630–638, 1255–1267 | 11: `GET /api/vignettes`, `/api/vignettes/{vid}/source`, `/api/vignettes/{vid}/tutorial`; `POST /api/sessions`, `/api/sessions/draft`, `/save_vignette`; `GET /api/sessions`; `POST /param`, `/start`; `GET /save`; `POST /api/sessions/load_save` |
| `routes/time.py` | 616–628, 640–676, 775–778 | 7: `POST`/`GET /clock`, `POST /step`, `/advance`, `/rewind`, `/undo`, `/red_step` |
| `routes/facilitation.py` | 504–553, 678–693, 879–891, 947–978, 1098–1105 | 15: `POST`/`GET /observer/view`, `GET /observer/designation`, `POST /roles/assign`, `GET /roles/staffing`, `GET /roles/scope`, `POST /inject`, `GET /inject_library`, `POST /gate/decide`, `/roe/change`, `GET /injects`, `/injects/pending`, `POST /injects/{handle}/cancel`, `/edit`, `GET /controller_view` |
| `routes/creator.py` | 695–773 | 11: `POST /force/tle`, `/force/bulk_import`, `/force/ground`, `GET /api/ground_sites`, `GET`/`PUT /creator/state`, `PATCH`/`DELETE /creator/asset/{asset_id}`, `GET /creator/scene`, `POST`/`GET /creator/seats` |
| `routes/orders.py` | 780–832, 874–877, 907–945 | 16: `POST /order`, `/order/validate`, `GET /orders/{cell}`, `POST /maneuver/compute`, `/jam/compute`, `/engage/compute`, `/cyber/compute`, `/sigint/compute`, `/preview/consequence`, `/cancel`, `GET`/`POST /recovery/{cell}/{asset}`, `POST /ssn/{cell}/request`, `GET /ssn/{cell}/requests`, `POST /ssn/{cell}/cancel`, `GET /ssn/{cell}/coverage` |
| `routes/views.py` | 575–580, 834–872, 893–905, 980–1001, 1208–1211 | 10: `GET /brief/{cell}`, `/activity/{cell}`, `/coaching/{cell}`, `/conjunctions/{cell}`, `/windows/{cell}/{asset}`, `/next_contacts/{cell}`, `/view/{cell}`, `/scene/{cell}`, `/ric_view/{cell}`, `/alarms/{cell}` |
| `routes/telemetry.py` | 1016–1091 | 5: `GET /telemetry/{cell}/{asset}`, `…/export.csv`, `…/{param}`, `/maneuver_ledger/{cell}/{asset}`, `…/export.csv` |
| `routes/exports.py` | 1003–1014, 1213–1253 | 3: `GET /tle/{cell}`, `/ephemeris/truth`, `/ephemeris/{cell}` |
| `routes/aar.py` | 1093–1096, 1107–1143, 1145–1198, 1200–1206 | 14: `GET /godview`, `/eventlog`, `/objectives`, `/aar`, `/aar/objectives`, `/aar/at`, `/aar/export.csv`, `/aar/export.json`, `POST /aar/playback/start`, `/advance`, `GET /aar/playback/state`, `POST /aar/playback/viewpoint`, `/speed`, `GET /assessment` |

(Paths are relative to `/api/sessions/{sid}` unless absolute.) 11 + 7 + 15 + 11 + 16 + 10 + 5 + 3 + 14 = 92.

**What is not there.** No lifespan, startup or shutdown hook; no background clock task (the clock is
`SessionManager`'s lazy clock, advanced by `catch_up` on each read, ADR-0014); no middleware,
exception handler, CORS or trusted-host setting; no WebSocket. The session registry is not in
`server.py`: it is `InProcessSession._sessions` (32-session cap), reached only through `api`.
Module-level state is `STATIC_DIR`, `_ID_RE`, `_SEAT_RE`, `_NUMBER_ONLY` and `app`; everything else
is per app, held by the closures and by `app.state.api`.

**Seat and role checks, as built** (CLAUDE.md trust model; GDS-09 §4). All are rejection rules at
the client-asserted-seat level, not authentication.

| Mechanism | Where | Routes | Answer order |
|---|---|---|---|
| `_require(sid)` | closure, 418–420 | Every `{sid}` route except `GET /brief/{cell}` (§9.3.6 F6) | 404 first |
| `_finite_json_guard` | route dependency, 440–448 | The 20 White controls (`FR-4310`, `FR-4320`): `observer/view`, `roles/assign`, `save_vignette`, `clock`, `param`, `start`, `step`, `advance`, `rewind`, `undo`, `inject`, three `force/*`, `PUT creator/state`, `PATCH`/`DELETE creator/asset`, `POST creator/seats`, `red_step`, `load_save` | 404, then 403 unless the query `cell` is `white`, then 400 for a non-finite or boolean-as-number body. The handler body **repeats** `_require(sid); _require_white(cell)` (defence in depth). |
| `_inject_finite_guard` | dependency, 458–465 | `injects/{handle}/cancel`, `/edit` | 404, 403 with this family's wording (`only White Cell may cancel an inject`; verb from the path suffix), 400. Body repeats the check. |
| `_finite_json_guard_open` | dependency, 450–456 | The other 16 mutating routes | 404, then 400; the seat rule is in the body. |
| `_reject_observer(req.cell)` | body | `order`, `order/validate`, five `*/compute`, `preview/consequence`, `cancel`, `gate/decide`, `roe/change` (11) | 403 for the Observer seat (`IP-1130`). Gate and ROE are then role-checked in the session layer. |
| `_reject_observer(cell)` (path) | body | `POST recovery/{cell}/{asset}`, `ssn/{cell}/request`, `ssn/{cell}/cancel` (3) | 403 for the Observer seat. |
| `_refuse_player_seat_on_create(cell)` | body | `POST /api/sessions`, `/api/sessions/draft` | 403 when the query names blue, red or observer; no seat is allowed (`IP-1072`). |
| `_playback_finite_guard` + session rule | dependency 467–491; `playback_seat_decision` in `inprocess.py`; `_playback_ack` and `PlaybackSeatRefused` in the bodies | four `aar/playback/*` POSTs; `GET aar/playback/state` | 404; a seat the playback rule refuses gets 403 even with a bad body; else 400; else the session's rule (`FR-7340`). |
| In-body read checks | body | `GET controller_view` (403 unless `white`), `GET roles/scope` with `seat` (422 bad charset; 403 unless `cell` is white, blue or red) | — |

**Fog.** Every cell-scoped read passes `cell` to an `api` method and the session layer filters
(`SessionAPI`/`CellController`). One exception: `GET /conjunctions/{cell}` (857–872) filters in the
route, reading `mgr.world` through the private `api._locked_read` (§9.3.6 F1).

**Who reaches in** (`git grep` over the whole repository: `spacesim/`, `tools/`, `.claude/`, docs):

- `from spacesim.ui_web.server import create_app`: 29 test files. `create_app(api)` with an injected
  `InProcessSession`: 15 call sites, so every closure must capture **the `api` passed in**.
- `from spacesim.ui_web.server import app` (the module-level instance, its sessions shared across a
  test module): `test_jam_delivery_paths.py`, `test_observe_order_remediation.py`,
  `test_order_param_hardening.py`.
- `app.state.api`: 8 test files. Guard `__name__`s: `test_white_control_nonfinite.py` reads
  `{d.call.__name__ for d in route.dependant.dependencies}` and requires one of the four names on
  every mutating route.
- The string `spacesim.ui_web.server:app`: `ui_web/__main__.py`, `.claude/skills/run-spacesim/driver.py`
  and `SKILL.md`, `spacesim.config.yaml`, `CLAUDE.md`, training and architecture documents.
  `test_browser_console_rules.py` serves `create_app()` with `uvicorn.Server` (the 42 browser tests).
- Nothing imports a model, a helper or `STATIC_DIR` from `server.py`; nothing monkeypatches it;
  `spacesim/ui_web/__init__.py` exports nothing. About 30 live documents (training Sources footers,
  the RTM, FS and ADS files) cite `ui_web/server.py` as a file, never by line; only implementation
  packages cite old line numbers (`server.py:445-448`), and they are records, left as they are.

#### 9.3.2 Target modules

All new files are under `spacesim/ui_web/`; the route modules are a package, `routes/` (with an
`__init__.py`, so `include = ["spacesim*"]` packages it). Each route module has one public
function, `register(app: FastAPI, api: InProcessSession, g: Guards) -> None` (rule 1).

| Module | Moves in | One-line responsibility |
|---|---|---|
| `validation.py` | Lines 38–118 and 395–411 whole | Request-input policy: id and seat charsets, the non-finite body check, the vignette-load error mapping. |
| `models.py` | Lines 121–392 whole (34 classes) | Request bodies and their validators. |
| `guards.py` | The eight closures of lines 418–502, as `make_guards(api) -> Guards` | The seat and session rules (404, 403, 400) every route module applies. |
| `routes/lifecycle.py` | §9.3.1 table | Vignette catalogue, session creation, parameters, start, save and load. |
| `routes/time.py` | " | White time control and the Red doctrine step. |
| `routes/facilitation.py` | " | White facilitation: injects and the pending queue, ROE, gates, roles, Observer designation, controller view. |
| `routes/creator.py` | " | Force edits and the Vignette Creator. |
| `routes/orders.py` | " | Player intents: orders, previews, cancellation, safe-mode recovery, SSN tasking. |
| `routes/views.py` | " | Cell-scoped picture reads. |
| `routes/telemetry.py` | " | Per-asset telemetry, series, manoeuvre ledger and their CSV exports. |
| `routes/exports.py` | " | TLE and ephemeris exports (truth and cell-observed). |
| `routes/aar.py` | " | Ground-truth reads, the AAR, its exports and playback, the assessment. |

**Stays in `server.py`** (about 45 lines): the module docstring, `STATIC_DIR`, and `create_app`
with its signature, `api = api or InProcessSession()`, the `FastAPI(title=…)` line, one
`g = make_guards(api)`, nine `<module>.register(app, api, g)` calls (no `APIRouter`, no
`include_router`), the static mount after them, `app.state.api = api`, and `app = create_app()`. `uvicorn
spacesim.ui_web.server:app`, `python3 -m spacesim.ui_web` and every existing import keep working
unchanged. Models and helpers are **not** re-exported: no file imports them from `server.py`, and an
unused re-export would trip `F401`.

The families follow GDS-09 §3 with two departures: `ground_sites` goes with the Creator (its only
caller, `FR-5140`), and `/ephemeris/truth` goes with `/ephemeris/{cell}` (so that the overlapping
pair sits in one module, rule 5) while the other ground-truth reads join the AAR. `/red_step` sits
with time control, as GDS-09 places it.

#### 9.3.3 Handler and dependency rules

1. **Per-app `register` functions, not shared state.** Each route module has one function,
   `register(app: FastAPI, api: InProcessSession, g: Guards) -> None`. Its first line binds the
   guard names the bodies use (`_require, _require_white = g.require, g.require_white`, …), then the
   handlers are defined inside it exactly as they are inside `create_app` today, under the same
   `@app.get(...)`, `@app.post(...)` … decorators. Both are one indentation level deep, so **every
   moved handler is byte-identical, decorator included**; the only difference is the enclosing
   function (`create_app` becomes `register`). No `APIRouter`, no `include_router` (amendment
   note), no module-level `api`, no `request.app.state.api` dependency, no global registry: tests
   build several apps with different sessions.
2. **Guards keep their identity.** `make_guards(api)` defines the eight closures with the same
   `def` names and signatures (`request, sid=None, cell=None`; the guards' parameters are part of
   each route's OpenAPI parameters) and returns them in a frozen dataclass `Guards` whose fields drop
   the leading underscore (a field cannot start with one; the functions keep their `__name__`).
   One `make_guards` call per app, so every route of an app shares the same guard objects.
   `_playback_ack` is not a guard; it moves into `routes/aar.py`'s factory.
3. **Guards stay where they are attached.** Each route keeps `dependencies=[Depends(<guard>)]` on
   its own decorator, in the same position. There is no router, so no router-level
   `dependencies=`, `prefix=`, `tags=`, `responses=` or `default_response_class=` exists to add (each
   would change the dependant list, the answer order, the paths or the OpenAPI document); none may
   be introduced on `app` either. Paths are written in full, as now.
4. **Seat checks and fog stay at the seam.** Every handler body moves verbatim, so each still calls
   the same `api` method with the same `cell` or `seat`; filtering stays in `InProcessSession`,
   `SessionManager` and `CellController`. No check moves into the browser, none moves out of a body
   into a guard or back, and the repeated `_require(sid); _require_white(cell)` lines stay (they are
   defence in depth, not dead code). The one route that filters in the server (`conjunctions`) moves
   verbatim too; relocating that filter is a separate package (F1).
5. **Order where matching depends on it; composition by call position.** Only two pairs of routes
   can match the same URL: `telemetry/{cell}/{asset}/export.csv` before `…/{param}`, and
   `ephemeris/truth` before `ephemeris/{cell}`. Each pair lives in one module (`routes/telemetry.py`,
   `routes/exports.py`) and its handlers keep their source order inside `register`, so the order of
   the pair is the order in that function. `create_app` composes by call: each move deletes the
   module's handlers from `create_app` and puts one `register(app, api, g)` call **at the position
   of the first handler it removed**. Handlers of one module that were interleaved with others
   (the §9.3.1 line ranges) are all registered together, in their original relative order, at that
   one point; routes still in `create_app` keep their order around it. Because no pair spans two
   modules, the order of the `register` calls among modules decides nothing, and global route order
   otherwise changes with each move; the pin compares a sorted table (P1) and P2 checks the pairs.
   The static mount stays the last entry of `app.routes`. A route module's `register` call may
   never be placed after the static mount, and may not be conditional.
6. **Annotations resolve from the router module's globals.** With `from __future__ import
   annotations`, FastAPI resolves `req: OrderRequest`, `-> Ack`, `-> list[OrderAck]`, `-> CellView`
   and `-> SceneView` through the endpoint's `__globals__`, which is the route module. Every name
   used in a handler annotation must be a **module-level runtime import** in that route module, never under
   `TYPE_CHECKING` and never inside `register`. (`Query`, `Depends`, `PlainTextResponse` are
   evaluated at definition time and must be imported too.)
7. **Imports.** Leaves first: `validation.py` imports nothing from `ui_web`; `models.py` imports
   `validation`; `guards.py` imports `validation` and the session types; each route module imports
   `models`, `validation`, `guards` (type only), `FastAPI` (type only, for `register`'s signature)
   and the session or engine names its bodies use. **No new module imports
   `spacesim.ui_web.server`.** Function-local imports stay in their functions
   (`load_vignette`, `load_ground_sites`, `VignetteValidationError`, `export_csv`, `csv`, `io`).
   The `Order` import moves to `routes/orders.py` as it is (F2).
8. **Nothing runs at import** except what runs now: `server.py`'s `app = create_app()`. Route,
   guard and model modules define things only (`register` is called by `create_app`, not at import).
9. **Bodies move verbatim,** comments and docstrings included: docstrings are the OpenAPI
   `description`, and error strings are asserted by tests. Package-history comments move with their
   code (the §9.1.6 ruling). Each move adds its module to `docs/architecture/code-map.md` in the same
   pull request.

#### 9.3.4 The moves, in order: invariant, check and tier

One move per pull request. **Every move** runs the whole suite, including the 42 `-m browser`
console tests (CI runs them; a session without Chromium says so in the PR), and: the route-table
and OpenAPI pins (§9.3.5) are byte-identical (`git diff --exit-code spacesim/tests/baseline/`); the
behaviour baseline is byte-identical; `test_determinism.py` and `test_import_guard.py` pass; no test
file is in the diff; for every moved handler, `inspect.getsource` before and after is identical, decorator
included, and the only difference is the enclosing function (`create_app` → `register`; module-level
helpers and models: identical); the live `app.routes` still has **97 entries**, every one an
`APIRoute`, a `Route` or the `Mount` (no `_IncludedRouter`), and the route-table pins and
`test_white_control_nonfinite.py` count the same 92 / 42 routes as before the move; `python3 -I -c "import
spacesim.ui_web.server"` succeeds as the first import of a fresh interpreter, and so does each new
module (the cycle check); `ruff check .` is clean; and the console is driven once with the
`run-spacesim` skill (`uvicorn spacesim.ui_web.server:app`: load a vignette, start, a Blue order, a
White inject, the AAR, the Creator), the PR saying what was driven. "Opus-safe" means the tier under
Tier A can do it against these checks; a fresh Opus session verifies (§10).

| # | Move | Could break | Tests that judge it (beyond the pins) | Tier |
|---|---|---|---|---|
| 0 | **Tests first** (tests and their baseline files only): the four pins of §9.3.5. **Done** (§2, A6 `server.py` move 0) | Nothing; it makes every later move judgeable | Itself; each pin must fail when its behaviour is deliberately broken (verifier) | Opus, verified by a fresh session (§10 "Move 0") |
| 1 | `validation.py`. **Done** (§2, A6 `server.py` move 1) | `_NUMBER_ONLY`'s suffix keys; the refusal strings; `_vignette_load_errors`' local import and its 400/404/400 order | `test_white_control_nonfinite.py` (84), `test_authoring_boundary_validation.py` (78), `test_vignette_load_validation.py` (23), `test_vignette_id_scan.py`, `test_role_scope_enforcement.py` (34) | Opus-safe: module-level, pure |
| 2 | `models.py`. **Done** (§2, A6 `server.py` move 2) | OpenAPI component names; validator messages; defaults; `Any`/`Literal` resolved from the new module | OpenAPI pin; `test_authoring_boundary_validation.py`, `test_web.py` (57), `test_observer.py` (35) | Opus-safe: declarations only |
| 3 | `guards.py`, and the empty `routes/__init__.py`. **Done** (§2, A6 `server.py` move 3) | The answer order 404 → 403 → 400 on all 42 mutating routes; guard names; the closures capturing the injected `api`; `_playback_finite_guard`'s body re-reads and its private call | `test_white_control_nonfinite.py`, `test_white_only_controls.py` (72), `test_white_only_extension.py` (49), `test_observer.py`, `test_aar_playback_seats.py` (14); move 0's seat matrix | Opus, with Fable reading the diff if the owner adds it to §10 F2 (it carries the trust-model rules); otherwise Opus with a fresh Opus verifier |
| 4 | `routes/aar.py`. **Done** (§2, A6 `server.py` move 4) | The playback 403 mapping (`_playback_ack`, `PlaybackSeatRefused`); ground-truth reads stay unbound (`FR-6220`) | `test_aar_playback_seats.py`, `test_white_control_nonfinite.py` (playback), `test_aar.py`, `test_web.py`, `test_defensive_audit_2026.py` (37) | Opus-safe |
| 5 | `routes/telemetry.py` and `routes/exports.py`. **Done** (§2, A6 `server.py` move 5) | The two overlap pairs; CSV text; 400 versus 404 on spans and fog | Move 0's order pin; `test_span_bounds.py` (40), `test_telemetry.py`, `test_ephemeris.py`, `test_tle_export.py`, the ledger tests in `test_web.py` and `test_session_features.py` | Opus-safe after move 0 |
| 6 | `routes/views.py`. **Done** (§2, A6 `server.py` move 6) | Fog on ten cell-scoped reads, including the in-route `conjunctions` filter and its lock | `test_defensive_audit_2026.py` (fog endpoint matrix), `test_activity_fog_matrix.py` (16), `test_inject_notice_fog.py` (40), `test_web.py` | Opus-safe: bodies verbatim; the fog tests watch the result |
| 7 | `routes/creator.py`. **Done** (§2, A6 `server.py` move 7) | White-only edits; the 422 schema refusals (`owner`, `lat_deg`, `lon_deg`) | `test_vignette_creator_ui.py` (16), `test_authoring_boundary_validation.py`, `test_white_only_extension.py`, `test_bulk_import.py`, `test_bulk_import_session.py`, `test_creator_browser.py` | Opus-safe |
| 8 | `routes/orders.py` | Observer refusal by body and by path; the `Order` construction; the role-scope `seat` hand-off | `test_observer.py`, `test_role_scope_enforcement.py`, `test_order_param_hardening.py`, `test_jam_delivery_paths.py`, `test_observe_order_remediation.py` (the three that use the module-level `app`), `test_gated_order_resume.py`, `test_web.py` | Opus-safe |
| 9 | `routes/facilitation.py` | White-only facilitation, the inject-queue 403 wording, `controller_view`'s in-body 403, `roles/scope`'s 422/403 | `test_white_only_controls.py`, `test_pending_inject_queue.py` (27), `test_controller_view.py` (10), `test_role_scope_enforcement.py`, `test_observer.py`, `test_session_setup.py` (13) | Opus-safe |
| 10 | `routes/time.py` and `routes/lifecycle.py`; `create_app` is then composition only | Clock refusals (400 with the reason); creation's seat asymmetry; `load_save`'s 400 for an unusable save | `test_white_control_correctness.py`, `test_time_advance_bound.py`, `test_undo_clock_floor.py`, `test_clock_lag_watchdog.py`, `test_save_load_robustness.py` (57), `test_save_format_gate.py`, `test_vignette_load_validation.py`, `test_session_setup.py` | Opus-safe |

**Registration position (moves 4 to 10).** Each move removes one module's handlers from
`create_app` and adds one `<module>.register(app, api, g)` call at the place of the first handler
removed (§9.3.3 rule 5), with the module import at the top of `server.py` (`g` is already bound). Move 5 moves two modules (`telemetry`, `exports`):
two calls, each at its own first handler; the two overlap pairs sit one in each, so neither call
can reorder a pair. Move 10 (`time`, `lifecycle`) leaves `create_app` as composition only, and
the last call stays above the static mount.

Every move is mechanical against the pins: no body changes, and the pins see every route's
path, method, name, guards, parameters, models and seat answers. Move 3 is the only one that
re-homes logic (the closures); the rest move handlers. If the owner wants the smallest safe split,
stop after move 3 (`server.py` is then about 820 lines of routes over three helper modules).

#### 9.3.5 What the existing tests do not pin (move 0)

Checked against `spacesim/tests/` at `106cf11`. What exists: `test_white_control_nonfinite.py`
derives the 42 mutating routes from the live table and requires a guard on each and a 400 for a
`NaN` body; `test_white_only_controls.py`, `test_white_only_extension.py`, `test_observer.py` (27 of
the 42 routes, hand-listed) and `test_aar_playback_seats.py` check seat refusals; the fog tests list
seven cell-scoped reads by hand. Nothing pins the route table itself, the OpenAPI document, the
order constraints, or the seat answer of every route.

| Pin (move 0) | What it fixes | Form |
|---|---|---|
| **P1 Route table** | For each API route, sorted by path then method: methods, path, name, `response_model` (as a string), `status_code`, response class, `include_in_schema`, the guard names in order, and the parameters from `route.dependant` (path, query and body names, required or default, annotation; sub-dependency parameters included); then the four FastAPI routes and the mount (`name == "static"`, `html=True`). Plus the counts 92 / 42. | Generated file `spacesim/tests/baseline/route_table.json`, re-blessed only as A4's file is (§3) |
| **P2 Order** | Generated from the live table: for any two routes sharing a method whose paths can match the same URL, the one with a literal where the other has a parameter comes first; the last entry of `app.routes` is the static mount. | Assertions, no file |
| **P3 OpenAPI** | `app.openapi()` with each operation's `description` (the docstring) removed, dumped with sorted keys. Operation ids, parameters, request and response schemas and component names stay in. | Generated file `spacesim/tests/baseline/openapi.json` |
| **P4 Seat matrix** | Every mutating route of the live table must have an entry in a policy table in the test (White-only, White-only inject wording, create, Observer-by-body, Observer-by-path, playback); a route without one fails. For each route and each seat (none, blue, red, observer, white): 403 exactly where the policy says, never elsewhere; plus `controller_view`, `roles/scope?seat=` and `aar/playback/state`. For every `{sid}` route, with its required parameters supplied: an unknown session is 404 before any seat check, except `GET /brief/{cell}` (500 today, `BL-0436`), named in the test and removed when `BL-0436` is fixed. Also `create_app(api).state.api is api` and `from spacesim.ui_web.server import app, create_app`. | Assertions, no file |

P4 is the refusal half of the live-route-table test the process review asked for (finding P-4,
packet B5 item 4); the fog half stays with B5. A dependency refresh (NFR-1510) may change P1 and
P3 (FastAPI renders them); that packet re-blesses them and says why.

#### 9.3.6 Do not move, risks and findings

| Stays | Reason |
|---|---|
| `create_app`'s signature and default, the `FastAPI(title=…)`, `app.state.api`, `app = create_app()`, `STATIC_DIR`, the conditional static mount registered last | The import surface, the uvicorn target, the 29 + 3 test importers, and the catch-all mount. |
| The guard names and signatures; the repeated seat checks in bodies; `_NUMBER_ONLY`'s suffix keys; `_inject_finite_guard`'s verb and `_playback_finite_guard`'s action taken from the path | The guard test reads the names; the parameters are OpenAPI parameters; the rest is behaviour the pins only partly see. |
| The overlapping pairs together and in order | Path matching. |
| The `conjunctions` filter, the `Order` import, the private calls (`_sessions`, `_playback_current`, `_locked_read`), the content imports | Moved verbatim; changing them is F1 to F4's work, not a move. |

**Risks.** (1) A closure that captures a module-level `api` or reads `app.state.api` at import
would share sessions between apps; P4's identity check and the 15 `create_app(api)` sites catch it.
(2) A name imported under `TYPE_CHECKING` or inside `register` breaks annotation resolution:
FastAPI then fails at definition time or treats a body as a query parameter; P1 and P3 catch it.
(3) Router-level options silently reorder dependencies or change the schema (rule 3). (4) An import
cycle if a route module imports `server`. (5) **`include_router` does not copy routes (verified,
2026-12-05).** Under `fastapi==0.162.0` / `starlette==1.10.0` it adds one `_IncludedRouter` entry
(no `.path`) to `app.routes`, so move 0's pins and any test that walks the table cannot see the
included routes (97 entries became 84 in the move-4 attempt). The plan therefore uses no
`APIRouter`: `register(app, api, g)` defines each handler with `@app.<method>(...)` directly, which
adds one `APIRoute` per route to `app.routes` exactly as `create_app` does today. Nothing may
introduce `APIRouter` or `include_router`; a dependency refresh (NFR-1510) that changes how
`app.add_api_route` or the decorators register routes is caught by P1, P2 and the entry-count check
of §9.3.4. (6) Defect packages that touch `server.py` (`BL-0436`,
`BL-0439`, `BL-0441` and `BL-0442`, which add a host check, middleware or limits to `create_app`)
should not land between moves 3 and 10; the one-PR rule serialises them, and the owner picks
before or after the split. (7) Documents that cite `ui_web/server.py` stay true at file level only;
no move edits them except `code-map.md`; a later documentation pass (`08-training-manual-authoring`
for training Sources, `04` for the RTM) may repoint them to the route files.

**Findings** (not resolved here; each is its own package or a documentation fix if the owner wants
it):

- **F1 — fog logic in the route layer.** `GET /conjunctions/{cell}` filters `mgr.world.conjunctions`
  by owner inside the route. GDS-03's presentation section says the route layer "contains no
  simulation or fog-of-war logic itself"; GDS-09 §1 and ADR-0004 put fog at
  `SessionAPI`/`CellController`; CLAUDE.md invariant 3 says the same. The fix is a session-layer
  method returning the same rows, with a fog test, not a move.
- **F2 — the presentation layer imports the engine.** `server.py` builds `Order` from
  `spacesim.engine.orders`. GDS-03 says the presentation layer has no direct dependency on the
  engine; GDS-09 §1 and the CLAUDE.md layout say `ui_web` depends on `session`, not `engine`. The
  import guard polices only `engine/`, so nothing checks this direction.
- **F3 — and the content layer.** `load_vignette`, `VignetteValidationError` and
  `load_ground_sites` are imported from `spacesim.content`, and `vignette_source` reads a file path
  from disk; GDS-03 says the presentation layer reaches content only through the session API.
- **F4 — private reach-ins.** The server calls `InProcessSession._sessions`, `_playback_current`
  and `_locked_read`; the seam has no public "session exists" or playback-viewpoint read.
- **F5 — GDS-09 is one route short.** §3 says 91 API routes; the live table has 92. The missing one
  is `GET /roles/scope` (`IP-1160`, `FR-3510`), absent from the family table, and its seat rule (422
  for a bad seat, 403 unless the console seat is white, blue or red) is not in §4. FastAPI's
  `/docs`, `/redoc` and `/openapi.json` are also served and not mentioned.
- **F6 — one route skips the session check.** `GET /brief/{cell}` has no `_require(sid)`, so an
  unknown session is a 500 (`BL-0436` already records it). P4 names it as the only exception.
- **F7 — B6's order rule cannot hold for a split by concern.** §5 B6 asked for an identical route
  table "in path, method, order and guards". Global order cannot survive moving interleaved routes
  into routers without a central route list in `server.py`, which would defeat the split; and it
  decides nothing except for the two pairs. This plan replaces "identical order" with P1 (sorted)
  plus P2 (the order that matters); B6 is amended to point here.
- **F8 — a stale exemption in a test.** `test_defensive_audit_2026.py` lists
  `/api/sessions/{sid}/objectives/red` as an exempt authored-content read; that route does not exist
  (`/objectives` takes no cell). Harmless; noted for whoever next edits the file.

### 9.4 `ui_web/static/app.js` (3,233 lines)

#### 9.4.1 Responsibility inventory

`app.js` is one classic script (`"use strict"`, no IIFE, no `import`/`export`): **194 top-level
declarations naming 198 globals** (134 functions, 43 of them `async`; 35 `let` and 29 `const`
bindings) and **25 top-level statements that act at load**: 17 `DOMContentLoaded` listeners
(16 `addEventListener`, 1 `window.addEventListener`), 3 `document` mouse listeners
(`mouseover`, `mousemove`, `mouseout`), 1 `window` `keydown` listener and 4 `window.*`
assignments (`cellAccent`, `redrawAll`, `maybePulse`, `drawTerminator`). Every top-level statement
starts at column 0 and every nested line is indented, so the file can be inventoried by script
(§9.4.4). No name is declared twice.

| Lines | What | Owns |
|---|---|---|
| 5–24 | 19 shared state bindings: `SID`, `CELL`, `SCENE`, `ASSETS`, `DEFAULT_STATION`, `mapCam`, `DRILL`, `FLEET_FILTER`, `NEXT`, `ALARMS`, `EFFECT_WINDOWS`, `NOW`, `REALTIME_GEN`, `REALTIME_ON`, the clock-ticker anchors, `NET_STALE_MS` | The console's state. Read and written from every region; `SID`, `CELL`, `SCENE`, `ASSETS` also by `ricview.js`, `tleexport.js`, the tests and `tools/record_walkthrough.py`. |
| 26–79 | `countdown`, `$`, `esc`, `api` (`get`, `post`, `_mutate`, `put`, `patch`, `del`), `iso`, `localTimeStr` | Helpers. `api` is where the seat is attached to every mutation (below); `creator.js` calls it too. |
| 81–164, 195–223 | `ACTIONS_BY_KIND`, `TARGET_REQUIRED_ACTIONS`, `PARAM_TEMPLATE`, `VERB_ROLE`, `REASON_TIPS` | Order catalogue tables (pure data; `PARAM_TEMPLATE`'s arrows read `DEFAULT_STATION` when called). |
| 165–193 | `ROLE_FILTER`; `OP_SEAT`, `OP_SEAT_SID`, `ROLE_SCOPE`, `opSeatKey`, `loadOpSeat`, `roleCovers`, `refreshRoleScope`, `onOpSeatChange` | Role filter and the operator seat (`IP-1160`, display filter only; the server's gate is the control). |
| 225–456 | `loadVignettes`, `updateSessionSummary`, `setBanner`, `refusalParts`, `showLoadFailure`, `reportControlError`, `clearControlError`, `loadSession`, `joinSessionFromHash`, `startRealtimeClock`, `stopRealtimeClock`, `startClockTicker`, `stopClockTicker`, `updateClockDisplay`, `start`, `exerciseStartEpoch`, `rewind`, `setServerClock`, `fireInject`, `saveAsScenario` | Session lifecycle, the poll loop and local clock, the status line. |
| 458–586 | `INJECT_LIBRARY`, `loadInjectLibrary`, `loadInjectTemplate`, `injectScheduleAt`, `fireBuiltInject`, `onInjectWhenChange`, `renderPendingInjects`, `pendingInjectAction`, `refreshComparePanel` | White Cell injects, the pending queue (`FR-4450`) and the Compare panel (`FR-4620`). |
| 588–648 | `renderQueue`, `drawRibbon`, `setCell` | Order queue, pass ribbon; seat switching. |
| 650–755, 942–954 | `composeBody`, `actionsFor`, `PREVIEW_EDIT`, `previewOrder`, `renderConsequencePreview`, `CONSEQUENCE`, `issueOrder` | Plan-first composition: dry-run preview with its latest-edit token, consequence preview and confirm. |
| 757–893 | `TASK_MODE`, `planTask`, `ssnCoverage`, `renderSsnQueue`, `setTaskMode`, `ISR_BEAM_INFO`, `BEAM_MODES_BY_TYPE`, `TASK_SENSOR_ENTRIES`, `beamModesForSensor`, `populateBeamModes`, `updateIsrInfo` | Sensor tasking and SSN requests. |
| 895–940 | `LAYOUT_PANELS`, `popOut`, `applyLayoutCull` | Pop-out windows. |
| 956–1174 | `VERB_FORM_SCHEMA`, `_esc`, `renderVerbForm`, `updateOParamsFromVerbForm`, `onActorChange`, `onActionChange` | Typed verb forms and the actor/action cascade. |
| 1176–1397 | `MNVR_FIELD_IDS`, `mnvrModeChange`, `mnvrGatherParams`, `numVal`, `computeManeuver`, `JAM_PREVIEW`, the jam, engage and cyber gather/summary/compute functions | Parameter assistants. |
| 1399–1587 | `REFRESH_SEQ`, `refresh` | The poll body: one supersede-guarded read of the seat's picture, then every renderer. |
| 1589–1706, 1709–1727 | `ACTIVITY`, `renderActivity`, `ACTIVITY_CELL_COLOR`, `ACTIVITY_HITBOX`, `drawActivityGantt`, `drawActivityBar`; load statement 1 | Activity timeline (Gantt) and its click-to-detail listener. |
| 1729–1814 | `prettyObjectiveId`, `renderObjectives`, `renderConjunctions`, `renderCoaching` | Read-only panels. |
| 1816–1957 | `rollup`, `fleetPasses`, `TARGET_ASSETS`, `TARGET_TRACKS`, `populateTargetOptions`, `TARGETABLE_KINDS`, `buildTargetGroups`, `targetOptionsHtml`, `populateTargetPicker`, `renderFleet`, `renderAlarms` | Fleet rail, alarms, target pickers. |
| 1959–2033 | `saveSession`, `loadSaveFile`, `refreshAAR`, `aarAt`, `refreshStaffingReport`, `refreshAssessment` | Save and load files; AAR scrub; staffing; assessment. |
| 2035–2165 | `drawMap`, `initMapControls` | 2D belief map. |
| 2167–2347 | `DRILL_DB`, `DRILL_LAST_TEL`, `_renderDrillTitle`, `updateDrillTitle`, `renderOrbitalElements`, `openDrill`, `renderRecovery`, `VERB_SUBSYSTEM`, `verbsForSubsystem`, `loadVerb`, `drawParam` | Subsystem drill-down, recovery strip, graphs. |
| 2349–2463 | Load statement 2: the main boot | Map and globe init, about 40 control bindings, the four menus, `applyLayoutCull`, then join the hash's session (seat from `?cell=`, else Blue) or show the White load screen. |
| 2465–2582 | `onShortcut`; `window.cellAccent`, `window.redrawAll`; `applyToggle`; `PREV_VALUES`, `window.maybePulse`; `ACRONYMS`, `_tipEl`, `tipEl`, `hideTip`, `showTip`; the three `document` mouse listeners | Keyboard, display toggles, diff pulse, tooltips. |
| 2584–2714 | Playbooks (`pbKey` … `renderPlaybooks`), bookmarks (`bmKey` … `renderBookmarks`), `window.drawTerminator`, `refreshAarLinks`; load statements 3 and 4 | Per-browser presets and bookmarks; terminator overlay. |
| 2716–2820 | `PALETTE`, `paletteOpen` … `paletteRun`, the `window` `keydown` listener, load statement 5, `stepBy`, `rewindTo` | Command palette; the White time helpers it shares with the toolbar. |
| 2822–2926 | `BATCH`, `batchRender`, load statement 6; `COACH_STEPS`, `COACH_I`, `coachOpen`, `coachClose`, `coachShow`, load statement 7 | Batch selection; coachmark tour. |
| 2928–3133 | Branches (`brKey` … `compareBranches`), `tutorialOpen`, `tutorialClose`, `LAST_BRIEF_SID`, `renderBrief`, `toggleBrief`, `inspectorOpen`; load statements 8 to 11 | AAR branches, tutorial, mission brief, vignette inspector. |
| 3135–3233 | `BUTTON_HINTS`; load statements 12 to 17 (handover, button hints, help, manoeuvre listeners, jam/engage/cyber listeners, `Creator.init`) | Wiring. |

**How it is loaded.** `index.html` (841 lines, 309 element ids, no inline `<script>`, no `on…=`
attribute) ends with nine classic `<script src>` tags in this order: `world.js`, `symbology.js`,
`graph.js`, `globe.js`, `ricview.js`, `tleexport.js`, `app.js`, `creator.js`, `panels.js`. No
`type="module"`, no `defer` or `async`, no bundler. The other eight files are IIFEs: `world.js`,
`symbology.js`, `graph.js`, `globe.js` and `creator.js` publish one `window` object each
(`WorldMap`, `Symbology`, `Graph`, `Globe`, `Creator`); `ricview.js`, `tleexport.js` and
`panels.js` publish nothing. None declares a top-level binding, so the global lexical scope is
`app.js`'s alone.

**What the files share through the global scope.** Top-level `let`/`const` in a classic script is
a global binding visible to every later script and to `page.evaluate`, but it is **not** a `window`
property; a top-level `function` is both. Both facts are load-bearing:

- `ricview.js` and `tleexport.js` read `SID`, `SCENE`, `ASSETS` (behind `typeof` guards) and `CELL`
  (unguarded) at run time; `creator.js` calls `api.post` and `drawMap` (`typeof`-guarded); `globe.js`
  calls `window.cellAccent`; `app.js` calls `window.Globe`, `Graph`, `WorldMap`, `Symbology`,
  `Creator`, and its own `window.batchRender`, `window.refreshAarLinks`, `window.redrawAll`,
  `window.maybePulse`, `window.drawTerminator`.
- The browser tests evaluate twelve `app.js` names in the page: `SCENE`, `SID`, `REALTIME_ON`,
  `ASSETS`, `$`, `drawMap`, `bmSave`, `startRealtimeClock`, `loadSession`, `onActorChange`,
  `previewOrder`, `openDrill`. `tools/record_walkthrough.py` evaluates `SCENE`, `SID` and `refresh()`.
- Two reads through `window` of a top-level `let` find nothing, today: `window.JAM_PREVIEW`
  (1171, 2092) and `creator.js`'s `window.SCENE = scene` (§9.4.6 F1, F2).

**Load and listener order.** At load, in script order: `ricview.js` and `tleexport.js` register
one `DOMContentLoaded` listener each, then `app.js` registers its 17 and its 4 document and window
listeners, then `panels.js` registers its `init`. They fire in that order. Order is observable in
three places: the `#assets` click listener of the main boot (2353, opens the drill-down) runs
before the batch listener (2836, shift-click toggle), so a shift-click does both; on `document`,
`keydown` reaches `onShortcut`, then the menu Escape (2444), then the coachmark Escape (2925, which
stops propagation, so the `window` palette listener (2790) never sees an Escape that closed the
tour); and the button-hint pass (3177) runs before `Creator.init` (3233) and `panels.js`'s injected
controls.

**How the console talks to the server.** All requests go through `api` (`fetch`, JSON, throws the
response text on a non-2xx) except three plain `fetch` reads: the vignette inspector
(`/api/vignettes/{vid}/source`), `ricview.js` and `tleexport.js`. The seat is client-asserted, as
the trust model says: every `POST`/`PUT`/`PATCH`/`DELETE` through `api` appends `?cell=<CELL>`
(44–60, `IP-1130`, `IP-1174`); cell-scoped reads name the seat in the path (`/view/${CELL}`,
`/orders/${CELL}`, …) or in a query (`roles/scope?…&cell=`, `controller_view?cell=white`); order
bodies carry `cell`, which for White is the actor's owner (654). The server enforces every rule;
the client's own gates are display only (`.white-only` hiding, Observer controls disabled, the
palette's White-only time and inject entries, the role filter). **Polling:** `startRealtimeClock`
(340–352) runs `refresh()` 1 s after start and then 1.5 s after each refresh completes, guarded by
a generation counter; it starts on Start, on joining a session, on rewind and on loading a running
save, never on Load alone. A 1 Hz local ticker interpolates the clock without a request and shows
"no updates from server" after 4 s. One `refresh()` issues 12 `GET`s for a player seat and 14 for
White (godview and objectives instead of view, plus pending injects), more with an operator seat,
SSN mode, an open drill-down or an open Compare panel; `ricview.js` polls every 1.5 s while open.
**Fog** is the server's: the client renders the godview for White and the cell view otherwise
(`refresh`, 1411–1429) and filters nothing for fog. Two reads differ from GDS-08 (§9.4.6 F3, F4).

**Who reaches in** (`git grep` over `spacesim/`, `tools/`, `.claude/`):

- **Browser tests (42, marker `browser`):** `test_browser_console_rules.py` 36 (one, the browser
  lookup test, needs no browser), `test_creator_browser.py` 3, `test_vignette_tutorials.py` 2,
  `test_origin_retag.py` 1 (a records check). They drive the page by DOM id and by the twelve
  globals above.
- **Static tests that read `app.js` as text (4 files, 7 tests):** `test_beam_mode_modality.py`
  (`function beamModesForSensor`, `populateBeamModes`, `"fence"`, `"dish"`),
  `test_console_small_fixes.py` (the bodies of `fireInject` and `loadVignettes`, `as_scenario:
  true`), `test_defensive_audit_2026.py` (four `esc(…)` snippets inside `refresh`),
  `test_role_scope_console_static.py` (`const VERB_ROLE`, `function composeBody`, `const
  REASON_TIPS`; and `id="o-seat"` in `index.html`). `test_panel_registry.py` reads `index.html` and
  `panels.js`, not `app.js`.
- **`test_training_sources.py`** resolves every backticked identifier that follows a file in a
  training `> **Sources:**` footer: 90 identifiers follow `app.js` in 14 files under
  `docs/training/`. A moved identifier fails the suite until its footer names the new file.
- **Tools:** `tools/record_walkthrough.py` and `.claude/skills/run-spacesim/driver.py` drive the
  page by DOM id (and the globals above); `tools/render_manual.py` draws with Pillow from engine data
  and reads no DOM (it mirrors `symbology.js` and `globe.js` shapes in Python).
- **Documents:** 115 files under `docs/` mention `app.js`, most of them frozen records; the live
  ones that name its parts are GDS-08 §3, `code-map.md` and the training footers.

#### 9.4.2 Module strategy and target modules

**Strategy: stay with classic scripts, loaded in order from `index.html`.** New files are plain
`"use strict"` scripts with top-level declarations only, sharing the one global scope exactly as
`app.js` does today. ES modules are rejected because each of these would change behaviour:
module-scoped names would hide the globals that `ricview.js`, `tleexport.js`, `creator.js`, the
browser tests and the walkthrough recorder read (above), unless about fifteen of them were
re-published on `window`; a module's top-level `function` is not a `window` property, so
`window.batchRender` and `window.refreshAarLinks` would go `undefined` without an error; module
scripts are deferred, so they would run after `creator.js` and `panels.js`, and `panels.js`'s
`init` would fire before `app.js`'s boot; and every moved body would need `import`/`export` edits,
so no move would be verbatim. Classic scripts keep identifier resolution, hoisting within each
file, strict mode, `this` and listener order as they are, given the rules in §9.4.3.

**Checked on `main` at `ac02206`** (throwaway worktree, nothing committed): the catalogue tables
at lines 81–141 moved into a new `catalog.js` with one `<script>` tag before `app.js`; the
inventory diff of §9.4.4 reported "same" (194 declarations, 25 load statements unchanged), and the
42 browser tests passed. `node --check` passes on all nine scripts today.

**What changes outside `app.js`.** In `index.html`, only one `<script src="/<file>.js"></script>`
per new file, between `tleexport.js` and `app.js`. Nothing in `server.py`: `StaticFiles(html=True)`
at `/` serves any file in the directory. No CSP exists, and with no inline script or handler a
future `script-src 'self'` would still hold. No cache header is set today; that is a deployment
risk for the split, not a check failure (§9.4.6 F10).

All new files are in `spacesim/ui_web/static/`. Canonical script order (each move inserts its tag
at its slot): `core.js`, `catalog.js`, `session.js`, `views.js`, `compose.js`, `assistants.js`,
`tasking.js`, `picture.js`, `facilitation.js`, `aar.js`, `ux.js`, then `app.js`. Line counts are
the moved declaration text, comments included.

| Module | Moves in (names) | Lines | One-line responsibility |
|---|---|---|---|
| `core.js` | The 19 state bindings (5–24); `countdown`, `$`, `esc`, `api`, `iso`, `localTimeStr`; `refusalParts`, `showLoadFailure`, `reportControlError`, `clearControlError` | 102 | Shared state, the request wrapper that carries the seat, the status line. |
| `catalog.js` | `ACTIONS_BY_KIND`, `TARGET_REQUIRED_ACTIONS`, `PARAM_TEMPLATE`, `VERB_ROLE`, `REASON_TIPS`, `CONSEQUENCE`, `ISR_BEAM_INFO`, `BEAM_MODES_BY_TYPE`, `VERB_FORM_SCHEMA`, `MNVR_FIELD_IDS`, `TARGETABLE_KINDS`, `VERB_SUBSYSTEM` | 291 | Order catalogue tables (data only). |
| `session.js` | `loadVignettes`, `updateSessionSummary`, `setBanner`, `loadSession`, `joinSessionFromHash`, the five realtime and ticker functions, `start`, `exerciseStartEpoch`, `rewind`, `setServerClock`, `saveAsScenario`, `setCell`, `saveSession`, `loadSaveFile`, `stepBy`, `rewindTo` | 248 | Load, join, save, the poll loop, White time control, seat switching. |
| `views.js` | `REFRESH_SEQ`, `refresh`, `prettyObjectiveId`, `renderObjectives`, `renderConjunctions`, `renderCoaching`, `rollup`, `fleetPasses`, `renderFleet`, `renderAlarms`, `LAST_BRIEF_SID`, `renderBrief`, `toggleBrief` | 405 | The poll body and the read-only panels it fills. |
| `compose.js` | `ROLE_FILTER`, the operator-seat block (165–193), `renderQueue`, `drawRibbon`, `composeBody`, `actionsFor`, `PREVIEW_EDIT`, `previewOrder`, `renderConsequencePreview`, `issueOrder`, `_esc`, `renderVerbForm`, `updateOParamsFromVerbForm`, `onActorChange`, `onActionChange`, the target picker (1832–1931 but `TARGETABLE_KINDS`), `verbsForSubsystem`, `loadVerb` | 375 | Plan-first command composition. |
| `assistants.js` | The manoeuvre, jam, engage and cyber functions and `JAM_PREVIEW` (1187–1397) | 199 | Parameter assistants. |
| `tasking.js` | `TASK_MODE`, `planTask`, `ssnCoverage`, `renderSsnQueue`, `setTaskMode`, `TASK_SENSOR_ENTRIES`, `beamModesForSensor`, `populateBeamModes`, `updateIsrInfo` | 108 | Sensor tasking and SSN. |
| `picture.js` | Activity Gantt (1593–1706), `drawMap`, `initMapControls`, the drill-down (2168–2301, 2330–2347) | 392 | The canvases: 2D map, timeline, drill-down and its graphs. |
| `facilitation.js` | `fireInject`, inject library and builder, pending queue, `refreshComparePanel`, `refreshStaffingReport`, `refreshAssessment` | 159 | White Cell facilitation panels. |
| `aar.js` | `refreshAAR`, `aarAt`, `refreshAarLinks`, `brKey`, `brList`, `brSave`, `renderBranches`, `compareBranches` | 54 | AAR scrub, export links, branches. |
| `ux.js` | `LAYOUT_PANELS`, `popOut`, `applyLayoutCull`, `onShortcut`, `applyToggle`, `PREV_VALUES`, `ACRONYMS`, the tooltip helpers, playbooks, bookmarks, `PALETTE` and its five functions, `BATCH`, `batchRender`, `COACH_STEPS`, `COACH_I` and its three functions, `tutorialOpen`, `tutorialClose`, `inspectorOpen`, `BUTTON_HINTS` | 351 | Pop-outs, palette, shortcuts, display toggles, presets, tour, help surfaces. |

Every one of the 198 names is assigned (checked by script). **Stays in `app.js`** (about 425
lines): the header comment, `"use strict"`, and the 25 load statements in their order: the main
boot, the 16 feature wiring blocks, the three tooltip listeners, the palette `keydown` listener and
the four `window.*` exports. `app.js` becomes the console's wiring file; its name and its
`<script>` position do not change.

#### 9.4.3 Handler, state and load-order rules

1. **Classic scripts only.** No `type="module"`, `import`, `export`, `defer`, `async`, bundler, or
   IIFE around moved code (an IIFE hides names exactly as a module does).
2. **New files declare; `app.js` acts.** A new file holds only `function`, `async function`,
   `const` and `let` declarations. Every statement that acts at load (the 17 listeners, the 4
   `window.*` assignments, the 4 other listeners) stays in `app.js`, in its order, byte-identical.
   This keeps the registration order of every listener and the `#assets`, `keydown` and
   hint-before-panels interactions of §9.4.1 without having to reason about them per move.
3. **Keep each declaration's kind.** A `function` stays a `function` (it is read as
   `window.batchRender`, `window.refreshAarLinks` and `typeof drawMap`); a `let` stays a `let` (other
   files assign it); a `const` stays a `const`. No renames, no state object, no getters: the tests
   and the other scripts read `SID`, `SCENE`, `REALTIME_ON` and the rest by name.
4. **Load-time initialisers stay local.** A top-level initialiser may reference only names declared
   earlier in the same file or in an earlier file (today all are literals or functions that read
   globals when called). A reference to a later file's `let` or `const` is a temporal-dead-zone
   `ReferenceError` at load, which every browser test reports as a page error.
5. **No name twice.** A second `let`/`const` of a name makes the later file a `SyntaxError` at load
   (the whole file is lost); a second `function` of a name silently overrides the first. The
   inventory diff fails on both.
6. **`"use strict";` is line 1 of every new file**, as in `app.js`; strict mode is per script.
7. **Bodies move verbatim,** comments included, as whole top-level statements with their leading
   comment block. Package-history comments move with their code (the §9.1.6 ruling). Known defects
   move as they are (§9.4.6 F1, F2, F4, F5, F8, F9): fixing one is its own package.
8. **Seat and fog stay at the server.** `api` moves byte-identical; every request keeps its path,
   its `cell` value and its place inside its function; no move adds a filter, a cache, a request or
   a check, and the client's display gates move verbatim and stay advisory. Nothing moves into the
   client that the server decides.
9. **`index.html` changes by script tags only,** at the canonical slots of §9.4.2. Element ids,
   classes, panels and the existing tags' order do not change; `creator.js` and `panels.js` stay
   after `app.js`. The eight other static files, `style.css` and `server.py` are not edited.
10. **Each move updates, in the same pull request:** `docs/architecture/code-map.md` (the new file
    in the `static/` list); and the training `> **Sources:**` footers that cite a moved identifier
    after `app.js`, by changing the file name only (per module, the identifiers and files to
    repoint: `core` 4 in 4, `catalog` 7 in 8, `session` 12 in 8, `views` 7 in 2, `compose` 11 in 7,
    `assistants` 6 in 1, `tasking` 4 in 1, `picture` 9 in 2, `facilitation` 9 in 3, `aar` 6 in 1,
    `ux` 15 in 3). The prose is not touched; the footer diff shows file names only. GDS-08 §3's
    module list is left to a documentation pass after the last move (§9.4.6 F7).

#### 9.4.4 The moves, in order: invariant, check and tier

One move per pull request. **Every move** runs the whole suite, including the 42 `-m browser` tests
and move 0's pins (CI runs them; a session without Chromium says so in the PR), and: the static
tests pass unchanged; the behaviour baseline is byte-identical (no Python changes);
`test_doc_integrity.py`, `test_test_origins.py` and `test_training_sources.py` pass; `ruff check
.` is clean; `node --check` passes on every static `.js`; no test file is in the diff; and the
**inventory diff** says "same". The inventory diff is a script kept outside the repository (§3
rule 7; run it against `git archive` snapshots of `main` and of the branch) that checks: every
top-level declaration across the console files exists once with the same kind and byte-identical
text (leading comments included); the sequence of load statements, read across the files in
`index.html` order, is identical; the DOM ids each file reads, the ids `index.html` defines and the
`/api` paths the files call are the same multisets; new files have `"use strict"`, no load
statements, and contiguous tags before `app.js`; old tag order is kept; `node --check` passes. On
`main` it reports 194 declarations (198 names), 25 load statements, 261 id reads and 309 `index.html`
ids; it fails on a renamed function and on a changed listener target (both tried). The PR pastes
its output. Then the console is driven with the `run-spacesim` skill (`uvicorn
spacesim.ui_web.server:app`): launch, screenshot, and by hand load a vignette, start, a Blue order,
a White inject, the AAR, the Creator, one pop-out window and each of the four seats, with the
browser console open; the PR says what was driven and that no error was logged. "Opus-safe" means
the tier under Tier A can do it against these checks; a fresh Opus session verifies (§10).

| # | Move | Could break | Tests that judge it (beyond the pins) | Tier |
|---|---|---|---|---|
| 0 | **Tests first** (tests and their baseline files only): the five pins of §9.4.5, and the four static test files retargeted to read the console source | Nothing; it makes every later move judgeable | Itself; each pin must fail when its behaviour is deliberately broken (verifier); the retargeted assertions are textually unchanged | Opus, verified by a fresh session (§10 "Move 0") |
| 1 | `catalog.js` | A table lost or edited; `PARAM_TEMPLATE` reading `DEFAULT_STATION` at call time | `test_role_scope_console_static.py`, `test_beam_mode_modality.py`, the role-scope browser tests 21 to 24, the plan-first tests, `test_vignette_tutorials.py` (browser) | Opus-safe: data only |
| 2 | `core.js` | Every region reads it; the seat query on every mutation; `$` and the state names evaluated by tests and read by `ricview.js`, `tleexport.js`, `creator.js` | The whole browser suite; `test_creator_browser.py` (`api` from `creator.js`); P1 and P3 | Opus-safe: declarations only, verbatim; P3 watches the seat on every request |
| 3 | `aar.js` | Export links; branch compare; the truth reads stay as they are (F4) | P5 (AAR slider, branches) | Opus-safe |
| 4 | `tasking.js` | Beam modes per sensor; SSN for White as Blue | `test_beam_mode_modality.py`; P5 (tasking) | Opus-safe |
| 5 | `assistants.js` | `JAM_PREVIEW` must stay a `let` (F1 stays as it is) | P5 (assistants); `test_vignette_tutorials.py` | Opus-safe |
| 6 | `facilitation.js` | White-only injects and pending queue; refusals in the status line | `test_a_refused_inject_is_reported…`, the palette inject tests, `test_console_small_fixes.py`; P5 (inject builder, pending cancel, Compare) | Opus-safe |
| 7 | `picture.js` | What the canvases draw (the fog tests read the map's labels); `drawMap` evaluated by tests and called by `creator.js`; drill-down role buttons | The four fog tests, test 24 (drill-down), the sensor-window test; P5 (map, timeline, drill-down) | Opus-safe: bodies verbatim, the fog tests watch the result |
| 8 | `compose.js` | Plan-first: the dry-run token, Issue disabled with its reason, consequence confirm; role-scoped action lists | The plan-first, consequence, dry-run, role-scope (21 to 24) and Observer dry-run tests; `test_role_scope_console_static.py` | Opus-safe |
| 9 | `ux.js` | White-only palette entries; bookmark refusal; pop-out culling; `window.batchRender` (a `function`); tour Escape | The palette and bookmark tests, the low-height menu test; P2, P4, P5 | Opus-safe |
| 10 | `session.js` | Load, join and resume; the poll loop's start and stop and its generation guard; seat switching; time-control refusals | The load, save-file, legacy-save, rewind, undo, step and span tests; P3 | Opus, with a fresh Opus verifier reading P3's output |
| 11 | `views.js`; `app.js` is then wiring only | The supersede guard (`REFRESH_SEQ`); the godview-or-cell-view choice; the order of reads inside `refresh`; the escapes `test_defensive_audit_2026.py` pins | The whole browser suite; `test_defensive_audit_2026.py`; P3 per seat | Opus, with a fresh Opus verifier reading P3's output |

Every move is mechanical against the inventory diff: no body changes, no load statement moves,
and the pins see every global, listener, request and seat answer. Moves 10 and 11 carry the poll
loop and the per-seat reads. If the owner wants the smallest safe split, stop after move 9
(`app.js` is then about 1,200 lines: session, the poll body and the wiring).

#### 9.4.5 What the existing tests do not pin (move 0)

Checked against `spacesim/tests/` at `ac02206`. **What exists:** of the 42 browser tests, 4 cover
fog of war (a player's surfaces name nothing undetected; White sees what cells cannot), 4
plan-first (refused and malformed orders disable Issue; the dry-run follows the last edit, twice),
3 consequence confirmation, 5 seat gates (palette time and inject entries for a non-White seat,
bookmark refusal), 9 refusals and loads shown not thrown (time control, load twice, unparseable and
legacy saves, a player's load, an inject, two toolbar steps), 1 menu reach, 2 start-epoch checks,
1 sensor-window and Observer dry-run, 2 advance and span, 4 operator-seat role scope, 3 Creator
refusals, 2 tutorial menus, plus the lookup and retag checks. Every test joins by hash, so join is
covered; the `seat()` helper switches seats and waits for the scene each seat requests.

**Not covered:** pop-out windows; which panels each seat shows; the global names and their kinds;
listener order; the full request set of a poll and the `cell` each request names; and every panel
without a rule test: AAR, branches, assessment, Compare, inject builder and pending queue,
staffing, Observer designation, tasking, the four assistants, activity timeline, map controls,
drill-down graphs, palette navigation, tour, tutorial, inspector, handover, help, display toggles,
playbooks, bookmarks, batch, save download, brief toggle.

| Pin (move 0) | What it fixes | Form |
|---|---|---|
| **P1 Globals** | For each of the 198 top-level names, `typeof <name>` evaluated in the page after boot, and for each `function` that `typeof window.<name>` is `"function"`; plus the `window` objects `Globe`, `Graph`, `WorldMap`, `Symbology`, `Creator`, `cellAccent`, `redrawAll`, `maybePulse`, `drawTerminator`. Catches a dropped or renamed global, a `function` turned into a `const`, a name hidden by an IIFE or a module. | Generated file `spacesim/tests/baseline/console_globals.json` |
| **P2 Listener order** | An init script wraps `EventTarget.prototype.addEventListener` and records, in call order until the first task after `DOMContentLoaded`, each call's target (`window`, `document`, or the element's id or tag), event type and a hash of the listener's source. Bodies move verbatim, so the hashes survive a move; a reordered or lost registration does not. | Generated file `spacesim/tests/baseline/console_listeners.json` |
| **P3 Seats and requests** | For each seat (white, blue, red, observer), after `seat()` and with the poll loop stopped: `body[data-cell]`, how many `.white-only` elements are displayed, `#issue` and the `#order-panel` controls' disabled state, which panels have content, no page error; and the sorted request templates (session id removed, seat kept) of one explicit `refresh()`, which pins 12 `GET`s for a player and 14 for White, the `/scene/blue` request for White and `/scene/observer` for the Observer as built (F3). | Generated file `spacesim/tests/baseline/console_requests.json` plus assertions |
| **P4 Pop-outs** | For each `LAYOUT_PANELS` token (seven), open `/?layout=<token>&cell=<seat>#<sid>`: the set of visible `main > [id]`, `#brief-panel` and `#viewers-panel > [id]`, `body.popout`, `data-layout`, and the seat the window takes (`cell=observer` gives Blue, as built, F5); and the View → Pop out button opens a window with that URL (`expect_popup`). | Assertions |
| **P5 Click paths** | One small case per region not covered above, each asserting a visible result and no page error: the list in "Not covered". Prompts and downloads through Playwright's dialog and download handlers. | Assertions, one parametrised module |

Also in move 0: a test helper returns the console source, the `<script src>` files of `index.html`
concatenated in order, and the four static test files read it instead of `app.js` alone. Their
assertions stay textually identical, and still fail when a pinned snippet is removed (verifier).
This edits existing tests, so move 0 is a tests-only packet, not a behaviour-preserving one (§3
rule 5). The pins carry `@pytest.mark.verifies("NFR-2840", …)` plus the requirement of each
behaviour where the RTM names one. The three baseline files are re-blessed only as A4's is (§3).

#### 9.4.6 Do not move, risks and findings

| Stays | Reason |
|---|---|
| The 25 load statements in `app.js`, in order (§9.4.1) | Listener registration order is behaviour (the `#assets` pair, the `keydown` chain, hints before `Creator.init` and `panels.js`). |
| `app.js`'s name and tag position; `creator.js` and `panels.js` after it; the other tags' order | The DOMContentLoaded order across files and the `IP-1174` and `panels.js` init timing. |
| `ricview.js`, `tleexport.js`, `creator.js`, `panels.js`, `globe.js`, `graph.js`, `world.js`, `symbology.js`, `style.css`, `index.html` except tags, `server.py` | Out of scope; each reads the globals by name. |
| The global names and kinds listed in §9.4.1 (`SID`, `CELL`, `SCENE`, `ASSETS`, `api`, `$`, `drawMap`, `REALTIME_ON`, the test-evaluated functions, `batchRender` and `refreshAarLinks` as `function`s) | Other scripts, the tests and the recorder read them. |
| `esc` and `_esc` both, `window.JAM_PREVIEW`, the White `/scene/blue` read, the per-poll AAR read | Behaviour as built (F1, F3, F4, F9); changing them is a package, not a move. |

**Risks.** (1) A duplicate declaration kills a whole file at load or silently overrides a function;
the inventory diff and every browser test's page-error check catch it. (2) An IIFE, a module or a
`function`-to-`const` change hides a name or a `window` property; P1 catches it. (3) A load-time
initialiser that reaches into a later file is a temporal-dead-zone error at load; every browser test
sees the page error. (4) A missing `"use strict"` changes semantics without an error; the inventory
diff checks it. (5) The training footers: forgetting one fails `test_training_sources.py` loudly.
(6) Browser caches across an upgrade (F10). (7) Defect and feature packages that edit `app.js`
(`BL-0440`, `BL-0414`, `BL-0415`, and the fixes F1 to F9 may become) should not land between moves 1
and 11 unless the inventory baseline is re-taken after them; the one-PR rule serialises them, and
the owner picks before or after the split. (8) `tools/record_walkthrough.py` and the `run-spacesim`
driver depend on DOM ids and the global names; neither changes under these rules, and the
`run-spacesim` walk exercises the driver on every move.

**Findings** (not resolved here; each is its own package or a documentation fix if the owner wants
it):

- **F1 — the jam footprint is never drawn.** `JAM_PREVIEW` is a top-level `let` (1282), but
  `drawMap` tests `window.JAM_PREVIEW` (2092) and `onActionChange` clears it only `if
  (window.JAM_PREVIEW)` (1171). A `let` is not a `window` property, so the jam assistant's footprint
  overlay never appears on the 2D map and the clear branch never runs.
- **F2 — the Creator's 2D preview draws the wrong picture.** `creator.js:183` sets `window.SCENE =
  scene` and calls `drawMap()`, which reads `app.js`'s `let SCENE`, so the 2D half of the preview
  shows the live session's picture (or nothing) while the globe, handed the scene directly, shows
  the draft. GDS-08 §7.8 and `code-map.md` say the preview is 2D and 3D.
- **F3 — White's and the Observer's viewers do not show what GDS-08 says.** `refresh` fetches
  `/scene/blue` for White (1561), so White's map and globe draw Blue's belief, not the ground truth
  GDS-08 §5 gives White by default. For the Observer it fetches `/scene/observer`; `build_scene`
  keeps only objects owned by `observer`, so the Observer's viewers are empty whatever White
  designated (GDS-08 §1, `IP-1130`), while its panels follow the designation.
- **F4 — ground truth reaches a player tab's page.** `refreshAAR` and `aarAt` run on every poll for
  every seat (1582); `/aar/at` is a no-cell truth read (`FR-6220`), so a Blue or Red tab fills its
  hidden White-only `#aar-panel` with every asset's true health and both sides' objectives. Nothing
  is drawn, but it is in the page, against GDS-08 §2's anti-pattern and §5. The server's exposure is
  the trust model's; the client asking for it as a player is not needed (two `GET`s per poll).
- **F5 — an Observer's pop-out opens as Blue.** `popOut` passes `cell=observer`; the boot accepts
  only white, blue or red from `?cell=` and falls back to Blue (2455), so the window gets Blue's
  view and command controls. The server accepts them (client-asserted seat).
- **F6 — GDS-08 describes console features `app.js` does not have.** Undo (§7.6; `BL-0415`), live
  ROE change and gate approval (§7.6; `BL-0414`) are already on the backlog. Not yet: AAR playback by
  viewpoint and speed (§7.7; no static file calls the five `aar/playback/*` routes, the console
  scrubs `/aar/at`), cyber and SIGINT figures in the assistants (§7.2; `/cyber/compute` and
  `/sigint/compute` are never called, the cyber assistant only summarises its fields), "one
  selection drives everything" (§4; a fleet-row click opens the drill-down only, and neither map nor
  globe selects on click), and alarms deep-linking to the parameter (§7.3; they open the asset).
- **F7 — GDS-08 is stale on the client.** Its verification status says 30 browser tests "as of
  `VR-1077`" and that the Creator has no browser test; there are 42, three of them the Creator's.
  After B7 its §3 module list misses the eleven new files (route to `03` after move 11, as §9.3.6
  risk 7 does for the route modules).
- **F8 — a verb offered twice.** `actionsFor` pushes `wx.schedule_collection` for a weather payload
  at 685 and again at 688, so the Action list shows it twice.
- **F9 — more HTML sinks than `BL-0440` names.** `app.js` assigns `innerHTML` 63 times. `BL-0440`
  names three unescaped sinks (conjunctions, coaching, the first inject list); others interpolate
  server text unescaped too, for example alarm text (1952), the recovery diagnosis and blocked
  reason (2281, 2284), manoeuvre and jam `res.error` (1249, 1313), queue and SSN rows (598–600,
  819), fleet rows (1942), drill chips (2235) and palette labels (2781). Two identical escapers exist
  (`esc` at 37, `_esc` at 1078), a third in `ricview.js`. `BL-0440`'s package should take the full
  list; it edits lines B7 moves (risk 7).
- **F10 — no cache policy on the console's files.** The static mount sends `ETag` and
  `Last-Modified` but no `Cache-Control`, so a browser may reuse a cached `app.js` or `index.html`
  after an upgrade. Old and new halves do not mix: a new `index.html` with a cached old `app.js`
  declares every name twice (`SyntaxError`), an old `index.html` with a new `app.js` lacks the
  moved functions. Tests use fresh browser contexts and cannot see it. The owner chooses: a release
  note telling users to hard-reload, or a small package adding `Cache-Control: no-cache` for the
  static files before move 1 (a `server.py` change, serialised with B6).
- **F11 — B7's packet text.** §5 B7 asked for "one extracted file per commit" and a by-hand walk
  without pop-outs or seats. This plan replaces it with one §9.4.4 move per pull request, the
  inventory diff and the pins; B7 is amended to point here.

## 10. Tier reallocation (owner, 2026-11-15: Fable quota at 90%)

Fable is reserved for what only it can do. **Everything else in §4 moves to Opus**, with a fresh Opus
session verifying (not the author). A packet that stops under §3 rule 9 for a reason the plan names
goes to Fable only if it is on the list below.

**Fable, essential only (read-only review and one design):**

| ID | What Fable does | Why it cannot move |
|---|---|---|
| F1 | **A7, `BL-0432` design only** (bus-tick horizon): choose tick-to-ceiling or stop-the-clock, write the requirement text and the save/event-log compatibility rule. | The choice changes every event log and what happens to saved exercises. |
| F2 | **Diff review, not authoring,** of the three risky moves: §9.1 moves 7 and 8 (`manager.py` inject queue and handler bodies) and §9.2 move 6 (`orders.py` handler bodies). Opus writes them; Fable reads the diff against the baseline and the §9 rules and answers approve / change. | A mistake there corrupts replay or saves without failing a test. A review costs a fraction of authoring. |

**Moved to Opus (with what Fable's work leaves behind):**
- **A2** domain-files map: Opus, using A1's method (§8) and its lessons (short-form citations, mis-numbered section references); F2-style spot check is optional.
- **A3** ledger design and **A8** gate inventory: Opus; both are low-urgency (steps 5 and 6).
- **A5c, A5d** `server.py` and `app.js` plans: Opus, same format as §9.1 and §9.2.
- **Move 0** (tests the baseline lacks): Opus writes characterisation tests that pin current behaviour (handler registry, save key order, `dry_run` mirrors `issue`, a failing manoeuvre at execute, execute-payload keys, `get_series` for another cell's asset). They must pass on unmodified code; a verifier checks that each fails when the behaviour is deliberately broken.
- **A6** the `manager.py` and `orders.py` moves: Opus, one move per PR, in §9 order; moves 7, 8 and 6 wait for F2 review.
- **A7, `BL-0431`** (order previews leak truth): Opus designs it; the default is *belief-based preview, refuse when the actor or target is not the caller's own or tracked*; the owner confirms before it is built, because it is a fog-of-war decision.
- **A9** final review: a fresh Opus session; independence matters more than tier.

**Stop rule change.** §3 rule 9 says "hand back to Tier A". Read it as: leave the branch pushed without a PR, write what happened in the chat, and the owner decides whether it is an F1/F2 item or waits.


## 11. A2 output — successor map for the domain documents

Made 2026-11-16 at `140be2f`. Input to B3. Short forms are used throughout (`domain 003 §4`); GDS-NN
means `docs/architecture/NN-*.md`; "the domains folder" is the folder that holds the domain
documents (its full path is not written here, because B3 declares it retired and the check polices
the full form). §4 and §5 say `domain 001`…`domain 008`: **there are nine** (`domain 009`, Doctrine
Development, exists and is cited by 21 live documents). B3 declares all nine IDs.

**Method.** Every live file (all `*.md`, plus `*.py`, `*.js`, `*.yaml`) was scanned for a `DOM-`
ID, the folder name, "domain document" and "domain framework", with the section that follows
(`§n`, `§§n–m`, ranges and lists expanded). Frozen records were excluded: `docs/reviews/`,
`docs/implementation/verification/`, `docs/architecture/adr/`, the two archive files, the
journal's run log; so were the domain documents themselves and this file. Each DOM section was then
read against the GDS ladder, the requirement leaves, the master documents, the skills and the
pipeline ledgers. **Confirmed** means the DOM text and the successor were both read and the
successor carries the content (or the DOM text is framing that the successor states). **Partial**
means the successor carries the requirement-level or one half of the content, or the content lives
only in a feature specification, a skill or a research topic. **NOT absorbed** means no live
document outside the domain documents states it. **Navigation** means a "Related topics" section
with no content. The journal's claim that "most was absorbed" holds for `domain 005` §3, §4, §6,
`domain 007` §3–§6, `domain 008` §3 and `domain 002` §5, `domain 004` §4–§5, and for nothing else:
GDS-06 to GDS-10 each recorded a DOM merge-gate line (`BL-0293`); GDS-00 to GDS-05 predate the
instruction and recorded none, so `domain 001`, `domain 003` and `domain 009` were never checked against
the ladder until this table.

**How B3 uses the table.** (a) A requirement's *Source documents* line: replace the DOM citation
with the successor in the same row, or remove it where the successor is already on the line.
(b) A GDS level's own "Absorbs", "Merge gate" and "Departures" text is provenance: keep the
sentence, name the source as "the retired domain framework (`domain 005` §3)" only if the ID check
allows it (see §11.6 finding 2), otherwise as "the retired assessment/validation/... domain
document". (c) Body text outside the two permitted places: **repoint to the successor** in the
row, do not merely add "retired". (d) A row marked NOT absorbed or partial in §11.4 is migrated
first, as its own commit, before any citation of it is touched.

### 11.1 Who cites the domain documents

Live documents citing each ID, by folder (a document citing two IDs counts under each; `*` and
`xxx` are the generic forms `DOM-*` and `DOM-xxx`). Frozen records and the domain folder itself
excluded. `training/` has none: the plan's expectation of training citations does not hold.

| ID | requirements | architecture | features | research | master | training | skills | other | **docs** | code |
|---|---|---|---|---|---|---|---|---|---|---|
| `domain 001` | 0 | 1 | 6 | 3 | 4 | 0 | 0 | 2 | 16 | 0 |
| `domain 002` | 3 | 4 | 8 | 24 | 4 | 0 | 1 | 6 | 50 | 1 |
| `domain 003` | 0 | 0 | 9 | 10 | 3 | 0 | 1 | 3 | 26 | 0 |
| `domain 004` | 2 | 2 | 2 | 1 | 4 | 0 | 0 | 4 | 15 | 0 |
| `domain 005` | 3 | 4 | 3 | 18 | 5 | 0 | 1 | 5 | 39 | 2 |
| `domain 006` | 0 | 1 | 0 | 0 | 2 | 0 | 1 | 0 | 4 | 0 |
| `domain 007` | 1 | 2 | 7 | 2 | 2 | 0 | 1 | 3 | 18 | 0 |
| `domain 008` | 1 | 1 | 2 | 25 | 3 | 0 | 1 | 1 | 34 | 0 |
| `domain 009` | 0 | 1 | 4 | 11 | 3 | 0 | 1 | 1 | 21 | 0 |
| `DOM-*` / `DOM-xxx` | 0 | 1 / 1 | 0 / 1 | 0 | 3 / 1 | 0 | 0 / 3 | 0 | 4 / 6 | 0 |

The "docs" column excludes code files; adding them gives 51 for `domain 002` and 41 for `domain 005`, and one more file in the any-form total below (117).

Distinct live documents, any form (an ID, the folder path, or "domain document/framework"):
**116**, with 765 mention lines: `requirements/` 3 (56 lines), `architecture/` 7 (36), `features/` 20
(169), `research/` 59 (359), `master/` 7 (46), `training/` 0, `.claude/skills/` 7 (46), other 13 (53:
`ROADMAP.md`, `docs/INDEX.md`, `docs/pipeline/backlog.md`, three `feature-planning/` files, seven
`implementation/` files). Two code files cite them (`spacesim/session/assessment.py`,
`spacesim/tools/research_batch.py`; §11.6 finding 5). Frozen files that also cite them and are
left alone: 16 (six ADRs, one verification report, seven review reports, the two archives).

The requirements are not where the weight is. Only three baseline leaves name a DOM section on
their *Source documents* line: `FR-10110` (`domain 002` §§3–6), `FR-10210` (`domain 004` §§4–6) and
`NFR-2810` (`domain 005` §3–§4, with GDS-06 NFR-19 already first on the line); three candidates do
the same (`CR-19` `domain 002` §§3–6, `CR-20` `domain 004` §5, `CR-21` `domain 004` §6). Outside Source
lines the requirement files carry 10 more leaf-level mentions that B3 may not reword (Rationale of
`FR-10110`, `FR-10210`, `NFR-2810`, `NFR-3010`, `NFR-3020`, `NFR-3030`, `NFR-3040`, `NFR-3050`,
`NFR-3060`; Postconditions of `FR-10210`), and about 40 lines of change-note, section-heading and
candidate prose (see §11.6 finding 2). The bulk is the 59 research topics (359 lines) and the 20
feature specifications (169 lines), whose metadata blocks name a DOM as *Dependencies*.

### 11.2 The map, `domain 001` to `domain 003`

"Cited" is the number of live documents that cite that section in the form `DOM-nnn §n`.

#### `domain 001` Training Framework (9 sections)

| § | Content | Successor | Status | Cited |
|---|---|---|---|---|
| 1 | Purpose: how SpaceSim teaches | MSTR-001 §2 (training corpus co-equal); MSTR-003 §1–§2; GDS-01 and GDS-00 "Training-corpus elevation" | confirmed (framing) | 0 |
| 2 | Scope split against domain 002, -003, -009 | none wanted: the split dies with the DOM ladder | confirmed (framing) | 0 |
| 3 | Four training-objective classes (mechanical, tactical, operational, judgment) and the `intro_brief` rule | none. GDS-07 §5 has a free-text `learning_objectives` field; `docs/vignettes/00-vignette-framework.md` "Authoring philosophy" says "explicit learning objectives" with no classes | **NOT absorbed** | 0 by section (named by MSTR-005 §4 chain and FS-101 §7) |
| 4 | Five-step skill progression over the 19 vignettes; design rule "assign every new vignette a slot" | GDS-01 "The learning path is an operational workflow"; `FR-11310`, `FR-11320`, `FR-T2`; `docs/training/16-learning-path.md`. The mapping of each step to an objective class travels only with §3 | confirmed (steps and rule); class labels lost with §3 | 1 (FS-201, loosely: it means per-trainee progression, which is domain 002 §7) |
| 5 | `tutorial:` and `intro_brief:` mechanisms | GDS-07 §5 (fields), GDS-08 §4 "Brief" row and §8 menus, `FR-11420` (machine-verified tutorials); `test_vignette_tutorials.py` | confirmed | 0 |
| 6 | Coaching notes as just-in-time instruction; "inform, never act" | GDS-07 §5 (`coaching`), GDS-08 §7.6 | partial: mechanism carried, the one-line rule "coaching never acts for the cell" is not | 0 |
| 7 | FS must state objective class and progression slot in "Educational Value" | MSTR-003 §9 (FS must name the training objective it serves) | partial: the class and slot parts need §3 | 1 (FS-101) |
| 8 | Open work: `training_objectives:` field; cross-check 19 vignettes | overtaken: `learning_objectives` shipped; placement is `docs/training/16-learning-path.md` and `FR-11310` | partial: class tagging not done, and moot unless §3 migrates | 2 (FS-101, same document) |
| 9 | Related topics | none | navigation | 0 |

#### `domain 002` Assessment Framework (9 sections)

| § | Content | Successor | Status | Cited |
|---|---|---|---|---|
| 1 | Purpose: measuring vs delivering | `FR-10110` Rationale; GDS-07 §8; MSTR-003 §8 | confirmed (framing) | 0 |
| 2 | Scope split against domain 001, -005 | none wanted | confirmed (framing) | 0 |
| 3 | Binary objective-flip is insufficient | MSTR-003 §8 ("competency, not just completion"); `FR-10110`; ADR-0032 | confirmed | 4 |
| 4 | Six measurement dimensions with data sources | `FR-10110` names all six and implements three; GDS-05 `FR-A1`; GDS-07 §8; FS-201 Scope and System Behaviour (three implemented with sources; the three deferred are named, with a one-line reason each). Definitions and data sources of resource economy, escalation discipline and time-to-decision exist only in `domain 002` §4 | partial | 13 |
| 5 | Rubric, not a single score | GDS-05 `FR-A1`; GDS-07 §8; `FR-10110` Postconditions; ADR-0032; FS-201 (tier labels for the three dimensions) | confirmed | 9 |
| 6 | Automated, facilitator and self-assessment modes | FS-201 System Behaviour "Assessment modes"; FS-107 (the AAR as self-assessment). Nothing in the GDS ladder or the requirements | partial (feature level only) | 7 |
| 7 | Reporting surface: per exercise, and longitudinal per trainee | per exercise: `FR-10110` Acceptance Criteria, FS-201. Longitudinal: gap, `BL-0303` (DEFERRED), GDS-07 OQ4, Release 2.0 plan F-31, `CR-21` | partial: per-exercise half confirmed, longitudinal half **NOT absorbed** by decision | 3 |
| 8 | What FS-201 must state | FS-201 itself (Scope, Acceptance Criteria) | confirmed (met in place) | 0 |
| 9 | Related topics | none | navigation | 2 (R206, R207) |

#### `domain 003` White Cell Framework (10 sections)

| § | Content | Successor | Status | Cited |
|---|---|---|---|---|
| 1 | Purpose: White Cell as instructional designer | MSTR-003 §7; GDS-01 §5, §7; GDS-08 §7.1, §7.6 | confirmed | 3 |
| 2 | Scope, including session setup (`FS-115`) and classification banner (`FS-112`) | GDS-05 `FR-W1`, `FR-W2`, `FR-W5`; `FR-4110`, `FR-4210`, `FR-4510`; `NFR-3100` | confirmed | 1 |
| 3 | Authority and visibility; "no back door to ground truth" | `CLAUDE.md` Trust model and invariant 3; GDS-05 `FR-W6`, OR-9; `FR-4610`, `FR-6220`; GDS-09 §4; GDS-08 §5, §7.6 | confirmed | 3 |
| 4 | Inject mechanism; library as a living content set; design implication for FS-108 | GDS-05 `FR-W4`, `FR-W8`; `FR-4410`, `FR-4450`, `FR-4460`; GDS-07 §4 (inject library artifact); GDS-08 §7.6 (builder). The "add reusable templates, do not script one-offs into a vignette" rule has no home | partial | 6 |
| 5 | Clock and pacing authority; rewind/undo/branch White-only | GDS-05 `FR-W3`; `FR-4310`, `FR-4320`, `FR-4330`; ADR-0016 | confirmed | 3 |
| 6 | Session administration (save/resume, discovery, join-by-URL, pop-out) | GDS-05 `FR-L3`; GDS-09 §3, §6; GDS-08 §7.1, §7.9, §8; FS-109, FS-110. The "facilitation concern, not infrastructure" framing stays an Open Question in FS-109 and FS-106 | confirmed | 6 |
| 7 | White Cell as red-team enabler: see which preset drives Red, switch or tune it mid-exercise | visibility: `NFR-3060`, GDS-06 NFR-9 last bullet, `FR-9110`. Switching or hand-tuning the preset mid-exercise has no leaf | partial | 4 |
| 8 | What a White-Cell-facing FS must state (authority tier; no new god-view) | no-new-god-view: invariant 3, `FR-6220`. "State the tier" is not in the skill 06 template | partial | 1 |
| 9 | Open work: FS-108; composing injects into a sequence | FS-108 exists (candidate); vignette-scheduled and condition-triggered injects (`FR-4410`, `FR-4420`) cover part of the second item; composing library templates ahead of a session is unspecified | partial (stale) | 3 |
| 10 | Related topics | none | navigation | 1 (R307) |

### 11.3 The map, `domain 004` to `domain 009`

#### `domain 004` Research Framework (9 sections)

| § | Content | Successor | Status | Cited |
|---|---|---|---|---|
| 1 | Purpose: encyclopedia program and instrument-grade research | MSTR-007 §1 for the encyclopedia; FS-301 Purpose for instrument-grade use; GDS-00 §3 (researcher audience row) | partial: the umbrella statement is in no GDS or master document | 0 |
| 2 | Scope | none wanted | confirmed (framing) | 0 |
| 3 | Two research activities, not to be conflated; the risk the split guards against | FS-301 Scope ("Two distinct research activities: boundary statement"). MSTR-007 does not state it | partial (feature level only) | 1 |
| 4 | SpaceSim as an instrument: reproducible, full trace, data-driven manipulation | GDS-07 §8 (the event log is the research record); invariant 6; NFR-3 | confirmed | 2 |
| 5 | Gap: no export or cohort layer; FS-301 closes it | GDS-07 §8 (`RunRecord`, `research_batch`); GDS-05 `FR-A2`; `FR-10210`; ADR-0033; FS-301 | confirmed | 4 |
| 6 | Authorization and ethics boundary: no human-subjects feature without go-ahead and the institution's IRB | `CR-21` (candidate, Source cites this section); requirements/01 "Explicitly not authorized by this category"; FS-301 Scope and non-goals; MSTR-006 §3 (authorization gate); ADR-0033 (Decision: "No human-subjects-research feature is authorized by this decision"). Not in the GDS ladder | partial (candidate requirement and FS only) | 3 |
| 7 | The encyclopedia is authored under research-method discipline | MSTR-007 §6 (authoring cadence). A remark, not a rule | confirmed (no successor wanted) | 0 |
| 8 | What FS-301 must state (tag, export schema, non-goal) | FS-301 itself | confirmed (met in place) | 1 |
| 9 | Related topics | none | navigation | 0 |

#### `domain 005` Validation Framework (8 sections)

| § | Content | Successor | Status | Cited |
|---|---|---|---|---|
| 1 | Purpose: verification vs validation | GDS-06 NFR-19 (first two sentences) | confirmed | 1 |
| 2 | Scope: fidelity claims, instrument validity | NFR-19 for fidelity; instrument validity is §5 | confirmed for (a); (b) follows §5 | 0 |
| 3 | Verification is strong; validation is the gap | GDS-06 NFR-19; NFR-3; `NFR-2810` | confirmed | 3 |
| 4 | Validation of fidelity claims against cited reference values; the June 2026 power audit as precedent | GDS-06 NFR-19; `NFR-2810` (Source line already names NFR-19) | confirmed | 6 |
| 5 | Validation of assessment instruments: face validity, internal consistency, sensitivity to manipulation | **none.** GDS-06 NFR-19 says it "is a feature-level method for FS-201, not a system quality attribute, and is not absorbed here"; FS-201 cites it but does not state the three checks; R410 has face validity only | **NOT absorbed** | 7 (R404, R408, FS-201, FS-301, IP-2010, IP-3010, and GDS-06's own "not absorbed" note) and the shipped disclosure string in `session/assessment.py` |
| 6 | Monte Carlo as validation workhorse; variability across seeds, never inside the engine | GDS-06 NFR-3 ("absorbs domain 005 §6"); `NFR-1500`; `FR-10210` Postconditions; GDS-07 §8; `research_batch.py` | confirmed | 6 |
| 7 | Disclosure rule: an IP or metric claiming meaning must cite which §5 checks it passed | FS-201 System Behaviour "Validation discipline"; IP-2010 Definition of Done; `session/assessment.py::DISCLOSURE`. No baseline rule | partial (feature and code level) | 3 |
| 8 | Related topics | none | navigation | 0 |

#### `domain 006` Governance Framework (8 sections)

GDS-06's merge gate says "not absorbed: process, not a system quality attribute; belongs with the
MSTR governance documents". Nothing was ever moved there. Live section citations of this document:
none; whole-document citations: GDS-06, MSTR-005 (tree), MSTR-006 (one sentence), the doctrine
research skill (a wrong path, see §11.6 finding 6).

| § | Content | Successor | Status | Cited |
|---|---|---|---|---|
| 1 | Purpose: simulator content and feature-scope lifecycle, sibling of MSTR-006 | MSTR-006 §1 names the sibling; the product-content half has no home | **NOT absorbed** | 0 |
| 2 | Scope | none wanted | confirmed (framing) | 0 |
| 3 | Four content-change classes and the authorization each needs | class 4 (large undertaking): MSTR-006 §3. Class 2 (scope-expanding needs an FS first): `00-intake` entry stages, `CLAUDE.md` "Pipeline", skills README. Class 3 (rebalancing needs audit and regression test): `CLAUDE.md` "Test-first", the A4 baseline, `NFR-2810`. Class 1 (additive, low risk: record in ROADMAP or vignette index): none. The table itself has no home | partial | 0 |
| 4 | The former future-work list graduates into FSs; "→ see FS-xxx" | superseded: the list is retired; the successors are `docs/pipeline/backlog.md` (`DEFERRED` rows) and the LATER rows of the Release 2.0 plan (`CLAUDE.md` "Where things are") | confirmed (superseded) | 0 |
| 5 | Audit reports as the shape of a retrospective review | none. The three June 2026 audits remain under `docs/reviews/` as precedent; the shape guidance is nowhere | **NOT absorbed** (low value) | 0 |
| 6 | Decision rights table | row 2: MSTR-006 §3; row 4: MSTR-006 §6 (escalate scope or strategic change to the owner) and `CLAUDE.md` invariants; row 1: `00-intake`; row 3 (White Cell judges doctrine balance): none | partial | 0 |
| 7 | Every FS names the list item it graduates from; every IP names its change class | obsolete for the first half; the second half is in no IP template (skill 07) | **NOT absorbed** | 0 |
| 8 | Related topics | none | navigation | 0 |

#### `domain 007` Human Factors Framework (8 sections)

| § | Content | Successor | Status | Cited |
|---|---|---|---|---|
| 1 | Purpose | GDS-06 NFR-9 intro; GDS-08 Purpose and §2 | confirmed (framing) | 0 |
| 2 | Scope | none wanted | confirmed (framing) | 0 |
| 3 | Intentional vs accidental friction | GDS-06 NFR-9 bullet "Intentional vs accidental friction"; GDS-08 §2; `NFR-3000`; skill 06 "Console Friction" section | confirmed | 5 |
| 4 | Four cognitive-load principles (belief legible, causes surfaced, summary and detail agree, affordances reflect permission) | GDS-06 NFR-9 bullets 3–6; GDS-08 §5, §6; `NFR-3010`–`NFR-3050`; `NFR-2840` (browser suite) | confirmed | 8 |
| 5 | Panels follow the panel-manager contract | GDS-06 NFR-9 panel bullet; GDS-08 §4; `NFR-3030` | confirmed | 3 |
| 6 | Accessibility: consistent keyboard bindings, presentation mode | GDS-06 NFR-9 first bullet; GDS-08 §8; `NFR-3000` | confirmed | 1 |
| 7 | What FS-105 and FS-106 must state ("Human Factors" consideration) | skill 06 "Console Friction" (owner decision `BL-0312`) | confirmed | 0 |
| 8 | Related topics | none | navigation | 0 |

#### `domain 008` AI Integration Framework (7 sections)

| § | Content | Successor | Status | Cited |
|---|---|---|---|---|
| 1 | Purpose: in-world AI vs AI that builds the simulator | R500 index and the future-operations skill restate it; no GDS or master text | partial | 0 |
| 2 | Scope | none wanted | confirmed (framing) | 0 |
| 3 | In-world AI today: presets as data, seeded RNG, legible to White Cell | GDS-06 NFR-3, NFR-7, NFR-9 (last bullet); `NFR-3060`; ADR-0030, ADR-0021; `FR-9110` | confirmed | 12 |
| 4 | Future in-world AI: any AI must preserve plan-first; **advisor, not decider**; anything beyond advisory is pending authorization | determinism and "enters only through logged `SessionAPI` calls": ADR-0030, invariants 1 and 4. The **advisor-only constraint and its authorization gate are in no live document** outside the R501–R509 topics and the future-operations skill | partial: the heaviest-cited section in the folder | 17 (R202, R203, R206, R207, R209, R210, R212, R213, R311, the R200 and R500 indexes, R501, R503, R506, R507, R509, the future-operations skill) |
| 5 | Coding AI: documentation-driven development; a coding agent is not exempt from determinism | MSTR-006 §4, §8; `CLAUDE.md` "Working rules" and "Pipeline"; skills README | confirmed | 3 |
| 6 | Every R501–R509 topic carries a tag (in-world, coding-agent, or both); an FS proposing in-world AI cites §4 and flags pending authorization | the tag: 10 files carry the literal label "domain 008 §6 tag" (nine topics and the R500 index); the future-operations skill makes it mandatory. The FS-side rule is in no skill 06 text | partial | 11 |
| 7 | Related topics | none | navigation | 0 |

#### `domain 009` Doctrine Development Framework (7 sections)

| § | Content | Successor | Status | Cited |
|---|---|---|---|---|
| 1 | Purpose: doctrine becomes playable content without flattening it | MSTR-001 §4 (moderate fidelity); `docs/research/01`–`03`, `07`; skill 02 doctrine | confirmed (framing) | 0 |
| 2 | Scope | none wanted | confirmed (framing) | 0 |
| 3 | Translation pipeline (doctrine, then parameters, then vignette or preset content); every threat picture and ROE block traceable to its source | `doctrinal_basis` vignette field: GDS-07 §5, all 19 vignettes, `docs/vignettes/00-vignette-framework.md`. Its values are topic tags (for example `orbital_warfare`), not pointers to research documents, so the traceability the rule asks for is not met | partial | 1 |
| 4 | Translation principles: data not code; calibrated realism; legal and ROE norms are load-bearing | bullet 1: invariant 6, GDS-06 NFR-7. Bullet 2: MSTR-001 §4. Bullet 3: `docs/research/07`, `FR-P7` (per-cell ROE); the rule "a new effect category or weapon class goes through the legal and ROE mapping before it ships" is not carried | partial | 4 (FS-103, FS-104, R212, R213) |
| 5 | Doctrine review cadence: recheck vignettes and presets after a research revision | none. `docs/research/10` has a review cadence for the research corpus, not for the content built on it | **NOT absorbed** | 1 (R305) |
| 6 | Open work: `doctrine_basis:` field; link preset names to research | first item shipped under the name `doctrinal_basis`; second item open, no backlog row | partial (stale) | 1 (FS-104, and it cites §6 for the wrong thing, §11.5) |
| 7 | Related topics | none | navigation | 0 |

### 11.4 Tally and migrate first

**Tally, 75 sections in nine documents:** 38 confirmed, 22 partial, 6 NOT absorbed (`domain 001` §3,
`domain 005` §5, `domain 006` §1, §5, §7, `domain 009` §5), 9 navigation. Of the 42 sections a live document
cites by number: 21 confirmed, 17 partial, 2 NOT absorbed (`domain 005` §5, `domain 009` §5), 2
navigation. Only `domain 007` is fully confirmed (apart from its navigation section).

**Migrate first.** Each item is its own commit in B3, before any citation of the section is
touched, wording kept (rule (d)). M1 to M3 are required; M4 to M6 are owner choices, because no live
document cites the sections by number, and each has a "drop" alternative that loses only what the
row says.

| # | Content | Move to | Why | Then repoint |
|---|---|---|---|---|
| M1 | `domain 005` §5 (three instrument-validity checks) and §7 (disclosure rule) | FS-201, a new "Validity checks" subsection after System Behaviour, no renumbering | GDS-06 NFR-19 hands it to FS-201 and says it is not absorbed; today FS-201 cites it without stating it | R404, R408, FS-301, IP-2010, IP-3010; the `NFR-2810` and GDS-06 NFR-19 provenance text |
| M2 | `domain 008` §4 (advisor, not decider; anything beyond advisory is pending authorization) and the FS-side half of §6 | MSTR-003, a new §2a (no renumbering); the tag convention itself to the R500 index | 17 live documents depend on a constraint that no document outside the R5xx topics and one skill states; ADR-0030 covers only determinism and the `SessionAPI` path | R200-tier topics, R311, R500 index, R501, R503, R506, R507, R509, future-operations skill |
| M3 | `domain 002` §4 rows for resource economy, escalation discipline and time-to-decision, with the sentence that all six derive from data the engine already produces | FS-201 Scope, as a short "Deferred dimensions" list | FS-201 defers three dimensions it never defines; 13 documents cite §4 for "six dimensions" | R105, R202, R208, R211, R402, R403; FS-103, FS-105, FS-107, FS-202, FS-301 |
| M4 | `domain 001` §3 (objective classes) with the §4 step-to-class mapping | `docs/vignettes/00-vignette-framework.md`, beside "Authoring philosophy" | the only home of the taxonomy that MSTR-005 §4's chain still names | MSTR-005 §4 chain; FS-101 |
| M5 | `domain 009` §3 to §5 (translation chain, three principles, review cadence) | the same vignette framework file, a "Doctrine to content" subsection | `doctrinal_basis` ships as tags; the ROE-mapping rule and the cadence are not stated anywhere | FS-103, FS-104, R212, R213, R305 |
| M6 | `domain 006` §3 (change classes) and §6 (decision rights), the former future-work list references reworded to the backlog and the Release 2.0 plan | MSTR-006, new §3a and §6a | GDS-06 says it belongs with the MSTR governance documents; nothing was ever moved | GDS-06 merge-gate text; MSTR-005; MSTR-006; the doctrine research skill |

**Recorded gaps, no migration** (an owner decision or a backlog row already exists): the
longitudinal half of `domain 002` §7 (`BL-0303`, Release 2.0 plan F-31, GDS-07 OQ4); `domain 006` §1, §5
and §7 (accepted loss: no live document cites them); `domain 003` §4 "reusable templates, not one-offs"
and §7 "switch or tune the preset mid-exercise" (candidates for FS-108 and FS-111, no move needed);
`domain 009` §6's second item (preset names to research documents) has no backlog row and needs one.

### 11.5 Lessons from B1 for B3

1. **Short forms outnumber full forms, and the ID check will not match half of them.** With the ID
   column filled, the check finds `domain 005` anywhere (link text, file names, tables) but not
   `DOM-*`, `DOM-xxx`, "domain document", "domain framework", "Owning domain", or a bare
   `domains/`. Search for all of these and for the nine file basenames as well (20 feature
   specifications link them). `docs/INDEX.md` line 6 and MSTR-005's folder tree use `domains/`.
2. **Section numbers can be wrong at the source.** Of about 60 citations read in context, four are
   mis-attributed: R412 says `domain 002` §5 for the three assessment modes (it is §6); FS-104 says
   `domain 009` §6 for SSN dispersion presets as doctrine data (§3 to §4); MSTR-002 §2 cites
   `domain 001` for a heading "Plan-execute as the unit of learning" that exists only as MSTR-003 §3;
   FS-201 cites `domain 001` §4 for per-trainee progression (that is `domain 002` §7, and see finding 7).
   The map's "Successor" column says where the *content* went, so B3 reads the sentence, finds the
   content, then picks the successor; it does not map the number mechanically. About 110 of the
   roughly 175 section citations were not read in context; B3 reads each as it edits.
3. **Quoted text is not altered.** R208 quotes `domain 002` §4 ("time-to-decision... a proxy for...");
   `FR-10210`'s Rationale quotes `domain 004` §5. Keep the quotation and change only its attribution,
   to the successor that now holds the same words. That is why M1 and M3 keep the wording: the
   quotation must still be true at its new address. The label "domain 008 §6 tag:" in ten R500 files
   is a defined term, not a quotation; rename it once, in all ten files, the skill and the index.
4. **Rationale, Acceptance Criteria and Postconditions are not touched**, but the ID check will
   find ten of them (finding 2). A requirement's provenance clause ("GDS-06 NFR-9, absorbing
   `domain 007` §4") is not its meaning; the owner decides whether deleting the trailing clause is
   allowed (finding 2).
5. **A body-text citation with a confirmed successor is repointed, not marked "retired".** The
   successor is the one in the row, at section level (`domain 007` §4 becomes GDS-06 NFR-9, and GDS-08
   §5 for the display rules). A citation of a partial or NOT-absorbed section is repointed to the
   migrated location (§11.4), never to the GDS level that merely mentions it.
6. **Metadata blocks are where the count is.** "Dependencies", "Referenced By", "Feature Mapping"
   and "Related Topics" name a DOM in 20 feature specifications and 59 research topics. Replace a
   DOM in "Dependencies" or "Feature Mapping" with the GDS section or ADS of the first section
   that the document cites; drop it from "Referenced By" lists (they describe the retired
   document's own citers).
7. **Provenance text in the ladder** ("Absorbs `domain 005` §3–4", the merge-gate lines, the TRACE
   rows in GDS-10) is rule (b): keep the sentence. Whether it may keep the ID is finding 2.
8. **Work one folder per commit**, as B3 already says, in the order: M1 to M3, then
   `requirements/` (six Source lines), `architecture/` (7 files), `features/` (20), `research/`
   (59), `master/` and the skills (14), the rest (13).
9. **Run the gates after each commit**, as in B1d; do not leave the ID row for the last commit,
   because the check also lists broken links to the nine basenames, which is the only complete
   list of the files to touch.

### 11.6 Findings

1. **There are nine domain documents, not eight.** §4 (A2) and §5 (B3) say `domain 001`…`domain 008`.
   Declare all nine IDs; `domain 009` is cited by 21 live documents.
2. **Owner decision needed before B3: the ID check against provenance text in requirements.** Ten
   leaf-level mentions sit in Rationale (`FR-10110`, `FR-10210`, `NFR-2810`, `NFR-3010`–`NFR-3060`)
   and Postconditions (`FR-10210`), and about 40 lines of change notes, the heading "domain 002/004/005
   backfill" (in `requirements/01`, `02` and `03`) and candidate prose (`CR-19`–`CR-21`). §3 rule 9
   forbids rewording Description and Acceptance Criteria only, but the B1 practice and this
   packet's instruction extend to Rationale. Options: (a) allow B3 to delete the provenance
   clause "absorbing DOM-nnn §n" and reword the change notes, listing every such line in the pull
   request for `04` (recommended: none changes a requirement's meaning); (b) fill the ID column
   later, after `04` has done it. Without (a) or (b) B3 cannot be green.
3. **This file will fail the check after B3.** It is live. Every line in §4, §5 and §11 that names a
   DOM ID, and two the domains folder mentions in §4 and §5, become findings once the row exists. B3's last
   commit rewrites them mechanically (for example `domain 003` to `domain 003`, and the folder
   path to "the domains folder"); the instructions here were written plainly so that the table
   stays readable until then.
4. **No requirement is left without a source.** `FR-10110` Source (`domain 002` §§3–6): replace with
   MSTR-003 §8, GDS-05 `FR-A1`, GDS-07 §8 (FS-201 and ADR-0032 are already on the line).
   `FR-10210` (`domain 004` §§4–6): GDS-07 §8, GDS-05 `FR-A2`, `CR-21` and ADR-0033 (the §6 successors, so §6 is not dropped; FS-301 and ADR-0033 are on the
   line). `NFR-2810` (`domain 005` §3–§4): remove the clause; GDS-06 NFR-19 is already first. `CR-19`,
   `CR-20`: as `FR-10110` and `FR-10210`. `CR-21` (`domain 004` §6): FS-301 Scope, MSTR-006 §3.
5. **Code citations (for C4, and one for a real package).** `spacesim/session/assessment.py` cites
   `domain 002`/`domain 005` in comments (lines 2, 13, 33) and in `DISCLOSURE`, a string shown with
   every dimension in the competency report (lines 38 to 40: "Face validity only (domain 005 §5)"; "domain 002 §5").
   C4 is comments only, so that string needs its own small code package, with the report text
   re-checked; nothing in `spacesim/tests/` quotes the literal. `spacesim/tools/research_batch.py` line 6 is a docstring (C4).
6. **A skill cites the wrong folder.** The doctrine research skill's grounding row names the
   three domain files under `docs/master/`; they were never there. The same row relies on
   `domain 006`, which nothing absorbed. B5 or the skills pass in B3 repairs both.
7. **FS-201 promises a longitudinal per-trainee report that GDS-07 OQ4 and the White Cell manual
   say does not exist.** Its User Workflows and System Behaviour sections cite `domain 001` §4 and
   `domain 002` §5 for it. Repointing the citations will make the claim look sourced. Route to
   `06`/`04`; B3 does not change the claim.
8. **The domain layer is part of the traceability chain.** MSTR-005 §4 and skill 06 define
   training objective → domain document → research → ADS → feature specification; ROADMAP's
   feature and research-tier tables have an "Owning domain" column (about 15 rows);
   `feature-index.md` has a source column citing `domain 003` §6 twice. Retiring the layer needs a
   new top-of-chain. Recommended: the GDS section in the "Successor" column of the first section
   a document cites (for example FS-110: GDS-05 `FR-L3`), and "Owning domain" renamed "Grounding".
   The chain text is B3 (master) and B5 (skills).
9. **The ladder's absorption claims were made for GDS-06 to GDS-10 only.** GDS-00 to GDS-05
   predate `BL-0293`. This table is the first check of `domain 001`, `domain 003` and `domain 009` against
   the ladder (and of `domain 002` §4, §6, `domain 004` §1 to §3, §6 against anything but GDS-07). The
   GDS-06 and GDS-08 statements ("no other section has non-functional/UI content") hold, but
   GDS-08 §7.1 and §7.6 do carry `domain 003`'s White Cell surface (§3, §4).
10. **The plan's premises.** "Many cite them as requirement sources": six Source lines.
    "117 documents": 116 live (plus 16 frozen and two code files), none under `training/`.
    "Journal runs #197 to #204 say most was absorbed": true of the sections listed at the head of
    §11, not of the documents (38 of 75 sections confirmed).
11. **`domain 009` §6 is stale in one place.** It says `doctrine_basis:` is "not yet implemented";
    `doctrinal_basis` shipped (GDS-07 §5, 19 of 19 vignettes), but as topic tags, so §3's
    traceability aim and §6's second item stand. M5 states this.

**Rows for Fable's spot check (uncertain).** (1) `domain 002` §4 partial: FS-201's one-line reason per
deferred dimension may be enough to call it confirmed. (2) `domain 004` §6 partial: the ethics
boundary is a candidate requirement and an FS non-goal only; confirm no GDS or ADR states it.
(3) `domain 001` §4 and `domain 003` §3, §5, §6 confirmed from requirement titles and the GDS text; the
learning-path document and each `FR-43xx`/`FR-44xx` leaf were not read line by line. (4) `domain 007`
all confirmed from GDS-06 NFR-9 bullets and the `NFR-30xx` leaves; the browser suite's coverage
was not re-read. (5) `domain 009` §3 partial: the `doctrinal_basis` values were read in one
vignette and counted in 19, not read in all. (6) `domain 006` §3, §6 "homes" (intake stages, skills
README) were taken from `CLAUDE.md`, `BL-0293` and the plan, not from each skill. (7) The
migrate-first targets in M4 to M6 are recommendations; the choice of the vignette framework file
and MSTR-006 is Tier B judgment and may be overruled.

**Not independently verified** (an independent Sonnet agent did the spot check, because Fable was unavailable; it approved with two corrections, now applied): the MSTR-006 §6 "escalate" claim used for `domain 006` §6; each `FR-43xx`/`FR-44xx` leaf's text; and about 110 section citations not read in context.

## 12. Lint audit of the last 46 findings

Packet C3l (2026-12-04), read-only: no production or test code changed. After C3k,
`python3 -m ruff check --output-format concise .` (ruff 0.17.6) reports 46 findings in 13 rules.
Each was read in context and given one verdict: **defect** (wrong in some reachable case),
**deliberate** (correct as written, or a false positive), or **style** (a rewrite that is
provably equivalent). Line numbers are as of `a9724c9`.

**Result.** 0 defects, 28 deliberate, 18 style. No broad `except` is in `spacesim/engine/`. The
one broad `except` in the engine is `simulation.py:81` (ADR-0038: a failed handler is recorded as
an event, not raised); it already carries `# noqa: BLE001`. One defect was found *next to* a
finding, not in one. See §12.2 (`BL-0457`).

**Disposition key.** *C3m*: fix in the style packet (`BL-0458`). *noqa*: keep the code and add an
inline `# noqa: <code> — <reason>` in C3m. *ignore*: keep the code and add a global ruff ignore
(§12.3).

### 12.1 The 46 findings

| # | File:line | Rule | Verdict | Reason | Disposition |
|---|---|---|---|---|---|
| 1 | `.claude/skills/run-spacesim/driver.py:56` | BLE001 | deliberate | `wait_for` polls a starting server: `urlopen` raises `URLError`, `ConnectionResetError`, `RemoteDisconnected` or a timeout until it is up. The deadline bounds the loop, which then returns `False`. | noqa |
| 2 | `spacesim/content/bulk_import.py:126` | B023 | deliberate (false positive) | `_float` reads `block`, but it is called only in the same iteration, by the `objects.append({...})` below it. It is never stored or called after `block` changes. | noqa |
| 3 | `spacesim/engine/perturbations.py:190` | RUF007 | style | `_interp`: `itertools.pairwise(anchors)` yields the same consecutive pairs in the same order as `zip(anchors, anchors[1:])`, and none for fewer than two items. `anchors` is a module tuple. Both forms are lazy, so the early `return` is unchanged and no float is touched. | C3m (engine: determinism and baseline) |
| 4 | `spacesim/engine/simulation.py:265` | RUF007 | style | `replay_stepwise`: `pos` is a list; same pairs. `any()` short-circuits the same way, because both forms are lazy. | C3m (engine) |
| 5 | `spacesim/session/aar.py:86` | RUF007 | style | `worlds_at_times`: `ts` is a list of `int`; same pairs, same short-circuit. | C3m |
| 6 | `spacesim/session/inprocess.py:372` | BLE001 | deliberate | `inject_library` is a UI read of the shipped `content/inject_library.yaml`. A parse or shape error (`YAMLError`, `AttributeError` on a non-dict entry) gives an empty list instead of a 500. `test_inject_library_loads_nonempty` guards the shipped file. The empty result is cached and not logged; a log line would help, but this is not a defect. | noqa |
| 7 | `spacesim/session/inprocess.py:607` | BLE001 | deliberate (UI boundary) | `compute_maneuver` is a read-only preview for the planner form; any solver failure goes back as `{"error": ...}`. The tuple `(ValueError, Exception)` is redundant: `ValueError` is a subclass, so `except Exception` catches exactly the same set. | C3m: drop `ValueError`, add noqa |
| 8 | `spacesim/session/manager.py:473` | PLR0124 | deliberate | In `step`, `dt_sim_s != dt_sim_s` is the NaN test. Unlike `math.isnan`, it does not overflow on a huge `int` (`math.isnan(10**400)` raises `OverflowError`), so the suggested rewrite would change behaviour. | noqa |
| 9 | `spacesim/session/manager.py:721` | BLE001 | deliberate (validation boundary) | White's add-by-TLE: a malformed TLE or asset (pydantic `ValidationError` and others) becomes `(False, reason)`, not a 500. It runs only before start and writes nothing to the event log, so determinism is not exposed. | noqa |
| 10 | `spacesim/session/manager.py:763` | BLE001 | deliberate (validation boundary) | OMM add: `float()` of the element values, the Kepler solver (`mean_to_true`), `OrbitState`, `Asset`. Any failure is a refusal, as in #9. | noqa |
| 11 | `spacesim/session/manager.py:841` | BLE001 | deliberate (validation boundary) | `add_ground_asset`, the `BL-0124` remediation: a bad `owner`, `kind` or lat/long gives `Ack(ok=False)` instead of a 500. | noqa |
| 12 | `spacesim/session/manager.py:882` | BLE001 | deliberate (validation boundary) | `creator_set_state`: a missing `id` (`KeyError`), a non-dict entry (`TypeError`) or a `ValidationError` refuses the whole list atomically (FR-5120). | noqa |
| 13 | `spacesim/session/manager.py:903` | BLE001 | deliberate (validation boundary) | `creator_edit_asset`: the merged patch failing validation is a refusal (FR-5150). | noqa |
| 14 | `spacesim/session/manager.py:1027` | RUF012 | style | `_RECOVERY_STEPS` is only read (`list(self._RECOVERY_STEPS)` at line 1046; no other use in the repo). A tuple gives the same `list(...)` and cannot be mutated through the class. | C3m |
| 15 | `spacesim/session/manager.py:1169` | TRY004 | deliberate | `edit_inject` refuses a boolean `at_sim_t`. `InProcessSession.edit_inject` catches only `ValueError` and turns it into `Ack(ok=False)` and a 400, so a `TypeError` would escape as a 500. | ignore |
| 16 | `spacesim/session/manager.py:1303` | TRY004 | deliberate | `validate_save`: "save is not a JSON object". The `load_save` route catches `(ValueError, FileNotFoundError)` (`server.py:1265`, "never a 500 for an unusable save"). | ignore |
| 17 | `spacesim/session/manager.py:1319` | TRY004 | deliberate | `validate_save`: `seed`/`final_time` must be integers; same catcher as #16. | ignore |
| 18 | `spacesim/session/manager.py:1469` | TRY004 | deliberate | `fire_inject` refuses a boolean `at_sim_t`. `InProcessSession.fire_inject` catches `ValueError`, and `test_inject_at_sim_t_boolean_is_a_400_and_changes_nothing` pins the 400. | ignore |
| 19 | `spacesim/session/span_bounds.py:37` | TRY004 | deliberate | The module contract is "everything else raises `ValueError` (mapped to a 400)". `test_non_integer_guards` asserts `ValueError` for `True`, `False`, NaN, inf, `1.5` and `None`. | ignore |
| 20 | `spacesim/session/span_bounds.py:42` | TRY004 | deliberate | Same; the float branch. | ignore |
| 21 | `spacesim/session/span_bounds.py:44` | TRY004 | deliberate | Same; the non-string branch (`None`). | ignore |
| 22 | `spacesim/tests/test_activity_fog_matrix.py:271` | RUF015 | style | `next(r for r in ... if r["kind"] == "effect")` returns the same first match; the predicate is a pure dict read. With no match it raises `StopIteration` instead of `IndexError`, and the test fails either way. | C3m |
| 23 | `spacesim/tests/test_browser_console_rules.py:152` | BLE001 | deliberate | A test-server readiness poll: 200 tries, then `RuntimeError`. | noqa |
| 24 | `spacesim/tests/test_inject_rewind_rearm.py:270` | BLE001 | deliberate, too broad | Any exception from `from_state`, a regression included, becomes a skip. The realistic refusal is `ValueError`, and pydantic's `ValidationError` is one. The test passes today and is not skipped (checked). | C3m: narrow to `except ValueError` (test tightening; still passes, checked) |
| 25 | `spacesim/tests/test_origin_retag.py:366` | PLW1510 | style | The return code is returned and asserted to be `0` by the caller. `check=False` is the default, made explicit. | C3m |
| 26 | `spacesim/tests/test_phase_angle_gain.py:59` | RUF007 | style | `pairwise(vals)` on a list; same pairs inside `all()`. | C3m |
| 27 | `spacesim/tests/test_phase_angle_gain.py:70` | RUF007 | style | Same. | C3m |
| 28 | `spacesim/tests/test_reference_skyfield.py:35` | BLE001 | deliberate | This optional cross-check skips when skyfield's `load.timescale()` cannot get its data (offline). | noqa |
| 29 | `spacesim/tests/test_role_scope_enforcement.py:453` | B023 (`cell`) | deliberate (false positive) | `o()` is called only in the same inner iteration (`validate_order`/`issue_order`) and never stored. | noqa (one comment covers #29 to #31) |
| 30 | same line | B023 (`actor`) | deliberate (false positive) | Same. | noqa |
| 31 | same line | B023 (`verb`) | deliberate (false positive) | Same. | noqa |
| 32 | `spacesim/tests/test_run_tool_browser_lookup.py:23` | S102 | deliberate | `exec` runs only `find_chromium`, compiled from the AST of two checked-in scripts (`tools/record_walkthrough.py`, the skill driver), so the test can call it without importing Playwright or PIL. The input is repository source, not data. The server never loads test code, so no user or network input can reach it; the trust model is unaffected. | noqa |
| 33 | `spacesim/tests/test_self_contained_save.py:98` | B017 | style (test tightening) | After the file is deleted or renamed, `load_vignette` raises `FileNotFoundError` (`vignette.py:311`). `pytest.raises(FileNotFoundError)` keeps the test green (checked) and stops it passing on an unrelated error. | C3m |
| 34 | `spacesim/tests/test_test_origins.py:94` | FURB192 | style | `min()` of a set of ID strings equals `sorted(...)[0]`; tied items are equal strings. The line before asserts the set is not empty. | C3m |
| 35 | `spacesim/tests/test_test_origins.py:123` | PLW1510 | style | The return code is asserted (`in (0, 5)`); `check=False` made explicit. | C3m |
| 36 | `spacesim/tests/test_test_origins.py:133` | PLW1510 | style | The return code is asserted (`!= 0`); `check=False` made explicit. | C3m |
| 37 | `spacesim/tests/test_vignette_tutorials.py:990` | SIM115 | style | `Path(...).read_text(encoding="utf-8")` reads the same text and closes the file at once, not when garbage is collected. | C3m |
| 38 | `spacesim/tests/test_white_control_nonfinite.py:216` | FURB192 | style | `r.methods` is a non-empty set of method strings, so `min()` is the first item of `sorted()`. | C3m |
| 39 | `spacesim/tests/test_white_control_nonfinite.py:229` | FURB192 | style | Same. | C3m |
| 40 | `spacesim/tests/test_white_control_nonfinite.py:231` | FURB192 | style | Same. | C3m |
| 41 | `spacesim/version.py:18` | PLW1510 | style | The return code is checked (`if result.returncode == 0`), so `check=False` is exactly the current behaviour. | C3m |
| 42 | `spacesim/version.py:26` | S110 | deliberate | FR-5510's "never raises" contract: git missing (`FileNotFoundError`), not a repository (non-zero exit) and a timeout (`TimeoutExpired`) all fall back to `__version__`. The comment already names these cases. | noqa |
| 43 | `spacesim/version.py:26` | BLE001 | deliberate | Same line and reason as #42. | noqa (with #42) |
| 44 | `tools/build_coastlines.py:51` | BLE001 | deliberate | An offline generator. `_readboundarydata` is private Basemap API, and the country borders are optional. | noqa |
| 45 | `tools/record_walkthrough.py:67` | BLE001 | deliberate | `click_if` in the walkthrough recorder is best effort and returns `False`. | noqa |
| 46 | `tools/render_manual.py:501` | RUF015 | style | Same as #22. If ISS is missing, both forms fail the render. | C3m |

**Counts by verdict.** Defect 0. Deliberate 28: BLE001 14, TRY004 7, B023 4, PLR0124, S102,
S110. Style 18: RUF007 5, FURB192 4, PLW1510 4, RUF015 2, SIM115, RUF012, B017.

**Checked, not committed.** The 18 style rewrites, the narrowing in #24 and the noqa lines were
applied in a throwaway worktree. That run passed `test_determinism.py`,
`test_behaviour_baseline.py` (baseline JSON unchanged), every test file touched, and the AAR,
replay, ephemeris, telemetry, recovery and version tests. C3m must still run the whole suite.

### 12.2 Defect found next to a finding (`BL-0457`)

While checking #8, `step`'s `x != x` turned out to be overflow-safe, but its sibling is not.
`SessionManager._require_finite` (`manager.py:462`) calls `math.isfinite(value)` on an `int`,
which raises `OverflowError` for an integer above about 1.8e308. `advance_to`, `rewind_to` and
`undo_last` use it, and their `InProcessSession` wrappers catch only `ValueError`. So a White
request with a 309-digit integer returns 500 instead of 400. Nothing changes, and the session
stays usable afterwards. The route models type those fields `int` (`TimeRequest.t`,
`UndoRequest.n`), so JSON carries the integer through unchanged. `step` (a `float` field) and the
clock rate are not affected. Reproduction (read-only, at `a9724c9`):

```
$ python3 -c 'from spacesim.content.vignette import load_vignette; from spacesim.session.manager import SessionManager
m = SessionManager(load_vignette("leo-isr-denial"), seed=1); m.advance_to(10**400)'
OverflowError: int too large to convert to float        (rewind_to(10**400), undo_last(10**400): the same)
TestClient, White seat, started session: POST /advance {"t": 1 followed by 400 zeros} -> 500;
/rewind -> 500; /undo {"n": ...} -> 500; POST /advance {"t": 1} -> 400 (normal refusal)
```

The fix belongs in its own test-first package. Accept an `int` as finite before calling
`math.isfinite`; the span or count check then refuses it with a 400.

### 12.3 Recommended final configuration

After C3m merges, a plain `ruff check .` exits 0 with this change. Verified in the same worktree:
"All checks passed!".

```toml
[tool.ruff.lint]
extend-select = [ ...unchanged... ]   # still needed for the codes outside ruff's default set
# TRY004: ValueError is this project's refusal contract. Callers map it to HTTP 400 and tests
# assert it (span_bounds, validate_save, inject at_sim_t); a TypeError would become a 500.
ignore = ["TRY004"]
```

- **No per-file ignores.** Keep BLE001, B023, S102, S110 and PLR0124 live everywhere, so new code
  (the engine above all) is still checked. The 17 kept lines get an inline
  `# noqa: <code> — <reason>`, as the 9 existing `# noqa: BLE001` lines already do (one each in
  `engine/simulation.py`, `session/manager.py` and `tools/build_coastlines.py`; six in
  `content/vignette.py`). A `tools/**` per-file ignore was tried, and it made the existing
  noqa in `tools/build_coastlines.py:68` unused (RUF100, which is enforced). Inline comments
  avoid that.
- **CI.** Replace the report-only step and the grep-based enforced step with one blocking
  `ruff check .`, and update the `[tool.ruff.lint]` comment to match.
