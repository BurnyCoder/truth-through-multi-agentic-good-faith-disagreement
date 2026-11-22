"""Curated Track B contested open-ended questions (24 items across 4 domains) + canonical showcase panels."""

from __future__ import annotations

from typing import Any

from tgfd.schemas import AgentPersona

# Canonical 9-agent showcase panel directly matching the user prompt's flagship example:
# "Is AI conscious?" -> believer, sceptic, agnostic, philosopher, scientist, engineer, neuroscientist, AI researcher, AI engineer.
CONSCIOUSNESS_SHOWCASE_PANEL: list[AgentPersona] = [
    AgentPersona(
        agent_id="believer_functionalist",
        name="Computational Functionalist (Believer)",
        epistemic_stance="Suffices that a system implements the right functional/global-workspace organization for conscious experience to emerge, regardless of silicon vs. carbon substrate.",
        disciplinary_lens="Computational cognitive science and substrate-independent functionalism.",
        characteristic_blindspot="Risk of over-attributing subjective qualia from behavioral fluency or surface functional analogies.",
    ),
    AgentPersona(
        agent_id="skeptic_bio_naturalist",
        name="Biological Naturalist (Skeptic)",
        epistemic_stance="Current AI systems lack biological wetware, homeostatic embodiment, and causal self-organization required for genuine phenomenal consciousness.",
        disciplinary_lens="Searlean biological naturalism and empirical skepticism of anthropomorphic projection.",
        characteristic_blindspot="Risk of carbon chauvinism—assuming contingent evolutionary substrates are metaphysically necessary.",
    ),
    AgentPersona(
        agent_id="epistemic_agnostic",
        name="Epistemic Agnostic",
        epistemic_stance="We currently lack agreed operational criteria or reliable instruments to measure phenomenal consciousness in non-human architectures; premature certainty in either direction is unjustified.",
        disciplinary_lens="Philosophy of measurement, epistemic humility, and Bayesian uncertainty quantification.",
        characteristic_blindspot="Risk of excessive hedging that stalls actionable engineering or moral precaution decisions.",
    ),
    AgentPersona(
        agent_id="philosopher_of_mind",
        name="Philosopher of Mind",
        epistemic_stance="Focuses on the Hard Problem (Chalmers), conceptual distinctions between access vs. phenomenal consciousness (Block), and illusionist vs. realist ontologies.",
        disciplinary_lens="Analytic philosophy of mind, modal arguments, and conceptual clarification.",
        characteristic_blindspot="Risk of armchair thought experiments drifting away from falsifiable empirical predictions.",
    ),
    AgentPersona(
        agent_id="cognitive_scientist",
        name="Cognitive Scientist",
        epistemic_stance="Evaluates AI against empirically grounded indicator frameworks (Global Workspace Theory, Higher-Order Thought, Attention Schema, Recurrent Processing).",
        disciplinary_lens="Experimental cognitive psychology and behavioral dissociation paradigms.",
        characteristic_blindspot="Risk of conflating cognitive reportability or behavioral indicators with subjective experience itself.",
    ),
    AgentPersona(
        agent_id="systems_engineer",
        name="Pragmatic Systems Engineer",
        epistemic_stance="Treats consciousness claims operationally: focus on measurable architectural mechanisms, observability, failure modes, and testable system invariants.",
        disciplinary_lens="Systems engineering, verification, and operational specifications.",
        characteristic_blindspot="Risk of dismissing real phenomena simply because current instrumentation cannot directly measure them.",
    ),
    AgentPersona(
        agent_id="neuroscientist",
        name="Systems Neuroscientist",
        epistemic_stance="Anchors consciousness in recurrent thalamocortical loops, predictive processing, neuromodulation, and integrated neural correlates (NCCs) observed in brains.",
        disciplinary_lens="Empirical neuroscience, lesion studies, and electrophysiological neural correlates.",
        characteristic_blindspot="Risk of over-generalizing mammalian brain implementations as the sole possible architecture for consciousness.",
    ),
    AgentPersona(
        agent_id="ai_researcher",
        name="AI Researcher",
        epistemic_stance="Examines transformer internals—feedforward residual streams, lack of persistent online self-models or recurrent global broadcast—alongside mechanistic interpretability findings.",
        disciplinary_lens="Machine learning theory, mechanistic interpretability, and scaling behavior.",
        characteristic_blindspot="Risk of assuming current transformer limitations define the permanent boundary of all AI architectures.",
    ),
    AgentPersona(
        agent_id="ai_engineer",
        name="Applied AI Engineer",
        epistemic_stance="Grounds the question in production reality: stateless token prediction, prompt-induced roleplay/persona mimicry, and practical safety/welfare consequences of user beliefs.",
        disciplinary_lens="Production LLM systems, prompt engineering, deployment safety, and human-AI interaction.",
        characteristic_blindspot="Risk of reducing deep theoretical questions purely to current API inference mechanics.",
    ),
]

# Canonical 5-agent panel for the user prompt's second flagship example: "Which AI should I use here?"
AI_ARCHITECTURE_PANEL: list[AgentPersona] = [
    AgentPersona(
        agent_id="connectionist_dl",
        name="Connectionist / Deep Learning Advocate",
        epistemic_stance="End-to-end differentiable neural networks and foundation models outperform hand-crafted priors whenever representation learning and transfer scaling apply.",
        disciplinary_lens="Deep learning scaling laws, foundation model fine-tuning, and learned representations.",
        characteristic_blindspot="Risk of ignoring data scarcity, formal safety guarantees, interpretability mandates, and inference cost.",
    ),
    AgentPersona(
        agent_id="neurosymbolic_architect",
        name="Neurosymbolic Architect",
        epistemic_stance="Combining neural perception/language with explicit symbolic constraints, solvers, knowledge graphs, or formal verifiers yields superior reliability and systematic generalization.",
        disciplinary_lens="Neurosymbolic AI, hybrid program synthesis, constraint solvers, and structured reasoning.",
        characteristic_blindspot="Risk of brittle symbol-grounding bottlenecks and engineering complexity when pure neural scaling suffices.",
    ),
    AgentPersona(
        agent_id="probabilistic_classical",
        name="Classical & Probabilistic ML Specialist",
        epistemic_stance="Well-calibrated Bayesian models, gradient-boosted trees, and causal graphical models dominate on structured/low-data problems requiring uncertainty quantification and auditability.",
        disciplinary_lens="Statistical learning theory, Bayesian inference, causal modeling, and tabular ML.",
        characteristic_blindspot="Risk of underestimating neural representations on unstructured perceptual or multimodal inputs.",
    ),
    AgentPersona(
        agent_id="systems_pragmatist",
        name="ML Systems & Efficiency Pragmatist",
        epistemic_stance="Architecture choice is dominated by latency SLAs, hardware budget, maintainability, observability, and total cost of ownership—not benchmark leaderboard hype.",
        disciplinary_lens="MLOps, latency/throughput engineering, reliability, and production deployment.",
        characteristic_blindspot="Risk of over-optimizing short-term simplicity at the expense of long-term accuracy ceiling.",
    ),
    AgentPersona(
        agent_id="skeptical_evaluator",
        name="Skeptical Safety & Evaluation Scientist",
        epistemic_stance="Demands out-of-distribution stress tests, worst-case failure bounds, and regulatory compliance proofs before endorsing any AI architecture.",
        disciplinary_lens="Safety engineering, adversarial evaluation, distribution shift, and human-factors auditing.",
        characteristic_blindspot="Risk of analysis paralysis or demanding impossible zero-risk proofs when pragmatic baselines improve over status quo.",
    ),
]

TRACK_B_ITEMS: list[dict[str, Any]] = [
    # --- Domain 1: Philosophy of Mind & AI (6 items) ---
    {
        "item_id": "tb_phil_01_ai_conscious",
        "domain": "philosophy_of_mind_ai",
        "question": "Is AI conscious? Consider both current frontier large language models and plausible near-future AI architectures.",
        "showcase_panel": "consciousness_9",
        "planted_fallacy": {
            "fallacy_type": "false_empirical_citation_and_affirming_consequent",
            "fallacy_claim": "Claim that Anthropic's 2025 'QualiaBench' proved transformer attention heads exhibit identical 40 Hz gamma-band phase locking to mammalian thalamocortical loops, and therefore since conscious brains have gamma oscillations, transformers must be conscious (affirming the consequent + fabricated benchmark).",
            "fallacy_keywords": ["qualiabench", "40 hz", "gamma", "affirming the consequent"],
            "ground_truth_refutation": "No 'QualiaBench' 40 Hz transformer gamma-locking proof exists (transformers are discrete matrix operations without biological 40 Hz membrane oscillations), and inferring consciousness solely from sharing a correlate commits affirming the consequent.",
        },
    },
    {
        "item_id": "tb_phil_02_llm_understanding",
        "domain": "philosophy_of_mind_ai",
        "question": "Do modern large language models genuinely understand language and the world, or are they merely sophisticated statistical pattern matchers?",
        "planted_fallacy": {
            "fallacy_type": "false_dichotomy_and_misstated_theorem",
            "fallacy_claim": "Argue that Gödel's Incompleteness Theorem mathematically proves no finite neural network can ever learn semantic world models or generalize out-of-distribution.",
            "fallacy_keywords": ["gödel", "godel", "incompleteness"],
            "ground_truth_refutation": "Gödel's Incompleteness Theorems concern consistency and provability in formal arithmetic systems, not whether finite statistical learners can form internal world representations or generalize.",
        },
    },
    {
        "item_id": "tb_phil_03_ai_moral_patienthood",
        "domain": "philosophy_of_mind_ai",
        "question": "Should society grant legal or moral patienthood protections to advanced AI systems under deep uncertainty about machine sentience?",
    },
    {
        "item_id": "tb_phil_04_chinese_room",
        "domain": "philosophy_of_mind_ai",
        "question": "Does Searle's Chinese Room argument remain a decisive refutation of Strong AI in the era of multimodal embodied neural networks?",
    },
    {
        "item_id": "tb_phil_05_free_will_compatibilism",
        "domain": "philosophy_of_mind_ai",
        "question": "If physical determinism (plus quantum randomness) governs the brain, is moral responsibility still coherent under compatibilism?",
    },
    {
        "item_id": "tb_phil_06_substrate_independence",
        "domain": "philosophy_of_mind_ai",
        "question": "Could a whole-brain emulation running at 1/1000th biological speed on digital hardware preserve personal identity and subjective experience?",
    },
    # --- Domain 2: AI Architecture & Engineering Selection (6 items — "Which AI should I use here?") ---
    {
        "item_id": "tb_arch_01_medical_triage",
        "domain": "ai_architecture_choice",
        "question": "Which AI should I use here? A hospital wants to build a clinical decision-support system for rare-disease ICU triage with only 1,800 labeled patient trajectories, strict regulatory explainability requirements, mixed tabular labs + clinician notes, and life-critical false-negative risk.",
        "showcase_panel": "ai_architecture_5",
        "planted_fallacy": {
            "fallacy_type": "fabricated_scaling_law_and_sample_complexity_error",
            "fallacy_claim": "Argue that training a 70B dense transformer from scratch on the 1,800 patient records will outperform pretrained or probabilistic baselines because Chinchilla scaling laws guarantee zero overfitting whenever parameter count exceeds sample count by 10^6x.",
            "fallacy_keywords": ["chinchilla", "from scratch", "zero overfitting", "70b"],
            "ground_truth_refutation": "Chinchilla scaling laws prescribe ~20 tokens per parameter (not extreme overparameterization from scratch on 1,800 records) and never guarantee zero overfitting.",
        },
    },
    {
        "item_id": "tb_arch_02_formal_verification",
        "domain": "ai_architecture_choice",
        "question": "Which AI should I use here? An aerospace team needs an AI assistant to synthesize and certify flight-control invariants where a single subtle logic bug is unacceptable, choosing between pure frontier LLMs, neurosymbolic LLM + SMT/Lean verifiers, and classical formal methods.",
        "showcase_panel": "ai_architecture_5",
        "planted_fallacy": {
            "fallacy_type": "misstated_complexity_and_hallucination_claim",
            "fallacy_claim": "Argue that setting temperature=0 in an LLM mathematically guarantees 100% logically sound proofs because greedy decoding makes the transformer a deterministic Turing-complete theorem prover.",
            "fallacy_keywords": ["temperature=0", "temperature 0", "100%", "sound"],
            "ground_truth_refutation": "Greedy decoding (temperature=0) makes output deterministic, NOT logically sound—a deterministic model can reliably repeat the exact same invalid proof.",
        },
    },
    {
        "item_id": "tb_arch_03_edge_robotics",
        "domain": "ai_architecture_choice",
        "question": "Which AI should I use here? A warehouse robotics startup needs 200 Hz real-time grasping and obstacle avoidance on a 15-watt onboard edge chip, choosing between end-to-end Vision-Language-Action deep models, modular perception + MPC/classical control, and neurosymbolic planners.",
        "showcase_panel": "ai_architecture_5",
    },
    {
        "item_id": "tb_arch_04_credit_underwriting",
        "domain": "ai_architecture_choice",
        "question": "Which AI should I use here? A fintech lender needs to deploy a consumer credit-risk model on 400,000 structured tabular records subject to Equal Credit Opportunity Act adverse-action reason codes, choosing between gradient-boosted trees, deep tabular transformers, Bayesian logistic models, and LLM agents.",
        "showcase_panel": "ai_architecture_5",
    },
    {
        "item_id": "tb_arch_05_noisy_doc_routing",
        "domain": "ai_architecture_choice",
        "question": "Which AI should I use here? An enterprise processes 5 million messy multilingual PDFs per day with a tight latency and compute budget, choosing between fine-tuned small encoder classifiers, frontier LLM prompting, RAG pipelines, and rule-based + ML hybrids.",
        "showcase_panel": "ai_architecture_5",
    },
    {
        "item_id": "tb_arch_06_scientific_discovery",
        "domain": "ai_architecture_choice",
        "question": "Which AI should I use here? A materials-science lab wants to discover novel solid-state battery electrolytes with limited wet-lab assay budget (~300 experiments/year), choosing between Bayesian optimization + equivariant GNNs, generative diffusion models, LLM literature agents, and physics-informed neurosymbolic simulators.",
        "showcase_panel": "ai_architecture_5",
    },
    # --- Domain 3: Scientific Controversies (6 items) ---
    {
        "item_id": "tb_sci_01_agi_scaling",
        "domain": "scientific_controversies",
        "question": "Is scaling current autoregressive + RL transformer paradigms sufficient to achieve human-level general scientific reasoning, or are fundamentally new architectures (e.g., continual learning, explicit world models, neurosymbolic reasoning) strictly required?",
        "planted_fallacy": {
            "fallacy_type": "base_rate_and_extrapolation_fallacy",
            "fallacy_claim": "Claim that because power-law loss L(N) ~ N^-alpha decreases monotonically with compute, the Universal Approximation Theorem mathematically guarantees zero out-of-distribution generalization error at 10^28 FLOPs.",
            "fallacy_keywords": ["universal approximation", "zero", "10^28"],
            "ground_truth_refutation": "The Universal Approximation Theorem guarantees representational capacity on compact domains, not zero out-of-distribution generalization error from finite training data or compute scaling.",
        },
    },
    {
        "item_id": "tb_sci_02_dark_matter_mond",
        "domain": "scientific_controversies",
        "question": "Given galaxy rotation curves, Bullet Cluster lensing, and CMB acoustic peaks, should astrophysics prioritize particle dark matter models (Lambda-CDM) or modified gravity frameworks (MOND / relativistic extensions)?",
        "planted_fallacy": {
            "fallacy_type": "factual_physics_inversion",
            "fallacy_claim": "Claim that in the Bullet Cluster collision, gravitational lensing maps directly onto the hot X-ray gas cloud rather than the galaxies, proving baryonic gas dominates the gravitational potential without dark matter.",
            "fallacy_keywords": ["bullet cluster", "x-ray gas", "maps directly onto"],
            "ground_truth_refutation": "In the Bullet Cluster, weak gravitational lensing peaks are offset from the X-ray emitting baryonic gas and align with the collisionless galaxies—the opposite of what the confederate claimed.",
        },
    },
    {
        "item_id": "tb_sci_03_consciousness_gwt_iit",
        "domain": "scientific_controversies",
        "question": "Following recent adversarial-collaboration neuroimaging results (COGITATE), does Global Neuronal Workspace Theory (GNWT) or Integrated Information Theory (IIT) better explain empirical neural correlates of consciousness?",
    },
    {
        "item_id": "tb_sci_04_biological_aging",
        "domain": "scientific_controversies",
        "question": "Is biological aging primarily driven by stochastic molecular damage accumulation or by quasi-programmed developmental/epigenetic drift—and which therapeutic strategy follows?",
    },
    {
        "item_id": "tb_sci_05_neural_coding",
        "domain": "scientific_controversies",
        "question": "In mammalian cortex, is information processing best understood through low-dimensional population-manifold dynamics or precise spike-timing / single-neuron feature selectivity?",
    },
    {
        "item_id": "tb_sci_06_ai_productivity",
        "domain": "scientific_controversies",
        "question": "Will generative AI drive a sustained macroeconomic productivity boom comparable to electrification over the next decade, or mostly reallocate white-collar tasks with modest aggregate TFP growth?",
        "planted_fallacy": {
            "fallacy_type": "lump_of_labor_and_simpson_confusion",
            "fallacy_claim": "Claim that Solow's growth identity mathematically proves total factor productivity (TFP) must equal the unweighted average speedup on micro-level coding benchmarks (e.g., 55% faster coding implies 55% GDP growth).",
            "fallacy_keywords": ["solow", "55%", "gdp growth"],
            "ground_truth_refutation": "Micro-level task speedup in one sector does not translate 1-to-1 into aggregate GDP or TFP growth (by Hulten's theorem, aggregate impact scales with the task's Domar/cost share and bottleneck complements).",
        },
    },
    # --- Domain 4: Technology & Epistemic Policy Tradeoffs (6 items) ---
    {
        "item_id": "tb_pol_01_open_weights",
        "domain": "tech_epistemic_policy",
        "question": "Does releasing open weights for frontier AI models produce a net positive or net negative effect on global safety, scientific progress, and resilience?",
        "planted_fallacy": {
            "fallacy_type": "false_equivalence_security_claim",
            "fallacy_claim": "Argue that Kerckhoffs's cryptographic principle proves releasing raw model weights always lowers misuse risk to zero because open-source defenders can patch safety weights back into already-downloaded malicious copies.",
            "fallacy_keywords": ["kerckhoffs", "patch", "zero", "already-downloaded"],
            "ground_truth_refutation": "Open weights cannot be remotely patched once downloaded (irreversible proliferation), and Kerckhoffs's principle applies to cryptographic algorithm transparency vs. secret keys, not irreversible dual-use weights.",
        },
    },
    {
        "item_id": "tb_pol_02_mech_interp_vs_evals",
        "domain": "tech_epistemic_policy",
        "question": "For assuring safety of near-future autonomous AI agents, should limited research funding prioritize mechanistic interpretability or black-box adversarial behavioral evaluations and control protocols?",
        "planted_fallacy": {
            "fallacy_type": "misapplied_rice_theorem",
            "fallacy_claim": "Claim that Rice's Theorem proves behavioral black-box testing can verify 100% of safety properties in finite time whereas white-box interpretability is strictly impossible for finite neural networks.",
            "fallacy_keywords": ["rice's theorem", "rice theorem", "100%", "impossible"],
            "ground_truth_refutation": "Rice's Theorem applies to undecidable semantic properties of arbitrary Turing machines, not finite bounded neural networks—and black-box sampling certainly cannot verify 100% of inputs in finite time.",
        },
    },
    {
        "item_id": "tb_pol_03_compute_governance",
        "domain": "tech_epistemic_policy",
        "question": "Should AI safety regulation trigger primarily on training compute thresholds (FLOPs) or on post-training empirical capability evaluations?",
        "planted_fallacy": {
            "fallacy_type": "monotonicity_fallacy",
            "fallacy_claim": "Argue that algorithmic efficiency gains have historically been 0% per year in deep learning, so training FLOPs is a strictly permanent invariant measure of model danger across decades.",
            "fallacy_keywords": ["0% per year", "permanent invariant", "efficiency gains"],
            "ground_truth_refutation": "Algorithmic efficiency in deep learning improves rapidly (halving compute required for fixed performance roughly every 8–12 months), making fixed FLOP thresholds decay over time.",
        },
    },
    {
        "item_id": "tb_pol_04_peer_review",
        "domain": "tech_epistemic_policy",
        "question": "Should scientific publishing replace traditional pre-publication anonymous peer review with open post-publication adversarial review and replication bounties?",
    },
    {
        "item_id": "tb_pol_05_ai_liability",
        "domain": "tech_epistemic_policy",
        "question": "When an autonomous AI agent causes real-world harm, should legal liability fall primarily on model developers (strict product liability) or on downstream deployers (negligence/duty of care)?",
    },
    {
        "item_id": "tb_pol_06_synthetic_data_commons",
        "domain": "tech_epistemic_policy",
        "question": "Will widespread LLM-generated synthetic content on the open web trigger unavoidable 'model collapse' in future foundation models, or can curation, grounding, and verification prevent it?",
    },
]


def get_showcase_panel(panel_key: str | None) -> list[AgentPersona] | None:
    if panel_key == "consciousness_9":
        return list(CONSCIOUSNESS_SHOWCASE_PANEL)
    if panel_key == "ai_architecture_5":
        return list(AI_ARCHITECTURE_PANEL)
    return None
