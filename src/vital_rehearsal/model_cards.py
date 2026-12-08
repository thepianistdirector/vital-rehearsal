"""Versioned model applicability cards (Wave 106: VR-W06-01..03).

Cards are immutable versioned specifications: changing supported mechanisms,
domain bounds, or exclusions creates a new card_revision and invalidates prior
study seals rather than silently reinterpreting earlier studies.
"""

from __future__ import annotations

import copy

from .contracts import ContractError, canonical_json, digest

CARD_SCHEMA_VERSION = "vital-model-card/1"

# Each published card_revision is pinned to its content digest. Any change to a
# card's content must add a new revision here; it can never re-use an old one.
REVISION_DIGESTS = {
    "bental-2006-combination@1": "e415646daea10c56958cc404a447e5c6feee847bc258ac473d004caac73d283f",
    "synthetic-fcfs@1": "966ff92bc67ff32f118cd0b22cc1c8c76407eb4f63b0a798a8af633a06f07c97",
}


def _with_digest(card: dict) -> dict:
    body = copy.deepcopy(card)
    body.pop("card_sha256", None)
    body["card_sha256"] = digest(canonical_json(body))
    if REVISION_DIGESTS.get(body["card_revision"]) != body["card_sha256"]:
        raise ContractError(
            f"model card content changed without a new card_revision: {body['card_revision']}"
        )
    return body


def bental_card(base_card: dict) -> dict:
    """Enrich the rights-admitted Ben-Tal 2006 CellML combination exposure card."""
    card = copy.deepcopy(base_card)
    card.update(
        {
            "card_schema_version": CARD_SCHEMA_VERSION,
            "card_revision": f"{base_card['id']}@1",
            "compatibility_consequence": (
                "Breaking on revision bump: changing supported horizon, perturbation bounds, "
                "source archive revision, or represented mechanisms requires a new card_revision "
                "and invalidates prior sealed studies rather than reinterpreting them."
            ),
            "represented_mechanisms": [
                "Single-compartment alveolar volume and pressure mechanics (V_A, P_A)",
                "Lumped pulmonary O2 and CO2 gas exchange fractions and partial pressures (f_o, f_c, p_o, p_c)",
                "Prescribed sinusoidal pleural pressure forcing (P_L), independent of model state",
                "Source-normalized auxiliary state (z) coupled only to blood CO2 partial pressure p_c; "
                "physiological interpretation pending qualified review",
            ],
            "omitted_mechanisms": [
                "Whole-body multi-organ physiological interactions and systemic hemodynamics",
                "Spatial lung heterogeneity, multi-compartment airway branching, and regional ventilation-perfusion mismatch",
                "Neural respiratory control, chemoreceptor feedback loops, and autoregulation",
                "Pharmacokinetics, drug dosing, patient-specific calibration, and clinical intervention responses",
                "Care-process workflow timing and hospital resource coupling",
            ],
            "evidence_categories": {
                "code_verification": {
                    "status": "VERIFIED_LOCAL_AND_CI",
                    "source": "tests/test_research.py; tests/test_model_cards.py; .github/workflows/ci.yml",
                    "summary": (
                        "Deterministic seal binding, manifest integrity, solver execution, timeout/failure "
                        "retention, and source-derivative discrepancy checks verified automatically."
                    ),
                },
                "reference_agreement": {
                    "status": "SHARED_EQUATION_NUMERICAL_ONLY",
                    "source": "research/reproduction/; docs/benchmarks/bental-2006/ADMISSION.md",
                    "summary": (
                        "Cross-solver numerical comparison against PMR source-default scipy.integrate.ode "
                        "VODE/BDF on the same equations; the source pressure-derivative inconsistency "
                        "(-6.25 mmHg/s mean signed offset; |residual| 5.09-7.41 mmHg/s over the cycle, "
                        "research/reproduction/manuscript.md) remains preserved and visible."
                    ),
                },
                "empirical_validation": {
                    "status": "NOT_ESTABLISHED",
                    "source": "docs/benchmarks/bental-2006/ADMISSION.md",
                    "summary": (
                        "No independent empirical physiological dataset or original paper figure reproduction "
                        "has been obtained for this combination exposure."
                    ),
                },
                "qualified_interpretation": {
                    "status": "PENDING",
                    "source": "BLOCKERS.md; STATUS.md",
                    "summary": (
                        "Qualified cardio-respiratory modeling review of source semantics, pressure-derivative "
                        "discrepancy, and E/z normalization remains pending."
                    ),
                },
            },
            "supported_transitions": [
                "numerical_integration",
                "bounded_resistance_sensitivity",
            ],
        }
    )
    return _with_digest(card)


def synthetic_fcfs_card() -> dict:
    """Return the versioned applicability card for the standalone synthetic FCFS queue."""
    card = {
        "id": "synthetic-fcfs",
        "model": "synthetic-fcfs",
        "card_schema_version": CARD_SCHEMA_VERSION,
        "card_revision": "synthetic-fcfs@1",
        "admission": "SYNTHETIC_PROCESS_ENGINEERING_ONLY",
        "license": "AGPL-3.0-or-later",
        "limitation": (
            "Wholly synthetic nonpreemptive FCFS multi-server queueing benchmark; "
            "no real patient records, empirical hospital data, or physiology coupling."
        ),
        "order": "jobs: arrival then ASCII id; server: earliest prior finish time then server id",
        "coupling": "NONE",
        "time_unit": "second",
        "supported_domain": "1..16 servers; 1..10000 synthetic jobs; service_delay_s in 0..100 s; deterministic FCFS only.",
        "compatibility_consequence": (
            "Breaking on revision bump: changing queueing discipline, tie-breaking order, or parameter bounds "
            "requires a new card_revision and invalidates prior sealed studies."
        ),
        "represented_mechanisms": [
            "Deterministic nonpreemptive FCFS multi-server queue assignment",
            "Explicit arrival ordering (arrival_s then ASCII job id) and earliest-finish server dispatch",
            "Constant additive per-job service_delay_s sensitivity shift",
        ],
        "omitted_mechanisms": [
            "Physiological state dynamics or any care-to-physiology feedback coupling",
            "Priority triage preemption, stochastic arrival distributions, and abandonment/balking",
            "Real clinical staffing schedules, hospital capacity records, or patient-level data",
        ],
        "evidence_categories": {
            "code_verification": {
                "status": "VERIFIED_LOCAL_AND_CI",
                "source": "tests/test_research.py; tests/test_model_cards.py; .github/workflows/ci.yml",
                "summary": "Deterministic scheduling, known two-server analytical check, and manifest integrity verified.",
            },
            "reference_agreement": {
                "status": "ANALYTICAL_KNOWN_ANSWER",
                "source": "research/scheduling/; tests/test_research.py",
                "summary": "Verified against hand-calculated multi-server waiting and completion schedules.",
            },
            "empirical_validation": {
                "status": "NOT_ESTABLISHED",
                "source": "docs/v1/CONTRACT.md",
                "summary": "Wholly synthetic workload only; no empirical clinical or hospital operations data is modeled.",
            },
            "qualified_interpretation": {
                "status": "PENDING",
                "source": "BLOCKERS.md; STATUS.md",
                "summary": "Any future interpretation of queue delays as clinical events requires separate qualified review.",
            },
        },
        "supported_transitions": [
            "deterministic_fcfs_schedule",
        ],
    }
    return _with_digest(card)


def card_for(model_id: str) -> dict:
    """Return the immutable versioned applicability card for an admitted built-in model."""
    from .research_model import MODEL, card as bental_base_card

    if model_id == MODEL:
        return bental_base_card()
    if model_id == "synthetic-fcfs":
        return synthetic_fcfs_card()
    raise ContractError(f"unsupported model card requested: {model_id}")
