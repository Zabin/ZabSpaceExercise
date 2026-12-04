"""IP-1096 — the competency report's disclosure cites live sources, not retired documents.

``session/assessment.py::DISCLOSURE`` is shown with every dimension of the competency report
(FS-201, ``FR-10110``). It must name no document declared retired in ``docs/INDEX.md`` and must
cite where the validity checks and the no-aggregation rule now live: FS-201 "Validity checks" and
GDS-05 ``FR-A1`` (``BL-0453``).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from spacesim.content.vignette import load_vignette
from spacesim.session import assessment
from spacesim.session.manager import SessionManager

ROOT = Path(__file__).resolve().parents[2]
DOCS_INDEX = ROOT / "docs" / "INDEX.md"


def _retired_entries() -> list[tuple[str, bool]]:
    """(text, is_id) for every row of the `## Retired documents` table in ``docs/INDEX.md``:
    each former ID, each former file's name, and each former folder's path."""
    lines = DOCS_INDEX.read_text(encoding="utf-8").split("\n")
    start = lines.index("## Retired documents")
    out: list[tuple[str, bool]] = []
    for line in lines[start + 1:]:
        if re.match(r"^#{1,2}\s", line):
            break
        cells = [c.strip().strip("`").strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0] in ("Former path", "") or set(cells[0]) <= set("-: "):
            continue
        path, doc_id = cells[0].rstrip("/"), cells[1]
        out.append((path.rsplit("/", 1)[-1] if path.endswith(".md") else path, False))
        if doc_id:
            out.append((doc_id, True))
    return out


@pytest.mark.verifies("FR-10110")
def test_retired_entries_are_read_from_the_docs_index():
    """Guards the test below against passing vacuously: the table parses and holds the retired
    validation and assessment domain documents' IDs."""
    ids = {text for text, is_id in _retired_entries() if is_id}
    assert len(ids) >= 9
    assert all(i.startswith("DOM-") for i in ids)


@pytest.mark.verifies("FR-10110")
def test_disclosure_names_no_retired_document():
    for text, is_id in _retired_entries():
        rx = re.compile(r"(?<![\w-])" + re.escape(text) + r"(?![\w-])") if is_id else re.compile(re.escape(text))
        assert not rx.search(assessment.DISCLOSURE), f"DISCLOSURE names retired {text!r}"


@pytest.mark.verifies("FR-10110")
def test_disclosure_cites_fs201_validity_checks_and_gds05_fr_a1():
    d = assessment.DISCLOSURE
    assert "FS-201 Validity checks" in d
    assert "GDS-05 FR-A1" in d
    assert "ADR-0032" in d


@pytest.mark.verifies("FR-10110")
def test_disclosure_keeps_its_meaning_and_every_report_carries_it_verbatim():
    d = assessment.DISCLOSURE
    for phrase in (
        "Face validity only",
        "first-cut design choices, not empirically validated thresholds",
        "Not a leaderboard score",
        "dimensions are not commensurable and are never aggregated",
    ):
        assert phrase in d
    mgr = SessionManager(load_vignette("leo-isr-denial"), seed=1)
    mgr.start()
    report = assessment.assessment_report(mgr)
    assert [report[cell]["disclosure"] for cell in ("blue", "red")] == [d, d]
