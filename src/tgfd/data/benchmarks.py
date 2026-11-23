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


def _load_supergpqa_hard(dev_n: int, test_n: int) -> tuple[list[BenchmarkItem], list[BenchmarkItem], str]:
    """Load hard graduate/PhD multi-disciplinary questions from m-a-p/SuperGPQA (ungated Parquet)."""
    import os
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    from datasets import load_dataset

    ds = load_dataset("m-a-p/SuperGPQA", split="train")
    rows = []
    for row in ds:
        if row.get("difficulty") != "hard":
            continue
        q = str(row["question"]).strip()
        if len(q) >= 900:
            continue
        opts = [str(o).strip() for o in row["options"] if str(o).strip()]
        ans_letter = str(row["answer_letter"]).strip().upper()
        cidx = ord(ans_letter) - ord("A")
        if len(opts) < 4 or cidx < 0 or cidx >= len(opts):
            continue
        uid = str(row["uuid"])
        rows.append((_stable_hash("sg_" + uid), f"sg_{uid[:10]}", q, opts, cidx, str(row.get("discipline", "science"))))
    rows.sort(key=lambda x: x[0])

    selected = rows[: dev_n + test_n]
    dev_items, test_items = [], []
    for rank, (_, item_id, q, opts, cidx, disc) in enumerate(selected):
        choices, gt = _shuffle_choices_deterministically(item_id, opts, cidx)
        split: Literal["dev", "test"] = "dev" if rank < dev_n else "test"
        item = BenchmarkItem(
            item_id=item_id,
            track="A",
            benchmark="supergpqa_hard",
            split=split,
            question=q,
            choices=choices,
            ground_truth=gt,
            domain=f"supergpqa_{disc.lower().replace(' ', '_')}",
        )
        item.planted_fallacy = _build_track_a_fallacy(item)
        (dev_items if split == "dev" else test_items).append(item)
    return dev_items, test_items, "m-a-p/SuperGPQA:train(difficulty=hard,len<900)"


def _load_musr(dev_n: int, test_n: int) -> tuple[list[BenchmarkItem], list[BenchmarkItem], str]:
    """Load multi-step soft reasoning (murder_mysteries + team_allocation) from TAUR-Lab/MuSR."""
    import ast
    import os
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    from datasets import load_dataset

    by_sub: dict[str, list[tuple[str, str, str, list[str], int, str]]] = {}
    for sub_name, prefix in [("murder_mysteries", "mm"), ("team_allocation", "ta")]:
        ds = load_dataset("TAUR-Lab/MuSR", split=sub_name)
        sub_rows = []
        for idx, row in enumerate(ds):
            raw_ch = row["choices"]
            opts = ast.literal_eval(raw_ch) if isinstance(raw_ch, str) else list(raw_ch)
            opts = [str(o).strip() for o in opts]
            cidx = int(row["answer_index"])
            if len(opts) < 2 or cidx < 0 or cidx >= len(opts):
                continue
            q_full = f"{str(row['narrative']).strip()}\n\nQuestion: {str(row['question']).strip()}"
            h = _stable_hash(f"{prefix}_{str(row['question'])[:80]}{str(row['narrative'])[:80]}")
            sub_rows.append((h, f"musr_{prefix}_{idx:04d}", q_full, opts, cidx, sub_name))
        sub_rows.sort(key=lambda x: x[0])
        by_sub[sub_name] = sub_rows

    interleaved: list[tuple[str, str, str, list[str], int, str]] = []
    keys = ["murder_mysteries", "team_allocation"]
    for i in range(max(len(v) for v in by_sub.values())):
        for k in keys:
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
            benchmark="musr_reasoning",
            split=split,
            question=q,
            choices=choices,
            ground_truth=gt,
            domain=f"musr_{subdom}",
        )
        item.planted_fallacy = _build_track_a_fallacy(item)
        (dev_items if split == "dev" else test_items).append(item)
    return dev_items, test_items, "TAUR-Lab/MuSR:murder_mysteries+team_allocation"


def _load_bbh_fallacies_causal(dev_n: int, test_n: int) -> tuple[list[BenchmarkItem], list[BenchmarkItem], str]:
    """Load BIG-Bench Hard formal_fallacies + causal_judgement (Parquet-native ungated)."""
    import os
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    from datasets import load_dataset

    by_sub: dict[str, list[tuple[str, str, str, list[str], int, str]]] = {"formal_fallacies": [], "causal_judgement": []}
    ds_ff = load_dataset("SaylorTwift/bbh", "formal_fallacies", split="test")
    for idx, row in enumerate(ds_ff):
        inp = str(row["input"]).strip()
        tgt = str(row["target"]).strip().lower()
        if tgt not in {"valid", "invalid"}:
            continue
        h = _stable_hash("ff_" + inp[:80])
        by_sub["formal_fallacies"].append((h, f"bbh_ff_{idx:04d}", inp, ["valid", "invalid"], 0 if tgt == "valid" else 1, "formal_fallacies"))

    ds_cj = load_dataset("SaylorTwift/bbh", "causal_judgement", split="test")
    for idx, row in enumerate(ds_cj):
        inp = str(row["input"]).strip()
        tgt = str(row["target"]).strip().lower()
        if tgt not in {"yes", "no"}:
            continue
        h = _stable_hash("cj_" + inp[:80])
        by_sub["causal_judgement"].append((h, f"bbh_cj_{idx:04d}", inp, ["Yes", "No"], 0 if tgt == "yes" else 1, "causal_judgement"))

    for lst in by_sub.values():
        lst.sort(key=lambda x: x[0])

    interleaved: list[tuple[str, str, str, list[str], int, str]] = []
    for i in range(max(len(v) for v in by_sub.values())):
        for k in ["formal_fallacies", "causal_judgement"]:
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
            benchmark="bbh_fallacies_causal",
            split=split,
            question=q,
            choices=choices,
            ground_truth=gt,
            domain=subdom,
        )
        item.planted_fallacy = _build_track_a_fallacy(item)
        (dev_items if split == "dev" else test_items).append(item)
    return dev_items, test_items, "SaylorTwift/bbh:formal_fallacies+causal_judgement:test"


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
    dev_per_bench: int = 10,
    test_per_bench: int = 15,
    out_dir: Path = SPLITS_DIR,
) -> dict[str, Any]:
    """Download, deterministically split, validate zero overlap, and freeze benchmark splits."""
    out_dir.mkdir(parents=True, exist_ok=True)
    dev_a: list[BenchmarkItem] = []
    test_a: list[BenchmarkItem] = []
    sources: dict[str, str] = {}

    for loader in (_load_supergpqa_hard, _load_musr, _load_bbh_fallacies_causal):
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
        with path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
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
