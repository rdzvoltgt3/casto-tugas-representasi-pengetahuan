"""Golden tests: the Python engine must reproduce exactly what Pellet (OWL 2 DL + 23 SWRL clauses) materialised
in stco-inferred.ttl, for every spatial x physiological context pair, every TrainingContext and every Practitioner."""
import itertools

import pytest
from rdflib import Namespace

from app.engine import Profile, adaptations, evaluate, phys_checks, phys_from_individual, space_from_individual, spatial_checks, substitutes_strict_r11
from app.kb import local

S = Namespace("https://purl.org/stco/ontology#")


def rel(kb, p):
    return {(local(s), local(o)) for s, o in kb.graph.subject_objects(S[p])}


def test_spatial_relations_match_pellet(kb):
    comp, inc = set(), set()
    for e, env in itertools.product(kb.exercises.values(), kb.envs):
        c = spatial_checks(e, space_from_individual(kb, env))
        if c["R5"]: comp.add((e.id, env))
        if c["R6"]: inc.add((e.id, env))
    assert comp == rel(kb, "isSpatiallyCompatibleWith")
    assert inc == rel(kb, "isSpatiallyIncompatibleWith")


def test_physiological_relations_match_pellet(kb):
    comp, contra = set(), set()
    for e, ph in itertools.product(kb.exercises.values(), kb.phys):
        c = phys_checks(e, phys_from_individual(kb, ph))
        if c["R7"]: comp.add((e.id, ph))
        if c["R8"]: contra.add((e.id, ph))
    assert comp == rel(kb, "isPhysiologicallyCompatibleWith")
    assert contra == rel(kb, "isPhysiologicallyContraindicatedIn")


@pytest.mark.parametrize("ctx", ["Ctx_Gym_NormalFed", "Ctx_BoardingRoom_NormalFed", "Ctx_BoardingRoom_RamadanMidday",
                                 "Ctx_BoardingRoomBodyweight_RamadanPreIftar", "Ctx_BoardingRoom_RamadanPostIftar"])
def test_context_suitability_and_adaptation(kb, ctx):
    c = kb.contexts[ctx].extra
    sp, ph = space_from_individual(kb, c["env"]), phys_from_individual(kb, c["phys"])
    res = evaluate(kb, sp, ph, Profile("Difficulty_Advanced", set(), set()))
    suitable = {e for e, v in res.evals.items() if v.checks["R9"]}
    assert suitable == {e for e, cc in rel(kb, "isSuitableForContext") if cc == ctx}
    assert set(adaptations(kb, sp, ph)) == {a for cc, a in rel(kb, "recommendsAdaptation") if cc == ctx}


def test_substitutes_union_match_pellet(kb):
    got = set()
    for ctx, v in kb.contexts.items():
        sp, ph = space_from_individual(kb, v.extra["env"]), phys_from_individual(kb, v.extra["phys"])
        res = evaluate(kb, sp, ph, Profile("Difficulty_Advanced", set(), set()))
        for e1, subs in substitutes_strict_r11(kb, sp, res.evals).items():
            got |= {(e1, e2) for e2 in subs}
    assert got == rel(kb, "hasContextualSubstitute")


@pytest.mark.parametrize("pid", ["Practitioner_Budi_GymNormal", "Practitioner_Rina_GymKneeInjury",
                                 "Practitioner_Andi_KosRamadanMidday", "Practitioner_Fajar_KosRamadanPreIftar"])
def test_practitioner_candidates_and_contraindications(kb, pid):
    p = kb.practitioners[pid].extra
    c = kb.contexts[p["ctx"]].extra
    res = evaluate(kb, space_from_individual(kb, c["env"]), phys_from_individual(kb, c["phys"]),
                   Profile(p["level"], set(p["goals"]), set(p["injuries"])))
    assert {e for e, v in res.evals.items() if v.checks["R14"]} == {e for e, pp in rel(kb, "isCandidateExerciseFor") if pp == pid}
    assert {e for e, v in res.evals.items() if v.checks["R13"]} == {e for e, pp in rel(kb, "isContraindicatedForPractitioner") if pp == pid}
    assert {e for e, v in res.evals.items() if v.checks["R12"]} == {e for e, pp in rel(kb, "isSkillAppropriateFor") if pp == pid}
    # recommended = CQ07/CQ17 semantics (candidate AND NOT contraindicated)
    expected = {e for e, pp in rel(kb, "isCandidateExerciseFor") if pp == pid} - {e for pp, e in rel(kb, "hasContraindicatedExercise") if pp == pid}
    assert set(res.recommended) == expected


def test_kb_has_no_hardcoded_thresholds(kb):
    # thresholds used by the engine come from ontology individuals
    assert kb.phys["Phys_RamadanDaytime_Midday"].extra["max_rpe"] == 6.5
    assert kb.envs["Env_BoardingRoom_Minimal"].extra["area"] == 2.5
    assert len(kb.exercises) == 30
