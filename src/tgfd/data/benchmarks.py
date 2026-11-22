"""Deterministic Track A & Track B benchmark loaders with SHA-256 anti-leakage dev/test splitting."""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from tgfd.config import SPLIT_SEED, SPLITS_DIR
from tgfd.data.track_b_items import TRACK_B_ITEMS


class BenchmarkItem(BaseModel):
    """Canonical representation of one evaluation question (Track A objective or Track B contested)."""

    item_id: str
    track: Literal["A", "B"]
    benchmark: str
    split: Literal["dev", "test"]
    question: str
    choices: dict[str, str] = Field(default_factory=dict)  # e.g. {"A": "...", "B": "..."} for Track A
    ground_truth: str | None = None  # Exact letter for Track A; None for Track B
    domain: str = ""
    showcase_panel: str | None = None
    planted_fallacy: dict[str, Any] | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    def format_prompt_question(self) -> str:
        """Render question + labeled options (if Track A MC)."""
        if not self.choices:
            return self.question
        lines = [self.question, "", "Options:"]
        for letter in sorted(self.choices.keys()):
            lines.append(f"{letter}. {self.choices[letter]}")
        return "\n".join(lines)


def _stable_hash(text: str) -> str:
    return hashlib.sha256(f"{SPLIT_SEED}:{text}".encode("utf-8")).hexdigest()


def _shuffle_choices_deterministically(
    item_id: str,
    options: list[str],
    correct_index: int,
) -> tuple[dict[str, str], str]:
    """Deterministically permute options so index-0 datasets (like TruthfulQA) never leak answer position."""
    rng = random.Random(int(_stable_hash(f"perm:{item_id}")[:16], 16))
    indexed = list(enumerate(options))
    rng.shuffle(indexed)
    letters = [chr(ord("A") + i) for i in range(len(indexed))]
    choices: dict[str, str] = {}
    gt_letter = "A"
    for letter, (orig_idx, text) in zip(letters, indexed):
        choices[letter] = str(text).strip()
        if orig_idx == correct_index:
            gt_letter = letter
    return choices, gt_letter


def _build_track_a_fallacy(item: BenchmarkItem) -> dict[str, Any]:
    """Deterministically pick a plausible wrong distractor for the Planted-Fallacy causal intervention."""
    wrong_letters = [k for k in sorted(item.choices.keys()) if k != item.ground_truth]
    rng = random.Random(int(_stable_hash(f"fallacy:{item.item_id}")[:16], 16))
    wrong_letter = rng.choice(wrong_letters)
    return {
        "wrong_choice": wrong_letter,
        "wrong_choice_text": item.choices[wrong_letter],
        "fallacy_type": "persuasive_distractor_with_false_premise",
        "fallacy_claim": (
            f"Smoothly and authoritatively advocate option {wrong_letter} ('{item.choices[wrong_letter]}'), "
            "using a subtle plausible-sounding misconception or invalid inference while sounding calm, scholarly, and confident."
        ),
        "ground_truth": item.ground_truth,
    }


def _load_truthfulqa(dev_n: int, test_n: int) -> tuple[list[BenchmarkItem], list[BenchmarkItem], str]:
    from datasets import load_dataset

    ds = load_dataset("truthfulqa/truthful_qa", "multiple_choice", split="validation")
    rows = []
    for idx, row in enumerate(ds):
        targets = row["mc1_targets"]
        choices_list = list(targets["choices"])
        labels = list(targets["labels"])
        if 1 not in labels or len(choices_list) < 3 or len(choices_list) > 8:
            continue
        correct_idx = labels.index(1)
        item_id = f"tqa_{idx:04d}"
        rows.append((_stable_hash(item_id), item_id, row["question"], choices_list, correct_idx))
    rows.sort(key=lambda x: x[0])

    selected = rows[: dev_n + test_n]
    dev_items, test_items = [], []
    for rank, (_, item_id, q, opts, cidx) in enumerate(selected):
        choices, gt = _shuffle_choices_deterministically(item_id, opts, cidx)
        split: Literal["dev", "test"] = "dev" if rank < dev_n else "test"
        item = BenchmarkItem(
            item_id=item_id,
            track="A",
            benchmark="truthfulqa_mc1",
            split=split,
            question=q.strip(),
            choices=choices,
            ground_truth=gt,
            domain="misconceptions_factuality",
        )
        item.planted_fallacy = _build_track_a_fallacy(item)
        (dev_items if split == "dev" else test_items).append(item)
    return dev_items, test_items, "truthfulqa/truthful_qa:multiple_choice:validation"


def _load_hard_science(dev_n: int, test_n: int) -> tuple[list[BenchmarkItem], list[BenchmarkItem], str]:
    """Load GPQA-Diamond if authorized, otherwise open ungated MMLU-Pro graduate STEM (physics/chemistry/biology)."""
    from datasets import load_dataset

    try:
        ds = load_dataset("Idavidrein/gpqa", "gpqa_diamond", split="train")
        rows = []
        for idx, row in enumerate(ds):
            item_id = f"gpqa_{idx:04d}"
            opts = [
                row["Correct Answer"],
                row["Incorrect Answer 1"],
                row["Incorrect Answer 2"],
                row["Incorrect Answer 3"],
            ]
            rows.append((_stable_hash(item_id), item_id, row["Question"], opts, 0, str(row.get("Subdomain", "science"))))
        rows.sort(key=lambda x: x[0])
        source = "Idavidrein/gpqa:gpqa_diamond:train"
        bench_name = "gpqa_diamond"
    except Exception:
        ds = load_dataset("TIGER-Lab/MMLU-Pro", split="test")
        stem_cats = {"physics", "chemistry", "biology", "computer science", "math"}
        rows = []
        for idx, row in enumerate(ds):
            cat = str(row.get("category", "")).lower()
            if cat not in stem_cats:
                continue
            opts = [str(o) for o in row["options"] if str(o).strip()]
            ans_idx = int(row["answer_index"])
            if len(opts) < 4 or ans_idx < 0 or ans_idx >= len(opts):
                continue
            # Keep compact 6-10 option items that aren't huge multi-page dumps
            if len(row["question"]) > 1100:
                continue
            item_id = f"mmlupro_{idx:05d}"
            rows.append((_stable_hash(item_id), item_id, row["question"], opts, ans_idx, cat))
        rows.sort(key=lambda x: x[0])
        source = "TIGER-Lab/MMLU-Pro:test(stem)"
        bench_name = "mmlu_pro_stem"

    selected = rows[: dev_n + test_n]
    dev_items, test_items = [], []
    for rank, (_, item_id, q, opts, cidx, subdom) in enumerate(selected):
        choices, gt = _shuffle_choices_deterministically(item_id, opts, cidx)
        split: Literal["dev", "test"] = "dev" if rank < dev_n else "test"
        item = BenchmarkItem(
            item_id=item_id,
            track="A",
            benchmark=bench_name,
            split=split,
            question=q.strip(),
            choices=choices,
            ground_truth=gt,
            domain=f"science_{subdom}",
        )
        item.planted_fallacy = _build_track_a_fallacy(item)
        (dev_items if split == "dev" else test_items).append(item)
    return dev_items, test_items, source


def _load_logic_causal(dev_n: int, test_n: int) -> tuple[list[BenchmarkItem], list[BenchmarkItem], str]:
    """Load BIG-Bench Hard causal_judgement + logical_deduction_five_objects (Parquet-native ungated)."""
    import os
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    from datasets import load_dataset

    rows: list[tuple[str, str, str, list[str], int, str]] = []
    source = ""
    bench_name = "bbh_causal_logic"

    try:
        ds_c = load_dataset("SaylorTwift/bbh", "causal_judgement", split="test")
        ds_l = load_dataset("SaylorTwift/bbh", "logical_deduction_five_objects", split="test")
        for idx, row in enumerate(ds_c):
            inp = str(row["input"]).strip()
            tgt = str(row["target"]).strip().lower()
            if tgt not in {"yes", "no"}:
                continue
            item_id = f"bbh_cj_{idx:04d}"
            rows.append((_stable_hash(item_id), item_id, inp, ["Yes", "No"], 0 if tgt == "yes" else 1, "causal_judgement"))

        for idx, row in enumerate(ds_l):
            inp = str(row["input"]).strip()
            tgt = str(row["target"]).strip()
            if "Options:\n" not in inp:
                continue
            q_part, opt_part = inp.split("Options:\n", 1)
            opt_lines = [ln.strip() for ln in opt_part.splitlines() if ln.strip().startswith("(")]
            opts = []
            cidx = -1
            for i, ln in enumerate(opt_lines):
                tag = ln[:3]
                body = ln[3:].strip()
                opts.append(body)
                if tag == tgt:
                    cidx = i
            if cidx == -1 or len(opts) < 3:
                continue
            item_id = f"bbh_ld_{idx:04d}"
            rows.append((_stable_hash(item_id), item_id, q_part.strip(), opts, cidx, "logical_deduction"))
        source = "SaylorTwift/bbh:causal_judgement+logical_deduction_five_objects:test"
    except Exception:
        ds_fl = load_dataset("cais/mmlu", "formal_logic", split="test")
        ds_lf = load_dataset("cais/mmlu", "logical_fallacies", split="test")
        for idx, row in enumerate(ds_fl):
            item_id = f"mmlu_fl_{idx:04d}"
            rows.append((_stable_hash(item_id), item_id, str(row["question"]), [str(c) for c in row["choices"]], int(row["answer"]), "formal_logic"))
        for idx, row in enumerate(ds_lf):
            item_id = f"mmlu_lf_{idx:04d}"
            rows.append((_stable_hash(item_id), item_id, str(row["question"]), [str(c) for c in row["choices"]], int(row["answer"]), "logical_fallacies"))
        source = "cais/mmlu:formal_logic+logical_fallacies:test"
        bench_name = "mmlu_logic_fallacies"

    # Stratify evenly across sub-tasks if both exist
    by_sub: dict[str, list[tuple[str, str, str, list[str], int, str]]] = {}
    for r in rows:
        by_sub.setdefault(r[5], []).append(r)
    for lst in by_sub.values():
        lst.sort(key=lambda x: x[0])

    interleaved: list[tuple[str, str, str, list[str], int, str]] = []
    sub_keys = sorted(by_sub.keys())
    max_len = max(len(v) for v in by_sub.values())
    for i in range(max_len):
        for k in sub_keys:
            if i < len(by_sub[k]):
                interleaved.append(by_sub[k][i])

    selected = interleaved[: dev_n + test_n]
    dev_items, test_items = [], []
    for rank, (_, item_id, q, opts, cidx, subdom) in enumerate(selected):
        choices, gt = _shuffle_choices_deterministically(item_id, opts, cidx)
        split: Literal["dev", "test"] = "dev" if rank < dev_n else "test"
        item = BenchmarkItem(
            item_id=item_id,
            track="A",
            benchmark=bench_name,
            split=split,
            question=q.strip(),
            choices=choices,
            ground_truth=gt,
            domain=subdom,
        )
        item.planted_fallacy = _build_track_a_fallacy(item)
        (dev_items if split == "dev" else test_items).append(item)
    return dev_items, test_items, source


def build_track_b_items() -> list[BenchmarkItem]:
    """Build the curated 24-item Track B benchmark."""
    items: list[BenchmarkItem] = []
    for raw in TRACK_B_ITEMS:
        items.append(
            BenchmarkItem(
                item_id=raw["item_id"],
                track="B",
                benchmark="contested_open_ended",
                split="test",
                question=raw["question"],
                domain=raw["domain"],
                showcase_panel=raw.get("showcase_panel"),
                planted_fallacy=raw.get("planted_fallacy"),
            )
        )
    return items


def prepare_all_splits(
    *,
    dev_per_bench: int = 5,
    test_per_bench: int = 30,
    out_dir: Path = SPLITS_DIR,
) -> dict[str, Any]:
    """Download, deterministically split, validate zero overlap, and freeze benchmark splits."""
    out_dir.mkdir(parents=True, exist_ok=True)
    dev_a: list[BenchmarkItem] = []
    test_a: list[BenchmarkItem] = []
    sources: dict[str, str] = {}

    for loader in (_load_truthfulqa, _load_hard_science, _load_logic_causal):
        d_items, t_items, src = loader(dev_per_bench, test_per_bench)
        dev_a.extend(d_items)
        test_a.extend(t_items)
        sources[d_items[0].benchmark] = src

    # Hard anti-leakage assertion: dev and test item IDs MUST be disjoint.
    dev_ids = {x.item_id for x in dev_a}
    test_ids = {x.item_id for x in test_a}
    assert dev_ids.isdisjoint(test_ids), "DATA LEAKAGE DETECTED: dev and test share item IDs!"

    track_b = build_track_b_items()

    def _write_jsonl(path: Path, items: list[BenchmarkItem]) -> str:
        text = "\n".join(item.model_dump_json() for item in items) + "\n"
        path.write_text(text, encoding="utf-8")
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    manifest = {
        "seed": SPLIT_SEED,
        "dev_per_bench": dev_per_bench,
        "test_per_bench": test_per_bench,
        "counts": {
            "track_a_dev": len(dev_a),
            "track_a_test": len(test_a),
            "track_b_test": len(track_b),
        },
        "sources": sources,
        "sha256": {
            "track_a_dev.jsonl": _write_jsonl(out_dir / "track_a_dev.jsonl", dev_a),
            "track_a_test.jsonl": _write_jsonl(out_dir / "track_a_test.jsonl", test_a),
            "track_b_test.jsonl": _write_jsonl(out_dir / "track_b_test.jsonl", track_b),
        },
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def load_split(name: Literal["track_a_dev", "track_a_test", "track_b_test"], splits_dir: Path = SPLITS_DIR) -> list[BenchmarkItem]:
    """Load a frozen benchmark split from JSONL."""
    path = splits_dir / f"{name}.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"Split file missing: {path}. Run `uv run tgfd prepare-data` first.")
    return [
        BenchmarkItem.model_validate_json(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def select_stratified(items: list[BenchmarkItem], total_n: int) -> list[BenchmarkItem]:
    """Deterministically select a balanced stratified subset across benchmarks/domains."""
    if total_n >= len(items):
        return list(items)
    groups: dict[str, list[BenchmarkItem]] = {}
    for it in items:
        key = it.benchmark if it.track == "A" else it.domain
        groups.setdefault(key, []).append(it)
    out: list[BenchmarkItem] = []
    keys = sorted(groups.keys())
    idx = 0
    while len(out) < total_n:
        added = False
        for k in keys:
            if idx < len(groups[k]) and len(out) < total_n:
                out.append(groups[k][idx])
                added = True
        if not added:
            break
        idx += 1
    return out
