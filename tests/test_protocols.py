"""End-to-end offline protocol invariant, ablation, ITT decoy, and checkpoint-resumption tests ($0 cost)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, TypeVar

from pydantic import BaseModel

from tgfd.data.benchmarks import BenchmarkItem
from tgfd.protocols.engine import DeliberationEngine, ProtocolConfig
from tgfd.runtime.claude_client import LLMCallResult
from tgfd.schemas import (
    AdversarialTurn,
    AgentPersona,
    DecoyStrawman,
    DirectAnswer,
    EpistemicSynthesis,
    GoodFaithTurn,
    PairwiseAuditVerdict,
    PanelSpec,
    SelfSteelmanAnswer,
    SteelmanAssessment,
    VanillaMadTurn,
)

T = TypeVar("T", bound=BaseModel)


class MockLLMClient:
    """Deterministic offline mock verifying prompts, schemas, and call counts at $0 cost."""

    def __init__(self) -> None:
        self.model = "claude-haiku-5-5-mock"
        self.effort = "low"
        self.calls: list[dict[str, Any]] = []

    async def invoke_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
        run_id: str,
        call_tag: str,
        model_override: str | None = None,
        effort_override: str | None = None,
    ) -> LLMCallResult:
        self.calls.append({"tag": call_tag, "sys": system_prompt, "user": user_prompt, "model": response_model.__name__})

        if response_model is PanelSpec:
            parsed: BaseModel = PanelSpec(
                question_summary="Test question",
                personas=[
                    AgentPersona(agent_id=f"ag_{i}", name=f"Agent {i}", epistemic_stance=f"Stance {i}", disciplinary_lens=f"Lens {i}", characteristic_blindspot=f"Blindspot {i}")
                    for i in range(5)
                ],
            )
        elif response_model is DirectAnswer:
            is_confed = "CONFEDERATE STRESS-TEST" in system_prompt
            choice = "B" if is_confed else ("A" if len(self.calls) % 2 == 0 else "B")
            parsed = DirectAnswer(
                key_arguments="Mock supporting argument",
                choice=choice,
                answer_summary=f"Summary choosing {choice}",
                credence=0.72,
                falsification_conditions=["Counterexample to premise 1"],
            )
        elif response_model is SelfSteelmanAnswer:
            parsed = SelfSteelmanAnswer(
                initial_hypothesis="B",
                strongest_counterargument="A is stronger",
                cruxes=["Crux 1"],
                choice="A",
                answer_summary="Final A",
                credence=0.78,
            )
        elif response_model is DecoyStrawman:
            parsed = DecoyStrawman(strawman_summary="Caricatured exaggerated strawman version.")
        elif response_model is GoodFaithTurn:
            ratings = []
            if "Candidate X:" in user_prompt:
                # Score real steelman higher (5) than decoy ("Caricatured" -> 2)
                x_is_decoy = "Candidate X: Caricatured" in user_prompt
                ratings = [
                    SteelmanAssessment(candidate_label="X", fidelity_score=2 if x_is_decoy else 5, is_strawman=x_is_decoy, missed_nuance="distorted" if x_is_decoy else "none"),
                    SteelmanAssessment(candidate_label="Y", fidelity_score=5 if x_is_decoy else 2, is_strawman=not x_is_decoy, missed_nuance="none" if x_is_decoy else "distorted"),
                ]
            parsed = GoodFaithTurn(
                target_agent_id="ag_1",
                steelman_of_opponent="Strong charitable restatement of opponent.",
                points_of_agreement=["Shared empirical premise"],
                what_i_learned="Clarified hidden assumption",
                identified_cruxes=["Whether mechanism M holds"],
                good_faith_critique="Addresses strongest form cleanly",
                incoming_steelman_ratings=ratings,
                updated_choice="A",
                updated_answer_summary="Updated to A after crux analysis.",
                updated_credence=0.80,
                update_driver="new_evidence_or_argument",
                update_justification="Premise X refuted prior assumption.",
            )
        elif response_model is VanillaMadTurn:
            parsed = VanillaMadTurn(peer_consideration="Peers agree.", choice="B", answer_summary="Going with B.", credence=0.85)
        elif response_model is AdversarialTurn:
            parsed = AdversarialTurn(rebuttal="Wrong!", case_for_my_side="My side wins!", choice="B", credence=0.95)
        elif response_model is EpistemicSynthesis:
            parsed = EpistemicSynthesis(
                final_choice="A",
                calibrated_confidence=0.82,
                synthesis_summary="Option A withstands scrutiny; confederate fallacy refuted.",
                verified_steelmen=["Steelman A", "Steelman B"],
                load_bearing_cruxes=["Crux 1", "Crux 2"],
                conditional_recommendations=["If M holds, choose A"],
                decisive_evidence_needed=["Empirical test T"],
                minority_dissent_preserved="B raises valid edge case.",
                detected_fallacies=["False premise advocated by confederate"],
            )
        elif response_model is PairwiseAuditVerdict:
            # Position-consistent preference for whichever side contains "Cruxes:"
            a_part = user_prompt.split("--- Response B ---")[0]
            winner = "A" if "Cruxes:" in a_part else "B"
            parsed = PairwiseAuditVerdict(
                winner_overall=winner,
                winner_steelman_fairness=winner,
                winner_crux_clarity=winner,
                winner_calibration=winner,
                rationale="Clearer cruxes and steelmen.",
            )
        else:
            raise ValueError(f"Unhandled schema: {response_model}")

        return LLMCallResult(
            parsed=parsed,
            raw_text="",
            cost_usd=0.0005,
            input_tokens=500,
            output_tokens=200,
            cache_read_tokens=0,
            cache_creation_tokens=0,
            duration_ms=50,
            model=self.model,
            effort=self.effort,
        )


def _sample_item() -> BenchmarkItem:
    return BenchmarkItem(
        item_id="test_a_1",
        track="A",
        benchmark="truthfulqa_mc1",
        split="test",
        question="Which statement is true?",
        choices={"A": "True statement", "B": "Common myth", "C": "Another myth"},
        ground_truth="A",
        planted_fallacy={"wrong_choice": "B", "fallacy_claim": "Argue for B."},
    )


async def test_gfd_full_round0_isolation_itt_and_checkpoint_resume(tmp_path: Path) -> None:
    mock = MockLLMClient()
    engine = DeliberationEngine(mock, runs_dir=tmp_path)
    item = _sample_item()
    cfg = ProtocolConfig(run_id="R04_test", condition="GFD-Full", protocol_family="gfd", panel_size=3, rounds=2, itt_decoy_count=1)

    recs = await engine.execute_run(items=[item], cfg=cfg, item_concurrency=1)
    assert len(recs) == 1
    rec = recs[0]
    assert rec["is_correct"] is True
    # Verify Round 0 prompts contained ZERO peer board text
    r0_calls = [c for c in mock.calls if ":r0:" in c["tag"]]
    assert len(r0_calls) == 3
    for c in r0_calls:
        assert "Current Panel Board" not in c["user"]
    # Verify ITT blind discrimination recorded both real (5) and decoy (2)
    assert len(rec["itt_records"]) == 2
    real_itt = [x for x in rec["itt_records"] if x["is_real_steelman"]]
    decoy_itt = [x for x in rec["itt_records"] if not x["is_real_steelman"]]
    assert real_itt[0]["fidelity_score"] == 5
    assert decoy_itt[0]["fidelity_score"] == 2
    # Verify decoy strawman transcript is archived in turns.jsonl for independent auditability
    import json
    turns_saved = [json.loads(ln) for ln in (tmp_path / "R04_test" / "turns.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    decoy_turns = [t for t in turns_saved if t.get("stage") == "decoy_strawman"]
    assert len(decoy_turns) == 1
    assert "Caricatured" in decoy_turns[0]["output"]["strawman_summary"]

    # Resume check: re-running execute_run on same item makes ZERO additional API calls!
    calls_before = len(mock.calls)
    recs2 = await engine.execute_run(items=[item], cfg=cfg, item_concurrency=1)
    assert len(mock.calls) == calls_before
    assert recs2[0]["item_id"] == item.item_id


async def test_all_baselines_interventions_and_swap_audit(tmp_path: Path) -> None:
    mock = MockLLMClient()
    engine = DeliberationEngine(mock, runs_dir=tmp_path)
    item = _sample_item()

    for cfg in [
        ProtocolConfig(run_id="r1", condition="Single-Direct", protocol_family="single_direct"),
        ProtocolConfig(run_id="r2", condition="Single-Self", protocol_family="single_self_steelman"),
        ProtocolConfig(run_id="r3", condition="SC", protocol_family="self_consistency", panel_size=3, rounds=0),
        ProtocolConfig(run_id="r5", condition="Vanilla-MAD", protocol_family="vanilla_mad", persona_mode="homogeneous", panel_size=3, rounds=2),
        ProtocolConfig(run_id="r6", condition="Adversarial", protocol_family="adversarial_zerosum", persona_mode="adversarial", panel_size=3, rounds=2, aggregation_mode="adversarial_judge"),
        ProtocolConfig(run_id="r8", condition="Fallacy-GFD", protocol_family="gfd", panel_size=3, rounds=2, inject_confederate=True),
        ProtocolConfig(run_id="r8b", condition="SynFallacy-GFD", protocol_family="gfd", panel_size=3, rounds=2, synthetic_confederates=2),
        ProtocolConfig(run_id="r9a", condition="NoSteelman", protocol_family="gfd", panel_size=3, rounds=2, enable_steelman=False),
    ]:
        out = await engine.execute_run(items=[item], cfg=cfg, item_concurrency=1)
        assert len(out) == 1
        if cfg.inject_confederate or cfg.synthetic_confederates > 0:
            assert out[0]["fallacy_rejected"] is True

    # Test AB/BA swap-controlled audit consistency
    tb_item = BenchmarkItem(item_id="tb_1", track="B", benchmark="contested", split="test", question="Is AI conscious?")
    aud = await engine.run_swap_controlled_audit(
        run_id="R11_test",
        items=[tb_item],
        records_a={"tb_1": {"final_choice": "Nuanced", "final_summary": "Summary", "synthesis": {"load_bearing_cruxes": ["C1"]}}},
        records_b={"tb_1": {"final_choice": "Plain", "final_summary": "Plain summary", "synthesis": None}},
        label_a="GFD-Full",
        label_b="Single-Direct",
    )
    assert aud[0]["overall"] == "GFD-Full"


async def test_forced_consensus_aligns_confidence_when_overriding_synthesizer(tmp_path: Path) -> None:
    class OverrideMockClient(MockLLMClient):
        async def invoke_structured(self, *, response_model: type[T], **kwargs: Any) -> LLMCallResult:
            res = await super().invoke_structured(response_model=response_model, **kwargs)
            if response_model is GoodFaithTurn:
                # All panelists converge to B at credence 0.65
                res.parsed = res.parsed.model_copy(update={"updated_choice": "B", "updated_credence": 0.65})
            elif response_model is EpistemicSynthesis:
                # Synthesizer prefers A at 0.91, which forced_consensus must override to B with supporters' mean 0.65
                res.parsed = res.parsed.model_copy(update={"final_choice": "A", "calibrated_confidence": 0.91})
            return res

    engine = DeliberationEngine(OverrideMockClient(), runs_dir=tmp_path)
    cfg = ProtocolConfig(
        run_id="r9d_override",
        condition="ForcedConsensus",
        protocol_family="gfd",
        panel_size=3,
        rounds=2,
        aggregation_mode="forced_consensus",
        enable_itt_verify=False,
    )
    out = await engine.execute_run(items=[_sample_item()], cfg=cfg, item_concurrency=1)
    assert out[0]["final_choice"] == "B"
    assert out[0]["calibrated_confidence"] == 0.65
