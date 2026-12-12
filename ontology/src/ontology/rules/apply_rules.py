"""
STCO — SWRL Rule Injection & Pellet Materialization Pipeline
=============================================================
Loads the core OWL 2 DL ontology (stco.owl), injects all 23 DL-Safe SWRL rule
clauses (representing Rules R1–R14 with sub-clauses), exports:
  - src/ontology/artifacts/stco-with-rules.owl  (RDF/XML)
  - src/ontology/artifacts/stco-with-rules.ttl  (Turtle)

Then runs the Pellet OWL 2 DL + SWRL reasoner to materialize all inferred
class realizations, property-chain deductions, and SWRL object-property
assertions, exporting:
  - src/ontology/artifacts/stco-inferred.owl    (RDF/XML)
  - src/ontology/artifacts/stco-inferred.ttl    (Turtle)
"""

import sys
import time
from pathlib import Path
from owlready2 import World, Imp, sync_reasoner_pellet
from rdflib import Graph, URIRef
from rdflib.namespace import RDF, OWL

ROOT_ONTOLOGY_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_ONTOLOGY_DIR))

from build_ontology import (
    BASE_IRI,
    VERSION_IRI,
    ARTIFACTS_DIR,
    bind_standard_prefixes,
    build_core_ontology,
    normalize_graph,
    skolemize_bnode_ids,
)

# Formal DL-Safe SWRL Rules in Owlready2 syntax (equivalent to rules/stco_rules.swrl)
SWRL_RULES = [
    (
        "R1_SpatialDimensionsMatch",
        "StrengthExercise(?e), SpatialEnvironmentContext(?env), "
        "requiredFloorAreaSqm(?e, ?reqArea), usableFloorAreaSqm(?env, ?availArea), "
        "requiredCeilingClearanceM(?e, ?reqCeil), ceilingHeightM(?env, ?availCeil), "
        "lessThanOrEqual(?reqArea, ?availArea), lessThanOrEqual(?reqCeil, ?availCeil) "
        "-> satisfiesSpatialDimensionsOf(?e, ?env)",
    ),
    (
        "R2_EquipmentBodyweightUniversal",
        "StrengthExercise(?e), SpatialEnvironmentContext(?env), "
        "requiresNoExternalEquipment(?e, true) "
        "-> satisfiesEquipmentOf(?e, ?env)",
    ),
    (
        "R3_EquipmentAvailableMatch",
        "StrengthExercise(?e), SpatialEnvironmentContext(?env), "
        "requiresPrimaryEquipment(?e, ?eq), hasAvailableEquipment(?env, ?eq) "
        "-> satisfiesEquipmentOf(?e, ?env)",
    ),
    (
        "R4_AcousticAndImpactCompliance",
        "StrengthExercise(?e), SpatialEnvironmentContext(?env), "
        "hasNoiseLevel(?e, ?nl), hasSeverityRank(?nl, ?eNoise), maxAllowedNoiseRank(?env, ?maxNoise), "
        "hasImpactLevel(?e, ?il), hasSeverityRank(?il, ?eImp), maxAllowedImpactRank(?env, ?maxImp), "
        "lessThanOrEqual(?eNoise, ?maxNoise), lessThanOrEqual(?eImp, ?maxImp) "
        "-> satisfiesAcousticImpactOf(?e, ?env)",
    ),
    (
        "R5_FullSpatialCompatibility",
        "satisfiesSpatialDimensionsOf(?e, ?env), "
        "satisfiesEquipmentOf(?e, ?env), "
        "satisfiesAcousticImpactOf(?e, ?env) "
        "-> isSpatiallyCompatibleWith(?e, ?env)",
    ),
    (
        "R6a_SpatialIncompatibility_FloorOverflow",
        "StrengthExercise(?e), SpatialEnvironmentContext(?env), "
        "requiredFloorAreaSqm(?e, ?reqArea), usableFloorAreaSqm(?env, ?availArea), "
        "greaterThan(?reqArea, ?availArea) "
        "-> isSpatiallyIncompatibleWith(?e, ?env)",
    ),
    (
        "R6b_SpatialIncompatibility_ImpactOverflow",
        "StrengthExercise(?e), SpatialEnvironmentContext(?env), "
        "hasImpactLevel(?e, ?il), hasSeverityRank(?il, ?eImp), maxAllowedImpactRank(?env, ?maxImp), "
        "greaterThan(?eImp, ?maxImp) "
        "-> isSpatiallyIncompatibleWith(?e, ?env)",
    ),
    # [PATCH v1.1] R6c/R6d close the gap where a ceiling or noise violation left an exercise
    # neither compatible nor incompatible (so no substitute could be inferred).
    (
        "R6c_SpatialIncompatibility_CeilingOverflow",
        "StrengthExercise(?e), SpatialEnvironmentContext(?env), "
        "requiredCeilingClearanceM(?e, ?reqCeil), ceilingHeightM(?env, ?availCeil), "
        "greaterThan(?reqCeil, ?availCeil) "
        "-> isSpatiallyIncompatibleWith(?e, ?env)",
    ),
    (
        "R6d_SpatialIncompatibility_NoiseOverflow",
        "StrengthExercise(?e), SpatialEnvironmentContext(?env), "
        "hasNoiseLevel(?e, ?nl), hasSeverityRank(?nl, ?eNoise), maxAllowedNoiseRank(?env, ?maxNoise), "
        "greaterThan(?eNoise, ?maxNoise) "
        "-> isSpatiallyIncompatibleWith(?e, ?env)",
    ),
    (
        "R7_PhysiologicalCompatibility",
        "StrengthExercise(?e), PhysiologicalTemporalContext(?phys), "
        "defaultRPE(?e, ?rpe), recommendedMaxRPE(?phys, ?maxRpe), "
        "hasHydrationRisk(?e, ?hr), hasSeverityRank(?hr, ?eHyd), maxAllowedHydrationRiskRank(?phys, ?maxHyd), "
        "lessThanOrEqual(?rpe, ?maxRpe), lessThanOrEqual(?eHyd, ?maxHyd) "
        "-> isPhysiologicallyCompatibleWith(?e, ?phys)",
    ),
    (
        "R8_PhysiologicalContraindication_DryFasting",
        "StrengthExercise(?e), PhysiologicalTemporalContext(?phys), "
        "isFastingState(?phys, true), allowsFluidIntake(?phys, false), "
        "hasHydrationRisk(?e, ?hr), hasSeverityRank(?hr, ?eHyd), maxAllowedHydrationRiskRank(?phys, ?maxHyd), "
        "greaterThan(?eHyd, ?maxHyd) "
        "-> isPhysiologicallyContraindicatedIn(?e, ?phys)",
    ),
    # [PATCH v1.1] R8b: an RPE above the dry-fasting cap was previously neither compatible nor
    # contraindicated (Ex_LatPulldownMachine, Ex_PikePushUp at midday).
    (
        "R8b_PhysiologicalContraindication_DryFastingRPE",
        "StrengthExercise(?e), PhysiologicalTemporalContext(?phys), "
        "isFastingState(?phys, true), allowsFluidIntake(?phys, false), "
        "defaultRPE(?e, ?rpe), recommendedMaxRPE(?phys, ?maxRpe), "
        "greaterThan(?rpe, ?maxRpe) "
        "-> isPhysiologicallyContraindicatedIn(?e, ?phys)",
    ),
    (
        "R9_CompositeContextSuitability",
        "TrainingContext(?ctx), hasSpatialContext(?ctx, ?env), hasPhysiologicalContext(?ctx, ?phys), "
        "isSpatiallyCompatibleWith(?e, ?env), isPhysiologicallyCompatibleWith(?e, ?phys) "
        "-> isSuitableForContext(?e, ?ctx)",
    ),
    (
        "R10a_Adaptation_DryFastingVolume",
        "TrainingContext(?ctx), hasPhysiologicalContext(?ctx, ?phys), "
        "isFastingState(?phys, true), allowsFluidIntake(?phys, false) "
        "-> recommendsAdaptation(?ctx, Adapt_ReduceVolume30Pct)",
    ),
    (
        "R10b_Adaptation_DryFastingRPE",
        "TrainingContext(?ctx), hasPhysiologicalContext(?ctx, ?phys), "
        "isFastingState(?phys, true), allowsFluidIntake(?phys, false) "
        "-> recommendsAdaptation(?ctx, Adapt_CapRPEAt7)",
    ),
    (
        "R10c_Adaptation_DryFastingRest",
        "TrainingContext(?ctx), hasPhysiologicalContext(?ctx, ?phys), "
        "isFastingState(?phys, true), allowsFluidIntake(?phys, false) "
        "-> recommendsAdaptation(?ctx, Adapt_ExtendRestInterval120s)",
    ),
    (
        "R10d_Adaptation_DryFastingMiddayWindow",
        "TrainingContext(?ctx), hasPhysiologicalContext(?ctx, ?phys), "
        "isFastingState(?phys, true), allowsFluidIntake(?phys, false), "
        "hoursUntilRehydration(?phys, ?hrs), greaterThan(?hrs, 1.5) "  # [PATCH v1.1] was 3.0: (1.5, 3.0] was unhandled
        "-> recommendsAdaptation(?ctx, Adapt_AvoidHighSweatMiddayWindow)",
    ),
    (
        "R10e_Adaptation_DryFastingPreIftarWindow",
        "TrainingContext(?ctx), hasPhysiologicalContext(?ctx, ?phys), "
        "isFastingState(?phys, true), allowsFluidIntake(?phys, false), "
        "hoursUntilRehydration(?phys, ?hrs), lessThanOrEqual(?hrs, 1.5) "
        "-> recommendsAdaptation(?ctx, Adapt_PreIftarModerateWindow)",
    ),
    (
        "R10f_Adaptation_ConstrainedIndoorTempo",
        "TrainingContext(?ctx), hasSpatialContext(?ctx, ?env), "
        "IndoorEnvironment(?env), usableFloorAreaSqm(?env, ?area), lessThanOrEqual(?area, 6.0) "
        "-> recommendsAdaptation(?ctx, Adapt_ControlledTempoLowNoise)",
    ),
    (
        "R11_ContextualExerciseSubstitution",
        "StrengthExercise(?e1), StrengthExercise(?e2), "
        "TrainingContext(?ctx), hasSpatialContext(?ctx, ?env), "
        "isSpatiallyIncompatibleWith(?e1, ?env), isSuitableForContext(?e2, ?ctx), "
        "hasMovementPattern(?e1, ?mp), hasMovementPattern(?e2, ?mp), "
        "targetsPrimaryMuscle(?e1, ?m), targetsPrimaryMuscle(?e2, ?m) "
        "-> hasContextualSubstitute(?e1, ?e2)",
    ),
    (
        "R12_SkillLevelAppropriateness",
        "Practitioner(?p), hasExperienceLevel(?p, ?plvl), hasLevelRank(?plvl, ?pRank), "
        "StrengthExercise(?e), hasDifficultyLevel(?e, ?elvl), hasLevelRank(?elvl, ?eRank), "
        "greaterThanOrEqual(?pRank, ?eRank) "
        "-> isSkillAppropriateFor(?e, ?p)",
    ),
    (
        "R13_InjuryContraindication",
        "Practitioner(?p), hasInjuryCondition(?p, ?inj), affectsAnatomicalJoint(?inj, ?j), "
        "StrengthExercise(?e), placesHighStressOnJoint(?e, ?j) "
        "-> isContraindicatedForPractitioner(?e, ?p)",
    ),
    (
        "R14_CandidateExerciseInference",
        "Practitioner(?p), hasTrainingGoal(?p, ?g), operatesInContext(?p, ?ctx), "
        "StrengthExercise(?e), supportsTrainingGoal(?e, ?g), "
        "isSuitableForContext(?e, ?ctx), isSkillAppropriateFor(?e, ?p) "
        "-> isCandidateExerciseFor(?e, ?p)",
    ),
]


def inject_swrl_rules(onto):
    """Attach all DL-Safe SWRL rules into the ontology."""
    with onto:
        for rule_name, rule_str in SWRL_RULES:
            imp = Imp()
            imp.set_as_rule(rule_str)
            imp.label.append(rule_name)


def save_rdflib_graph(g: Graph, owl_path: Path, ttl_path: Path, keep_existing_owl: bool = False) -> None:
    """Serialize an RDFLib graph cleanly with bound prefixes to Turtle (and optionally RDF/XML).
    When keep_existing_owl=True, Owlready2's native RDF/XML export is preserved so swrl:AtomList
    blank-node types remain 100% intact for Protégé and Pellet."""
    import warnings
    bind_standard_prefixes(g)
    for s in list(g.subjects(RDF.type, OWL.Ontology)):
        g.add((s, OWL.versionIRI, URIRef(VERSION_IRI)))
    normalize_graph(g)                      # [PATCH v1.1] declare annotation props, IRI-valued SKOS
    g = skolemize_bnode_ids(g)              # [PATCH v1.1] valid NCName rdf:nodeID in RDF/XML
    bind_standard_prefixes(g)
    # [PATCH v1.1] keep_existing_owl is ignored: the native Owlready2 file lacked the annotation-property
    # declarations and owl:versionIRI; rdflib keeps swrl:AtomList typing triples, verified by reloading.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        g.serialize(destination=str(owl_path), format="xml")
    g.serialize(destination=str(ttl_path), format="turtle")


def run_rules_and_materialize():
    """Build core ontology, inject SWRL rules, run Pellet, and export all artifacts."""
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    world, onto = build_core_ontology()

    # Count asserted triples before SWRL
    g_core = Graph()
    tmp_core = ARTIFACTS_DIR / "stco.owl"
    if not tmp_core.exists():
        onto.save(file=str(tmp_core), format="rdfxml")
    g_core.parse(str(tmp_core), format="xml")
    core_triples = len(g_core)

    # Inject SWRL rules and export stco-with-rules
    inject_swrl_rules(onto)
    with_rules_owl = ARTIFACTS_DIR / "stco-with-rules.owl"
    with_rules_ttl = ARTIFACTS_DIR / "stco-with-rules.ttl"
    onto.save(file=str(with_rules_owl), format="rdfxml")
    g_rules = Graph()
    g_rules.parse(str(with_rules_owl), format="xml")
    save_rdflib_graph(g_rules, with_rules_owl, with_rules_ttl, keep_existing_owl=True)

    # Run Pellet reasoner for full OWL 2 DL + SWRL materialization
    t0 = time.perf_counter()
    sync_reasoner_pellet(
        world,
        infer_property_values=True,
        infer_data_property_values=True,
    )
    elapsed = time.perf_counter() - t0

    # Collect merged asserted + inferred RDF graph from the Owlready2 world
    world_graph = world.as_rdflib_graph()
    g_inferred = Graph()
    for s, p, o in world_graph:
        g_inferred.add((s, p, o))

    # Materialize sound RDFS/OWL subclass type closure (x rdf:type C & C subClassOf* D => x rdf:type D)
    # for named STCO classes so both SPARQL consumers and closed-world SHACL targetClass checks
    # observe full class membership without requiring runtime RDFS expansion.
    from rdflib.namespace import RDFS
    subclass_edges = {}
    for sub, _, sup in g_inferred.triples((None, RDFS.subClassOf, None)):
        if isinstance(sub, URIRef) and isinstance(sup, URIRef):
            if str(sub).startswith(BASE_IRI) and str(sup).startswith(BASE_IRI):
                subclass_edges.setdefault(sub, set()).add(sup)

    def all_superclasses(cls_uri):
        visited = set()
        stack = list(subclass_edges.get(cls_uri, ()))
        while stack:
            cur = stack.pop()
            if cur not in visited:
                visited.add(cur)
                stack.extend(subclass_edges.get(cur, ()))
        return visited

    extra_types = []
    for ind, _, cls_uri in list(g_inferred.triples((None, RDF.type, None))):
        if isinstance(ind, URIRef) and isinstance(cls_uri, URIRef) and str(cls_uri).startswith(BASE_IRI):
            for sup in all_superclasses(cls_uri):
                extra_types.append((ind, RDF.type, sup))
    for t in extra_types:
        g_inferred.add(t)

    # Export materialized graph to both RDF/XML (.owl) and Turtle (.ttl)
    inferred_owl = ARTIFACTS_DIR / "stco-inferred.owl"
    inferred_ttl = ARTIFACTS_DIR / "stco-inferred.ttl"
    save_rdflib_graph(g_inferred, inferred_owl, inferred_ttl)

    # Compute summary stats
    inconsistent = list(world.inconsistent_classes())
    stats = {
        "pellet_elapsed_sec": round(elapsed, 3),
        "consistent": len(inconsistent) == 0,
        "unsatisfiable_classes": [c.name for c in inconsistent],
        "swrl_rule_count": len(SWRL_RULES),
        "core_triples": core_triples,
        "with_rules_triples": len(g_rules),
        "inferred_triples": len(g_inferred),
        "newly_inferred_triples": len(g_inferred) - len(g_rules),
    }
    return world, onto, stats


def main():
    world, onto, stats = run_rules_and_materialize()
    print("[OK] SWRL rules injected and materialized via Pellet:")
    for k, v in stats.items():
        print(f"     {k}: {v}")
    print(f"     CompactSpaceExercise ({len(onto.CompactSpaceExercise.instances())}): {[x.name for x in onto.CompactSpaceExercise.instances()]}")
    print(f"     FastingFriendlyExercise ({len(onto.FastingFriendlyExercise.instances())}): {[x.name for x in onto.FastingFriendlyExercise.instances()]}")
    print(f"     MultiConstraintSafeExercise ({len(onto.MultiConstraintSafeExercise.instances())}): {[x.name for x in onto.MultiConstraintSafeExercise.instances()]}")
    print(f"     DualConstraintTrainingContext: {[x.name for x in onto.DualConstraintTrainingContext.instances()]}")
    print(f"     Suitable for Ctx_BoardingRoom_RamadanMidday ({len(onto.Ctx_BoardingRoom_RamadanMidday.hasSuitableExercise)}): {[x.name for x in onto.Ctx_BoardingRoom_RamadanMidday.hasSuitableExercise]}")
    print(f"     Adaptations for Ctx_BoardingRoom_RamadanMidday: {[x.name for x in onto.Ctx_BoardingRoom_RamadanMidday.recommendsAdaptation]}")
    print(f"     Adaptations for Ctx_BoardingRoomBodyweight_RamadanPreIftar: {[x.name for x in onto.Ctx_BoardingRoomBodyweight_RamadanPreIftar.recommendsAdaptation]}")
    print(f"     Substitutes for BarbellBackSquat: {[x.name for x in onto.Ex_BarbellBackSquat.hasContextualSubstitute]}")
    print(f"     Contraindicated for Andi (Lumbar): {[x.name for x in onto.Practitioner_Andi_KosRamadanMidday.hasContraindicatedExercise]}")
    print(f"     Candidates for Andi (Kos + Ramadan Midday): {[x.name for x in onto.Practitioner_Andi_KosRamadanMidday.hasCandidateExercise]}")


if __name__ == "__main__":
    main()
