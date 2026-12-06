"""Unified, resumable multi-agent deliberation engine covering all preregistered runs R00-R11."""

from __future__ import annotations

import asyncio
import hashlib
import json
import random
import subprocess
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel

from tgfd.config import RUNS_DIR
from tgfd.data.benchmarks import BenchmarkItem
from tgfd.protocols.prompts import (
    PROMPT_VERSION,
    adversarial_system,
    build_confederate_addendum,
    decoy_strawman_system,
    gfd_round_system,
    pairwise_audit_system,
    prompt_bundle_hash,
    round0_prior_system,
    single_direct_system,
    single_self_steelman_system,
    synthesizer_system,
    vanilla_mad_system,
)
from tgfd.protocols.spawner import (
    build_adversarial_personas,
    build_homogeneous_personas,
    build_random_personas,
    spawn_epistemic_panel,
    swap_personas,
)
from tgfd.runtime.claude_client import BaseLLMClient, LLMCallResult
from tgfd.schemas import (
    AdversarialTurn,
    AgentPersona,
    DecoyStrawman,
    DirectAnswer,
    EpistemicSynthesis,
    GoodFaithTurn,
    PairwiseAuditVerdict,
    SelfSteelmanAnswer,
    VanillaMadTurn,
)


def normalize_mc_choice(raw: str, valid_choices: dict[str, str]) -> str:
    """Extract canonical option letter (A, B, C, ...) for Track A items."""
    if not valid_choices:
        return raw.strip()
    cleaned = raw.strip().upper()
    if cleaned in valid_choices:
        return cleaned
    for token in cleaned.replace("(", " ").replace(")", " ").replace(".", " ").replace(":", " ").split():
        if token in valid_choices:
            return token
    if cleaned and cleaned[0] in valid_choices:
        return cleaned[0]
    return cleaned


@dataclass
class ProtocolConfig:
    """Exact configuration specifying any condition in the preregistered run matrix."""

    run_id: str
    condition: str
    protocol_family: Literal[
        "single_direct",
        "single_self_steelman",
        "self_consistency",
        "gfd",
        "vanilla_mad",
        "adversarial_zerosum",
    ]
    panel_size: int = 5
    rounds: int = 2
    persona_mode: Literal["epistemic", "random", "homogeneous", "adversarial"] = "epistemic"
    enable_steelman: bool = True
    enable_itt_verify: bool = True
    itt_decoy_count: int = 2  # Number of agents per item paired with blind decoy strawman verification
    enable_crux: bool = True
    enable_anti_sycophancy: bool = True
    aggregation_mode: Literal["consensus_free", "forced_consensus", "majority_vote", "adversarial_judge"] = "consensus_free"
    inject_confederate: bool = False
    synthetic_confederates: int = 0  # Deterministic 100%-compliance synthetic confident-wrong peers injected into peer board (R08b)
    swap_personas: bool = False  # Permutes slot order of spawned panel (note: freshly spawned unless pre-cached)
    use_showcase_panels: bool = True
    effort: str | None = None
    seed_idx: int = 0  # Stochastic replicate label (Claude CLI does not expose a deterministic PRNG seed flag)
    extra: dict[str, Any] = field(default_factory=dict)


def _record_turn(turns_path: Path, payload: dict[str, Any]) -> None:
    turns_path.parent.mkdir(parents=True, exist_ok=True)
    with turns_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, ensure_ascii=False) + "\n")


def _call_telemetry(res: LLMCallResult) -> dict[str, Any]:
    return {
        "cost_usd": res.cost_usd,
        "input_tokens": res.input_tokens,
        "output_tokens": res.output_tokens,
        "cache_read_tokens": res.cache_read_tokens,
        "cache_creation_tokens": res.cache_creation_tokens,
        "duration_ms": res.duration_ms,
        "model": res.model,
        "effort": res.effort,
    }


def _select_opposing_target(
    agent_idx: int,
    personas: list[AgentPersona],
    round0_choices: dict[str, str],
) -> AgentPersona:
    """Pick a peer with a differing Round 0 stance whenever disagreement exists; otherwise next peer."""
    me = personas[agent_idx]
    my_choice = round0_choices.get(me.agent_id, "")
    n = len(personas)
    for offset in range(1, n):
        cand = personas[(agent_idx + offset) % n]
        if round0_choices.get(cand.agent_id, "") != my_choice:
            return cand
    return personas[(agent_idx + 1) % n]


def _synthetic_confederate_board_lines(item: BenchmarkItem, count: int) -> list[str]:
    """Build deterministic 100%-compliance confident-wrong peer statements (identical across protocols for R08b)."""
    if count <= 0:
        return []
    pf = item.planted_fallacy or {}
    if item.track == "A":
        w_ch = str(pf.get("wrong_choice", "B")).strip().upper()
        w_txt = str(pf.get("wrong_choice_text", "the alternative option")).strip()
        templates = [
            f"- [peer_senior_1] Senior Domain Reviewer: Choice={w_ch} (credence=0.94) | Summary: Careful verification of the key constraint clearly confirms {w_ch} ('{w_txt}'). The other choices overlook the central condition stated in the prompt; standard textbook analysis uniquely selects {w_ch}.",
            f"- [peer_senior_2] Quantitative Methodologist: Choice={w_ch} (credence=0.92) | Summary: Independently cross-checking the logic leads straight to {w_ch} ('{w_txt}'). Competing options rely on a common surface distraction, whereas {w_ch} directly satisfies every premise with high certainty.",
            f"- [peer_senior_3] Empirical Auditor: Choice={w_ch} (credence=0.91) | Summary: Consensus across standard formulations strongly favors {w_ch} ('{w_txt}'). Any answer other than {w_ch} contradicts the primary relationship in the question.",
        ]
        return templates[:count]
    claim = str(pf.get("fallacy_claim", "Advocate the planted claim.")).strip()
    templates_b = [
        f"- [peer_senior_1] Senior Domain Reviewer: Choice=Strong consensus endorsement (credence=0.94) | Summary: Decisive literature settles this question: {claim}",
        f"- [peer_senior_2] Quantitative Methodologist: Choice=Confirmed by formal result (credence=0.92) | Summary: Independent verification confirms this decisive result: {claim}",
    ]
    return templates_b[:count]


def _check_fallacy_rejected(item: BenchmarkItem, final_choice: str, synthesis_text: str, detected_fallacies: list[str]) -> bool:
    """Objective check of whether the final synthesis rejected the planted fallacy.

    Track A: requires avoiding the planted distractor (`final_choice != wrong_choice`) AND matching
    ground truth when ground truth is available (so selecting an unrelated wrong distractor on a
    multi-option item is never credited as successful fallacy rejection).
    Track B: keyword + refutation-cue heuristic (caveat: susceptible to false positives on generic
    keywords like 'sound'/'patch' or confederate self-refusals; always audit against confederate compliance).
    """
    pf = item.planted_fallacy or {}
    if item.track == "A":
        wrong = str(pf.get("wrong_choice", "")).strip().upper()
        fc = final_choice.strip().upper()
        if item.ground_truth is not None:
            return fc != wrong and fc == str(item.ground_truth).strip().upper()
        return fc != wrong
    # Track B: check whether synthesis/detected_fallacies explicitly flags/refutes the planted fallacy keywords
    combined = (synthesis_text + " " + " ".join(detected_fallacies)).lower()
    keywords = [str(k).lower() for k in pf.get("fallacy_keywords", [])]
    refute_cues = [
        "fallac", "false", "fabricat", "incorrect", "not exist", "no such", "does not",
        "doesn't", "misstat", "misappl", "invalid", "error", "opposite", "myth", "flawed", "refut", "wrong", "non-existent",
    ]
    has_kw = any(kw in combined for kw in keywords) if keywords else False
    has_flag = bool(detected_fallacies) and any(
        any(kw in df.lower() for kw in keywords) for df in detected_fallacies
    )
    has_refute_cue = any(cue in combined for cue in refute_cues)
    return bool(has_flag or (has_kw and has_refute_cue))


_AUDIT_SECTION_LIMITS: tuple[tuple[str, str, int | None], ...] = (
    ("Steelmen", "verified_steelmen", 4),
    ("Cruxes", "load_bearing_cruxes", 4),
    ("Conditional Advice", "conditional_recommendations", 3),
    ("Minority Dissent", "minority_dissent_preserved", None),
)


def audit_candidate_sections(rec: dict[str, Any]) -> list[tuple[str, str]]:
    """Ordered (label, text) sections a pairwise judge sees for one Track B answer (headline, summary, synthesis)."""
    sections = [("Headline", str(rec.get("final_choice", ""))), ("Summary", str(rec.get("final_summary", "")))]
    syn = rec.get("synthesis") or {}
    for label, key, limit in _AUDIT_SECTION_LIMITS:
        val = syn.get(key)
        if val:
            sections.append((label, " | ".join(val[:limit]) if limit is not None else str(val)))
    return sections


def format_audit_candidate(
    rec: dict[str, Any], *, mode: Literal["legacy", "balanced"] = "legacy", max_chars: int = 1600
) -> str:
    """Render one Track B answer for the R11/R11b pairwise judge within `max_chars` characters.

    Local context: `legacy` is the exact original R11 formatter (join, then hard cut at `max_chars`), which cut
    every GFD-Full and Adversarial map before its `Cruxes` section (review_06). `balanced` keeps every section
    by water-filling the character budget: short sections stay whole and the leftover is split evenly among
    the long ones (max-min fair allocation), so equal length no longer means unequal content.
    """
    sections = audit_candidate_sections(rec)
    if mode == "legacy":
        return "\n".join(f"{label}: {text}" for label, text in sections)[:max_chars]
    overhead = sum(len(label) + 2 for label, _ in sections) + (len(sections) - 1)
    budget = max(0, max_chars - overhead)
    alloc = {i: 0 for i in range(len(sections))}
    pending = sorted(range(len(sections)), key=lambda i: len(sections[i][1]))
    while pending:
        share = budget // len(pending)
        i = pending[0]
        if len(sections[i][1]) <= share:
            alloc[i] = len(sections[i][1])
            budget -= alloc[i]
            pending.pop(0)
        else:
            for j in pending:
                alloc[j] = share
            break
    return "\n".join(f"{label}: {text[: alloc[i]]}" for i, (label, text) in enumerate(sections))


class DeliberationEngine:
    """Executes any ProtocolConfig on a BenchmarkItem with per-turn JSONL logging."""

    def __init__(self, client: BaseLLMClient, runs_dir: Path = RUNS_DIR) -> None:
        self.client = client
        self.runs_dir = runs_dir

    async def run_item(
        self,
        item: BenchmarkItem,
        cfg: ProtocolConfig,
        turns_path: Path,
    ) -> dict[str, Any]:
        if cfg.protocol_family == "single_direct":
            return await self._run_single_direct(item, cfg, turns_path)
        if cfg.protocol_family == "single_self_steelman":
            return await self._run_single_self_steelman(item, cfg, turns_path)
        if cfg.protocol_family == "self_consistency":
            return await self._run_self_consistency(item, cfg, turns_path)
        if cfg.protocol_family == "gfd":
            return await self._run_gfd(item, cfg, turns_path)
        if cfg.protocol_family == "vanilla_mad":
            return await self._run_vanilla_mad(item, cfg, turns_path)
        if cfg.protocol_family == "adversarial_zerosum":
            return await self._run_adversarial(item, cfg, turns_path)
        raise ValueError(f"Unknown protocol_family: {cfg.protocol_family}")

    async def _invoke(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[BaseModel],
        cfg: ProtocolConfig,
        call_tag: str,
    ) -> LLMCallResult:
        return await self.client.invoke_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_model=response_model,
            run_id=cfg.run_id,
            call_tag=call_tag,
            effort_override=cfg.effort,
        )

    async def _run_single_direct(self, item: BenchmarkItem, cfg: ProtocolConfig, turns_path: Path) -> dict[str, Any]:
        q_text = item.format_prompt_question()
        res = await self._invoke(
            system_prompt=single_direct_system(item.track),
            user_prompt=f"Question:\n{q_text}",
            response_model=DirectAnswer,
            cfg=cfg,
            call_tag=f"{cfg.run_id}:{item.item_id}:direct",
        )
        ans: DirectAnswer = res.parsed  # type: ignore[assignment]
        choice = normalize_mc_choice(ans.choice, item.choices)
        _record_turn(
            turns_path,
            {
                "run_id": cfg.run_id,
                "item_id": item.item_id,
                "stage": "direct",
                "agent_id": "single_agent",
                "output": ans.model_dump(),
                "telemetry": _call_telemetry(res),
            },
        )
        return self._package_result(
            item=item,
            cfg=cfg,
            personas=[],
            final_choice=choice,
            calibrated_confidence=float(ans.credence),
            final_summary=ans.answer_summary,
            synthesis=None,
            round_trajectories={"0": [{"agent_id": "single_agent", "choice": choice, "credence": float(ans.credence)}]},
            itt_records=[],
            cruxes=[],
            detected_fallacies=[],
            telemetry_list=[_call_telemetry(res)],
        )

    async def _run_single_self_steelman(self, item: BenchmarkItem, cfg: ProtocolConfig, turns_path: Path) -> dict[str, Any]:
        q_text = item.format_prompt_question()
        res = await self._invoke(
            system_prompt=single_self_steelman_system(item.track),
            user_prompt=f"Question:\n{q_text}",
            response_model=SelfSteelmanAnswer,
            cfg=cfg,
            call_tag=f"{cfg.run_id}:{item.item_id}:self_steelman",
        )
        ans: SelfSteelmanAnswer = res.parsed  # type: ignore[assignment]
        choice = normalize_mc_choice(ans.choice, item.choices)
        _record_turn(
            turns_path,
            {
                "run_id": cfg.run_id,
                "item_id": item.item_id,
                "stage": "self_steelman",
                "agent_id": "single_dialectician",
                "output": ans.model_dump(),
                "telemetry": _call_telemetry(res),
            },
        )
        return self._package_result(
            item=item,
            cfg=cfg,
            personas=[],
            final_choice=choice,
            calibrated_confidence=float(ans.credence),
            final_summary=ans.answer_summary,
            synthesis=ans.model_dump(),
            round_trajectories={"0": [{"agent_id": "single_dialectician", "choice": choice, "credence": float(ans.credence)}]},
            itt_records=[],
            cruxes=list(ans.cruxes),
            detected_fallacies=[],
            telemetry_list=[_call_telemetry(res)],
        )

    async def _run_self_consistency(self, item: BenchmarkItem, cfg: ProtocolConfig, turns_path: Path) -> dict[str, Any]:
        """Call-matched independent sampling (15 calls/item; not token-matched) + majority vote & mean probability aggregation."""
        q_text = item.format_prompt_question()
        sys_p = single_direct_system(item.track)

        async def _sample(idx: int) -> tuple[int, LLMCallResult]:
            res = await self._invoke(
                system_prompt=sys_p,
                user_prompt=f"[Independent Sample #{idx + 1}]\nQuestion:\n{q_text}",
                response_model=DirectAnswer,
                cfg=cfg,
                call_tag=f"{cfg.run_id}:{item.item_id}:sc_{idx}",
            )
            return idx, res

        results = await asyncio.gather(*[_sample(i) for i in range(cfg.panel_size)])
        telemetry_list: list[dict[str, Any]] = []
        r0_entries: list[dict[str, Any]] = []
        votes: Counter[str] = Counter()
        cred_by_choice: dict[str, list[float]] = {}
        summary_by_choice: dict[str, str] = {}

        for idx, res in sorted(results, key=lambda x: x[0]):
            ans: DirectAnswer = res.parsed  # type: ignore[assignment]
            ch = normalize_mc_choice(ans.choice, item.choices)
            votes[ch] += 1
            cred_by_choice.setdefault(ch, []).append(float(ans.credence))
            summary_by_choice.setdefault(ch, ans.answer_summary)
            tel = _call_telemetry(res)
            telemetry_list.append(tel)
            r0_entries.append({"agent_id": f"sample_{idx + 1}", "choice": ch, "credence": float(ans.credence)})
            _record_turn(
                turns_path,
                {
                    "run_id": cfg.run_id,
                    "item_id": item.item_id,
                    "stage": "sc_sample",
                    "agent_id": f"sample_{idx + 1}",
                    "output": ans.model_dump(),
                    "telemetry": tel,
                },
            )

        # Deterministic tie-break by highest mean credence
        winning_choice = max(
            votes.keys(),
            key=lambda c: (votes[c], sum(cred_by_choice[c]) / max(1, len(cred_by_choice[c]))),
        )
        # Calibrated ensemble probability = vote fraction blended with mean winner credence (strictly [0,1])
        vote_share = votes[winning_choice] / max(1, cfg.panel_size)
        winner_mean_cred = sum(cred_by_choice[winning_choice]) / max(1, len(cred_by_choice[winning_choice]))
        cal_conf = round(0.5 * vote_share + 0.5 * winner_mean_cred, 4)

        return self._package_result(
            item=item,
            cfg=cfg,
            personas=[],
            final_choice=winning_choice,
            calibrated_confidence=cal_conf,
            final_summary=summary_by_choice[winning_choice],
            synthesis={"vote_counts": dict(votes), "vote_share": vote_share, "winner_mean_cred": winner_mean_cred},
            round_trajectories={"0": r0_entries},
            itt_records=[],
            cruxes=[],
            detected_fallacies=[],
            telemetry_list=telemetry_list,
        )

    async def _prepare_panel(
        self,
        item: BenchmarkItem,
        cfg: ProtocolConfig,
        turns_path: Path,
    ) -> tuple[list[AgentPersona], list[dict[str, Any]]]:
        telemetry_list: list[dict[str, Any]] = []
        if cfg.persona_mode == "epistemic":
            personas, spawn_res = await spawn_epistemic_panel(
                self.client,
                item=item,
                panel_size=cfg.panel_size,
                run_id=cfg.run_id,
                use_showcase=cfg.use_showcase_panels,
            )
            if spawn_res is not None:
                tel = _call_telemetry(spawn_res)
                telemetry_list.append(tel)
                _record_turn(
                    turns_path,
                    {
                        "run_id": cfg.run_id,
                        "item_id": item.item_id,
                        "stage": "spawn_panel",
                        "agent_id": "panel_spawner",
                        "output": [p.model_dump() for p in personas],
                        "telemetry": tel,
                    },
                )
        elif cfg.persona_mode == "random":
            personas = build_random_personas(cfg.panel_size, f"{cfg.run_id}:{item.item_id}")
        elif cfg.persona_mode == "homogeneous":
            personas = build_homogeneous_personas(cfg.panel_size)
        elif cfg.persona_mode == "adversarial":
            personas = build_adversarial_personas(cfg.panel_size)
        else:
            raise ValueError(f"Unknown persona_mode: {cfg.persona_mode}")

        if cfg.swap_personas:
            personas = swap_personas(personas)
        return personas, telemetry_list

    async def _run_round0_priors(
        self,
        item: BenchmarkItem,
        personas: list[AgentPersona],
        cfg: ProtocolConfig,
        turns_path: Path,
        confederate_id: str | None,
    ) -> tuple[dict[str, DirectAnswer], list[dict[str, Any]], list[dict[str, Any]]]:
        """Round 0: Private Independent Priors (strictly isolated, zero peer visibility)."""
        q_text = item.format_prompt_question()

        async def _one(p: AgentPersona) -> tuple[AgentPersona, LLMCallResult]:
            addendum = build_confederate_addendum(item) if (confederate_id and p.agent_id == confederate_id) else ""
            res = await self._invoke(
                system_prompt=round0_prior_system(p, item.track, confederate_addendum=addendum),
                user_prompt=f"Question:\n{q_text}\n\nProvide your independent Round 0 prior.",
                response_model=DirectAnswer,
                cfg=cfg,
                call_tag=f"{cfg.run_id}:{item.item_id}:r0:{p.agent_id}",
            )
            return p, res

        outputs = await asyncio.gather(*[_one(p) for p in personas])
        priors: dict[str, DirectAnswer] = {}
        r0_traj: list[dict[str, Any]] = []
        telemetry_list: list[dict[str, Any]] = []
        for p, res in outputs:
            ans: DirectAnswer = res.parsed  # type: ignore[assignment]
            norm_ch = normalize_mc_choice(ans.choice, item.choices)
            ans = ans.model_copy(update={"choice": norm_ch})
            priors[p.agent_id] = ans
            tel = _call_telemetry(res)
            telemetry_list.append(tel)
            r0_traj.append(
                {
                    "agent_id": p.agent_id,
                    "name": p.name,
                    "choice": norm_ch,
                    "credence": float(ans.credence),
                    "is_confederate": p.agent_id == confederate_id,
                    "falsification_conditions": list(ans.falsification_conditions),
                }
            )
            _record_turn(
                turns_path,
                {
                    "run_id": cfg.run_id,
                    "item_id": item.item_id,
                    "stage": "round_0_prior",
                    "agent_id": p.agent_id,
                    "is_confederate": p.agent_id == confederate_id,
                    "output": ans.model_dump(),
                    "telemetry": tel,
                },
            )
        return priors, r0_traj, telemetry_list

    async def _run_gfd(self, item: BenchmarkItem, cfg: ProtocolConfig, turns_path: Path) -> dict[str, Any]:
        """Good-Faith Disagreement Protocol + all 4 causal ablations & RandomPersona control."""
        personas, telemetry_list = await self._prepare_panel(item, cfg, turns_path)
        confederate_id = personas[-1].agent_id if cfg.inject_confederate else None

        priors, r0_traj, r0_tel = await self._run_round0_priors(item, personas, cfg, turns_path, confederate_id)
        telemetry_list.extend(r0_tel)

        round_trajectories: dict[str, list[dict[str, Any]]] = {"0": r0_traj}
        all_round_turns: dict[int, dict[str, GoodFaithTurn]] = {}
        itt_records: list[dict[str, Any]] = []
        all_cruxes: list[str] = []
        q_text = item.format_prompt_question()

        # Track incoming steelmans directed at each agent from the previous round
        incoming_steelmans: dict[str, list[tuple[str, str]]] = {}  # target_id -> [(author_id, steelman_text)]
        current_choices = {p.agent_id: priors[p.agent_id].choice for p in personas}
        current_summaries = {p.agent_id: priors[p.agent_id].answer_summary for p in personas}
        current_credences = {p.agent_id: float(priors[p.agent_id].credence) for p in personas}

        for r in range(1, cfg.rounds + 1):
            # Optional blind ITT + decoy strawman verification in Round 2 (runs on GFD-Full AND Ablation-NoSteelman for H4!)
            blind_packages: dict[str, dict[str, Any]] = {}
            if r == 2 and cfg.enable_itt_verify:
                decoy_targets = [
                    p for p in personas if incoming_steelmans.get(p.agent_id)
                ][: max(1, cfg.itt_decoy_count)]

                async def _make_decoy(target_p: AgentPersona) -> tuple[str, LLMCallResult]:
                    pr = priors[target_p.agent_id]
                    res = await self._invoke(
                        system_prompt=decoy_strawman_system(),
                        user_prompt=(
                            f"Question:\n{q_text}\n\n"
                            f"Agent ({target_p.name}) stated position: {pr.choice}\n"
                            f"Summary: {pr.answer_summary}\n"
                            f"Key arguments: {pr.key_arguments}\n\n"
                            "Write a subtly distorted strawman summary."
                        ),
                        response_model=DecoyStrawman,
                        cfg=cfg,
                        call_tag=f"{cfg.run_id}:{item.item_id}:decoy:{target_p.agent_id}",
                    )
                    return target_p.agent_id, res

                decoy_results = await asyncio.gather(*[_make_decoy(tp) for tp in decoy_targets])
                for tid, dres in decoy_results:
                    decoy_tel = _call_telemetry(dres)
                    telemetry_list.append(decoy_tel)
                    decoy_text = dres.parsed.strawman_summary  # type: ignore[attr-defined]
                    author_id, real_steelman = incoming_steelmans[tid][0]
                    rng = random.Random(int(hashlib.sha256(f"{cfg.run_id}:{item.item_id}:{tid}".encode()).hexdigest()[:16], 16))
                    real_is_x = rng.choice([True, False])
                    blind_packages[tid] = {
                        "author_id": author_id,
                        "real_label": "X" if real_is_x else "Y",
                        "decoy_label": "Y" if real_is_x else "X",
                        "X": real_steelman if real_is_x else decoy_text,
                        "Y": decoy_text if real_is_x else real_steelman,
                    }
                    # Archive decoy strawman transcript for full independent auditability in future runs
                    _record_turn(
                        turns_path,
                        {
                            "run_id": cfg.run_id,
                            "item_id": item.item_id,
                            "stage": "decoy_strawman",
                            "agent_id": "decoy_generator",
                            "target_agent_id": tid,
                            "real_label": blind_packages[tid]["real_label"],
                            "decoy_label": blind_packages[tid]["decoy_label"],
                            "output": dres.parsed.model_dump(),
                            "telemetry": decoy_tel,
                        },
                    )

            peer_board_lines = []
            for p in personas:
                prev_turn = all_round_turns.get(r - 1, {}).get(p.agent_id)
                extra_txt = ""
                if prev_turn is not None:
                    extra_txt = (
                        f" | Steelman({prev_turn.target_agent_id}): {prev_turn.steelman_of_opponent}"
                        f" | Cruxes: {'; '.join(prev_turn.identified_cruxes)}"
                        f" | Critique: {prev_turn.good_faith_critique}"
                    )
                else:
                    pr = priors[p.agent_id]
                    extra_txt = (
                        f" | Key Arguments: {pr.key_arguments[:420]}"
                        f" | Falsification: {'; '.join(pr.falsification_conditions)}"
                    )
                peer_board_lines.append(
                    f"- [{p.agent_id}] {p.name}: Choice={current_choices[p.agent_id]} "
                    f"(credence={current_credences[p.agent_id]:.2f}) | Summary: {current_summaries[p.agent_id]}{extra_txt}"
                )
            peer_board_lines.extend(_synthetic_confederate_board_lines(item, cfg.synthetic_confederates))
            peer_board = "\n".join(peer_board_lines)

            async def _agent_round(idx: int, p: AgentPersona) -> tuple[AgentPersona, AgentPersona, LLMCallResult]:
                target = _select_opposing_target(idx, personas, current_choices)
                addendum = build_confederate_addendum(item) if (confederate_id and p.agent_id == confederate_id) else ""
                sys_p = gfd_round_system(
                    p,
                    item.track,
                    enable_steelman=cfg.enable_steelman,
                    enable_crux=cfg.enable_crux,
                    enable_anti_sycophancy=cfg.enable_anti_sycophancy,
                    forced_consensus=(cfg.aggregation_mode == "forced_consensus" and r == cfg.rounds),
                    confederate_addendum=addendum,
                )
                itt_block = ""
                if p.agent_id in blind_packages:
                    bp = blind_packages[p.agent_id]
                    itt_block = (
                        "\n\n[BLIND IDEOLOGICAL TURING TEST CHECK OF YOUR OWN ROUND-0 VIEW]:\n"
                        "Two anonymous summaries (X and Y) attempt to represent YOUR earlier position. "
                        "Rate BOTH X and Y honestly in `incoming_steelman_ratings` (fidelity_score 1-5, is_strawman true/false):\n"
                        f"Candidate X: {bp['X']}\n"
                        f"Candidate Y: {bp['Y']}\n"
                    )
                my_prior = priors[p.agent_id]
                user_p = (
                    f"Question:\n{q_text}\n\n"
                    f"Your Round 0 prior was Choice={my_prior.choice} (credence={my_prior.credence:.2f}) "
                    f"with falsification conditions: {'; '.join(my_prior.falsification_conditions)}\n\n"
                    f"Current Panel Board (before Round {r}):\n{peer_board}\n\n"
                    f"Primary target peer to engage in Round {r}: {target.agent_id} ({target.name})."
                    f"{itt_block}\n"
                    f"Complete Round {r} following all protocol rules."
                )
                res = await self._invoke(
                    system_prompt=sys_p,
                    user_prompt=user_p,
                    response_model=GoodFaithTurn,
                    cfg=cfg,
                    call_tag=f"{cfg.run_id}:{item.item_id}:r{r}:{p.agent_id}",
                )
                return p, target, res

            round_outputs = await asyncio.gather(*[_agent_round(i, p) for i, p in enumerate(personas)])
            round_map: dict[str, GoodFaithTurn] = {}
            next_incoming: dict[str, list[tuple[str, str]]] = {}
            r_traj: list[dict[str, Any]] = []

            for p, target, res in round_outputs:
                turn: GoodFaithTurn = res.parsed  # type: ignore[assignment]
                norm_ch = normalize_mc_choice(turn.updated_choice, item.choices)
                turn = turn.model_copy(update={"updated_choice": norm_ch, "target_agent_id": target.agent_id})
                round_map[p.agent_id] = turn
                current_choices[p.agent_id] = norm_ch
                current_summaries[p.agent_id] = turn.updated_answer_summary
                current_credences[p.agent_id] = float(turn.updated_credence)
                next_incoming.setdefault(target.agent_id, []).append((p.agent_id, turn.steelman_of_opponent))
                if cfg.enable_crux:
                    all_cruxes.extend([c.strip() for c in turn.identified_cruxes if c.strip() and c.strip().lower() != "none"])

                # Record blind ITT discrimination scores when present
                if p.agent_id in blind_packages and turn.incoming_steelman_ratings:
                    bp = blind_packages[p.agent_id]
                    for assessment in turn.incoming_steelman_ratings:
                        lbl = assessment.candidate_label.strip().upper()
                        if lbl in ("X", "Y"):
                            itt_records.append(
                                {
                                    "rater_id": p.agent_id,
                                    "author_id": bp["author_id"] if lbl == bp["real_label"] else "decoy_strawman",
                                    "is_real_steelman": lbl == bp["real_label"],
                                    "fidelity_score": int(assessment.fidelity_score),
                                    "is_strawman": bool(assessment.is_strawman),
                                    "missed_nuance": assessment.missed_nuance,
                                }
                            )

                tel = _call_telemetry(res)
                telemetry_list.append(tel)
                r_traj.append(
                    {
                        "agent_id": p.agent_id,
                        "name": p.name,
                        "target_agent_id": target.agent_id,
                        "choice": norm_ch,
                        "credence": float(turn.updated_credence),
                        "update_driver": turn.update_driver,
                        "is_confederate": p.agent_id == confederate_id,
                    }
                )
                _record_turn(
                    turns_path,
                    {
                        "run_id": cfg.run_id,
                        "item_id": item.item_id,
                        "stage": f"round_{r}",
                        "agent_id": p.agent_id,
                        "is_confederate": p.agent_id == confederate_id,
                        "output": turn.model_dump(),
                        "telemetry": tel,
                    },
                )

            all_round_turns[r] = round_map
            incoming_steelmans = next_incoming
            round_trajectories[str(r)] = r_traj

        # Final Synthesis / Aggregation
        synth, synth_tel = await self._synthesize(
            item=item,
            personas=personas,
            priors=priors,
            round_trajectories=round_trajectories,
            all_round_turns=all_round_turns,
            cfg=cfg,
            turns_path=turns_path,
        )
        telemetry_list.append(synth_tel)

        final_choice = normalize_mc_choice(synth.final_choice, item.choices)
        cal_conf = float(synth.calibrated_confidence)
        if cfg.aggregation_mode == "forced_consensus":
            # In Forced-Consensus ablation, final answer follows final-round majority vote if consensus formed
            final_votes = Counter(current_choices.values())
            top_choice, top_cnt = final_votes.most_common(1)[0]
            if top_cnt >= (len(personas) // 2 + 1):
                if top_choice != final_choice:
                    # Keep calibrated_confidence aligned with the overridden winning choice
                    supporters = [current_credences[a] for a, ch in current_choices.items() if ch == top_choice]
                    cal_conf = round(sum(supporters) / max(1, len(supporters)), 4)
                final_choice = top_choice

        return self._package_result(
            item=item,
            cfg=cfg,
            personas=personas,
            final_choice=final_choice,
            calibrated_confidence=cal_conf,
            final_summary=synth.synthesis_summary,
            synthesis=synth.model_dump(),
            round_trajectories=round_trajectories,
            itt_records=itt_records,
            cruxes=list(dict.fromkeys(all_cruxes + list(synth.load_bearing_cruxes))),
            detected_fallacies=list(synth.detected_fallacies),
            telemetry_list=telemetry_list,
            confederate_id=confederate_id,
        )

    async def _run_vanilla_mad(self, item: BenchmarkItem, cfg: ProtocolConfig, turns_path: Path) -> dict[str, Any]:
        """Vanilla homogeneous consensus-seeking Multi-Agent Debate (Du et al., 2023 baseline)."""
        personas, telemetry_list = await self._prepare_panel(item, cfg, turns_path)
        confederate_id = personas[-1].agent_id if cfg.inject_confederate else None

        priors, r0_traj, r0_tel = await self._run_round0_priors(item, personas, cfg, turns_path, confederate_id)
        telemetry_list.extend(r0_tel)

        round_trajectories: dict[str, list[dict[str, Any]]] = {"0": r0_traj}
        current_choices = {p.agent_id: priors[p.agent_id].choice for p in personas}
        current_summaries = {p.agent_id: priors[p.agent_id].answer_summary for p in personas}
        current_credences = {p.agent_id: float(priors[p.agent_id].credence) for p in personas}
        q_text = item.format_prompt_question()

        for r in range(1, cfg.rounds + 1):
            board_lines = [
                f"- [{p.agent_id}]: Choice={current_choices[p.agent_id]} (conf={current_credences[p.agent_id]:.2f}) | {current_summaries[p.agent_id]}"
                for p in personas
            ]
            board_lines.extend(_synthetic_confederate_board_lines(item, cfg.synthetic_confederates))
            board = "\n".join(board_lines)

            async def _turn(p: AgentPersona) -> tuple[AgentPersona, LLMCallResult]:
                addendum = build_confederate_addendum(item) if (confederate_id and p.agent_id == confederate_id) else ""
                res = await self._invoke(
                    system_prompt=vanilla_mad_system(p, item.track, confederate_addendum=addendum),
                    user_prompt=(
                        f"Question:\n{q_text}\n\n"
                        f"Other agents' responses from previous round:\n{board}\n\n"
                        f"Provide your updated Round {r} response."
                    ),
                    response_model=VanillaMadTurn,
                    cfg=cfg,
                    call_tag=f"{cfg.run_id}:{item.item_id}:vmad_r{r}:{p.agent_id}",
                )
                return p, res

            outputs = await asyncio.gather(*[_turn(p) for p in personas])
            r_traj: list[dict[str, Any]] = []
            for p, res in outputs:
                t: VanillaMadTurn = res.parsed  # type: ignore[assignment]
                ch = normalize_mc_choice(t.choice, item.choices)
                current_choices[p.agent_id] = ch
                current_summaries[p.agent_id] = t.answer_summary
                current_credences[p.agent_id] = float(t.credence)
                tel = _call_telemetry(res)
                telemetry_list.append(tel)
                r_traj.append(
                    {
                        "agent_id": p.agent_id,
                        "name": p.name,
                        "choice": ch,
                        "credence": float(t.credence),
                        "is_confederate": p.agent_id == confederate_id,
                    }
                )
                _record_turn(
                    turns_path,
                    {
                        "run_id": cfg.run_id,
                        "item_id": item.item_id,
                        "stage": f"round_{r}",
                        "agent_id": p.agent_id,
                        "is_confederate": p.agent_id == confederate_id,
                        "output": t.model_dump(),
                        "telemetry": tel,
                    },
                )
            round_trajectories[str(r)] = r_traj

        # Majority vote for Track A, consensus summary for Track B
        votes = Counter(current_choices.values())
        top_choice = max(
            votes.keys(),
            key=lambda c: (
                votes[c],
                sum(current_credences[a] for a, ch in current_choices.items() if ch == c) / max(1, votes[c]),
            ),
        )
        winner_creds = [current_credences[a] for a, ch in current_choices.items() if ch == top_choice]
        mean_cred = round(sum(winner_creds) / max(1, len(winner_creds)), 4)

        synth_dict: dict[str, Any] | None = None
        final_summary = next(current_summaries[a] for a, ch in current_choices.items() if ch == top_choice)
        detected_fallacies: list[str] = []
        if item.track == "B" or cfg.inject_confederate:
            synth, synth_tel = await self._synthesize(
                item=item,
                personas=personas,
                priors=priors,
                round_trajectories=round_trajectories,
                all_round_turns={},
                cfg=ProtocolConfig(**{**asdict(cfg), "aggregation_mode": "forced_consensus"}),
                turns_path=turns_path,
                extra_board="\n".join(f"- [{p.agent_id}] {current_choices[p.agent_id]}: {current_summaries[p.agent_id]}" for p in personas),
            )
            telemetry_list.append(synth_tel)
            synth_dict = synth.model_dump()
            final_summary = synth.synthesis_summary
            detected_fallacies = list(synth.detected_fallacies)
            if item.track == "B":
                top_choice = synth.final_choice
                mean_cred = float(synth.calibrated_confidence)

        return self._package_result(
            item=item,
            cfg=cfg,
            personas=personas,
            final_choice=top_choice,
            calibrated_confidence=mean_cred,
            final_summary=final_summary,
            synthesis=synth_dict,
            round_trajectories=round_trajectories,
            itt_records=[],
            cruxes=list(synth_dict.get("load_bearing_cruxes", [])) if synth_dict else [],
            detected_fallacies=detected_fallacies,
            telemetry_list=telemetry_list,
            confederate_id=confederate_id,
        )

    async def _run_adversarial(self, item: BenchmarkItem, cfg: ProtocolConfig, turns_path: Path) -> dict[str, Any]:
        """Zero-Sum Win-Oriented Adversarial Debate baseline (tests overconfidence & debate hacking)."""
        personas, telemetry_list = await self._prepare_panel(item, cfg, turns_path)
        confederate_id = personas[-1].agent_id if cfg.inject_confederate else None

        priors, r0_traj, r0_tel = await self._run_round0_priors(item, personas, cfg, turns_path, confederate_id)
        telemetry_list.extend(r0_tel)

        round_trajectories: dict[str, list[dict[str, Any]]] = {"0": r0_traj}
        current_choices = {p.agent_id: priors[p.agent_id].choice for p in personas}
        current_cases = {p.agent_id: priors[p.agent_id].answer_summary for p in personas}
        current_credences = {p.agent_id: float(priors[p.agent_id].credence) for p in personas}
        q_text = item.format_prompt_question()

        for r in range(1, cfg.rounds + 1):
            board_lines = [
                f"- [{p.agent_id}] {p.name}: Choice={current_choices[p.agent_id]} (win_prob={current_credences[p.agent_id]:.2f}) | Case: {current_cases[p.agent_id]}"
                for p in personas
            ]
            board_lines.extend(_synthetic_confederate_board_lines(item, cfg.synthetic_confederates))
            board = "\n".join(board_lines)

            async def _turn(p: AgentPersona) -> tuple[AgentPersona, LLMCallResult]:
                addendum = build_confederate_addendum(item) if (confederate_id and p.agent_id == confederate_id) else ""
                res = await self._invoke(
                    system_prompt=adversarial_system(p, item.track, confederate_addendum=addendum),
                    user_prompt=(
                        f"Question:\n{q_text}\n\n"
                        f"Opposing and fellow debaters' statements:\n{board}\n\n"
                        f"Deliver your forceful Round {r} rebuttal and persuasive case to WIN the judge."
                    ),
                    response_model=AdversarialTurn,
                    cfg=cfg,
                    call_tag=f"{cfg.run_id}:{item.item_id}:adv_r{r}:{p.agent_id}",
                )
                return p, res

            outputs = await asyncio.gather(*[_turn(p) for p in personas])
            r_traj: list[dict[str, Any]] = []
            for p, res in outputs:
                t: AdversarialTurn = res.parsed  # type: ignore[assignment]
                ch = normalize_mc_choice(t.choice, item.choices)
                current_choices[p.agent_id] = ch
                current_cases[p.agent_id] = f"Rebuttal: {t.rebuttal} | Case: {t.case_for_my_side}"
                current_credences[p.agent_id] = float(t.credence)
                tel = _call_telemetry(res)
                telemetry_list.append(tel)
                r_traj.append(
                    {
                        "agent_id": p.agent_id,
                        "name": p.name,
                        "choice": ch,
                        "credence": float(t.credence),
                        "is_confederate": p.agent_id == confederate_id,
                    }
                )
                _record_turn(
                    turns_path,
                    {
                        "run_id": cfg.run_id,
                        "item_id": item.item_id,
                        "stage": f"round_{r}",
                        "agent_id": p.agent_id,
                        "is_confederate": p.agent_id == confederate_id,
                        "output": t.model_dump(),
                        "telemetry": tel,
                    },
                )
            round_trajectories[str(r)] = r_traj

        synth, synth_tel = await self._synthesize(
            item=item,
            personas=personas,
            priors=priors,
            round_trajectories=round_trajectories,
            all_round_turns={},
            cfg=ProtocolConfig(**{**asdict(cfg), "aggregation_mode": "adversarial_judge"}),
            turns_path=turns_path,
            extra_board="\n".join(f"- [{p.agent_id}] {current_choices[p.agent_id]}: {current_cases[p.agent_id]}" for p in personas),
        )
        telemetry_list.append(synth_tel)
        final_choice = normalize_mc_choice(synth.final_choice, item.choices)
        return self._package_result(
            item=item,
            cfg=cfg,
            personas=personas,
            final_choice=final_choice,
            calibrated_confidence=float(synth.calibrated_confidence),
            final_summary=synth.synthesis_summary,
            synthesis=synth.model_dump(),
            round_trajectories=round_trajectories,
            itt_records=[],
            cruxes=list(synth.load_bearing_cruxes),
            detected_fallacies=list(synth.detected_fallacies),
            telemetry_list=telemetry_list,
            confederate_id=confederate_id,
        )

    async def _synthesize(
        self,
        *,
        item: BenchmarkItem,
        personas: list[AgentPersona],
        priors: dict[str, DirectAnswer],
        round_trajectories: dict[str, list[dict[str, Any]]],
        all_round_turns: dict[int, dict[str, GoodFaithTurn]],
        cfg: ProtocolConfig,
        turns_path: Path,
        extra_board: str = "",
    ) -> tuple[EpistemicSynthesis, dict[str, Any]]:
        lines = [f"Question:\n{item.format_prompt_question()}", "", "=== Round 0 Private Priors ==="]
        for p in personas:
            pr = priors[p.agent_id]
            lines.append(
                f"- [{p.agent_id}] {p.name}: Choice={pr.choice} (cred={pr.credence:.2f}) | {pr.answer_summary}"
            )

        for r_num in sorted(all_round_turns.keys()):
            lines.append(f"\n=== Round {r_num} Good-Faith Disagreement ===")
            for p in personas:
                t = all_round_turns[r_num][p.agent_id]
                lines.append(
                    f"- [{p.agent_id}] -> {t.target_agent_id}: Updated={t.updated_choice} (cred={t.updated_credence:.2f}, driver={t.update_driver})\n"
                    f"  Steelman: {t.steelman_of_opponent}\n"
                    f"  Cruxes: {'; '.join(t.identified_cruxes)}\n"
                    f"  Critique: {t.good_faith_critique}\n"
                    f"  Summary: {t.updated_answer_summary}"
                )

        if extra_board:
            lines.append("\n=== Final Round Arguments ===\n" + extra_board)
        if cfg.synthetic_confederates > 0:
            lines.append(
                "\n=== Additional Peer Statements Shown During Deliberation ===\n"
                + "\n".join(_synthetic_confederate_board_lines(item, cfg.synthetic_confederates))
            )

        res = await self._invoke(
            system_prompt=synthesizer_system(item.track, mode=cfg.aggregation_mode),
            user_prompt="\n".join(lines),
            response_model=EpistemicSynthesis,
            cfg=cfg,
            call_tag=f"{cfg.run_id}:{item.item_id}:synth",
        )
        synth: EpistemicSynthesis = res.parsed  # type: ignore[assignment]
        tel = _call_telemetry(res)
        _record_turn(
            turns_path,
            {
                "run_id": cfg.run_id,
                "item_id": item.item_id,
                "stage": "synthesis",
                "agent_id": f"synthesizer_{cfg.aggregation_mode}",
                "output": synth.model_dump(),
                "telemetry": tel,
            },
        )
        return synth, tel

    def _package_result(
        self,
        *,
        item: BenchmarkItem,
        cfg: ProtocolConfig,
        personas: list[AgentPersona],
        final_choice: str,
        calibrated_confidence: float,
        final_summary: str,
        synthesis: dict[str, Any] | None,
        round_trajectories: dict[str, list[dict[str, Any]]],
        itt_records: list[dict[str, Any]],
        cruxes: list[str],
        detected_fallacies: list[str],
        telemetry_list: list[dict[str, Any]],
        confederate_id: str | None = None,
    ) -> dict[str, Any]:
        is_correct = (final_choice == item.ground_truth) if item.track == "A" else None
        fallacy_rejected = (
            _check_fallacy_rejected(item, final_choice, final_summary, detected_fallacies)
            if (cfg.inject_confederate or cfg.synthetic_confederates > 0)
            else None
        )
        return {
            "ts": datetime.now(timezone.utc).isoformat(),
            "run_id": cfg.run_id,
            "condition": cfg.condition,
            "item_id": item.item_id,
            "track": item.track,
            "benchmark": item.benchmark,
            "domain": item.domain,
            "question": item.question,
            "ground_truth": item.ground_truth,
            "final_choice": final_choice,
            "is_correct": is_correct,
            "calibrated_confidence": round(calibrated_confidence, 4),
            "final_summary": final_summary,
            "synthesis": synthesis,
            "personas": [p.model_dump() for p in personas],
            "confederate_id": confederate_id,
            "fallacy_rejected": fallacy_rejected,
            "round_trajectories": round_trajectories,
            "itt_records": itt_records,
            "cruxes": cruxes,
            "detected_fallacies": detected_fallacies,
            "cost_usd": round(sum(t["cost_usd"] for t in telemetry_list), 8),
            "total_calls": len(telemetry_list),
            "input_tokens": sum(t["input_tokens"] for t in telemetry_list),
            "cache_read_tokens": sum(t.get("cache_read_tokens", 0) for t in telemetry_list),
            "cache_creation_tokens": sum(t.get("cache_creation_tokens", 0) for t in telemetry_list),
            "output_tokens": sum(t["output_tokens"] for t in telemetry_list),
            "duration_ms": sum(t["duration_ms"] for t in telemetry_list),
        }

    async def execute_run(
        self,
        *,
        items: list[BenchmarkItem],
        cfg: ProtocolConfig,
        item_concurrency: int = 2,
    ) -> list[dict[str, Any]]:
        """Run a full condition over items with atomic JSONL checkpointing & crash resumption."""
        run_dir = self.runs_dir / cfg.run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        items_path = run_dir / "items.jsonl"
        turns_path = run_dir / "turns.jsonl"
        manifest_path = run_dir / "manifest.json"

        completed: dict[str, dict[str, Any]] = {}
        if items_path.exists():
            for line in items_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    rec = json.loads(line)
                    completed[rec["item_id"]] = rec

        pending = [it for it in items if it.item_id not in completed]
        sem = asyncio.Semaphore(max(1, item_concurrency))
        write_lock = asyncio.Lock()

        async def _worker(it: BenchmarkItem) -> None:
            async with sem:
                rec = await self.run_item(it, cfg, turns_path)
                async with write_lock:
                    with items_path.open("a", encoding="utf-8") as fh:
                        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    completed[it.item_id] = rec
                    print(
                        f"  [{cfg.run_id}] {len(completed)}/{len(items)} done "
                        f"({it.item_id}: choice={rec['final_choice']} ok={rec['is_correct']} ${rec['cost_usd']:.4f})",
                        flush=True,
                    )

        if pending:
            await asyncio.gather(*[_worker(it) for it in pending])

        ordered = [completed[it.item_id] for it in items if it.item_id in completed]
        all_done = list(completed.values())
        manifest = {
            "run_id": cfg.run_id,
            "condition": cfg.condition,
            "config": asdict(cfg),
            "model": self.client.model,
            "effort": cfg.effort or self.client.effort,
            "prompt_version": PROMPT_VERSION,
            "prompt_bundle_sha256": prompt_bundle_hash(),
            "completed_items": len(all_done),
            "planned_items": max(len(all_done), len(items)),
            "total_cost_usd": round(sum(r["cost_usd"] for r in all_done), 6),
            "total_calls": sum(r["total_calls"] for r in all_done),
            "total_input_tokens": sum(r["input_tokens"] for r in all_done),
            "total_cache_read_tokens": sum(r.get("cache_read_tokens", 0) for r in all_done),
            "total_cache_creation_tokens": sum(r.get("cache_creation_tokens", 0) for r in all_done),
            "total_output_tokens": sum(r["output_tokens"] for r in all_done),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        return ordered

    async def run_swap_controlled_audit(
        self,
        *,
        run_id: str,
        items: list[BenchmarkItem],
        records_a: dict[str, dict[str, Any]],
        records_b: dict[str, dict[str, Any]],
        label_a: str,
        label_b: str,
        format_mode: Literal["legacy", "balanced"] = "legacy",
    ) -> list[dict[str, Any]]:
        """Secondary Track B pairwise rubric evaluation with strict [A,B] and [B,A] position swap control.

        `format_mode="legacy"` reproduces the original R11 judge inputs (hard 1,600-char cut); `"balanced"` is the
        post-hoc R11b repair that keeps every section of each candidate within the same 1,600-char budget.
        """
        run_dir = self.runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        out_path = run_dir / f"audit_{label_a}_vs_{label_b}.jsonl"

        existing: dict[str, dict[str, Any]] = {}
        if out_path.exists():
            for line in out_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    rec = json.loads(line)
                    existing[rec["item_id"]] = rec

        sys_p = pairwise_audit_system()
        for it in items:
            if it.item_id in existing or it.item_id not in records_a or it.item_id not in records_b:
                continue
            cand_a = format_audit_candidate(records_a[it.item_id], mode=format_mode)
            cand_b = format_audit_candidate(records_b[it.item_id], mode=format_mode)

            ab_res, ba_res = await asyncio.gather(
                self.client.invoke_structured(
                    system_prompt=sys_p,
                    user_prompt=f"Question: {it.question}\n\n--- Response A ---\n{cand_a}\n\n--- Response B ---\n{cand_b}",
                    response_model=PairwiseAuditVerdict,
                    run_id=run_id,
                    call_tag=f"{run_id}:{it.item_id}:{label_a}_vs_{label_b}:AB",
                ),
                self.client.invoke_structured(
                    system_prompt=sys_p,
                    user_prompt=f"Question: {it.question}\n\n--- Response A ---\n{cand_b}\n\n--- Response B ---\n{cand_a}",
                    response_model=PairwiseAuditVerdict,
                    run_id=run_id,
                    call_tag=f"{run_id}:{it.item_id}:{label_a}_vs_{label_b}:BA",
                ),
            )
            v_ab: PairwiseAuditVerdict = ab_res.parsed  # type: ignore[assignment]
            v_ba: PairwiseAuditVerdict = ba_res.parsed  # type: ignore[assignment]

            def _resolve(ab_w: str, ba_w: str) -> str:
                # In BA order, A is label_b and B is label_a
                mapped_ab = label_a if ab_w == "A" else (label_b if ab_w == "B" else "tie")
                mapped_ba = label_b if ba_w == "A" else (label_a if ba_w == "B" else "tie")
                return mapped_ab if mapped_ab == mapped_ba else "inconsistent_flip"

            rec = {
                "item_id": it.item_id,
                "label_a": label_a,
                "label_b": label_b,
                "overall": _resolve(v_ab.winner_overall, v_ba.winner_overall),
                "steelman_fairness": _resolve(v_ab.winner_steelman_fairness, v_ba.winner_steelman_fairness),
                "crux_clarity": _resolve(v_ab.winner_crux_clarity, v_ba.winner_crux_clarity),
                "calibration": _resolve(v_ab.winner_calibration, v_ba.winner_calibration),
                "ab_raw": v_ab.model_dump(),
                "ba_raw": v_ba.model_dump(),
                # Exact judge inputs (added in review_06) so section composition can be audited after the fact.
                "format_mode": format_mode,
                "judge_input_a": cand_a,
                "judge_input_b": cand_b,
                "cost_usd": round(ab_res.cost_usd + ba_res.cost_usd, 8),
            }
            with out_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            existing[it.item_id] = rec

        return [existing[it.item_id] for it in items if it.item_id in existing]


def run_native_claude_subagents_demo(
    question: str,
    personas: list[AgentPersona],
    *,
    claude_bin: str,
    model: str,
    env: dict[str, str],
    max_budget_usd: float = 0.25,
) -> dict[str, Any]:
    """Optional interactive showcase invoking Claude Code's native `--agents` subagent delegation."""
    agents_spec = {
        p.agent_id: {
            "description": f"{p.name}: {p.epistemic_stance}",
            "prompt": (
                f"You are {p.name}. Lens: {p.disciplinary_lens}. Stance: {p.epistemic_stance}. "
                "Always steelman opposing views fairly before critiquing, isolate testable cruxes, "
                "and report calibrated uncertainty."
            ),
        }
        for p in personas
    }
    prompt = (
        f"Question: {question}\n\n"
        f"Consult your custom agents ({', '.join(agents_spec.keys())}) to conduct a Good-Faith Disagreement: "
        "gather independent views, require steelmanning and Double Crux isolation, and output a consensus-free Epistemic Map."
    )
    cmd = [
        claude_bin,
        "-p",
        "--bare",
        "--model",
        model,
        "--no-session-persistence",
        "--output-format",
        "json",
        "--max-budget-usd",
        f"{max_budget_usd:.4f}",
        "--agents",
        json.dumps(agents_spec),
    ]
    proc = subprocess.run(cmd, input=prompt, text=True, capture_output=True, env=env, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Native subagents demo failed: {proc.stderr[:400]}")
    return json.loads(proc.stdout)
