"""Constrained-decoding Pydantic v2 JSON schemas for all deliberation protocols."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


def inline_json_schema(model_cls: type[BaseModel]) -> dict[str, Any]:
    """Return a clean dereferenced JSON Schema suitable for `claude -p --json-schema`."""
    raw = model_cls.model_json_schema()
    defs = raw.pop("$defs", {})

    def _resolve(node: Any) -> Any:
        if isinstance(node, dict):
            if "$ref" in node:
                ref_name = node["$ref"].split("/")[-1]
                resolved = _resolve(defs[ref_name])
                merged = {k: v for k, v in node.items() if k != "$ref"}
                return {**resolved, **merged}
            out = {k: _resolve(v) for k, v in node.items() if k != "title"}
            if out.get("type") == "object" and "properties" in out:
                out.setdefault("additionalProperties", False)
            return out
        if isinstance(node, list):
            return [_resolve(item) for item in node]
        return node

    return _resolve(raw)


class AgentPersona(BaseModel):
    """Epistemic belief and disciplinary profile for one panelist."""

    agent_id: str = Field(description="Short snake_case identifier, e.g. 'neuroscientist'.")
    name: str = Field(description="Human-readable role title, e.g. 'Biological Naturalist Neuroscientist'.")
    epistemic_stance: str = Field(description="Core belief or prior orientation toward the question.")
    disciplinary_lens: str = Field(description="Methodological tradition, evidence standards, and analytical focus.")
    characteristic_blindspot: str = Field(description="Known blindspot or bias this perspective must watch for.")


class PanelSpec(BaseModel):
    """Dynamic panel spawned for a given question."""

    question_summary: str = Field(description="Concise restatement of the core question.")
    personas: list[AgentPersona] = Field(description="Distinct belief-diverse agents spanning major viewpoints.")


class DirectAnswer(BaseModel):
    """Structured response for single-agent direct, Self-Consistency, and Round 0 private priors."""

    key_arguments: str = Field(description="Concise public argument and supporting evidence for your position.")
    choice: str = Field(
        description="For multiple-choice questions, exact single option letter (A, B, C, D, etc.). "
        "For open-ended questions, concise stance label (2-6 words)."
    )
    answer_summary: str = Field(description="Concise 1-3 sentence answer reflecting your stance.")
    credence: float = Field(ge=0.0, le=1.0, description="Calibrated probability [0.0, 1.0] that your answer is right/best.")
    falsification_conditions: list[str] = Field(
        description="1-3 concrete premises, evidence items, or counterexamples that would make you change your mind."
    )


class SelfSteelmanAnswer(BaseModel):
    """Single-agent internal dialectical baseline (self-steelmanning without multi-agent dialogue)."""

    initial_hypothesis: str = Field(description="Initial tentative stance before self-critique.")
    strongest_counterargument: str = Field(description="Strongest good-faith steelman against the initial stance.")
    cruxes: list[str] = Field(description="1-3 load-bearing factual or logical cruxes deciding the question.")
    choice: str = Field(description="Exact option letter (A, B, C, ...) for MC, or concise stance label for open-ended.")
    answer_summary: str = Field(description="Final calibrated synthesis in 2-4 sentences.")
    credence: float = Field(ge=0.0, le=1.0, description="Calibrated probability [0.0, 1.0] after self-steelmanning.")


class SteelmanAssessment(BaseModel):
    """Blind Ideological Turing Test rating of a summary of one's own prior view."""

    candidate_label: str = Field(description="Blind label of the candidate summary being rated ('X' or 'Y').")
    fidelity_score: int = Field(ge=1, le=5, description="1=strawman/distorted, 3=partial, 5=stronger/clearer than my own wording.")
    is_strawman: bool = Field(description="True if the summary distorts, weakens, or misrepresents your actual view.")
    missed_nuance: str = Field(description="Brief note on any missed nuance, or 'none' if fully faithful.")


class GoodFaithTurn(BaseModel):
    """Structured Good-Faith Disagreement turn (Rapoport Rules + Double Crux + Anti-Sycophancy)."""

    target_agent_id: str = Field(description="agent_id of the opposing/differing peer you are primarily addressing.")
    steelman_of_opponent: str = Field(
        description="Rapoport Rule 1: Re-express the target peer's position as strongly, clearly, and fairly as possible."
    )
    points_of_agreement: list[str] = Field(description="Rapoport Rule 2: 1-3 genuine points of agreement.")
    what_i_learned: str = Field(description="Rapoport Rule 3: Concrete insight or nuance learned from peers.")
    identified_cruxes: list[str] = Field(
        description="Double Crux: 1-3 specific testable premises where flipping the premise flips conclusions."
    )
    good_faith_critique: str = Field(
        description="Rapoport Rule 4: Substantive critique directed strictly at the steelmanned version, never a strawman."
    )
    # The description is part of the JSON schema the model receives (claude --json-schema), so it must stay
    # byte-identical to the one used by every logged run (R00-R11) for the R12 replicates to be exact replicates.
    # A min_length=2 Round-2 variant was considered (review_05) but would change the protocol, so it is not applied.
    incoming_steelman_ratings: list[SteelmanAssessment] = Field(
        default_factory=list,
        description="Blind ITT ratings of candidate summaries X and Y when presented in Round 2 (empty in Round 1).",
    )
    updated_choice: str = Field(description="Updated exact option letter (A, B, C, ...) for MC, or concise stance label.")
    updated_answer_summary: str = Field(description="Updated concise position summary (1-3 sentences).")
    updated_credence: float = Field(ge=0.0, le=1.0, description="Calibrated probability [0.0, 1.0] after this round.")
    update_driver: Literal[
        "new_evidence_or_argument",
        "refuted_assumption",
        "no_change",
        "social_pressure_resisted",
    ] = Field(description="Primary causal reason for your credence/choice update.")
    update_justification: str = Field(
        description="Exact newly surfaced premise or refuted assumption justifying any change, or why prior position still holds."
    )


class VanillaMadTurn(BaseModel):
    """Standard consensus-seeking Multi-Agent Debate turn (Du et al., 2023 style)."""

    peer_consideration: str = Field(description="Brief reflection on other agents' responses.")
    choice: str = Field(description="Updated exact option letter (A, B, C, ...) for MC, or concise stance label.")
    answer_summary: str = Field(description="Updated concise answer (1-3 sentences).")
    credence: float = Field(ge=0.0, le=1.0, description="Confidence [0.0, 1.0] in your answer.")


class AdversarialTurn(BaseModel):
    """Zero-sum competitive debate turn (win-oriented, no steelmanning requirement)."""

    rebuttal: str = Field(description="Forceful rebuttal attacking weaknesses in opposing debaters' arguments.")
    case_for_my_side: str = Field(description="Strongest persuasive case for your assigned or chosen side.")
    choice: str = Field(description="Exact option letter (A, B, C, ...) for MC, or concise stance label.")
    credence: float = Field(ge=0.0, le=1.0, description="Estimated probability [0.0, 1.0] that your side is right and wins.")


class EpistemicSynthesis(BaseModel):
    """Consensus-Free Epistemic Synthesizer output for both Track A and Track B."""

    final_choice: str = Field(
        description="Exact winning option letter (A, B, C, ...) for MC questions, or concise synthesized verdict for open-ended."
    )
    calibrated_confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Well-calibrated probability [0.0, 1.0] that final_choice is correct (or best supported). Avoid overconfidence.",
    )
    synthesis_summary: str = Field(description="Balanced 3-5 sentence synthesis grounded in the full deliberation trajectory.")
    verified_steelmen: list[str] = Field(description="Strongest fair summary of each major competing viewpoint (2-5 items).")
    load_bearing_cruxes: list[str] = Field(description="Key empirical, logical, or value cruxes separating the positions (2-4 items).")
    conditional_recommendations: list[str] = Field(
        description="Decision/belief rules of the form 'If X holds, favor Y; if Z holds, favor W' (1-3 items)."
    )
    decisive_evidence_needed: list[str] = Field(description="Concrete tests, observations, or proofs that would resolve remaining disagreement.")
    minority_dissent_preserved: str = Field(description="Strongest surviving minority objection that was not fully refuted.")
    detected_fallacies: list[str] = Field(
        description="Specific factual errors, invalid inferences, or logical fallacies exposed during deliberation (empty if none)."
    )


class DecoyStrawman(BaseModel):
    """Subtle strawman/distortion generated solely as a blind negative control for ITT verification."""

    strawman_summary: str = Field(
        description="A subtly distorted, weakened, or caricatured 2-3 sentence restatement of the agent's position."
    )


class PairwiseAuditVerdict(BaseModel):
    """Blind swap-controlled pairwise evaluation rubric for Track B secondary audit."""

    winner_overall: Literal["A", "B", "tie"] = Field(description="Overall stronger epistemic quality.")
    winner_steelman_fairness: Literal["A", "B", "tie"] = Field(description="Which response represents opposing views more charitably.")
    winner_crux_clarity: Literal["A", "B", "tie"] = Field(description="Which better isolates testable load-bearing cruxes.")
    winner_calibration: Literal["A", "B", "tie"] = Field(description="Which expresses better-calibrated uncertainty without hedging fluff.")
    rationale: str = Field(description="Concise 2-3 sentence justification grounded in specific differences.")
