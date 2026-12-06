"""Claims-consistency tests (review_06): numbers shown in README.md, reports/summary.md and reports/paper.typ must
come from results/summary_metrics.json via `uv run tgfd analyze`, and claims retracted by review_06 must not return.

Global context: `tgfd.eval.tables` renders every results table from the bundle and splices it between
`<!-- BEGIN:<name> -->` / `<!-- END:<name> -->` markers (Markdown) or writes `reports/generated/tables.typ` (Typst,
imported by the paper). These tests fail whenever a document or the bundle changes without re-running the analysis,
so a hand-edited number cannot silently diverge from the raw results.
"""

from __future__ import annotations

import json
import re

import pytest

from tgfd.config import PROJECT_ROOT, REPORTS_DIR, RESULTS_DIR
from tgfd.eval.tables import TABLES, to_markdown, to_typst

BUNDLE_PATH = RESULTS_DIR / "summary_metrics.json"
LEDGER_PATH = RESULTS_DIR / "budget_ledger.json"
DOCS = {"README.md": PROJECT_ROOT / "README.md", "summary.md": REPORTS_DIR / "summary.md", "paper.typ": REPORTS_DIR / "paper.typ"}
MARKDOWN_DOCS = ("README.md", "summary.md")
# Phrases that review_06 showed to be false or misleading (see reports/reviews/review_06_independent_audit.md).
RETRACTED = (
    "all testable",  # H3 is FALSIFIED only under the literal rule; H2's falsifying clause rests on a failed manipulation check.
    "length-matched",  # R11 inputs were cut to equal length but kept different sections (Cruxes 0/16 vs 12/16).
    "genuine, reproducible value",  # The ITT instrument works equally for random personas (R07) and a homogeneous panel (R09c).
    "Nixon 5-bin",  # compute_adaptive_ece is Roelofs' top-label ECE^EM_BIN, not Nixon et al.'s classwise ACE.
    "Nixon adapt",
    "46.3K",  # Old token figures mixed Track A+B for debates with Track A only for SC-Matched.
    "2.85×",
)

pytestmark = pytest.mark.skipif(not BUNDLE_PATH.exists(), reason="run `uv run tgfd analyze` first")


def _bundle() -> dict:
    return json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))


def _text(doc: str) -> str:
    return DOCS[doc].read_text(encoding="utf-8")


@pytest.mark.parametrize("doc", MARKDOWN_DOCS)
def test_spliced_markdown_tables_equal_regenerated_tables(doc: str) -> None:
    text, b, found = _text(doc), _bundle(), set()
    for name, fn in TABLES.items():
        m = re.search(rf"<!-- BEGIN:{name} -->\n(.*?)\n<!-- END:{name} -->", text, re.S)
        if m:
            found.add(name)
            assert m.group(1) == to_markdown(fn(b)), f"{doc}: table '{name}' is stale; run `uv run tgfd analyze`"
    assert {"master_table", "hypothesis_scorecard"} <= found, f"{doc} must embed the generated master table and scorecard"


def test_paper_uses_generated_typst_tables() -> None:
    typ, b = _text("paper.typ"), _bundle()
    assert '#import "generated/tables.typ"' in typ
    generated = (REPORTS_DIR / "generated" / "tables.typ").read_text(encoding="utf-8")
    for name, fn in TABLES.items():
        try:
            table = fn(b)
        except (KeyError, StopIteration):
            continue  # Same skip rule as write_tables: inputs absent (e.g. R12 tables before the replicates exist).
        assert to_typst(name, table) in generated, f"tables.typ '{name}' is stale; run `uv run tgfd analyze`"
    for name in ("master-table", "hypothesis-scorecard", "h3-estimators", "aggregator", "r11-audits"):
        assert f"#{name}" in typ, f"paper.typ does not place the generated table '{name}'"


@pytest.mark.parametrize("doc", list(DOCS))
def test_retracted_claims_do_not_reappear(doc: str) -> None:
    text = _text(doc)
    hits = [p for p in RETRACTED if p.lower() in text.lower()]
    assert not hits, f"{doc} still contains retracted claims: {hits}"


@pytest.mark.parametrize("doc", list(DOCS))
def test_prose_headline_numbers_match_results(doc: str) -> None:
    """Numbers that appear in running text (not only in generated tables) must equal the bundle / ledger values."""
    text, b = _text(doc), _bundle()
    h3 = next(h for h in b["hypotheses"] if h["id"] == "H3")
    frozen = h3["estimator_table"][0]  # First row is the frozen pre-results estimator named by the literal rule.
    assert f"{frozen['gfd']:.4f}" in text and f"{frozen['adv']:.4f}" in text, f"{doc}: frozen-estimator ECE values missing or stale"
    legacy = b["audit_06"]["r11_composition"]["legacy"]["GFD-Full"]
    assert f"{legacy['sections_surviving']['Cruxes']}/{legacy['sections_present']['Cruxes']}" in text, f"{doc}: R11 Cruxes-survival count missing"
    ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    assert f"{ledger['spent_usd']:.4f}" in text, f"{doc}: total ledger spend ${ledger['spent_usd']:.4f} missing or stale"
    r12_usd = sum(v for k, v in ledger["by_run_usd"].items() if k.startswith("R12_"))
    if r12_usd:
        assert f"{r12_usd:.4f}" in text, f"{doc}: R12 spend ${r12_usd:.4f} missing or stale"


@pytest.mark.parametrize("doc", list(DOCS))
def test_r12_prose_numbers_match_results(doc: str) -> None:
    """R12 numbers quoted in running text (pooled accuracies, override and mobility counts, ECE) must match the bundle."""
    sr = _bundle().get("seed_replication") or {}
    if "per_seed" not in sr:
        pytest.skip("R12 replicates not analysed yet")
    text, pooled = _text(doc), sr["pooled"]
    for name in ("gfd_full", "vanilla_mad", "adversarial_zerosum", "sc_matched"):
        assert f"{100 * pooled[name]['accuracy']:.1f}%" in text, f"{doc}: pooled R12 accuracy of {name} missing or stale"
    if doc == "summary.md":
        return  # The summary quotes only the pooled accuracies; the rest is in its generated tables.
    o, rm = sr["ra1"]["overrides"], sr["rm1"]["pooled"]
    assert f"{o['r_to_w']}–{o['w_to_r']}" in text, f"{doc}: R12 override count missing or stale"
    for name in ("gfd_full", "vanilla_mad"):
        assert f"{rm[name]['any_change']}/{rm[name]['pairs']}" in text, f"{doc}: R12 answer-change count of {name} missing or stale"
    e = sr["rh3"]["ece_frozen"]
    assert f"{e['ece_a']:.4f}" in text and f"{e['ece_b']:.4f}" in text, f"{doc}: pooled frozen ECE missing or stale"
