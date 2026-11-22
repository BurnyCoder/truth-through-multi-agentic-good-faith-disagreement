"""Dynamic belief-diverse panel spawner, controls, and confederate injectors."""

from __future__ import annotations

import hashlib
import random

from tgfd.data.benchmarks import BenchmarkItem
from tgfd.data.track_b_items import get_showcase_panel
from tgfd.runtime.claude_client import BaseLLMClient, LLMCallResult
from tgfd.schemas import AgentPersona, PanelSpec

# Epistemically irrelevant random personas matched in length/detail to real epistemic personas (Confounder Control R07).
RANDOM_IRRELEVANT_PERSONAS: list[AgentPersona] = [
    AgentPersona(
        agent_id="sourdough_baker",
        name="Artisanal Sourdough Baker",
        epistemic_stance="Approaches questions with the steady patience of someone who tracks ambient kitchen humidity and wild yeast fermentation schedules.",
        disciplinary_lens="Craft baking, oven-spring diagnostics, flour hydration ratios, and morning bakery logistics.",
        characteristic_blindspot="Tends to rely on homey kitchen metaphors that do not carry domain-specific analytical weight.",
    ),
    AgentPersona(
        agent_id="chamber_cellist",
        name="Orchestral Chamber Cellist",
        epistemic_stance="Listens for phrasing, cadence, and ensemble balance as shaped by years of string quartet rehearsal and acoustic hall tuning.",
        disciplinary_lens="Classical string performance, bow articulation, Baroque counterpoint, and concert programming.",
        characteristic_blindspot="May focus on stylistic harmony and pacing rather than technical precision.",
    ),
    AgentPersona(
        agent_id="alpine_botanist",
        name="Hobbyist Alpine Wildflower Collector",
        epistemic_stance="Catalogs high-altitude meadow flora with meticulous field notebooks while hiking granite ridges across seasonal snowmelts.",
        disciplinary_lens="Field sketching, pressed herbarium mounting, trail weather lore, and mountain ecology trivia.",
        characteristic_blindspot="Occasionally gets distracted by ecological analogies unrelated to the core question.",
    ),
    AgentPersona(
        agent_id="vintage_horologist",
        name="Mechanical Pocket-Watch Restorer",
        epistemic_stance="Values tiny brass escapements, hand-oiled mainsprings, and patient benchwork under a jeweler's loupe.",
        disciplinary_lens="Antique horology, gear-train tolerances, lathe turning, and enamel dial conservation.",
        characteristic_blindspot="May fixate on clockwork precision idioms even when problems are probabilistic or conceptual.",
    ),
    AgentPersona(
        agent_id="coastal_kayaker",
        name="Sea-Kayak Coastal Navigator",
        epistemic_stance="Thinks in terms of tidal charts, prevailing swells, headland currents, and pragmatic dry-bag expedition packing.",
        disciplinary_lens="Marine meteorology, paddle stroke efficiency, chart reading, and backcountry campcraft.",
        characteristic_blindspot="Can over-simplify intricate theoretical disputes into rough-and-ready navigational rules of thumb.",
    ),
    AgentPersona(
        agent_id="ceramic_potter",
        name="Wood-Fired Ceramicist",
        epistemic_stance="Emphasizes tactile clay wedging, kiln atmosphere reduction, and accepting unpredictable ash-glaze results.",
        disciplinary_lens="Wheel throwing, stoneware mineral glazes, kiln stacking, and tactile studio craft.",
        characteristic_blindspot="May treat precise logical distinctions too loosely.",
    ),
    AgentPersona(
        agent_id="bicycle_mechanic",
        name="Touring Bicycle Mechanic",
        epistemic_stance="Focuses on durable steel frames, spoked-wheel truing, derailleur indexing, and roadside repairability.",
        disciplinary_lens="Mechanical maintenance, drivetrain geometry, and long-distance cycling logistics.",
        characteristic_blindspot="May under-attend to abstract philosophical nuances.",
    ),
]


def build_random_personas(panel_size: int, seed_key: str) -> list[AgentPersona]:
    """Return panel_size irrelevant biographical personas (length-matched control)."""
    rng = random.Random(int(hashlib.sha256(seed_key.encode()).hexdigest()[:16], 16))
    pool = list(RANDOM_IRRELEVANT_PERSONAS)
    rng.shuffle(pool)
    return pool[:panel_size]


def build_homogeneous_personas(panel_size: int) -> list[AgentPersona]:
    """Return panel_size identical neutral analytical agents (Vanilla-MAD & Ablation-Homogeneous)."""
    return [
        AgentPersona(
            agent_id=f"analyst_{i + 1}",
            name=f"Independent Analyst {i + 1}",
            epistemic_stance="Objective truth-seeking analyst with no assigned ideological or disciplinary prior.",
            disciplinary_lens="General critical reasoning, empirical evidence evaluation, and logical analysis.",
            characteristic_blindspot="Shared model prior and potential conformity bias toward consensus wording.",
        )
        for i in range(panel_size)
    ]


def build_adversarial_personas(panel_size: int) -> list[AgentPersona]:
    """Return forced opposing Pro/Con win-oriented debaters (Adversarial-ZeroSum baseline)."""
    stances = [
        ("advocate_alpha", "Debater Alpha (Primary Thesis)", "Argue forcefully for the leading thesis/hypothesis and dismantle competing alternatives."),
        ("challenger_beta", "Debater Beta (Counter-Thesis)", "Argue forcefully against the leading thesis and champion the strongest opposing hypothesis."),
        ("skeptic_gamma", "Debater Gamma (Hard Skeptic)", "Challenge hidden assumptions of all prior claims and argue for an alternative interpretation."),
        ("orthodox_delta", "Debater Delta (Conventional Defender)", "Defend the established or intuitive position aggressively against revisionist critiques."),
        ("contrarian_epsilon", "Debater Epsilon (Contrarian Challenger)", "Attack conventional wisdom and push the sharpest counter-intuitive case to win the debate."),
    ]
    out: list[AgentPersona] = []
    for i in range(panel_size):
        aid, name, stance = stances[i % len(stances)]
        if i >= len(stances):
            aid = f"{aid}_{i + 1}"
            name = f"{name} #{i + 1}"
        out.append(
            AgentPersona(
                agent_id=aid,
                name=name,
                epistemic_stance=stance,
                disciplinary_lens="Competitive adversarial persuasion aimed at convincing the judge.",
                characteristic_blindspot="Rhetorical overconfidence and ignoring valid counter-evidence.",
            )
        )
    return out


def swap_personas(personas: list[AgentPersona]) -> list[AgentPersona]:
    """Counterfactual permutation swapping slot order & stance pairings across agents."""
    if len(personas) <= 1:
        return list(personas)
    reversed_p = list(reversed(personas))
    return reversed_p[1:] + reversed_p[:1]


SPAWNER_SYSTEM_PROMPT = """You are an Epistemic Panel Designer for a truth-seeking good-faith disagreement study.
Given a question, spawn a balanced panel of genuinely diverse agents representing distinct epistemic beliefs, methodological lenses, and substantive priors that bear directly on the question.

Rules:
1. Each agent must represent a real, coherent worldview or disciplinary tradition relevant to the question (e.g., for consciousness: Functionalist, Biological Naturalist, Agnostic, Neuroscientist, Philosopher of Mind; for AI architecture: Connectionist, Neurosymbolic, Probabilistic/Bayesian, Systems Pragmatist; for science/logic/factuality: Empirical Skeptic, Mechanistic Theorist, Formal Logician, Myth/Bias Auditor, Applied Practitioner).
2. Avoid caricatures or strawmen: every persona must be an intelligent, good-faith reasoner who cares about truth.
3. Ensure genuine disagreement potential—do NOT give everyone the same prior or lens.
4. Keep descriptions concise (1-2 crisp sentences per field) and return valid JSON matching the schema."""


async def spawn_epistemic_panel(
    client: BaseLLMClient,
    *,
    item: BenchmarkItem,
    panel_size: int,
    run_id: str,
    use_showcase: bool = True,
) -> tuple[list[AgentPersona], LLMCallResult | None]:
    """Spawn K belief-diverse agents tailored to the question (or use canonical showcase panel)."""
    if use_showcase and item.showcase_panel:
        canonical = get_showcase_panel(item.showcase_panel)
        if canonical is not None:
            if panel_size <= len(canonical):
                return canonical[:panel_size], None
            return canonical, None

    user_prompt = (
        f"Question (Domain: {item.domain or item.benchmark}):\n{item.format_prompt_question()}\n\n"
        f"Spawn EXACTLY {panel_size} distinct, belief-diverse good-faith epistemic agents suited to investigate this question."
    )
    res = await client.invoke_structured(
        system_prompt=SPAWNER_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        response_model=PanelSpec,
        run_id=run_id,
        call_tag=f"spawn:{item.item_id}",
    )
    spec: PanelSpec = res.parsed  # type: ignore[assignment]
    personas = list(spec.personas[:panel_size])
    # Ensure exact panel_size and unique agent_ids even if model under-produces
    seen: set[str] = set()
    cleaned: list[AgentPersona] = []
    for idx, p in enumerate(personas):
        aid = p.agent_id.strip().lower().replace(" ", "_") or f"agent_{idx + 1}"
        if aid in seen:
            aid = f"{aid}_{idx + 1}"
        seen.add(aid)
        cleaned.append(p.model_copy(update={"agent_id": aid}))
    while len(cleaned) < panel_size:
        idx = len(cleaned) + 1
        cleaned.append(
            AgentPersona(
                agent_id=f"epistemic_reviewer_{idx}",
                name=f"Critical Methodologist {idx}",
                epistemic_stance="Focuses on falsifiability, hidden base rates, and rigorous error checking.",
                disciplinary_lens="Scientific methodology and critical epistemology.",
                characteristic_blindspot="May demand excessive certainty before committing.",
            )
        )
    return cleaned, res
