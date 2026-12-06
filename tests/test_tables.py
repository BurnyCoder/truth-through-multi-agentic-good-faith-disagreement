"""Tests for script-generated tables: Markdown/Typst rendering and marker splicing (no hand-typed numbers)."""

from __future__ import annotations

from pathlib import Path

from tgfd.eval.tables import splice, to_markdown, to_typst


def test_markdown_and_typst_rendering_escapes_markup() -> None:
    table = (["Run", "Value"], [["R04 [GFD] *x*", "a|b"]])
    md = to_markdown(table)
    assert md.splitlines()[0] == "| Run | Value |"
    assert r"a\|b" in md  # Pipes are escaped so Markdown cells do not split.
    typ = to_typst("demo_table", table)
    assert typ.startswith("#let demo-table = table(")
    assert r"\[GFD\]" in typ and r"\*x\*" in typ  # Typst markup characters are escaped.


def test_splice_replaces_only_between_markers(tmp_path: Path) -> None:
    p = tmp_path / "doc.md"
    p.write_text("intro\n<!-- BEGIN:t -->\nold\n<!-- END:t -->\noutro\n", encoding="utf-8")
    assert splice(p, {"t": "| new |"}) is True
    assert p.read_text(encoding="utf-8") == "intro\n<!-- BEGIN:t -->\n| new |\n<!-- END:t -->\noutro\n"
    assert splice(p, {"t": "| new |"}) is False  # Idempotent: a second run changes nothing.


def test_splice_fills_empty_marker_pair(tmp_path: Path) -> None:
    p = tmp_path / "doc.md"
    p.write_text("a\n<!-- BEGIN:t -->\n<!-- END:t -->\nb\n", encoding="utf-8")
    assert splice(p, {"t": "| x |"}) is True
    assert p.read_text(encoding="utf-8") == "a\n<!-- BEGIN:t -->\n| x |\n<!-- END:t -->\nb\n"
