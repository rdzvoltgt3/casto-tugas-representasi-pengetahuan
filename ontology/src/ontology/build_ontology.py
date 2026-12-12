"""
Strength Training Context-Aware Ontology (STCO) — Core OWL 2 DL Builder
=======================================================================
Builds the complete STCO OWL 2 DL ontology (TBox, RBox, ABox, Defined Classes,
Property Chains, Disjointness Axioms, AllDifferent Axioms, and SKOS Alignments
to LiFT, OPE, PACO, EXMO, NCIt, and UBERON) using Owlready2 and RDFLib.

Outputs (in src/ontology/artifacts/):
  - stco.owl  (RDF/XML serialization — HermiT & Protégé compatible)
  - stco.ttl  (Turtle serialization — human-readable W3C RDF)

Methodology: Ontology Development 101 (Noy & McGuinness, 2001)
Profile:     OWL 2 DL (SROIQ(D))
"""

from pathlib import Path
from owlready2 import (
    World,
    Thing,
    ObjectProperty,
    DataProperty,
    AnnotationProperty,
    FunctionalProperty,
    TransitiveProperty,
    SymmetricProperty,
    AsymmetricProperty,
    IrreflexiveProperty,
    AllDisjoint,
    AllDifferent,
    ConstrainedDatatype,
    PropertyChain,
    locstr,
)
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, OWL, XSD, SKOS, DCTERMS

BASE_IRI = "https://purl.org/stco/ontology#"
ONTO_IRI = "https://purl.org/stco/ontology"
VERSION_IRI = "https://purl.org/stco/ontology/1.1.0"  # [PATCH v1.1]

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"


def bind_standard_prefixes(g: Graph) -> None:
    """Bind clean human-readable prefixes for Turtle and RDF/XML export."""
    g.bind("stco", Namespace(BASE_IRI))
    g.bind("owl", OWL)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)
    g.bind("skos", SKOS)
    g.bind("dcterms", DCTERMS)
    g.bind("schema", Namespace("https://schema.org/"))
    g.bind("lift", Namespace("https://purl.archive.org/domain/lift/"))
    g.bind("ope", Namespace("http://www.semanticweb.org/ontologies/2013/2/OPE.owl#"))
    g.bind(
        "paco",
        Namespace(
            "http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#"
        ),
    )
    g.bind("obo", Namespace("http://purl.obolibrary.org/obo/"))
    g.bind("ncit", Namespace("http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#"))


SKOS_MAPPING_PROPS = (SKOS.exactMatch, SKOS.closeMatch, SKOS.broadMatch, SKOS.narrowMatch, SKOS.relatedMatch)
EXTERNAL_ANNOTATION_PROPS = (
    SKOS.prefLabel, SKOS.altLabel, *SKOS_MAPPING_PROPS,
    URIRef("https://schema.org/description"),
    DCTERMS.title, DCTERMS.creator, DCTERMS.license, DCTERMS.created, DCTERMS.bibliographicCitation, DCTERMS.source,
)


def normalize_graph(g: Graph) -> None:
    """[PATCH v1.1] Make every serialization an OWL 2 DL document:
    (1) declare the external annotation properties actually used (OWL API reported 941 'undeclared
        annotation property' profile violations in v1.0), and
    (2) store SKOS mapping targets as IRIs instead of xsd:string literals."""
    for p in EXTERNAL_ANNOTATION_PROPS:
        if any(True for _ in g.triples((None, p, None))):
            g.add((p, RDF.type, OWL.AnnotationProperty))
    for p in SKOS_MAPPING_PROPS:
        for s, o in list(g.subject_objects(p)):
            if isinstance(o, Literal) and str(o).startswith(("http://", "https://")):
                g.remove((s, p, o))
                g.add((s, p, URIRef(str(o))))


def skolemize_bnode_ids(g: Graph) -> Graph:
    """[PATCH v1.1] rdflib writes BNode ids verbatim as rdf:nodeID; Owlready2 ids are numeric
    (e.g. '85'), which is not a valid NCName -> invalid RDF/XML (v1.0 stco-inferred.owl). Re-label them."""
    from rdflib import BNode
    mapping, out = {}, Graph()
    for prefix, ns in g.namespaces():
        out.bind(prefix, ns, override=True)
    def fix(t):
        if isinstance(t, BNode):
            if t not in mapping:
                mapping[t] = BNode(f"b{len(mapping)}")
            return mapping[t]
        return t
    for s, p, o in g:
        out.add((fix(s), p, fix(o)))
    return out


def annotate(entity, label_en: str, label_id: str, desc_id: str, alt_labels=None):
    """Attach bilingual rdfs:label, skos:prefLabel, optional skos:altLabel, and schema:description."""
    entity.label.append(locstr(label_en, lang="en"))
    entity.label.append(locstr(label_id, lang="id"))
    entity.prefLabel.append(locstr(label_en, lang="en"))
    entity.prefLabel.append(locstr(label_id, lang="id"))
    entity.comment.append(locstr(desc_id, lang="id"))
    entity.description.append(locstr(desc_id, lang="id"))
    if alt_labels:
        for alt in alt_labels:
            entity.altLabel.append(locstr(alt, lang="en"))


def build_core_ontology():
    """Construct the STCO OWL 2 DL ontology in an isolated Owlready2 World."""
    world = World()
    onto = world.get_ontology(BASE_IRI)

    # External annotation namespaces (SKOS, Schema.org, Dublin Core Terms)
    skos_ns = world.get_ontology("http://www.w3.org/2004/02/skos/core#")
    schema_ns = world.get_ontology("https://schema.org/")
    dcterms_ns = world.get_ontology("http://purl.org/dc/terms/")

    with skos_ns:
        class prefLabel(AnnotationProperty):
            pass

        class altLabel(AnnotationProperty):
            pass

        class exactMatch(AnnotationProperty):
            pass

        class closeMatch(AnnotationProperty):
            pass

        class broadMatch(AnnotationProperty):
            pass

        # [PATCH v1.1] needed for honest SKOS mapping semantics (part-of / group / related concepts)
        class narrowMatch(AnnotationProperty):
            pass

        class relatedMatch(AnnotationProperty):
            pass

    with schema_ns:
        class description(AnnotationProperty):
            pass

    with dcterms_ns:
        class title(AnnotationProperty):
            pass

        class creator(AnnotationProperty):
            pass

        class license(AnnotationProperty):
            pass

        class created(AnnotationProperty):
            pass

        class bibliographicCitation(AnnotationProperty):
            pass

        # [PATCH v1.1] LiFT has no published namespace: record provenance as text, not as invented IRIs
        class source(AnnotationProperty):
            pass

    with onto:
        # Ontology-level metadata
        onto.metadata.title.append(
            locstr("Strength Training Context-Aware Ontology (STCO)", lang="en")
        )
        onto.metadata.title.append(
            locstr("Ontologi Latihan Kekuatan Sadar-Konteks (STCO)", lang="id")
        )
        onto.metadata.comment.append(
            locstr(
                "Ontologi OWL 2 DL domain latihan kekuatan yang dirancang secara general "
                "dengan lapisan konteks modular (spasial-akustik-peralatan dan fisiologis-temporal) "
                "untuk mendukung penalaran adaptif pada kondisi normal maupun lingkungan terbatas "
                "(seperti kamar kos) dan kondisi puasa kering (seperti siang hari bulan Ramadan).",
                lang="id",
            )
        )
        onto.metadata.creator.append("Tim Pengembang Ontologi KRR — STCO")
        onto.metadata.license.append("https://creativecommons.org/licenses/by/4.0/")
        onto.metadata.created.append("2026-12-07")

        # =====================================================================
        # 1. TBOX — CLASS HIERARCHY (7 Orthogonal Top-Level Modules)
        # =====================================================================

        # --- Module A: Exercise Domain ---
        class ExerciseType(Thing):
            pass

        class StrengthExercise(ExerciseType):
            pass

        # Defined subclasses of StrengthExercise (classified automatically by DL reasoner)
        class BodyweightStrengthExercise(StrengthExercise):
            pass

        class WeightedStrengthExercise(StrengthExercise):
            pass

        class CompoundStrengthExercise(StrengthExercise):
            pass

        class IsolationStrengthExercise(StrengthExercise):
            pass

        class IsotonicStrengthExercise(StrengthExercise):
            pass

        class IsometricStrengthExercise(StrengthExercise):
            pass

        class CompactSpaceExercise(StrengthExercise):
            pass

        class HighImpactOrNoisyExercise(StrengthExercise):
            pass

        class FastingFriendlyExercise(StrengthExercise):
            pass

        class HighHydrationRiskExercise(StrengthExercise):
            pass

        class MultiConstraintSafeExercise(StrengthExercise):
            pass

        # --- Module B: Anatomical Structures ---
        class AnatomicalStructure(Thing):
            pass

        class BodyRegion(AnatomicalStructure):
            pass

        class MuscleGroup(AnatomicalStructure):
            pass

        class AnatomicalJoint(AnatomicalStructure):
            pass

        # --- Module C: Equipment Taxonomy ---
        class ExerciseEquipment(Thing):
            pass

        class NoEquipment(ExerciseEquipment):
            pass

        class PortableEquipment(ExerciseEquipment):
            pass

        class BodyweightSupportGear(PortableEquipment):
            pass

        class ElasticResistanceEquipment(PortableEquipment):
            pass

        class CompactFreeWeight(PortableEquipment):
            pass

        class HeavyOrStationaryEquipment(ExerciseEquipment):
            pass

        class BarbellSystemEquipment(HeavyOrStationaryEquipment):
            pass

        class StationaryMachineEquipment(HeavyOrStationaryEquipment):
            pass

        # --- Module D: Biomechanical & Qualitative Attributes ---
        class BiomechanicalAttribute(Thing):
            pass

        class MovementPattern(BiomechanicalAttribute):
            pass

        class MuscleActionType(BiomechanicalAttribute):
            pass

        class MovementComplexity(BiomechanicalAttribute):
            pass

        class ExerciseModality(BiomechanicalAttribute):
            pass

        class DifficultyLevel(BiomechanicalAttribute):
            pass

        class SeverityOrIntensityLevel(BiomechanicalAttribute):
            pass

        class TrainingGoal(BiomechanicalAttribute):
            pass

        class HealthOutcome(BiomechanicalAttribute):
            pass

        class StrengthTrainingOutcome(HealthOutcome):
            pass

        # --- Module E: General Contextual Layer (Spatial + Physiological + Composite) ---
        class TrainingContextEntity(Thing):
            pass

        class SpatialEnvironmentContext(TrainingContextEntity):
            pass

        class IndoorEnvironment(SpatialEnvironmentContext):
            pass

        class ConstrainedIndoorEnvironment(IndoorEnvironment):
            pass

        class SpaciousIndoorEnvironment(IndoorEnvironment):
            pass

        class OutdoorEnvironment(SpatialEnvironmentContext):
            pass

        class PhysiologicalTemporalContext(TrainingContextEntity):
            pass

        class FedPhysiologicalContext(PhysiologicalTemporalContext):
            pass

        class FastingPhysiologicalContext(PhysiologicalTemporalContext):
            pass

        class DryFastingDaytimeContext(FastingPhysiologicalContext):
            pass

        class HydratedFastingContext(FastingPhysiologicalContext):
            pass

        class TrainingContext(TrainingContextEntity):
            pass

        class HighSpatialConstraintContext(TrainingContext):
            pass

        class HighPhysiologicalConstraintContext(TrainingContext):
            pass

        class DualConstraintTrainingContext(TrainingContext):
            pass

        class AdaptationStrategy(TrainingContextEntity):
            pass

        # --- Module F: Practitioner & Clinical Safety ---
        class PractitionerEntity(Thing):
            pass

        class Practitioner(PractitionerEntity):
            pass

        class InjuryCondition(PractitionerEntity):
            pass

        # --- Module G: Training Program & FITT-VP Prescription ---
        class TrainingProgramEntity(Thing):
            pass

        class TrainingProgram(TrainingProgramEntity):
            pass

        class TrainingSession(TrainingProgramEntity):
            pass

        class ExercisePrescription(TrainingProgramEntity):
            pass

        # =====================================================================
        # 2. RBOX — OBJECT PROPERTIES, CHARACTERISTICS, INVERSES, CHAINS
        # =====================================================================

        # --- Biomechanical & Anatomical Relations ---
        class targetsMuscle(ObjectProperty):
            domain = [ExerciseType]
            range = [MuscleGroup]

        class targetsPrimaryMuscle(targetsMuscle):
            domain = [ExerciseType]
            range = [MuscleGroup]

        class targetsSynergistMuscle(targetsMuscle):
            domain = [ExerciseType]
            range = [MuscleGroup]

        class targetsAntagonistMuscle(targetsMuscle):
            domain = [ExerciseType]
            range = [MuscleGroup]

        class isTargetedByExercise(ObjectProperty):
            domain = [MuscleGroup]
            range = [ExerciseType]
            inverse_property = targetsMuscle

        class isPartOfBodyRegion(ObjectProperty, FunctionalProperty):
            domain = [MuscleGroup]
            range = [BodyRegion]

        class hasMuscleMember(ObjectProperty):
            domain = [BodyRegion]
            range = [MuscleGroup]
            inverse_property = isPartOfBodyRegion

        class targetsBodyRegion(ObjectProperty):
            domain = [ExerciseType]
            range = [BodyRegion]

        # OWL 2 DL Property Chain 1: targetsPrimaryMuscle o isPartOfBodyRegion -> targetsBodyRegion
        targetsBodyRegion.property_chain.append(
            PropertyChain([targetsPrimaryMuscle, isPartOfBodyRegion])
        )

        class placesHighStressOnJoint(ObjectProperty):
            domain = [ExerciseType]
            range = [AnatomicalJoint]

        class isStressedByExercise(ObjectProperty):
            domain = [AnatomicalJoint]
            range = [ExerciseType]
            inverse_property = placesHighStressOnJoint

        class hasMovementPattern(ObjectProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [MovementPattern]

        class hasMuscleAction(ObjectProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [MuscleActionType]

        class hasMovementComplexity(ObjectProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [MovementComplexity]

        class hasModality(ObjectProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [ExerciseModality]

        class hasDifficultyLevel(ObjectProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [DifficultyLevel]

        class hasImpactLevel(ObjectProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [SeverityOrIntensityLevel]

        class hasNoiseLevel(ObjectProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [SeverityOrIntensityLevel]

        class hasMetabolicDemand(ObjectProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [SeverityOrIntensityLevel]

        class hasHydrationRisk(ObjectProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [SeverityOrIntensityLevel]

        class requiresPrimaryEquipment(ObjectProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [ExerciseEquipment]

        class isPrimaryEquipmentFor(ObjectProperty):
            domain = [ExerciseEquipment]
            range = [ExerciseType]
            inverse_property = requiresPrimaryEquipment

        class supportsTrainingGoal(ObjectProperty):
            domain = [ExerciseType]
            range = [TrainingGoal]

        class hasIntendedOutcome(ObjectProperty):
            domain = [ExerciseType]
            range = [HealthOutcome]

        # --- Context & Environment Relations ---
        class hasAvailableEquipment(ObjectProperty):
            domain = [SpatialEnvironmentContext]
            range = [ExerciseEquipment]

        class hasSpatialContext(ObjectProperty, FunctionalProperty):
            domain = [TrainingContext]
            range = [SpatialEnvironmentContext]

        class hasPhysiologicalContext(ObjectProperty, FunctionalProperty):
            domain = [TrainingContext]
            range = [PhysiologicalTemporalContext]

        class recommendsAdaptation(ObjectProperty):
            domain = [TrainingContext]
            range = [AdaptationStrategy]

        # --- Deductive Compatibility & Substitution Relations (inferred via SWRL) ---
        class satisfiesSpatialDimensionsOf(ObjectProperty):
            domain = [ExerciseType]
            range = [SpatialEnvironmentContext]

        class satisfiesEquipmentOf(ObjectProperty):
            domain = [ExerciseType]
            range = [SpatialEnvironmentContext]

        class satisfiesAcousticImpactOf(ObjectProperty):
            domain = [ExerciseType]
            range = [SpatialEnvironmentContext]

        class isSpatiallyCompatibleWith(ObjectProperty):
            domain = [ExerciseType]
            range = [SpatialEnvironmentContext]

        class isSpatiallyIncompatibleWith(ObjectProperty):
            domain = [ExerciseType]
            range = [SpatialEnvironmentContext]

        class isPhysiologicallyCompatibleWith(ObjectProperty):
            domain = [ExerciseType]
            range = [PhysiologicalTemporalContext]

        class isPhysiologicallyContraindicatedIn(ObjectProperty):
            domain = [ExerciseType]
            range = [PhysiologicalTemporalContext]

        class isSuitableForContext(ObjectProperty):
            domain = [ExerciseType]
            range = [TrainingContext]

        class hasSuitableExercise(ObjectProperty):
            domain = [TrainingContext]
            range = [ExerciseType]
            inverse_property = isSuitableForContext

        class hasContextualSubstitute(ObjectProperty):
            domain = [ExerciseType]
            range = [ExerciseType]

        class isContextualSubstituteFor(ObjectProperty):
            domain = [ExerciseType]
            range = [ExerciseType]
            inverse_property = hasContextualSubstitute

        # --- Practitioner & Safety Relations ---
        class hasExperienceLevel(ObjectProperty, FunctionalProperty):
            domain = [Practitioner]
            range = [DifficultyLevel]

        class hasTrainingGoal(ObjectProperty):
            domain = [Practitioner]
            range = [TrainingGoal]

        class hasInjuryCondition(ObjectProperty):
            domain = [Practitioner]
            range = [InjuryCondition]

        class affectsAnatomicalJoint(ObjectProperty):
            domain = [InjuryCondition]
            range = [AnatomicalJoint]

        class operatesInContext(ObjectProperty, FunctionalProperty):
            domain = [Practitioner]
            range = [TrainingContext]

        class isSkillAppropriateFor(ObjectProperty):
            domain = [ExerciseType]
            range = [Practitioner]

        class isContraindicatedForPractitioner(ObjectProperty):
            domain = [ExerciseType]
            range = [Practitioner]

        class hasContraindicatedExercise(ObjectProperty):
            domain = [Practitioner]
            range = [ExerciseType]
            inverse_property = isContraindicatedForPractitioner

        # OWL 2 DL Property Chain 2:
        # hasInjuryCondition o affectsAnatomicalJoint o isStressedByExercise -> hasContraindicatedExercise
        hasContraindicatedExercise.property_chain.append(
            PropertyChain(
                [hasInjuryCondition, affectsAnatomicalJoint, isStressedByExercise]
            )
        )

        class isCandidateExerciseFor(ObjectProperty):
            domain = [ExerciseType]
            range = [Practitioner]

        class hasCandidateExercise(ObjectProperty):
            domain = [Practitioner]
            range = [ExerciseType]
            inverse_property = isCandidateExerciseFor

        # --- Program & FITT-VP Prescription Relations ---
        class hasTrainingSession(ObjectProperty):
            domain = [TrainingProgram]
            range = [TrainingSession]

        class isSessionOfProgram(ObjectProperty):
            domain = [TrainingSession]
            range = [TrainingProgram]
            inverse_property = hasTrainingSession

        class hasPrescribedExercise(ObjectProperty):
            domain = [TrainingSession]
            range = [ExercisePrescription]

        class prescribesExerciseType(ObjectProperty, FunctionalProperty):
            domain = [ExercisePrescription]
            range = [ExerciseType]

        class designedForContext(ObjectProperty, FunctionalProperty):
            domain = [TrainingSession]
            range = [TrainingContext]

        class sessionContainsExerciseType(ObjectProperty):
            domain = [TrainingSession]
            range = [ExerciseType]

        # OWL 2 DL Property Chain 3: hasPrescribedExercise o prescribesExerciseType -> sessionContainsExerciseType
        sessionContainsExerciseType.property_chain.append(
            PropertyChain([hasPrescribedExercise, prescribesExerciseType])
        )

        # =====================================================================
        # 3. RBOX — DATATYPE PROPERTIES (Quantitative Facets)
        # =====================================================================

        class requiredFloorAreaSqm(DataProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [float]

        class requiredCeilingClearanceM(DataProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [float]

        class defaultRPE(DataProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [float]

        class requiresNoExternalEquipment(DataProperty, FunctionalProperty):
            domain = [ExerciseType]
            range = [bool]

        class usableFloorAreaSqm(DataProperty, FunctionalProperty):
            domain = [SpatialEnvironmentContext]
            range = [float]

        class ceilingHeightM(DataProperty, FunctionalProperty):
            domain = [SpatialEnvironmentContext]
            range = [float]

        class maxAllowedNoiseRank(DataProperty, FunctionalProperty):
            domain = [SpatialEnvironmentContext]
            range = [int]

        class maxAllowedImpactRank(DataProperty, FunctionalProperty):
            domain = [SpatialEnvironmentContext]
            range = [int]

        class isFastingState(DataProperty, FunctionalProperty):
            domain = [PhysiologicalTemporalContext]
            range = [bool]

        class allowsFluidIntake(DataProperty, FunctionalProperty):
            domain = [PhysiologicalTemporalContext]
            range = [bool]

        class fastingDurationHours(DataProperty, FunctionalProperty):
            domain = [PhysiologicalTemporalContext]
            range = [float]

        class hoursUntilRehydration(DataProperty, FunctionalProperty):
            domain = [PhysiologicalTemporalContext]
            range = [float]

        class recommendedMaxRPE(DataProperty, FunctionalProperty):
            domain = [PhysiologicalTemporalContext]
            range = [float]

        class maxAllowedHydrationRiskRank(DataProperty, FunctionalProperty):
            domain = [PhysiologicalTemporalContext]
            range = [int]

        class recommendedMaxSessionDurationMin(DataProperty, FunctionalProperty):
            domain = [PhysiologicalTemporalContext]
            range = [int]

        class hasSeverityRank(DataProperty, FunctionalProperty):
            domain = [SeverityOrIntensityLevel]
            range = [int]

        class hasLevelRank(DataProperty, FunctionalProperty):
            domain = [DifficultyLevel]
            range = [int]

        class prescribedSets(DataProperty, FunctionalProperty):
            domain = [ExercisePrescription]
            range = [int]

        class prescribedRepsMin(DataProperty, FunctionalProperty):
            domain = [ExercisePrescription]
            range = [int]

        class prescribedRepsMax(DataProperty, FunctionalProperty):
            domain = [ExercisePrescription]
            range = [int]

        class prescribedTargetRPE(DataProperty, FunctionalProperty):
            domain = [ExercisePrescription]
            range = [float]

        class prescribedRestSec(DataProperty, FunctionalProperty):
            domain = [ExercisePrescription]
            range = [int]

        class prescribedTempo(DataProperty, FunctionalProperty):
            domain = [ExercisePrescription]
            range = [str]

        class hasSessionDurationMin(DataProperty, FunctionalProperty):
            domain = [TrainingSession]
            range = [int]

        class hasWeeklyFrequency(DataProperty, FunctionalProperty):
            domain = [TrainingProgram]
            range = [int]

        # =====================================================================
        # 4. DISJOINTNESS AXIOMS (Explicit Mutual Exclusion for Soundness)
        # =====================================================================
        AllDisjoint(
            [
                ExerciseType,
                AnatomicalStructure,
                ExerciseEquipment,
                BiomechanicalAttribute,
                TrainingContextEntity,
                PractitionerEntity,
                TrainingProgramEntity,
            ]
        )
        AllDisjoint([BodyRegion, MuscleGroup, AnatomicalJoint])
        AllDisjoint([NoEquipment, PortableEquipment, HeavyOrStationaryEquipment])
        AllDisjoint(
            [BodyweightSupportGear, ElasticResistanceEquipment, CompactFreeWeight]
        )
        AllDisjoint([BarbellSystemEquipment, StationaryMachineEquipment])
        AllDisjoint(
            [
                MovementPattern,
                MuscleActionType,
                MovementComplexity,
                ExerciseModality,
                DifficultyLevel,
                SeverityOrIntensityLevel,
                TrainingGoal,
                HealthOutcome,
            ]
        )
        AllDisjoint(
            [
                SpatialEnvironmentContext,
                PhysiologicalTemporalContext,
                TrainingContext,
                AdaptationStrategy,
            ]
        )
        AllDisjoint([IndoorEnvironment, OutdoorEnvironment])
        AllDisjoint([ConstrainedIndoorEnvironment, SpaciousIndoorEnvironment])
        AllDisjoint([FedPhysiologicalContext, FastingPhysiologicalContext])
        AllDisjoint([DryFastingDaytimeContext, HydratedFastingContext])
        AllDisjoint([Practitioner, InjuryCondition])
        AllDisjoint([TrainingProgram, TrainingSession, ExercisePrescription])
        AllDisjoint([BodyweightStrengthExercise, WeightedStrengthExercise])
        AllDisjoint([CompoundStrengthExercise, IsolationStrengthExercise])
        AllDisjoint([IsotonicStrengthExercise, IsometricStrengthExercise])

        # =====================================================================
        # 5. CONTROLLED VOCABULARY INDIVIDUALS (Attributes & Anatomy)
        # =====================================================================
        # Severity/Intensity ordinal scale
        Level_Low = SeverityOrIntensityLevel("Level_Low")
        Level_Low.hasSeverityRank = 1
        annotate(Level_Low, "Low Level", "Tingkat Rendah", "Tingkat rendah (peringkat ordinal 1) untuk kebisingan, benturan, beban metabolik, atau risiko dehidrasi.")

        Level_Moderate = SeverityOrIntensityLevel("Level_Moderate")
        Level_Moderate.hasSeverityRank = 2
        annotate(Level_Moderate, "Moderate Level", "Tingkat Sedang", "Tingkat sedang (peringkat ordinal 2) untuk kebisingan, benturan, beban metabolik, atau risiko dehidrasi.")

        Level_High = SeverityOrIntensityLevel("Level_High")
        Level_High.hasSeverityRank = 3
        annotate(Level_High, "High Level", "Tingkat Tinggi", "Tingkat tinggi (peringkat ordinal 3) untuk kebisingan, benturan, beban metabolik, atau risiko dehidrasi.")

        # Difficulty / Experience ordinal scale
        Difficulty_Beginner = DifficultyLevel("Difficulty_Beginner")
        Difficulty_Beginner.hasLevelRank = 1
        annotate(Difficulty_Beginner, "Beginner", "Pemula", "Tingkat kemahiran atau kesulitan dasar (peringkat 1).")

        Difficulty_Intermediate = DifficultyLevel("Difficulty_Intermediate")
        Difficulty_Intermediate.hasLevelRank = 2
        annotate(Difficulty_Intermediate, "Intermediate", "Menengah", "Tingkat kemahiran atau kesulitan menengah (peringkat 2).")

        Difficulty_Advanced = DifficultyLevel("Difficulty_Advanced")
        Difficulty_Advanced.hasLevelRank = 3
        annotate(Difficulty_Advanced, "Advanced", "Lanjut", "Tingkat kemahiran atau kesulitan lanjut (peringkat 3).")

        # Muscle Actions (aligned with OPE & LiFT)
        MuscleAction_Isotonic = MuscleActionType("MuscleAction_Isotonic")
        annotate(MuscleAction_Isotonic, "Isotonic Contraction", "Kontraksi Isotonik", "Kontraksi otot dinamis melibatkan fase konsentrik dan eksentrik.")
        MuscleAction_Isotonic.closeMatch.append("http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#Isotonic_Exercise")

        MuscleAction_Isometric = MuscleActionType("MuscleAction_Isometric")
        annotate(MuscleAction_Isometric, "Isometric Contraction", "Kontraksi Isometrik", "Kontraksi otot statis menghasilkan tegangan tanpa perubahan panjang otot atau sudut sendi.")
        MuscleAction_Isometric.closeMatch.append("http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#Isometric_Exercise")
        MuscleAction_Isometric.relatedMatch.append("http://purl.obolibrary.org/obo/EXMO_0000153")

        MuscleAction_Isokinetic = MuscleActionType("MuscleAction_Isokinetic")
        annotate(MuscleAction_Isokinetic, "Isokinetic Contraction", "Kontraksi Isokinetik", "Kontraksi otot pada kecepatan angular konstan menggunakan peralatan khusus.")
        MuscleAction_Isokinetic.closeMatch.append("http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#Isokinetic_Exercise")

        # Movement Complexity
        Complexity_MultiJoint = MovementComplexity("Complexity_MultiJoint")
        annotate(Complexity_MultiJoint, "Compound (Multi-Joint)", "Kompon (Multi-Sendi)", "Gerakan melibatkan dua atau lebih sendi utama secara simultan.")

        Complexity_SingleJoint = MovementComplexity("Complexity_SingleJoint")
        annotate(Complexity_SingleJoint, "Isolation (Single-Joint)", "Isolasi (Sendi Tunggal)", "Gerakan memfokuskan resistensi pada satu sendi utama.")

        # Exercise Modalities
        Modality_Bodyweight = ExerciseModality("Modality_Bodyweight")
        annotate(Modality_Bodyweight, "Bodyweight Modality", "Modalitas Berat Badan", "Latihan resistensi menggunakan bobot tubuh sendiri sebagai beban utama.")
        Modality_Bodyweight.closeMatch.append("http://purl.obolibrary.org/obo/EXMO_0000207")

        Modality_ResistanceBand = ExerciseModality("Modality_ResistanceBand")
        annotate(Modality_ResistanceBand, "Elastic Resistance Modality", "Modalitas Pita Resistensi Elastis", "Latihan resistensi menggunakan pita elastis dengan profil tegangan progresif.")

        Modality_FreeWeight = ExerciseModality("Modality_FreeWeight")
        annotate(Modality_FreeWeight, "Free Weight Modality", "Modalitas Beban Bebas", "Latihan resistensi menggunakan dumbbell, kettlebell, atau barbel.")

        Modality_Machine = ExerciseModality("Modality_Machine")
        annotate(Modality_Machine, "Machine Modality", "Modalitas Mesin Stasioner", "Latihan resistensi dengan lintasan gerak terpandu pada mesin gym.")

        Modality_Plyometric = ExerciseModality("Modality_Plyometric")
        annotate(Modality_Plyometric, "Plyometric Modality", "Modalitas Pliometrik", "Latihan daya ledak memanfaatkan siklus regang-pendek (stretch-shortening cycle).")

        # Movement Patterns
        patterns_spec = [
            ("Pattern_HorizontalPush", "Horizontal Push", "Dorongan Horizontal", "Pola gerak mendorong beban menjauhi torso pada bidang transversal."),
            ("Pattern_VerticalPush", "Vertical Push", "Dorongan Vertikal", "Pola gerak mendorong beban ke arah atas kepala pada bidang frontal/sagital."),
            ("Pattern_HorizontalPull", "Horizontal Pull", "Tarikan Horizontal", "Pola gerak menarik beban mendekati torso pada bidang transversal."),
            ("Pattern_VerticalPull", "Vertical Pull", "Tarikan Vertikal", "Pola gerak menarik tubuh ke atas atau menarik beban ke bawah dari atas kepala."),
            ("Pattern_SquatKneeDominant", "Squat / Knee-Dominant", "Squat / Dominan Lutut", "Pola gerak fleksi-ekstensi lutut dan pinggul bilateral."),
            ("Pattern_HipHinge", "Hip Hinge", "Engsel Pinggul (Hip Hinge)", "Pola gerak fleksi-ekstensi dominan sendi pinggul untuk rantai posterior."),
            ("Pattern_UnilateralLunge", "Unilateral Lunge", "Lunge / Unilateral Tungkai", "Pola gerak dominan satu tungkai pada bidang sagital."),
            ("Pattern_CoreStability", "Core Stability", "Stabilitas Inti (Core)", "Pola gerak anti-ekstensi, anti-rotasi, dan stabilisasi lumbopelvik."),
            ("Pattern_ArmIsolation", "Arm Isolation", "Isolasi Lengan", "Pola gerak sendi tunggal untuk otot fleksor atau ekstensor lengan."),
            ("Pattern_ExplosivePlyometric", "Explosive Plyometric", "Pliometrik Eksplosif", "Pola gerak lompatan/akselerasi eksplosif berkecepatan tinggi."),
        ]
        patterns = {}
        for pid, en, id_, desc in patterns_spec:
            p = MovementPattern(pid)
            annotate(p, en, id_, desc)
            patterns[pid] = p

        # Training Goals
        goals_spec = [
            ("Goal_MaximalStrength", "Maximal Strength", "Kekuatan Maksimal", "Peningkatan gaya kontraktil puncak (1RM) dan efisiensi rekrutmen unit motorik."),
            ("Goal_MuscleHypertrophy", "Muscle Hypertrophy", "Hipertrofi Otot", "Peningkatan luas penampang lintang serabut otot melalui tegangan mekanis dan volume."),
            ("Goal_MuscularEndurance", "Muscular Endurance", "Daya Tahan Otot", "Kemampuan otot mempertahankan kontraksi submaksimal berulang."),
            ("Goal_ExplosivePower", "Explosive Power", "Daya Ledak Otot", "Peningkatan laju produksi gaya (Rate of Force Development)."),
            ("Goal_StrengthMaintenance", "Strength Maintenance", "Pemeliharaan Kekuatan", "Mempertahankan massa otot dan kekuatan selama fase keterbatasan energi/waktu (mis. puasa atau perjalanan)."),
        ]
        goals = {}
        for gid, en, id_, desc in goals_spec:
            g = TrainingGoal(gid)
            annotate(g, en, id_, desc)
            goals[gid] = g

        # Health / Strength Outcomes (aligned with PACO, OPE, EXMO, GO)
        Outcome_IncreasedMuscleStrength = StrengthTrainingOutcome("Outcome_IncreasedMuscleStrength")
        annotate(Outcome_IncreasedMuscleStrength, "Increased Muscle Strength", "Peningkatan Kekuatan Otot", "Adaptasi neuromuskular yang meningkatkan kapasitas gaya otot.")
        Outcome_IncreasedMuscleStrength.exactMatch.append("http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Increased_muscle_strength")
        Outcome_IncreasedMuscleStrength.closeMatch.append("http://www.semanticweb.org/ontologies/2013/2/OPE.owl#StrengthFitnessHealthOutcome")
        Outcome_IncreasedMuscleStrength.closeMatch.append("http://purl.obolibrary.org/obo/EXMO_0000088")

        Outcome_MuscleHypertrophy = StrengthTrainingOutcome("Outcome_MuscleHypertrophy")
        annotate(Outcome_MuscleHypertrophy, "Muscle Hypertrophy", "Hipertrofi Otot", "Pertumbuhan ukuran sel otot rangka akibat stimulus latihan resistensi.")
        Outcome_MuscleHypertrophy.exactMatch.append("http://purl.obolibrary.org/obo/GO_0014896")

        Outcome_IncreasedBoneDensity = StrengthTrainingOutcome("Outcome_IncreasedBoneDensity")
        annotate(Outcome_IncreasedBoneDensity, "Increased Bone Strength", "Peningkatan Kepadatan Tulang", "Adaptasi osteogenik dari pembebanan mekanis latihan kekuatan.")
        Outcome_IncreasedBoneDensity.exactMatch.append("http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Increased_bone_strength")
        Outcome_IncreasedBoneDensity.relatedMatch.append("http://purl.obolibrary.org/obo/EXMO_0000384")

        Outcome_CoreStabilityEnhancement = StrengthTrainingOutcome("Outcome_CoreStabilityEnhancement")
        annotate(Outcome_CoreStabilityEnhancement, "Core Stability Enhancement", "Peningkatan Stabilitas Inti", "Peningkatan kekakuan dan kontrol batang tubuh melindungi tulang belakang.")

        # =====================================================================
        # 6. OWL 2 DL DEFINED CLASSES (owl:equivalentClass Axioms)
        #    Evaluated natively by BOTH HermiT and Pellet!
        # =====================================================================
        StrengthExercise.equivalent_to = [
            ExerciseType & hasIntendedOutcome.some(StrengthTrainingOutcome)
        ]
        BodyweightStrengthExercise.equivalent_to = [
            StrengthExercise & requiresNoExternalEquipment.value(True)
        ]
        WeightedStrengthExercise.equivalent_to = [
            StrengthExercise & requiresNoExternalEquipment.value(False)
        ]
        CompoundStrengthExercise.equivalent_to = [
            StrengthExercise & hasMovementComplexity.value(Complexity_MultiJoint)
        ]
        IsolationStrengthExercise.equivalent_to = [
            StrengthExercise & hasMovementComplexity.value(Complexity_SingleJoint)
        ]
        IsotonicStrengthExercise.equivalent_to = [
            StrengthExercise & hasMuscleAction.value(MuscleAction_Isotonic)
        ]
        IsometricStrengthExercise.equivalent_to = [
            StrengthExercise & hasMuscleAction.value(MuscleAction_Isometric)
        ]
        CompactSpaceExercise.equivalent_to = [
            StrengthExercise
            & requiredFloorAreaSqm.some(ConstrainedDatatype(float, max_inclusive=2.5))
            & requiredCeilingClearanceM.some(ConstrainedDatatype(float, max_inclusive=2.2))
            & hasImpactLevel.value(Level_Low)
            & hasNoiseLevel.value(Level_Low)
        ]
        HighImpactOrNoisyExercise.equivalent_to = [
            StrengthExercise & (hasImpactLevel.value(Level_High) | hasNoiseLevel.value(Level_High))
        ]
        FastingFriendlyExercise.equivalent_to = [
            StrengthExercise
            & hasHydrationRisk.value(Level_Low)
            & defaultRPE.some(ConstrainedDatatype(float, max_inclusive=7.0))
            & (hasMetabolicDemand.value(Level_Low) | hasMetabolicDemand.value(Level_Moderate))
        ]
        HighHydrationRiskExercise.equivalent_to = [
            StrengthExercise
            & (hasHydrationRisk.value(Level_High) | hasMetabolicDemand.value(Level_High))
        ]
        MultiConstraintSafeExercise.equivalent_to = [
            CompactSpaceExercise & FastingFriendlyExercise
        ]

        ConstrainedIndoorEnvironment.equivalent_to = [
            IndoorEnvironment & usableFloorAreaSqm.some(ConstrainedDatatype(float, max_inclusive=6.0))
        ]
        SpaciousIndoorEnvironment.equivalent_to = [
            IndoorEnvironment & usableFloorAreaSqm.some(ConstrainedDatatype(float, min_exclusive=6.0))
        ]
        FedPhysiologicalContext.equivalent_to = [
            PhysiologicalTemporalContext & isFastingState.value(False)
        ]
        FastingPhysiologicalContext.equivalent_to = [
            PhysiologicalTemporalContext & isFastingState.value(True)
        ]
        DryFastingDaytimeContext.equivalent_to = [
            PhysiologicalTemporalContext & isFastingState.value(True) & allowsFluidIntake.value(False)
        ]
        HydratedFastingContext.equivalent_to = [
            PhysiologicalTemporalContext & isFastingState.value(True) & allowsFluidIntake.value(True)
        ]
        HighSpatialConstraintContext.equivalent_to = [
            TrainingContext & hasSpatialContext.some(ConstrainedIndoorEnvironment)
        ]
        HighPhysiologicalConstraintContext.equivalent_to = [
            TrainingContext & hasPhysiologicalContext.some(DryFastingDaytimeContext)
        ]
        DualConstraintTrainingContext.equivalent_to = [
            HighSpatialConstraintContext & HighPhysiologicalConstraintContext
        ]

        # =====================================================================
        # 7. ANATOMY INDIVIDUALS (Regions, Muscles, Joints)
        # =====================================================================
        Region_UpperBody = BodyRegion("Region_UpperBody")
        annotate(Region_UpperBody, "Upper Body Region", "Regio Tubuh Atas", "Meliputi dada, bahu, punggung atas, dan lengan.")

        Region_LowerBody = BodyRegion("Region_LowerBody")
        annotate(Region_LowerBody, "Lower Body Region", "Regio Tubuh Bawah", "Meliputi paha depan, paha belakang, gluteus, dan betis.")

        Region_Core = BodyRegion("Region_Core")
        annotate(Region_Core, "Core / Trunk Region", "Regio Inti / Batang Tubuh", "Meliputi dinding abdomen, oblik, dan stabilisator lumbal.")

        muscles_spec = [
            ("Muscle_PectoralisMajor", "Pectoralis Major", "Otot Dada (Pectoralis Major)", Region_UpperBody, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C33284')]),
            ("Muscle_AnteriorDeltoid", "Anterior Deltoid", "Deltoid Anterior (Bahu Depan)", Region_UpperBody, [('broadMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C32446')]),
            ("Muscle_LateralDeltoid", "Lateral Deltoid", "Deltoid Lateral (Bahu Samping)", Region_UpperBody, [('broadMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C32446')]),
            ("Muscle_PosteriorDeltoid", "Posterior Deltoid", "Deltoid Posterior (Bahu Belakang)", Region_UpperBody, [('broadMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C32446')]),
            ("Muscle_TricepsBrachii", "Triceps Brachii", "Otot Trisep (Triceps Brachii)", Region_UpperBody, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C90604')]),
            ("Muscle_BicepsBrachii", "Biceps Brachii", "Otot Bisep (Biceps Brachii)", Region_UpperBody, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C32200')]),
            ("Muscle_LatissimusDorsi", "Latissimus Dorsi", "Otot Punggung Lebar (Latissimus Dorsi)", Region_UpperBody, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C33150')]),
            ("Muscle_Rhomboids", "Rhomboids", "Otot Rhomboid (Punggung Tengah)", Region_UpperBody, [('narrowMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C186136'), ('narrowMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C186137')]),
            ("Muscle_Trapezius", "Trapezius", "Otot Trapezius", Region_UpperBody, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C33809')]),
            ("Muscle_ForearmFlexors", "Forearm Flexors", "Otot Lengan Bawah (Forearm Flexors)", Region_UpperBody, []),
            ("Muscle_ErectorSpinae", "Erector Spinae", "Otot Erector Spinae (Punggung Bawah)", Region_Core, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C52902')]),
            ("Muscle_RectusAbdominis", "Rectus Abdominis", "Otot Perut (Rectus Abdominis)", Region_Core, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C33449')]),
            ("Muscle_TransverseAbdominis", "Transverse Abdominis", "Otot Inti Dalam (Transverse Abdominis)", Region_Core, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C53179')]),
            ("Muscle_Obliques", "Abdominal Obliques", "Otot Perut Samping (Obliques)", Region_Core, []),
            ("Muscle_GluteusMaximus", "Gluteus Maximus", "Otot Bokong (Gluteus Maximus)", Region_LowerBody, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C52560')]),
            ("Muscle_Quadriceps", "Quadriceps Femoris", "Otot Paha Depan (Quadriceps)", Region_LowerBody, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C33441')]),
            ("Muscle_Hamstrings", "Hamstrings", "Otot Paha Belakang (Hamstrings)", Region_LowerBody, [('exactMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C53042')]),
            ("Muscle_GastrocnemiusSoleus", "Gastrocnemius & Soleus", "Otot Betis (Gastrocnemius & Soleus)", Region_LowerBody, [('narrowMatch', 'http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C32666')]),
        ]
        muscles = {}
        for mid, en, id_, reg, ext_iri in muscles_spec:
            m = MuscleGroup(mid)
            m.isPartOfBodyRegion = reg
            annotate(m, en, id_, f"Kelompok otot rangka {en} pada regio {reg.name}.")
            for pred, iri in ext_iri:  # [PATCH v1.1] verified NCIt codes + honest SKOS predicate
                getattr(m, pred).append(iri)
            muscles[mid] = m

        joints_spec = [
            ("Joint_Shoulder", "Shoulder Joint (Glenohumeral)", "Sendi Bahu"),
            ("Joint_Elbow", "Elbow Joint", "Sendi Siku"),
            ("Joint_Wrist", "Wrist Joint", "Sendi Pergelangan Tangan"),
            ("Joint_LumbarSpine", "Lumbar Spine", "Tulang Belakang Lumbal (Punggung Bawah)"),
            ("Joint_Hip", "Hip Joint", "Sendi Pinggul"),
            ("Joint_Knee", "Knee Joint (Tibiofemoral/Patellofemoral)", "Sendi Lutut"),
            ("Joint_Ankle", "Ankle Joint", "Sendi Pergelangan Kaki"),
        ]
        joints = {}
        for jid, en, id_ in joints_spec:
            j = AnatomicalJoint(jid)
            annotate(j, en, id_, f"Struktur sendi biomekanis {en} yang menjadi titik evaluasi beban dan risiko cedera.")
            joints[jid] = j

        # =====================================================================
        # 8. EQUIPMENT INDIVIDUALS (General + Portable + Gym-Grade)
        # =====================================================================
        Equip_None = NoEquipment("Equip_None")
        annotate(Equip_None, "No External Equipment (Bodyweight Only)", "Tanpa Alat Tambahan", "Tidak memerlukan peralatan eksternal.")

        Equip_ExerciseMat = BodyweightSupportGear("Equip_ExerciseMat")
        annotate(Equip_ExerciseMat, "Exercise / Yoga Mat", "Matras Latihan", "Alas latihan lipat hemat ruang dan peredam lantai.")

        Equip_SturdyChairOrBedEdge = BodyweightSupportGear("Equip_SturdyChairOrBedEdge")
        annotate(Equip_SturdyChairOrBedEdge, "Sturdy Chair or Elevated Surface", "Permukaan Elevasi Kokoh (Kursi/Tepi Kasur)", "Permukaan elevasi stabil di ruang domestik untuk variasi incline atau split squat.")

        Equip_DoorframePullUpBar = BodyweightSupportGear("Equip_DoorframePullUpBar")
        annotate(Equip_DoorframePullUpBar, "Doorframe Pull-Up Bar", "Palang Pull-Up Kusen Pintu", "Palang tarik portabel yang dipasang pada kusen pintu.")
        Equip_DoorframePullUpBar.closeMatch.append("http://purl.obolibrary.org/obo/EXMO_0000231")

        Equip_ResistanceBand = ElasticResistanceEquipment("Equip_ResistanceBand")
        annotate(Equip_ResistanceBand, "Resistance Band", "Pita Resistensi (Resistance Band)", "Pita elastis portabel tanpa suara dan hampir tanpa jejak ruang.")
        Equip_ResistanceBand.exactMatch.append("http://purl.obolibrary.org/obo/EXMO_0000232")
        Equip_ResistanceBand.closeMatch.append("http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Elastic_band")

        Equip_AdjustableDumbbell = CompactFreeWeight("Equip_AdjustableDumbbell")
        annotate(Equip_AdjustableDumbbell, "Adjustable Dumbbell", "Dumbbell Dapat Disesuaikan", "Sepasang beban bebas kompak hemat ruang untuk latihan resistensi progresif.")
        Equip_AdjustableDumbbell.closeMatch.append("http://purl.obolibrary.org/obo/EXMO_0000225")

        Equip_Kettlebell = CompactFreeWeight("Equip_Kettlebell")
        annotate(Equip_Kettlebell, "Kettlebell", "Kettlebell", "Beban besi portabel dengan pegangan tunggal.")
        Equip_Kettlebell.exactMatch.append("http://purl.obolibrary.org/obo/EXMO_0000228")

        Equip_BarbellAndRack = BarbellSystemEquipment("Equip_BarbellAndRack")
        annotate(Equip_BarbellAndRack, "Barbell & Squat Rack", "Barbel dan Rak Beban", "Sistem barbel standar 2.2 m beserta rak pengaman; memerlukan luas lantai besar.")
        Equip_BarbellAndRack.closeMatch.append("http://purl.obolibrary.org/obo/EXMO_0000221")

        Equip_FlatWeightBench = BarbellSystemEquipment("Equip_FlatWeightBench")
        annotate(Equip_FlatWeightBench, "Flat Weight Bench & Barbell", "Bangku Beban Datar dan Barbel", "Bangku bench press standar gym dengan penyangga barbel.")
        Equip_FlatWeightBench.closeMatch.append("http://purl.obolibrary.org/obo/EXMO_0000222")

        Equip_PlyometricBox = HeavyOrStationaryEquipment("Equip_PlyometricBox")
        annotate(Equip_PlyometricBox, "Plyometric Jump Box", "Kotak Lompat Pliometrik", "Kotak kokoh untuk latihan lompat berbenturan tinggi.")

        Equip_CableMachine = StationaryMachineEquipment("Equip_CableMachine")
        annotate(Equip_CableMachine, "Cable Pulley / Lat Pulldown Machine", "Mesin Kabel / Lat Pulldown", "Mesin beban stasioner bertumpuk (weight stack) khas pusat kebugaran.")
        Equip_CableMachine.closeMatch.append("http://purl.obolibrary.org/obo/EXMO_0000235")

        Equip_LegPressMachine = StationaryMachineEquipment("Equip_LegPressMachine")
        annotate(Equip_LegPressMachine, "Leg Press Machine", "Mesin Leg Press", "Mesin stasioner dorongan tungkai berjejak besar.")
        Equip_LegPressMachine.closeMatch.append("http://purl.obolibrary.org/obo/EXMO_0000235")

        # =====================================================================
        # 9. STRENGTH EXERCISE CATALOG (30 Calibrated ExerciseType Individuals)
        #    Note: Declared as ExerciseType (NOT manually as StrengthExercise or
        #    CompactSpaceExercise / FastingFriendlyExercise) so HermiT & Pellet
        #    DEMONSTRATE genuine automatic DL classification via equivalentClass!
        # =====================================================================
        exercises_data = [
            # --- Standard Gym / Heavy / Explosive Exercises ---
            dict(
                id="Ex_BarbellBackSquat", en="Barbell Back Squat", id_lbl="Barbell Back Squat",
                desc="Squat beban barbel di punggung atas untuk kekuatan dan hipertrofi tungkai maksimal.",
                pattern="Pattern_SquatKneeDominant", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_FreeWeight, equip=Equip_BarbellAndRack, no_equip=False, diff=Difficulty_Intermediate,
                floor=6.5, ceil=2.4, noise=Level_Moderate, impact=Level_Moderate, rpe=8.5,
                metab=Level_High, hyd=Level_High,
                prim=["Muscle_Quadriceps", "Muscle_GluteusMaximus"], syn=["Muscle_Hamstrings", "Muscle_ErectorSpinae"],
                ant=["Muscle_RectusAbdominis"], stress=["Joint_Knee", "Joint_LumbarSpine"],
                goals=["Goal_MaximalStrength", "Goal_MuscleHypertrophy"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy, Outcome_IncreasedBoneDensity],
            ),
            dict(
                id="Ex_ConventionalBarbellDeadlift", en="Conventional Barbell Deadlift", id_lbl="Deadlift Barbel Konvensional",
                desc="Engsel pinggul angkat barbel dari lantai untuk kekuatan rantai posterior menyeluruh.",
                pattern="Pattern_HipHinge", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_FreeWeight, equip=Equip_BarbellAndRack, no_equip=False, diff=Difficulty_Intermediate,
                floor=6.0, ceil=2.2, noise=Level_High, impact=Level_High, rpe=8.5,
                metab=Level_High, hyd=Level_High,
                prim=["Muscle_Hamstrings", "Muscle_GluteusMaximus"], syn=["Muscle_ErectorSpinae", "Muscle_ForearmFlexors", "Muscle_Trapezius"],
                ant=["Muscle_Quadriceps"], stress=["Joint_LumbarSpine"],
                goals=["Goal_MaximalStrength", "Goal_MuscleHypertrophy"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_IncreasedBoneDensity],
            ),
            dict(
                id="Ex_BarbellBenchPress", en="Barbell Bench Press", id_lbl="Barbell Bench Press",
                desc="Dorongan horizontal barbel berbaring di bangku untuk dada, bahu depan, dan trisep.",
                pattern="Pattern_HorizontalPush", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_FreeWeight, equip=Equip_FlatWeightBench, no_equip=False, diff=Difficulty_Intermediate,
                floor=5.5, ceil=2.2, noise=Level_Moderate, impact=Level_Low, rpe=8.0,
                metab=Level_Moderate, hyd=Level_Moderate,
                prim=["Muscle_PectoralisMajor"], syn=["Muscle_AnteriorDeltoid", "Muscle_TricepsBrachii"],
                ant=["Muscle_LatissimusDorsi", "Muscle_Rhomboids"], stress=["Joint_Shoulder", "Joint_Wrist"],
                goals=["Goal_MaximalStrength", "Goal_MuscleHypertrophy"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_StandingBarbellOverheadPress", en="Standing Barbell Overhead Press", id_lbl="Overhead Press Barbel Berdiri",
                desc="Dorongan vertikal barbel di atas kepala dari posisi berdiri; menuntut ruang vertikal tinggi.",
                pattern="Pattern_VerticalPush", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_FreeWeight, equip=Equip_BarbellAndRack, no_equip=False, diff=Difficulty_Intermediate,
                floor=4.5, ceil=2.6, noise=Level_Low, impact=Level_Low, rpe=8.0,
                metab=Level_Moderate, hyd=Level_Moderate,
                prim=["Muscle_AnteriorDeltoid"], syn=["Muscle_TricepsBrachii", "Muscle_LateralDeltoid"],
                ant=["Muscle_LatissimusDorsi"], stress=["Joint_Shoulder", "Joint_LumbarSpine"],
                goals=["Goal_MaximalStrength", "Goal_MuscleHypertrophy"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_BarbellBentOverRow", en="Barbell Bent-Over Row", id_lbl="Barbell Bent-Over Row",
                desc="Tarikan horizontal barbel pada posisi pinggul menekuk untuk ketebalan punggung.",
                pattern="Pattern_HorizontalPull", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_FreeWeight, equip=Equip_BarbellAndRack, no_equip=False, diff=Difficulty_Intermediate,
                floor=5.0, ceil=2.2, noise=Level_Moderate, impact=Level_Low, rpe=8.0,
                metab=Level_High, hyd=Level_Moderate,
                prim=["Muscle_LatissimusDorsi", "Muscle_Rhomboids"], syn=["Muscle_BicepsBrachii", "Muscle_ErectorSpinae"],
                ant=["Muscle_PectoralisMajor"], stress=["Joint_LumbarSpine"],
                goals=["Goal_MaximalStrength", "Goal_MuscleHypertrophy"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_LatPulldownMachine", en="Cable Lat Pulldown", id_lbl="Lat Pulldown Mesin Kabel",
                desc="Tarikan vertikal terpandu menggunakan mesin kabel stasioner untuk otot latissimus dorsi.",
                pattern="Pattern_VerticalPull", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Machine, equip=Equip_CableMachine, no_equip=False, diff=Difficulty_Beginner,
                floor=4.0, ceil=2.5, noise=Level_Moderate, impact=Level_Low, rpe=7.0,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_LatissimusDorsi"], syn=["Muscle_BicepsBrachii", "Muscle_Rhomboids"],
                ant=["Muscle_AnteriorDeltoid"], stress=["Joint_Shoulder"],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_LegPressMachine", en="45-Degree Leg Press", id_lbl="Leg Press Mesin",
                desc="Dorongan tungkai menggunakan mesin stasioner tanpa pembebanan aksial tulang belakang.",
                pattern="Pattern_SquatKneeDominant", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Machine, equip=Equip_LegPressMachine, no_equip=False, diff=Difficulty_Beginner,
                floor=5.0, ceil=2.2, noise=Level_Moderate, impact=Level_Low, rpe=7.5,
                metab=Level_Moderate, hyd=Level_Moderate,
                prim=["Muscle_Quadriceps"], syn=["Muscle_GluteusMaximus", "Muscle_Hamstrings"],
                ant=["Muscle_Hamstrings"], stress=["Joint_Knee"],
                goals=["Goal_MaximalStrength", "Goal_MuscleHypertrophy"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_PlyometricBoxJump", en="Plyometric Box Jump", id_lbl="Lompat Kotak Pliometrik (Box Jump)",
                desc="Lompatan eksplosif ke atas kotak pliometrik; benturan, kebisingan, dan beban metabolik tinggi.",
                pattern="Pattern_ExplosivePlyometric", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Plyometric, equip=Equip_PlyometricBox, no_equip=False, diff=Difficulty_Intermediate,
                floor=4.0, ceil=2.6, noise=Level_High, impact=Level_High, rpe=8.5,
                metab=Level_High, hyd=Level_High,
                prim=["Muscle_Quadriceps", "Muscle_GluteusMaximus"], syn=["Muscle_GastrocnemiusSoleus"],
                ant=["Muscle_Hamstrings"], stress=["Joint_Knee", "Joint_Ankle"],
                goals=["Goal_ExplosivePower"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_IncreasedBoneDensity],
            ),
            dict(
                id="Ex_HighIntensityBurpee", en="High-Intensity Burpee", id_lbl="Burpee Intensitas Tinggi",
                desc="Rangkaian squat-pushup-lompat eksplosif; sangat tinggi kebutuhan metabolik, keringat, dan benturan.",
                pattern="Pattern_ExplosivePlyometric", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Plyometric, equip=Equip_None, no_equip=True, diff=Difficulty_Intermediate,
                floor=2.8, ceil=2.5, noise=Level_High, impact=Level_High, rpe=9.0,
                metab=Level_High, hyd=Level_High,
                prim=["Muscle_Quadriceps", "Muscle_PectoralisMajor"], syn=["Muscle_AnteriorDeltoid", "Muscle_RectusAbdominis"],
                ant=["Muscle_LatissimusDorsi"], stress=["Joint_Knee", "Joint_Wrist"],
                goals=["Goal_ExplosivePower", "Goal_MuscularEndurance"],
                outcomes=[Outcome_IncreasedMuscleStrength],
            ),
            dict(
                id="Ex_JumpSquat", en="Bodyweight Jump Squat", id_lbl="Jump Squat",
                desc="Squat eksplosif dengan lompatan vertikal; menghasilkan benturan lantai dan kebisingan tinggi.",
                pattern="Pattern_ExplosivePlyometric", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Plyometric, equip=Equip_None, no_equip=True, diff=Difficulty_Intermediate,
                floor=2.2, ceil=2.6, noise=Level_High, impact=Level_High, rpe=8.5,
                metab=Level_High, hyd=Level_High,
                prim=["Muscle_Quadriceps", "Muscle_GluteusMaximus"], syn=["Muscle_GastrocnemiusSoleus"],
                ant=["Muscle_Hamstrings"], stress=["Joint_Knee", "Joint_Ankle"],
                goals=["Goal_ExplosivePower"],
                outcomes=[Outcome_IncreasedMuscleStrength],
            ),
            # --- Compact Bodyweight & Isometric Strength Exercises ---
            dict(
                id="Ex_StandardPushUp", en="Standard Push-Up", id_lbl="Push-Up Standar",
                desc="Dorongan horizontal berat badan serbaguna, hening, hemat ruang, dan efektif melatih dada serta trisep.",
                pattern="Pattern_HorizontalPush", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_None, no_equip=True, diff=Difficulty_Beginner,
                floor=2.0, ceil=1.5, noise=Level_Low, impact=Level_Low, rpe=6.5,
                metab=Level_Moderate, hyd=Level_Low,
                prim=["Muscle_PectoralisMajor"], syn=["Muscle_TricepsBrachii", "Muscle_AnteriorDeltoid", "Muscle_RectusAbdominis"],
                ant=["Muscle_LatissimusDorsi", "Muscle_Rhomboids"], stress=["Joint_Wrist"],
                goals=["Goal_MuscleHypertrophy", "Goal_MuscularEndurance", "Goal_StrengthMaintenance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_InclinePushUp", en="Incline Push-Up (Elevated Surface)", id_lbl="Incline Push-Up (Tumpuan Elevasi)",
                desc="Variasi push-up dengan tangan pada permukaan elevasi kokoh; beban sendi ringan dan sangat ramah pemula/puasa.",
                pattern="Pattern_HorizontalPush", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_SturdyChairOrBedEdge, no_equip=False, diff=Difficulty_Beginner,
                floor=1.8, ceil=1.8, noise=Level_Low, impact=Level_Low, rpe=5.5,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_PectoralisMajor"], syn=["Muscle_TricepsBrachii", "Muscle_AnteriorDeltoid"],
                ant=["Muscle_Rhomboids"], stress=[],
                goals=["Goal_MuscularEndurance", "Goal_StrengthMaintenance", "Goal_MuscleHypertrophy"],
                outcomes=[Outcome_IncreasedMuscleStrength],
            ),
            dict(
                id="Ex_PikePushUp", en="Pike Push-Up", id_lbl="Pike Push-Up",
                desc="Dorongan vertikal berbasis berat badan dengan pinggul terangkat; pengganti overhead press di ruang berplafon rendah.",
                pattern="Pattern_VerticalPush", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_None, no_equip=True, diff=Difficulty_Intermediate,
                floor=2.0, ceil=1.8, noise=Level_Low, impact=Level_Low, rpe=7.0,
                metab=Level_Moderate, hyd=Level_Low,
                prim=["Muscle_AnteriorDeltoid"], syn=["Muscle_TricepsBrachii", "Muscle_LateralDeltoid"],
                ant=["Muscle_LatissimusDorsi"], stress=["Joint_Shoulder", "Joint_Wrist"],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_BodyweightSquat", en="Tempo Bodyweight Squat", id_lbl="Bodyweight Squat Tempo Terkontrol",
                desc="Squat berat badan dengan tempo eksentrik terkontrol, tanpa benturan, hemat ruang, dan aman saat puasa.",
                pattern="Pattern_SquatKneeDominant", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_None, no_equip=True, diff=Difficulty_Beginner,
                floor=1.5, ceil=2.1, noise=Level_Low, impact=Level_Low, rpe=6.0,
                metab=Level_Moderate, hyd=Level_Low,
                prim=["Muscle_Quadriceps", "Muscle_GluteusMaximus"], syn=["Muscle_Hamstrings"],
                ant=["Muscle_Hamstrings"], stress=["Joint_Knee"],
                goals=["Goal_MuscularEndurance", "Goal_StrengthMaintenance", "Goal_MuscleHypertrophy"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_IncreasedBoneDensity],
            ),
            dict(
                id="Ex_IsometricWallSit", en="Isometric Wall Sit", id_lbl="Wall Sit Isometrik",
                desc="Kontraksi isometrik statis kuadrisep bersandar pada dinding; sangat hening, ruang minimal 1.2 m2, dan rendah keringat.",
                pattern="Pattern_SquatKneeDominant", action=MuscleAction_Isometric, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_None, no_equip=True, diff=Difficulty_Beginner,
                floor=1.2, ceil=2.0, noise=Level_Low, impact=Level_Low, rpe=6.0,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_Quadriceps"], syn=["Muscle_GluteusMaximus"],
                ant=["Muscle_Hamstrings"], stress=["Joint_Knee"],
                goals=["Goal_MuscularEndurance", "Goal_StrengthMaintenance"],
                outcomes=[Outcome_IncreasedMuscleStrength],
            ),
            dict(
                id="Ex_GluteBridge", en="Bodyweight Glute Bridge", id_lbl="Glute Bridge",
                desc="Ekstensi pinggul berbaring untuk gluteus dan hamstring; nol tekanan aksial lumbal, ramah cedera lutut/punggung, dan sangat tenang.",
                pattern="Pattern_HipHinge", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_None, no_equip=True, diff=Difficulty_Beginner,
                floor=1.8, ceil=1.2, noise=Level_Low, impact=Level_Low, rpe=5.5,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_GluteusMaximus", "Muscle_Hamstrings"], syn=["Muscle_ErectorSpinae"],
                ant=["Muscle_Quadriceps"], stress=[],
                goals=["Goal_StrengthMaintenance", "Goal_MuscularEndurance", "Goal_MuscleHypertrophy"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_CoreStabilityEnhancement],
            ),
            dict(
                id="Ex_SingleLegGluteBridge", en="Single-Leg Glute Bridge", id_lbl="Single-Leg Glute Bridge",
                desc="Progresi unilateral hip hinge di lantai yang meningkatkan stimulus mekanis tanpa beban eksternal maupun beban geser lumbal.",
                pattern="Pattern_HipHinge", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_None, no_equip=True, diff=Difficulty_Intermediate,
                floor=1.8, ceil=1.2, noise=Level_Low, impact=Level_Low, rpe=6.5,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_GluteusMaximus", "Muscle_Hamstrings"], syn=["Muscle_ErectorSpinae", "Muscle_Obliques"],
                ant=["Muscle_Quadriceps"], stress=[],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_BulgarianSplitSquat", en="Bulgarian Split Squat", id_lbl="Bulgarian Split Squat",
                desc="Squat unilateral dengan kaki belakang bertumpu pada kursi/tepi kasur; stimulus hipertrofi tinggi di ruang sempit.",
                pattern="Pattern_UnilateralLunge", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_SturdyChairOrBedEdge, no_equip=False, diff=Difficulty_Intermediate,
                floor=2.2, ceil=2.1, noise=Level_Low, impact=Level_Low, rpe=7.5,
                metab=Level_Moderate, hyd=Level_Moderate,
                prim=["Muscle_Quadriceps", "Muscle_GluteusMaximus"], syn=["Muscle_Hamstrings"],
                ant=["Muscle_Hamstrings"], stress=["Joint_Knee"],
                goals=["Goal_MuscleHypertrophy", "Goal_MaximalStrength"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_ForearmPlank", en="Forearm Plank", id_lbl="Plank Lengan Bawah (Isometrik)",
                desc="Latihan stabilisasi inti anti-ekstensi isometrik; rendah stres metabolik, hening, dan cocok di ruang sangat terbatas.",
                pattern="Pattern_CoreStability", action=MuscleAction_Isometric, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_None, no_equip=True, diff=Difficulty_Beginner,
                floor=1.8, ceil=1.2, noise=Level_Low, impact=Level_Low, rpe=6.0,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_RectusAbdominis", "Muscle_TransverseAbdominis"], syn=["Muscle_Obliques", "Muscle_AnteriorDeltoid"],
                ant=["Muscle_ErectorSpinae"], stress=[],
                goals=["Goal_StrengthMaintenance", "Goal_MuscularEndurance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_CoreStabilityEnhancement],
            ),
            dict(
                id="Ex_DeadBugCoreHold", en="Dead Bug Isometric Hold", id_lbl="Dead Bug Hold (Anti-Ekstensi Inti)",
                desc="Stabilisasi inti terlentang yang menjaga tulang belakang lumbal netral; sangat aman bagi riwayat nyeri punggung bawah dan saat puasa.",
                pattern="Pattern_CoreStability", action=MuscleAction_Isometric, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_None, no_equip=True, diff=Difficulty_Beginner,
                floor=1.8, ceil=1.2, noise=Level_Low, impact=Level_Low, rpe=5.0,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_TransverseAbdominis", "Muscle_RectusAbdominis"], syn=["Muscle_Obliques"],
                ant=["Muscle_ErectorSpinae"], stress=[],
                goals=["Goal_StrengthMaintenance", "Goal_MuscularEndurance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_CoreStabilityEnhancement],
            ),
            dict(
                id="Ex_DoorframePullUp", en="Doorframe Pull-Up", id_lbl="Pull-Up Kusen Pintu",
                desc="Tarikan vertikal berat badan tingkat lanjut menggunakan palang kusen pintu; efektif tetapi menuntut intensitas tinggi.",
                pattern="Pattern_VerticalPull", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_Bodyweight, equip=Equip_DoorframePullUpBar, no_equip=False, diff=Difficulty_Advanced,
                floor=1.5, ceil=2.3, noise=Level_Low, impact=Level_Low, rpe=8.0,
                metab=Level_Moderate, hyd=Level_Moderate,
                prim=["Muscle_LatissimusDorsi"], syn=["Muscle_BicepsBrachii", "Muscle_ForearmFlexors"],
                ant=["Muscle_AnteriorDeltoid"], stress=["Joint_Shoulder", "Joint_Elbow"],
                goals=["Goal_MaximalStrength", "Goal_MuscleHypertrophy"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            # --- Minimal Portable Equipment Exercises (Resistance Band & Adjustable Dumbbell) ---
            dict(
                id="Ex_ResistanceBandSeatedRow", en="Resistance Band Seated Row", id_lbl="Seated Row Pita Resistensi",
                desc="Tarikan horizontal duduk memakai pita elastis di telapak kaki; tanpa benturan, hening, aman bagi punggung bawah, dan ramah puasa.",
                pattern="Pattern_HorizontalPull", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_ResistanceBand, equip=Equip_ResistanceBand, no_equip=False, diff=Difficulty_Beginner,
                floor=2.0, ceil=1.6, noise=Level_Low, impact=Level_Low, rpe=6.0,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_LatissimusDorsi", "Muscle_Rhomboids"], syn=["Muscle_BicepsBrachii", "Muscle_PosteriorDeltoid"],
                ant=["Muscle_PectoralisMajor"], stress=[],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance", "Goal_MuscularEndurance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_ResistanceBandChestPress", en="Resistance Band Chest Press", id_lbl="Chest Press Pita Resistensi",
                desc="Dorongan horizontal menggunakan pita elastis melingkari punggung atas; substitusi hening untuk bench press di ruang sempit.",
                pattern="Pattern_HorizontalPush", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_ResistanceBand, equip=Equip_ResistanceBand, no_equip=False, diff=Difficulty_Beginner,
                floor=1.8, ceil=2.0, noise=Level_Low, impact=Level_Low, rpe=6.0,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_PectoralisMajor"], syn=["Muscle_AnteriorDeltoid", "Muscle_TricepsBrachii"],
                ant=["Muscle_Rhomboids"], stress=[],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance", "Goal_MuscularEndurance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_ResistanceBandRomanianDeadlift", en="Resistance Band Romanian Deadlift", id_lbl="Romanian Deadlift Pita Resistensi",
                desc="Engsel pinggul menggunakan pita elastis tanpa benturan lantai; substitusi aman untuk deadlift barbel di kamar kos.",
                pattern="Pattern_HipHinge", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_ResistanceBand, equip=Equip_ResistanceBand, no_equip=False, diff=Difficulty_Beginner,
                floor=1.6, ceil=2.1, noise=Level_Low, impact=Level_Low, rpe=6.5,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_Hamstrings", "Muscle_GluteusMaximus"], syn=["Muscle_ErectorSpinae"],
                ant=["Muscle_Quadriceps"], stress=[],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_ResistanceBandBicepsCurl", en="Resistance Band Biceps Curl", id_lbl="Biceps Curl Pita Resistensi",
                desc="Gerakan isolasi fleksi siku menggunakan pita elastis; kebutuhan ruang sangat kecil dan stres metabolik minimal.",
                pattern="Pattern_ArmIsolation", action=MuscleAction_Isotonic, comp=Complexity_SingleJoint,
                mod=Modality_ResistanceBand, equip=Equip_ResistanceBand, no_equip=False, diff=Difficulty_Beginner,
                floor=1.2, ceil=2.0, noise=Level_Low, impact=Level_Low, rpe=5.5,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_BicepsBrachii"], syn=["Muscle_ForearmFlexors"],
                ant=["Muscle_TricepsBrachii"], stress=[],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance", "Goal_MuscularEndurance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_HalfKneelingBandOverheadPress", en="Half-Kneeling Band Overhead Press", id_lbl="Overhead Press Pita Posisi Setengah Berlutut",
                desc="Dorongan vertikal dari posisi berlutut sehingga aman pada plafon rendah (<= 2.0 m) tanpa beban aksial berlebih.",
                pattern="Pattern_VerticalPush", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_ResistanceBand, equip=Equip_ResistanceBand, no_equip=False, diff=Difficulty_Beginner,
                floor=1.6, ceil=2.0, noise=Level_Low, impact=Level_Low, rpe=6.0,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_AnteriorDeltoid"], syn=["Muscle_TricepsBrachii", "Muscle_LateralDeltoid"],
                ant=["Muscle_LatissimusDorsi"], stress=["Joint_Shoulder"],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_DumbbellGobletSquat", en="Dumbbell Goblet Squat", id_lbl="Goblet Squat Dumbbell",
                desc="Squat beban depan menggunakan satu dumbbell; postur tegak ramah punggung bawah dan sangat hemat ruang.",
                pattern="Pattern_SquatKneeDominant", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_FreeWeight, equip=Equip_AdjustableDumbbell, no_equip=False, diff=Difficulty_Beginner,
                floor=1.8, ceil=2.1, noise=Level_Low, impact=Level_Low, rpe=6.5,
                metab=Level_Moderate, hyd=Level_Low,
                prim=["Muscle_Quadriceps", "Muscle_GluteusMaximus"], syn=["Muscle_ErectorSpinae", "Muscle_RectusAbdominis"],
                ant=["Muscle_Hamstrings"], stress=["Joint_Knee"],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance", "Goal_MaximalStrength"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy, Outcome_IncreasedBoneDensity],
            ),
            dict(
                id="Ex_DumbbellFloorPress", en="Dumbbell Floor Press", id_lbl="Floor Press Dumbbell",
                desc="Dorongan horizontal berbaring di lantai tanpa bangku gym; lantai membatasi hiperekstensi bahu sehingga aman di kamar kos.",
                pattern="Pattern_HorizontalPush", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_FreeWeight, equip=Equip_AdjustableDumbbell, no_equip=False, diff=Difficulty_Beginner,
                floor=2.0, ceil=1.4, noise=Level_Low, impact=Level_Low, rpe=6.5,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_PectoralisMajor"], syn=["Muscle_TricepsBrachii", "Muscle_AnteriorDeltoid"],
                ant=["Muscle_Rhomboids"], stress=[],
                goals=["Goal_MaximalStrength", "Goal_MuscleHypertrophy", "Goal_StrengthMaintenance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_DumbbellHammerCurl", en="Standing Dumbbell Hammer Curl", id_lbl="Dumbbell Hammer Curl",
                desc="Isolasi fleksor siku dengan pegangan netral (selaras contoh kanonik ontologi LiFT); ruang minimal dan beban metabolik rendah.",
                pattern="Pattern_ArmIsolation", action=MuscleAction_Isotonic, comp=Complexity_SingleJoint,
                mod=Modality_FreeWeight, equip=Equip_AdjustableDumbbell, no_equip=False, diff=Difficulty_Beginner,
                floor=1.2, ceil=2.1, noise=Level_Low, impact=Level_Low, rpe=5.5,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_BicepsBrachii"], syn=["Muscle_ForearmFlexors"],
                ant=["Muscle_TricepsBrachii"], stress=[],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
            dict(
                id="Ex_DumbbellOneArmRow", en="Supported One-Arm Dumbbell Row", id_lbl="One-Arm Dumbbell Row Bertumpu",
                desc="Tarikan horizontal unilateral bertumpu pada kursi/tepi kasur; sangat stabil, ramah lumbal, hening, dan efisien ruang.",
                pattern="Pattern_HorizontalPull", action=MuscleAction_Isotonic, comp=Complexity_MultiJoint,
                mod=Modality_FreeWeight, equip=Equip_AdjustableDumbbell, no_equip=False, diff=Difficulty_Beginner,
                floor=2.0, ceil=1.8, noise=Level_Low, impact=Level_Low, rpe=6.5,
                metab=Level_Low, hyd=Level_Low,
                prim=["Muscle_LatissimusDorsi", "Muscle_Rhomboids"], syn=["Muscle_BicepsBrachii", "Muscle_PosteriorDeltoid"],
                ant=["Muscle_PectoralisMajor"], stress=[],
                goals=["Goal_MuscleHypertrophy", "Goal_StrengthMaintenance", "Goal_MaximalStrength"],
                outcomes=[Outcome_IncreasedMuscleStrength, Outcome_MuscleHypertrophy],
            ),
        ]

        exercises = {}
        for ex in exercises_data:
            ind = ExerciseType(ex["id"])
            annotate(ind, ex["en"], ex["id_lbl"], ex["desc"])
            ind.hasMovementPattern = patterns[ex["pattern"]]
            ind.hasMuscleAction = ex["action"]
            ind.hasMovementComplexity = ex["comp"]
            ind.hasModality = ex["mod"]
            ind.requiresPrimaryEquipment = ex["equip"]
            ind.requiresNoExternalEquipment = ex["no_equip"]
            ind.hasDifficultyLevel = ex["diff"]
            ind.requiredFloorAreaSqm = float(ex["floor"])
            ind.requiredCeilingClearanceM = float(ex["ceil"])
            ind.hasNoiseLevel = ex["noise"]
            ind.hasImpactLevel = ex["impact"]
            ind.defaultRPE = float(ex["rpe"])
            ind.hasMetabolicDemand = ex["metab"]
            ind.hasHydrationRisk = ex["hyd"]
            for m in ex["prim"]:
                ind.targetsPrimaryMuscle.append(muscles[m])
            for m in ex["syn"]:
                ind.targetsSynergistMuscle.append(muscles[m])
            for m in ex["ant"]:
                ind.targetsAntagonistMuscle.append(muscles[m])
            for j in ex["stress"]:
                ind.placesHighStressOnJoint.append(joints[j])
            for g in ex["goals"]:
                ind.supportsTrainingGoal.append(goals[g])
            for o in ex["outcomes"]:
                ind.hasIntendedOutcome.append(o)
            exercises[ex["id"]] = ind

        # Direct external match on LiFT's flagship example & PACO/EXMO examples
        exercises["Ex_DumbbellHammerCurl"].source.append("Diadaptasi dari contoh LiFT StandingDumbbellBicepsHammerCurl (Coladangelo, 2022, slide 14); LiFT tidak menerbitkan IRI")
        exercises["Ex_StandardPushUp"].closeMatch.append("http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Push_up")
        exercises["Ex_DoorframePullUp"].closeMatch.append("http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Pull_up")

        # =====================================================================
        # 10. CONTEXT INDIVIDUALS (General Spatial + Physiological + Composite)
        # =====================================================================
        Env_CommercialGym = IndoorEnvironment("Env_CommercialGym")
        annotate(Env_CommercialGym, "Commercial Fitness Center", "Pusat Kebugaran Komersial (Gym)", "Fasilitas gym standar berluas besar dengan peralatan lengkap dan toleransi benturan/suara tinggi.")
        Env_CommercialGym.usableFloorAreaSqm = 80.0
        Env_CommercialGym.ceilingHeightM = 3.8
        Env_CommercialGym.maxAllowedNoiseRank = 3
        Env_CommercialGym.maxAllowedImpactRank = 3
        Env_CommercialGym.hasAvailableEquipment = [
            Equip_ExerciseMat, Equip_SturdyChairOrBedEdge, Equip_DoorframePullUpBar,
            Equip_ResistanceBand, Equip_AdjustableDumbbell, Equip_Kettlebell,
            Equip_BarbellAndRack, Equip_FlatWeightBench, Equip_PlyometricBox,
            Equip_CableMachine, Equip_LegPressMachine,
        ]

        Env_HomeGymGarage = IndoorEnvironment("Env_HomeGymGarage")
        annotate(Env_HomeGymGarage, "Home Gym / Garage", "Home Gym Menengah", "Ruang latihan rumah ukuran sedang dengan peralatan bebas portabel dan bangku.")
        Env_HomeGymGarage.usableFloorAreaSqm = 16.0
        Env_HomeGymGarage.ceilingHeightM = 2.8
        Env_HomeGymGarage.maxAllowedNoiseRank = 2
        Env_HomeGymGarage.maxAllowedImpactRank = 2
        Env_HomeGymGarage.hasAvailableEquipment = [
            Equip_ExerciseMat, Equip_SturdyChairOrBedEdge, Equip_DoorframePullUpBar,
            Equip_ResistanceBand, Equip_AdjustableDumbbell, Equip_Kettlebell,
            Equip_FlatWeightBench,
        ]

        Env_BoardingRoom_Minimal = IndoorEnvironment("Env_BoardingRoom_Minimal")
        annotate(
            Env_BoardingRoom_Minimal,
            "Constrained Boarding Room (3x3m, Minimal Portable Gear)",
            "Kamar Kos 3x3 m (Alat Portabel Minimal)",
            "Contoh konkret ruang domestik terbatas (kamar kos) dengan ruang gerak efektif 2.5 m2, plafon 2.5 m, batas kebisingan & benturan rendah, serta pita resistensi dan adjustable dumbbell.",
        )
        Env_BoardingRoom_Minimal.usableFloorAreaSqm = 2.5
        Env_BoardingRoom_Minimal.ceilingHeightM = 2.5
        Env_BoardingRoom_Minimal.maxAllowedNoiseRank = 1
        Env_BoardingRoom_Minimal.maxAllowedImpactRank = 1
        Env_BoardingRoom_Minimal.hasAvailableEquipment = [
            Equip_ExerciseMat, Equip_SturdyChairOrBedEdge,
            Equip_ResistanceBand, Equip_AdjustableDumbbell,
        ]

        Env_BoardingRoom_BodyweightOnly = IndoorEnvironment("Env_BoardingRoom_BodyweightOnly")
        annotate(
            Env_BoardingRoom_BodyweightOnly,
            "Ultra-Compact Boarding Room (2.5x3m, Bodyweight Only)",
            "Kamar Kos Sangat Sempit (Tanpa Alat Beban)",
            "Kamar kos dengan ruang lantai efektif 2.0 m2, plafon 2.4 m, batas kebisingan & benturan rendah, hanya mengandalkan matras dan tepi kasur/kursi.",
        )
        Env_BoardingRoom_BodyweightOnly.usableFloorAreaSqm = 2.0
        Env_BoardingRoom_BodyweightOnly.ceilingHeightM = 2.4
        Env_BoardingRoom_BodyweightOnly.maxAllowedNoiseRank = 1
        Env_BoardingRoom_BodyweightOnly.maxAllowedImpactRank = 1
        Env_BoardingRoom_BodyweightOnly.hasAvailableEquipment = [
            Equip_ExerciseMat, Equip_SturdyChairOrBedEdge,
        ]

        Env_HotelRoom_Travel = IndoorEnvironment("Env_HotelRoom_Travel")
        annotate(
            Env_HotelRoom_Travel,
            "Compact Hotel Room (Travel Context)",
            "Kamar Hotel Sempit (Konteks Perjalanan)",
            "Bukti generalitas skema spasial: ruang kamar hotel berbatas luas efektif 2.4 m2 dengan resistance band.",
        )
        Env_HotelRoom_Travel.usableFloorAreaSqm = 2.4
        Env_HotelRoom_Travel.ceilingHeightM = 2.5
        Env_HotelRoom_Travel.maxAllowedNoiseRank = 1
        Env_HotelRoom_Travel.maxAllowedImpactRank = 1
        Env_HotelRoom_Travel.hasAvailableEquipment = [Equip_ResistanceBand]

        Env_OutdoorCalisthenicsPark = OutdoorEnvironment("Env_OutdoorCalisthenicsPark")
        annotate(
            Env_OutdoorCalisthenicsPark,
            "Outdoor Calisthenics Park",
            "Taman Kalistenik Terbuka",
            "Lingkungan ruang terbuka luas dengan palang pull-up publik dan toleransi akustik/benturan tinggi.",
        )
        Env_OutdoorCalisthenicsPark.usableFloorAreaSqm = 50.0
        Env_OutdoorCalisthenicsPark.ceilingHeightM = 10.0
        Env_OutdoorCalisthenicsPark.maxAllowedNoiseRank = 3
        Env_OutdoorCalisthenicsPark.maxAllowedImpactRank = 3
        Env_OutdoorCalisthenicsPark.hasAvailableEquipment = [
            Equip_DoorframePullUpBar, Equip_ResistanceBand,
        ]

        # Physiological-Temporal Contexts
        Phys_NormalFedHydrated = PhysiologicalTemporalContext("Phys_NormalFedHydrated")
        annotate(
            Phys_NormalFedHydrated,
            "Normal Fed & Euhydrated State",
            "Kondisi Normal Terhidrasi & Tidak Berpuasa",
            "Kondisi fisiologis standar dengan kecukupan glikogen dan akses hidrasi bebas selama sesi latihan.",
        )
        Phys_NormalFedHydrated.isFastingState = False
        Phys_NormalFedHydrated.allowsFluidIntake = True
        Phys_NormalFedHydrated.fastingDurationHours = 0.0
        Phys_NormalFedHydrated.hoursUntilRehydration = 0.0
        Phys_NormalFedHydrated.recommendedMaxRPE = 9.5
        Phys_NormalFedHydrated.maxAllowedHydrationRiskRank = 3
        Phys_NormalFedHydrated.recommendedMaxSessionDurationMin = 75

        Phys_RamadanDaytime_Midday = PhysiologicalTemporalContext("Phys_RamadanDaytime_Midday")
        annotate(
            Phys_RamadanDaytime_Midday,
            "Ramadan Daytime Dry Fasting (Midday Window)",
            "Puasa Siang Hari Ramadan (Tengah Hari)",
            "Puasa kering tanpa asupan cairan maupun kalori pada siang hari (sekitar 8.5 jam berpuasa, masih 5 jam menuju berbuka); memerlukan pembatasan RPE ketat (<= 6.5) dan risiko dehidrasi rendah.",
        )
        Phys_RamadanDaytime_Midday.isFastingState = True
        Phys_RamadanDaytime_Midday.allowsFluidIntake = False
        Phys_RamadanDaytime_Midday.fastingDurationHours = 8.5
        Phys_RamadanDaytime_Midday.hoursUntilRehydration = 5.0
        Phys_RamadanDaytime_Midday.recommendedMaxRPE = 6.5
        Phys_RamadanDaytime_Midday.maxAllowedHydrationRiskRank = 1
        Phys_RamadanDaytime_Midday.recommendedMaxSessionDurationMin = 35

        Phys_RamadanDaytime_PreIftar = PhysiologicalTemporalContext("Phys_RamadanDaytime_PreIftar")
        annotate(
            Phys_RamadanDaytime_PreIftar,
            "Ramadan Daytime Dry Fasting (Pre-Iftar Window)",
            "Puasa Sore Menjelang Berbuka Ramadan (Pre-Iftar)",
            "Puasa kering sekitar 1 jam menjelang berbuka (12.5 jam berpuasa); rehidrasi segera tersedia sehingga toleransi RPE moderat hingga 7.0 dengan risiko dehidrasi rendah.",
        )
        Phys_RamadanDaytime_PreIftar.isFastingState = True
        Phys_RamadanDaytime_PreIftar.allowsFluidIntake = False
        Phys_RamadanDaytime_PreIftar.fastingDurationHours = 12.5
        Phys_RamadanDaytime_PreIftar.hoursUntilRehydration = 1.0
        Phys_RamadanDaytime_PreIftar.recommendedMaxRPE = 7.0
        Phys_RamadanDaytime_PreIftar.maxAllowedHydrationRiskRank = 1
        Phys_RamadanDaytime_PreIftar.recommendedMaxSessionDurationMin = 40

        Phys_RamadanPostIftar_Evening = PhysiologicalTemporalContext("Phys_RamadanPostIftar_Evening")
        annotate(
            Phys_RamadanPostIftar_Evening,
            "Ramadan Post-Iftar Evening (Fed & Rehydrated)",
            "Malam Pasca-Berbuka Ramadan (Terhidrasi)",
            "Jendela malam 1-2 jam pasca berbuka dengan cairan dan karbohidrat telah dipulihkan; intensitas tinggi kembali dimungkinkan.",
        )
        Phys_RamadanPostIftar_Evening.isFastingState = False
        Phys_RamadanPostIftar_Evening.allowsFluidIntake = True
        Phys_RamadanPostIftar_Evening.fastingDurationHours = 0.0
        Phys_RamadanPostIftar_Evening.hoursUntilRehydration = 0.0
        Phys_RamadanPostIftar_Evening.recommendedMaxRPE = 8.5
        Phys_RamadanPostIftar_Evening.maxAllowedHydrationRiskRank = 3
        Phys_RamadanPostIftar_Evening.recommendedMaxSessionDurationMin = 60

        Phys_IntermittentFastingHydrated = PhysiologicalTemporalContext("Phys_IntermittentFastingHydrated")
        annotate(
            Phys_IntermittentFastingHydrated,
            "Hydrated Intermittent Fasting (16:8)",
            "Puasa Intermiten Terhidrasi (16:8)",
            "Bukti generalitas model fisiologis: puasa kalori dengan akses air/elektrolit tetap diperbolehkan.",
        )
        Phys_IntermittentFastingHydrated.isFastingState = True
        Phys_IntermittentFastingHydrated.allowsFluidIntake = True
        Phys_IntermittentFastingHydrated.fastingDurationHours = 14.0
        Phys_IntermittentFastingHydrated.hoursUntilRehydration = 0.0
        Phys_IntermittentFastingHydrated.recommendedMaxRPE = 8.0
        Phys_IntermittentFastingHydrated.maxAllowedHydrationRiskRank = 2
        Phys_IntermittentFastingHydrated.recommendedMaxSessionDurationMin = 50

        # Composite Training Contexts
        Ctx_Gym_NormalFed = TrainingContext("Ctx_Gym_NormalFed")
        annotate(Ctx_Gym_NormalFed, "Commercial Gym — Normal Fed State", "Konteks Normal: Gym Komersial & Terhidrasi", "Konteks dasar latihan kekuatan di fasilitas gym lengkap tanpa kendala puasa.")
        Ctx_Gym_NormalFed.hasSpatialContext = Env_CommercialGym
        Ctx_Gym_NormalFed.hasPhysiologicalContext = Phys_NormalFedHydrated

        Ctx_BoardingRoom_NormalFed = TrainingContext("Ctx_BoardingRoom_NormalFed")
        annotate(Ctx_BoardingRoom_NormalFed, "Boarding Room — Normal Fed State", "Konteks Kamar Kos 3x3m — Kondisi Normal", "Latihan di kamar kos dengan alat portabel minimal pada kondisi fisiologis normal terhidrasi.")
        Ctx_BoardingRoom_NormalFed.hasSpatialContext = Env_BoardingRoom_Minimal
        Ctx_BoardingRoom_NormalFed.hasPhysiologicalContext = Phys_NormalFedHydrated

        Ctx_BoardingRoom_RamadanMidday = TrainingContext("Ctx_BoardingRoom_RamadanMidday")
        annotate(Ctx_BoardingRoom_RamadanMidday, "Boarding Room (Minimal Gear) — Ramadan Midday Dry Fasting", "Konteks Ganda: Kamar Kos 3x3m & Siang Hari Ramadan", "Konteks gabungan dua tantangan utama: ruang sempit 2.5 m2 beralat minimal sekaligus puasa kering tengah hari.")
        Ctx_BoardingRoom_RamadanMidday.hasSpatialContext = Env_BoardingRoom_Minimal
        Ctx_BoardingRoom_RamadanMidday.hasPhysiologicalContext = Phys_RamadanDaytime_Midday

        Ctx_BoardingRoomBodyweight_RamadanPreIftar = TrainingContext("Ctx_BoardingRoomBodyweight_RamadanPreIftar")
        annotate(Ctx_BoardingRoomBodyweight_RamadanPreIftar, "Ultra-Compact Boarding Room (Bodyweight) — Ramadan Pre-Iftar", "Konteks Ganda: Kamar Kos Tanpa Alat & Sore Pra-Berbuka Ramadan", "Konteks gabungan ruang sangat sempit 2.0 m2 tanpa alat beban pada jendela 1 jam menjelang berbuka.")
        Ctx_BoardingRoomBodyweight_RamadanPreIftar.hasSpatialContext = Env_BoardingRoom_BodyweightOnly
        Ctx_BoardingRoomBodyweight_RamadanPreIftar.hasPhysiologicalContext = Phys_RamadanDaytime_PreIftar

        Ctx_BoardingRoom_RamadanPostIftar = TrainingContext("Ctx_BoardingRoom_RamadanPostIftar")
        annotate(Ctx_BoardingRoom_RamadanPostIftar, "Boarding Room (Minimal Gear) — Ramadan Post-Iftar", "Konteks Kamar Kos 3x3m — Malam Pasca-Berbuka Ramadan", "Konteks pembanding pada ruang kamar kos yang sama setelah praktisi berbuka dan terhidrasi kembali.")
        Ctx_BoardingRoom_RamadanPostIftar.hasSpatialContext = Env_BoardingRoom_Minimal
        Ctx_BoardingRoom_RamadanPostIftar.hasPhysiologicalContext = Phys_RamadanPostIftar_Evening

        # Contextual Adaptation Strategies (inferred onto TrainingContexts by SWRL)
        adapt_specs = [
            ("Adapt_ReduceVolume30Pct", "Reduce Total Set Volume by 25-35%", "Pengurangan Volume Set 25-35%", "Mengurangi total set per sesi sekitar 30% untuk mencegah katabolisme otot dan kelelahan berlebih saat puasa kering."),
            ("Adapt_CapRPEAt7", "Cap Subjective Intensity at RPE <= 7.0 (3-4 RIR)", "Pembatasan Intensitas Maksimal RPE <= 7.0", "Menjaga 3-4 repetisi cadangan (RIR) dan menghindari kegagalan otot (muscular failure) untuk melindungi sistem saraf dan cairan tubuh."),
            ("Adapt_ExtendRestInterval120s", "Extend Inter-Set Rest to 120-180s", "Perpanjangan Istirahat Antarset 120-180 Detik", "Memperpanjang waktu jeda antarset guna menekan peningkatan suhu inti dan laju keringat selama puasa tanpa cairan."),
            ("Adapt_AvoidHighSweatMiddayWindow", "Avoid High-Glycolytic / High-Sweat Work (>1.5h Before Rehydration)", "Hindari Latihan Pemicu Keringat Tinggi (Jeda Berbuka > 1,5 Jam)", "Pada tengah hari puasa dengan jarak rehidrasi panjang, utamakan kontraksi isometrik dan tempo terkendali berbeban termal rendah."),
            ("Adapt_PreIftarModerateWindow", "Utilize Pre-Iftar Moderate Window (<=1.5h Before Rehydration)", "Pemanfaatan Jendela Moderat Pra-Berbuka (<= 1.5 Jam)", "Menjelang berbuka, sesi 30-40 menit berintensitas moderat dapat dilakukan karena rehidrasi dan protein segera tersedia saat Iftar."),
            ("Adapt_ControlledTempoLowNoise", "Enforce Controlled Eccentric Tempo (3-1-1) & Zero-Drop Acoustic Control", "Tempo Eksentrik Terkontrol (3-1-1) & Kendali Akustik Ruang Sempit", "Menggunakan tempo terkontrol tanpa lompatan atau bantingan beban guna memaksimalkan tegangan mekanis di ruang sempit tanpa menimbulkan kebisingan."),
        ]
        for aid, en, id_, desc in adapt_specs:
            a = AdaptationStrategy(aid)
            annotate(a, en, id_, desc)

        # =====================================================================
        # 11. INJURY CONDITIONS & PRACTITIONER PERSONAS
        # =====================================================================
        Injury_KneePatellofemoralPain = InjuryCondition("Injury_KneePatellofemoralPain")
        annotate(Injury_KneePatellofemoralPain, "Patellofemoral Knee Pain", "Nyeri Lutut Patellofemoral", "Kondisi sensitivitas sendi lutut yang memerlukan penghindaran fleksi lutut berbeban tinggi.")
        Injury_KneePatellofemoralPain.affectsAnatomicalJoint.append(joints["Joint_Knee"])

        Injury_LowerBackLumbarStrain = InjuryCondition("Injury_LowerBackLumbarStrain")
        annotate(Injury_LowerBackLumbarStrain, "Lumbar Lower Back Strain", "Cedera / Ketegangan Punggung Bawah (Lumbal)", "Kondisi punggung bawah yang mengontraindikasikan pembebanan aksial/geser tinggi pada tulang belakang lumbal.")
        Injury_LowerBackLumbarStrain.affectsAnatomicalJoint.append(joints["Joint_LumbarSpine"])
        Injury_LowerBackLumbarStrain.closeMatch.append("http://purl.obolibrary.org/obo/EXMO_0000365")

        Injury_ShoulderImpingement = InjuryCondition("Injury_ShoulderImpingement")
        annotate(Injury_ShoulderImpingement, "Shoulder Impingement Syndrome", "Sindrom Jepitan Bahu (Shoulder Impingement)", "Kondisi cedera rotator cuff/bahu yang mengontraindikasikan dorongan atas kepala atau beban bahu ekstrem.")
        Injury_ShoulderImpingement.affectsAnatomicalJoint.append(joints["Joint_Shoulder"])
        Injury_ShoulderImpingement.broadMatch.append("http://purl.obolibrary.org/obo/EXMO_0000361")

        Injury_WristTendonitis = InjuryCondition("Injury_WristTendonitis")
        annotate(Injury_WristTendonitis, "Wrist Tendonitis", "Tendonitis Pergelangan Tangan", "Iritasi tendon pergelangan tangan yang membatasi pembebanan hiperekstensi pergelangan.")
        Injury_WristTendonitis.affectsAnatomicalJoint.append(joints["Joint_Wrist"])

        # Practitioners
        Practitioner_Budi_GymNormal = Practitioner("Practitioner_Budi_GymNormal")
        annotate(Practitioner_Budi_GymNormal, "Budi (Intermediate Gym Practitioner, Normal State)", "Budi — Praktisi Gym Menengah (Kondisi Normal)", "Praktisi tingkat menengah dengan tujuan hipertrofi di gym komersial pada kondisi normal tanpa cedera.")
        Practitioner_Budi_GymNormal.hasExperienceLevel = Difficulty_Intermediate
        Practitioner_Budi_GymNormal.hasTrainingGoal.append(goals["Goal_MuscleHypertrophy"])
        Practitioner_Budi_GymNormal.operatesInContext = Ctx_Gym_NormalFed

        Practitioner_Rina_GymKneeInjury = Practitioner("Practitioner_Rina_GymKneeInjury")
        annotate(Practitioner_Rina_GymKneeInjury, "Rina (Beginner Gym Practitioner with Knee Pain)", "Rina — Praktisi Pemula dengan Riwayat Nyeri Lutut", "Praktisi pemula di gym komersial dengan tujuan pemeliharaan/kekuatan yang memiliki cedera lutut patellofemoral.")
        Practitioner_Rina_GymKneeInjury.hasExperienceLevel = Difficulty_Beginner
        Practitioner_Rina_GymKneeInjury.hasTrainingGoal.append(goals["Goal_StrengthMaintenance"])
        Practitioner_Rina_GymKneeInjury.hasInjuryCondition.append(Injury_KneePatellofemoralPain)
        Practitioner_Rina_GymKneeInjury.operatesInContext = Ctx_Gym_NormalFed

        Practitioner_Andi_KosRamadanMidday = Practitioner("Practitioner_Andi_KosRamadanMidday")
        annotate(Practitioner_Andi_KosRamadanMidday, "Andi (Student in 3x3m Boarding Room, Ramadan Midday, Lumbar Strain)", "Andi — Mahasiswa Kamar Kos 3x3m, Siang Ramadan, Riwayat Nyeri Punggung", "Praktisi pemula yang berlatih di kamar kos 3x3m beralat minimal pada siang hari Ramadan dengan tujuan pemeliharaan kekuatan dan riwayat ketegangan punggung bawah.")
        Practitioner_Andi_KosRamadanMidday.hasExperienceLevel = Difficulty_Beginner
        Practitioner_Andi_KosRamadanMidday.hasTrainingGoal.append(goals["Goal_StrengthMaintenance"])
        Practitioner_Andi_KosRamadanMidday.hasInjuryCondition.append(Injury_LowerBackLumbarStrain)
        Practitioner_Andi_KosRamadanMidday.operatesInContext = Ctx_BoardingRoom_RamadanMidday

        Practitioner_Fajar_KosRamadanPreIftar = Practitioner("Practitioner_Fajar_KosRamadanPreIftar")
        annotate(Practitioner_Fajar_KosRamadanPreIftar, "Fajar (Intermediate Student, Bodyweight Kos, Ramadan Pre-Iftar)", "Fajar — Praktisi Menengah Kamar Kos Tanpa Alat, Sore Pra-Berbuka Ramadan", "Praktisi menengah di kamar kos sangat sempit tanpa alat beban yang berlatih 1 jam menjelang berbuka untuk mempertahankan hipertrofi.")
        Practitioner_Fajar_KosRamadanPreIftar.hasExperienceLevel = Difficulty_Intermediate
        Practitioner_Fajar_KosRamadanPreIftar.hasTrainingGoal.append(goals["Goal_MuscleHypertrophy"])
        Practitioner_Fajar_KosRamadanPreIftar.operatesInContext = Ctx_BoardingRoomBodyweight_RamadanPreIftar

        # =====================================================================
        # 12. SAMPLE FITT-VP PROGRAMS, SESSIONS, AND PRESCRIPTIONS
        # =====================================================================
        Program_GeneralFullBody_Normal = TrainingProgram("Program_GeneralFullBody_Normal")
        annotate(Program_GeneralFullBody_Normal, "General Full-Body Strength Program (Normal Fed)", "Program Latihan Kekuatan Full-Body Standar", "Program latihan kekuatan umum 3x/minggu berbasis prinsip progressive overload untuk kondisi normal.")
        Program_GeneralFullBody_Normal.hasWeeklyFrequency = 3

        Session_NormalGym_DayA = TrainingSession("Session_NormalGym_DayA")
        annotate(Session_NormalGym_DayA, "Normal Gym Session — Day A (Compound Focus)", "Sesi Gym Normal — Hari A", "Sesi latihan kekuatan standar 60 menit mencakup pola squat, dorongan horizontal, dan tarikan horizontal.")
        Session_NormalGym_DayA.designedForContext = Ctx_Gym_NormalFed
        Session_NormalGym_DayA.hasSessionDurationMin = 60
        Program_GeneralFullBody_Normal.hasTrainingSession.append(Session_NormalGym_DayA)

        def make_prescription(pid, label_en, label_id, ex_ind, sets, rmin, rmax, rpe, rest, tempo):
            pr = ExercisePrescription(pid)
            annotate(pr, label_en, label_id, f"Resep FITT-VP untuk {ex_ind.name}: {sets} set x {rmin}-{rmax} rep @ RPE {rpe}, istirahat {rest} dtk, tempo {tempo}.")
            pr.prescribesExerciseType = ex_ind
            pr.prescribedSets = sets
            pr.prescribedRepsMin = rmin
            pr.prescribedRepsMax = rmax
            pr.prescribedTargetRPE = float(rpe)
            pr.prescribedRestSec = rest
            pr.prescribedTempo = tempo
            return pr

        Session_NormalGym_DayA.hasPrescribedExercise = [
            make_prescription("Rx_Normal_Squat", "Prescription: Barbell Back Squat (4x6-8)", "Resep: Barbell Back Squat", exercises["Ex_BarbellBackSquat"], 4, 6, 8, 8.0, 150, "2-0-1-0"),
            make_prescription("Rx_Normal_Bench", "Prescription: Barbell Bench Press (4x6-8)", "Resep: Barbell Bench Press", exercises["Ex_BarbellBenchPress"], 4, 6, 8, 8.0, 150, "2-1-1-0"),
            make_prescription("Rx_Normal_Row", "Prescription: Barbell Bent-Over Row (3x8-10)", "Resep: Barbell Bent-Over Row", exercises["Ex_BarbellBentOverRow"], 3, 8, 10, 7.5, 120, "2-0-1-1"),
        ]

        Program_KosRamadan_Maintenance = TrainingProgram("Program_KosRamadan_Maintenance")
        annotate(Program_KosRamadan_Maintenance, "Constrained-Space Ramadan Maintenance Program", "Program Pemeliharaan Kekuatan Ruang Sempit & Puasa Ramadan", "Program latihan adaptif 3x/minggu bervolume rendah (-30% set) dan tempo terkontrol untuk kamar kos saat siang Ramadan.")
        Program_KosRamadan_Maintenance.hasWeeklyFrequency = 3

        Session_KosRamadan_MiddayA = TrainingSession("Session_KosRamadan_MiddayA")
        annotate(Session_KosRamadan_MiddayA, "Boarding Room Ramadan Midday Maintenance Session", "Sesi Pemeliharaan Kamar Kos — Siang Ramadan", "Sesi 30 menit hening tanpa benturan dengan batas RPE <= 6.5 dan istirahat 120 detik.")
        Session_KosRamadan_MiddayA.designedForContext = Ctx_BoardingRoom_RamadanMidday
        Session_KosRamadan_MiddayA.hasSessionDurationMin = 30
        Program_KosRamadan_Maintenance.hasTrainingSession.append(Session_KosRamadan_MiddayA)

        Session_KosRamadan_MiddayA.hasPrescribedExercise = [
            make_prescription("Rx_KosRamadan_FloorPress", "Prescription: Dumbbell Floor Press (2x8-10)", "Resep: Dumbbell Floor Press", exercises["Ex_DumbbellFloorPress"], 2, 8, 10, 6.5, 120, "3-1-1-0"),
            make_prescription("Rx_KosRamadan_BandRow", "Prescription: Resistance Band Seated Row (2x10-12)", "Resep: Resistance Band Seated Row", exercises["Ex_ResistanceBandSeatedRow"], 2, 10, 12, 6.0, 120, "3-1-1-1"),
            make_prescription("Rx_KosRamadan_GluteBridge", "Prescription: Glute Bridge (2x12-15)", "Resep: Glute Bridge", exercises["Ex_GluteBridge"], 2, 12, 15, 5.5, 120, "3-1-1-1"),
            make_prescription("Rx_KosRamadan_DeadBug", "Prescription: Dead Bug Isometric Hold (2x30s)", "Resep: Dead Bug Isometric Hold", exercises["Ex_DeadBugCoreHold"], 2, 1, 1, 5.5, 90, "isometric-30s"),
        ]

        # =====================================================================
        # 13. CLASS & PROPERTY ANNOTATIONS + EXTERNAL SKOS ALIGNMENTS
        #     (Ensures zero OOPS! P08 missing-annotation pitfalls)
        # =====================================================================
        class_meta = [
            (ExerciseType, "Exercise Type", "Tipe Latihan", "Templat generik gerakan latihan fisik sebelum diresepkan menjadi kemunculan sesi (selaras LiFT:ExerciseType).", ["https://purl.archive.org/domain/lift/ExerciseType", "http://purl.obolibrary.org/obo/EXMO_0000017"]),
            (StrengthExercise, "Strength Exercise", "Latihan Kekuatan", "Kelas terdefinisi (defined class) untuk tipe latihan yang bertujuan meningkatkan kekuatan otot, hipertrofi, atau kepadatan tulang (selaras PACO:Strength_exercise & EXMO).", ["http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Strength_exercise", "http://purl.obolibrary.org/obo/EXMO_0000396", "http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C154219"]),
            (BodyweightStrengthExercise, "Bodyweight Strength Exercise", "Latihan Kekuatan Berat Badan", "Kelas terdefinisi bagi latihan kekuatan yang tidak memerlukan alat eksternal.", ["http://purl.obolibrary.org/obo/EXMO_0000207"]),
            (WeightedStrengthExercise, "Equipment-Assisted Strength Exercise", "Latihan Kekuatan Menggunakan Alat", "Kelas terdefinisi bagi latihan kekuatan yang memerlukan peralatan eksternal.", []),
            (CompoundStrengthExercise, "Compound Strength Exercise", "Latihan Kekuatan Kompon (Multi-Sendi)", "Kelas terdefinisi bagi latihan kekuatan yang melibatkan dua atau lebih sendi utama.", []),
            (IsolationStrengthExercise, "Isolation Strength Exercise", "Latihan Kekuatan Isolasi (Sendi Tunggal)", "Kelas terdefinisi bagi latihan kekuatan yang memfokuskan kerja pada satu sendi utama.", []),
            (IsotonicStrengthExercise, "Isotonic Strength Exercise", "Latihan Kekuatan Isotonik", "Kelas terdefinisi bagi latihan kekuatan berkontraksi dinamis (konsentrik/eksentrik).", ["http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#Isotonic_Exercise"]),
            (IsometricStrengthExercise, "Isometric Strength Exercise", "Latihan Kekuatan Isometrik", "Kelas terdefinisi bagi latihan kekuatan berkontraksi statis tanpa perpindahan sendi.", ["http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#Isometric_Exercise"]),
            (CompactSpaceExercise, "Compact Space Exercise", "Latihan Layak Ruang Terbatas", "Kelas terdefinisi OWL 2 DL untuk latihan kekuatan dengan luas lantai <= 2.5 m2, plafon <= 2.2 m, serta benturan dan kebisingan rendah.", []),
            (HighImpactOrNoisyExercise, "High-Impact or Noisy Exercise", "Latihan Berbenturan atau Bising Tinggi", "Kelas terdefinisi untuk latihan berbenturan lantai atau kebisingan tinggi yang tidak sesuai pada hunian padat.", []),
            (FastingFriendlyExercise, "Fasting-Friendly Exercise", "Latihan Ramah Puasa Kering", "Kelas terdefinisi OWL 2 DL untuk latihan kekuatan dengan RPE <= 7.0, risiko dehidrasi rendah, dan beban metabolik rendah-sedang.", []),
            (HighHydrationRiskExercise, "High Hydration-Risk Exercise", "Latihan Berisiko Dehidrasi Tinggi", "Kelas terdefinisi bagi latihan berbeban glikolitik atau risiko dehidrasi tinggi.", []),
            (MultiConstraintSafeExercise, "Multi-Constraint Safe Exercise", "Latihan Aman Multi-Kendala (Ruang Sempit & Puasa Kering)", "Irisan kelas terdefinisi CompactSpaceExercise dan FastingFriendlyExercise.", []),
            (AnatomicalStructure, "Anatomical Structure", "Struktur Anatomi", "Entitas sistem muskuloskeletal yang terlibat atau terdampak oleh latihan kekuatan.", ["http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#Musculoskeletal_System_Part"]),
            (BodyRegion, "Body Region", "Regio Tubuh", "Pembagian wilayah anatomi tubuh (tubuh atas, tubuh bawah, inti).", ["https://purl.archive.org/domain/lift/BodyPart"]),
            (MuscleGroup, "Muscle or Muscle Group", "Otot atau Kelompok Otot", "Unit otot rangka yang berperan sebagai agonist, synergist, atau antagonist.", ["https://purl.archive.org/domain/lift/MuscleOrMuscleGroup", "http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#Muscle"]),
            (AnatomicalJoint, "Anatomical Joint", "Sendi Anatomi", "Persendian yang menjadi titik evaluasi beban biomekanis dan kontraindikasi cedera.", []),
            (ExerciseEquipment, "Exercise Equipment", "Peralatan Latihan", "Peralatan fisik atau kategori ketiadaan alat yang digunakan untuk latihan kekuatan.", ["https://purl.archive.org/domain/lift/Equipment", "http://purl.obolibrary.org/obo/EXMO_0000013", "http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Exercise_equipment"]),
            (NoEquipment, "No Equipment", "Tanpa Alat", "Kategori latihan tanpa ketergantungan peralatan eksternal.", []),
            (PortableEquipment, "Portable Equipment", "Peralatan Portabel", "Peralatan berjejak kecil yang mudah disimpan dan digunakan di ruang domestik terbatas.", ["http://www.semanticweb.org/ontologies/2013/2/OPE.owl#PersonalGearEquipment"]),
            (BodyweightSupportGear, "Bodyweight Support Gear", "Perlengkapan Bantu Berat Badan", "Alat bantu ringan seperti matras, tepi elevasi, atau palang pintu.", []),
            (ElasticResistanceEquipment, "Elastic Resistance Equipment", "Peralatan Resistensi Elastis", "Pita atau tabung elastis hening tanpa beban gravitasi berisik.", ["http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Elastic_band"]),
            (CompactFreeWeight, "Compact Free Weight", "Beban Bebas Kompak", "Beban bebas berjejak ringkas seperti adjustable dumbbell dan kettlebell.", ["http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Free_weights"]),
            (HeavyOrStationaryEquipment, "Heavy or Stationary Equipment", "Peralatan Berat atau Stasioner", "Peralatan berjejak luas atau bertumpuk beban khas pusat kebugaran.", ["http://www.semanticweb.org/ontologies/2013/2/OPE.owl#StationaryMachineEquipment"]),
            (BarbellSystemEquipment, "Barbell & Rack Equipment", "Sistem Barbel dan Rak", "Peralatan barbel standar dan bangku beban.", []),
            (StationaryMachineEquipment, "Stationary Machine Equipment", "Mesin Latihan Stasioner", "Mesin beban terpandu permanen.", ["http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Weight_machine"]),
            (BiomechanicalAttribute, "Biomechanical & Qualitative Attribute", "Atribut Biomekanika & Kualitatif", "Skema nilai terkendali yang mengkualifikasi gerakan, intensitas, dan tujuan latihan.", ["http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Modifier"]),
            (MovementPattern, "Movement Pattern", "Pola Gerak Fundamental", "Klasifikasi kinematik pola gerak latihan kekuatan.", ["https://purl.archive.org/domain/lift/MovementPattern"]),
            (MuscleActionType, "Muscle Action Type", "Tipe Kontraksi Otot", "Jenis mekanisme kontraksi otot (isotonik, isometrik, isokinetik).", ["https://purl.archive.org/domain/lift/MuscleAction"]),
            (MovementComplexity, "Movement Complexity", "Kompleksitas Sendi Gerakan", "Pembedaan antara gerakan multi-sendi (compound) dan sendi tunggal (isolation).", ["https://purl.archive.org/domain/lift/ExerciseMovement"]),
            (ExerciseModality, "Exercise Modality", "Modalitas Latihan", "Kategori sumber resistensi utama suatu gerakan.", ["https://purl.archive.org/domain/lift/Modality"]),
            (DifficultyLevel, "Difficulty / Experience Level", "Tingkat Kesulitan / Pengalaman", "Skala ordinal kemahiran teknis gerakan dan praktisi.", ["https://purl.archive.org/domain/lift/Difficulty"]),
            (SeverityOrIntensityLevel, "Severity or Intensity Level", "Tingkat Intensitas / Risiko Ordinal", "Skala ordinal 3 tingkat (Low=1, Moderate=2, High=3) untuk kebisingan, benturan, metabolisme, dan risiko hidrasi.", ["http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Intensity"]),
            (TrainingGoal, "Training Goal", "Tujuan Latihan", "Sasaran adaptasi fisiologis utama yang dikejar praktisi.", []),
            (HealthOutcome, "Health Outcome", "Luaran Kesehatan & Kebugaran", "Efek fisiologis positif yang diharapkan dari aktivitas latihan.", ["http://www.semanticweb.org/ontologies/2013/2/OPE.owl#HealthOutcome", "http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Exercise_effect"]),
            (StrengthTrainingOutcome, "Strength Training Outcome", "Luaran Latihan Kekuatan", "Luaran spesifik berupa peningkatan kekuatan otot, hipertrofi, stabilitas inti, atau kepadatan tulang.", ["http://www.semanticweb.org/ontologies/2013/2/OPE.owl#StrengthFitnessHealthOutcome"]),
            (TrainingContextEntity, "Training Context Entity", "Entitas Konteks Latihan", "Lapisan abstraksi umum yang memisahkan kondisi lingkungan dan fisiologis dari definisi inti latihan.", []),
            (SpatialEnvironmentContext, "Spatial Environment Context", "Konteks Lingkungan Spasial", "Representasi umum ruang fisik latihan mencakup luas efektif, plafon, akustik, benturan, dan alat tersedia.", ["http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Location"]),
            (IndoorEnvironment, "Indoor Environment", "Lingkungan Dalam Ruangan", "Lingkungan latihan tertutup beratap dengan batasan dimensi ruang.", ["http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Indoor"]),
            (ConstrainedIndoorEnvironment, "Constrained Indoor Environment", "Lingkungan Dalam Ruangan Terbatas", "Kelas terdefinisi bagi ruang dalam ruangan dengan luas lantai efektif <= 6.0 m2 (mencakup kamar kos dan kamar hotel).", ["http://purl.obolibrary.org/obo/EXMO_0000091"]),
            (SpaciousIndoorEnvironment, "Spacious Indoor Environment", "Lingkungan Dalam Ruangan Luas", "Kelas terdefinisi bagi ruang dalam ruangan dengan luas lantai efektif > 6.0 m2.", []),
            (OutdoorEnvironment, "Outdoor Environment", "Lingkungan Luar Ruangan", "Lingkungan latihan di area terbuka.", ["http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17#Outdoor"]),
            (PhysiologicalTemporalContext, "Physiological-Temporal Context", "Konteks Fisiologis-Temporal", "Representasi umum status metabolik, hidrasi, dan jendela waktu praktisi saat berlatih.", []),
            (FedPhysiologicalContext, "Fed Physiological Context", "Konteks Fisiologis Tidak Berpuasa (Fed)", "Kelas terdefinisi untuk kondisi tidak berpuasa.", []),
            (FastingPhysiologicalContext, "Fasting Physiological Context", "Konteks Fisiologis Berpuasa", "Kelas terdefinisi untuk kondisi berpuasa kalori.", []),
            (DryFastingDaytimeContext, "Dry Fasting Daytime Context", "Konteks Puasa Kering Siang Hari", "Kelas terdefinisi bagi kondisi puasa tanpa akses asupan cairan (mencakup puasa siang hari bulan Ramadan).", []),
            (HydratedFastingContext, "Hydrated Fasting Context", "Konteks Puasa Terhidrasi", "Kelas terdefinisi bagi puasa kalori yang tetap memperbolehkan asupan cairan.", []),
            (TrainingContext, "Composite Training Context", "Konteks Latihan Gabungan", "Situasi latihan menyeluruh yang menggabungkan konteks spasial dan konteks fisiologis-temporal.", []),
            (HighSpatialConstraintContext, "High Spatial-Constraint Context", "Konteks Berkendala Spasial Tinggi", "Kelas terdefinisi bagi konteks latihan yang terjadi pada ruang dalam ruangan terbatas.", []),
            (HighPhysiologicalConstraintContext, "High Physiological-Constraint Context", "Konteks Berkendala Fisiologis Tinggi", "Kelas terdefinisi bagi konteks latihan yang terjadi pada kondisi puasa kering.", []),
            (DualConstraintTrainingContext, "Dual-Constraint Training Context", "Konteks Berkendala Ganda (Spasial & Puasa Kering)", "Irisan kelas terdefinisi bagi konteks yang sekaligus memiliki keterbatasan ruang dan puasa kering.", []),
            (AdaptationStrategy, "FITT-VP Adaptation Strategy", "Strategi Adaptasi FITT-VP", "Modifikasi terstruktur terhadap volume, intensitas, istirahat, atau tempo akibat kendala konteks.", []),
            (PractitionerEntity, "Practitioner Entity", "Entitas Praktisi & Keselamatan", "Representasi pengguna latihan kekuatan beserta kondisi cedera muskuloskeletalnya.", []),
            (Practitioner, "Strength Training Practitioner", "Praktisi Latihan Kekuatan", "Individu yang menjalankan latihan kekuatan dengan profil pengalaman, tujuan, cedera, dan konteks aktif.", []),
            (InjuryCondition, "Musculoskeletal Injury Condition", "Kondisi Cedera Muskuloskeletal", "Kondisi cedera atau sensitivitas sendi yang memengaruhi keamanan pemilihan gerakan.", ["http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#Injury"]),
            (TrainingProgramEntity, "Training Program & Prescription Entity", "Entitas Program & Peresepan Latihan", "Struktur pemrograman FITT-VP terpadu untuk keterpakaian sistem rekomendasi.", ["https://purl.archive.org/domain/lift/Program", "http://purl.obolibrary.org/obo/EXMO_0000015"]),
            (TrainingProgram, "Training Program", "Program Latihan", "Rencana latihan kekuatan terstruktur dalam rentang mingguan.", ["https://purl.archive.org/domain/lift/Program", "http://purl.obolibrary.org/obo/EXMO_0000379"]),
            (TrainingSession, "Training Session", "Sesi Latihan", "Satu satuan pelaksanaan latihan dalam program yang dirancang untuk konteks tertentu.", ["https://purl.archive.org/domain/lift/Session"]),
            (ExercisePrescription, "Exercise Prescription", "Peresepan Latihan (FITT-VP)", "Spesifikasi operasional satu gerakan dalam sesi mencakup set, repetisi, RPE, istirahat, dan tempo.", ["http://purl.obolibrary.org/obo/EXMO_0000015"]),
        ]
        for cls, en, id_, desc, matches in class_meta:
            annotate(cls, en, id_, desc)
            for m_iri in matches:
                if m_iri.startswith("https://purl.archive.org/domain/lift/"):
                    # [PATCH v1.1] LiFT publishes no namespace/IRIs (slides + NKOS 2022 abstract only)
                    cls.source.append(f"Diadaptasi dari kelas LiFT '{m_iri.rsplit('/', 1)[-1]}' (Coladangelo, 2022); LiFT tidak menerbitkan IRI")
                elif m_iri in ("http://purl.obolibrary.org/obo/EXMO_0000091",):
                    cls.relatedMatch.append(m_iri)  # EXMO 'home exercise' is an exercise type, not an environment
                else:
                    cls.closeMatch.append(m_iri)

        # Annotate all Object and Data Properties (zero OOPS! P08 on properties!)
        prop_meta = [
            (targetsMuscle, "targets muscle", "menargetkan otot", "Relasi umum antara latihan dan kelompok otot yang dilibatkan."),
            (targetsPrimaryMuscle, "targets primary muscle (agonist)", "menargetkan otot primer (agonist)", "Relasi ke kelompok otot penggerak utama suatu gerakan."),
            (targetsSynergistMuscle, "targets synergist muscle", "menargetkan otot sinergis", "Relasi ke kelompok otot pembantu gerak."),
            (targetsAntagonistMuscle, "targets antagonist muscle", "menargetkan otot antagonis", "Relasi ke kelompok otot penyeimbang berlawanan."),
            (isTargetedByExercise, "is targeted by exercise", "ditargetkan oleh latihan", "Relasi invers dari targetsMuscle."),
            (isPartOfBodyRegion, "is part of body region", "merupakan bagian dari regio tubuh", "Relasi mereologis otot terhadap regio anatomi tubuh."),
            (hasMuscleMember, "has muscle member", "memiliki anggota otot", "Relasi invers dari isPartOfBodyRegion."),
            (targetsBodyRegion, "targets body region", "menargetkan regio tubuh", "Relasi deduktif (property chain) dari latihan menuju regio anatomi tubuh."),
            (placesHighStressOnJoint, "places high stress on joint", "memberi beban tinggi pada sendi", "Menandai sendi yang menerima gaya tekan/geser signifikan saat gerakan dilakukan."),
            (isStressedByExercise, "is stressed by exercise", "dibebani oleh latihan", "Relasi invers dari placesHighStressOnJoint."),
            (hasMovementPattern, "has movement pattern", "memiliki pola gerak", "Menghubungkan latihan dengan pola gerak biomekanis fundamentalnya."),
            (hasMuscleAction, "has muscle action", "memiliki tipe kontraksi otot", "Menghubungkan latihan dengan mekanisme kontraksi (isotonik/isometrik/isokinetik)."),
            (hasMovementComplexity, "has movement complexity", "memiliki kompleksitas gerak", "Menghubungkan latihan dengan kompleksitas sendi (multi-sendi vs sendi tunggal)."),
            (hasModality, "has modality", "memiliki modalitas latihan", "Menghubungkan latihan dengan kategori sumber resistensi."),
            (hasDifficultyLevel, "has difficulty level", "memiliki tingkat kesulitan", "Menghubungkan latihan dengan tingkat kesulitan teknis minimal."),
            (hasImpactLevel, "has impact level", "memiliki tingkat benturan lantai", "Menilai intensitas gaya benturan gerakan terhadap lantai."),
            (hasNoiseLevel, "has noise level", "memiliki tingkat kebisingan", "Menilai potensi kebisingan gerakan pada hunian dalam ruangan."),
            (hasMetabolicDemand, "has metabolic demand", "memiliki tuntutan metabolik", "Menilai kebutuhan energi glikolitik dan laju metabolik sistemik."),
            (hasHydrationRisk, "has hydration risk", "memiliki risiko dehidrasi", "Menilai potensi kehilangan cairan melalui keringat dan beban termal."),
            (requiresPrimaryEquipment, "requires primary equipment", "memerlukan peralatan utama", "Menghubungkan latihan dengan peralatan utamanya (atau Equip_None)."),
            (isPrimaryEquipmentFor, "is primary equipment for", "merupakan peralatan utama bagi", "Relasi invers dari requiresPrimaryEquipment."),
            (supportsTrainingGoal, "supports training goal", "mendukung tujuan latihan", "Menghubungkan latihan dengan tujuan adaptasi yang didukung."),
            (hasIntendedOutcome, "has intended outcome", "memiliki luaran yang dituju", "Menghubungkan latihan dengan luaran kebugaran/kesehatan utamanya."),
            (hasAvailableEquipment, "has available equipment", "memiliki peralatan tersedia", "Daftar peralatan fisik yang tersedia pada suatu lingkungan latihan."),
            (hasSpatialContext, "has spatial context", "memiliki konteks spasial", "Menghubungkan konteks latihan gabungan dengan lingkungan fisiknya."),
            (hasPhysiologicalContext, "has physiological context", "memiliki konteks fisiologis", "Menghubungkan konteks latihan gabungan dengan status fisiologis-temporalnya."),
            (recommendsAdaptation, "recommends adaptation", "merekomendasikan strategi adaptasi", "Strategi adaptasi FITT-VP yang diinferensikan untuk konteks tertentu."),
            (satisfiesSpatialDimensionsOf, "satisfies spatial dimensions of", "memenuhi dimensi spasial dari", "Dinferensikan via SWRL R1 bila luas lantai & tinggi plafon memenuhi."),
            (satisfiesEquipmentOf, "satisfies equipment of", "memenuhi ketersediaan alat dari", "Dinferensikan via SWRL R2/R3 bila alat tersedia atau tanpa alat."),
            (satisfiesAcousticImpactOf, "satisfies acoustic and impact bounds of", "memenuhi batas akustik & benturan dari", "Dinferensikan via SWRL R4 bila kebisingan dan benturan dalam batas ruang."),
            (isSpatiallyCompatibleWith, "is spatially compatible with", "kompatibel secara spasial dengan", "Dinferensikan via SWRL R5 bila dimensi, alat, dan akustik/benturan terpenuhi."),
            (isSpatiallyIncompatibleWith, "is spatially incompatible with", "tidak kompatibel secara spasial dengan", "Dinferensikan via SWRL R6a-R6d bila luas lantai, tinggi plafon, kebisingan, atau benturan melampaui batas ruang. Ketiadaan alat TIDAK diinferensikan (butuh negasi); ditangani konsumen secara closed-world."),
            (isPhysiologicallyCompatibleWith, "is physiologically compatible with", "kompatibel secara fisiologis dengan", "Dinferensikan via SWRL R7 bila RPE dan risiko hidrasi berada dalam ambang konteks."),
            (isPhysiologicallyContraindicatedIn, "is physiologically contraindicated in", "dikontraindikasikan secara fisiologis pada", "Dinferensikan via SWRL R8a (risiko hidrasi) atau R8b (RPE bawaan) yang melampaui batas konteks puasa kering."),
            (isSuitableForContext, "is suitable for context", "layak untuk konteks", "Dinferensikan via SWRL R9 bila latihan kompatibel secara spasial sekaligus fisiologis."),
            (hasSuitableExercise, "has suitable exercise", "memiliki latihan yang layak", "Relasi invers dari isSuitableForContext."),
            (hasContextualSubstitute, "has contextual substitute", "memiliki substitusi kontekstual", "Dinferensikan via SWRL R11 menghubungkan latihan tak kompatibel ke pengganti aman berpola gerak & otot primer sama."),
            (isContextualSubstituteFor, "is contextual substitute for", "merupakan substitusi kontekstual bagi", "Relasi invers dari hasContextualSubstitute."),
            (hasExperienceLevel, "has experience level", "memiliki tingkat pengalaman", "Tingkat kemahiran latihan kekuatan praktisi."),
            (hasTrainingGoal, "has training goal", "memiliki tujuan latihan", "Sasaran latihan yang ingin dicapai praktisi."),
            (hasInjuryCondition, "has injury condition", "memiliki kondisi cedera", "Riwayat cedera muskuloskeletal aktif milik praktisi."),
            (affectsAnatomicalJoint, "affects anatomical joint", "memengaruhi sendi anatomi", "Menghubungkan kondisi cedera dengan sendi yang terdampak."),
            (operatesInContext, "operates in context", "berlatih pada konteks", "Konteks latihan gabungan tempat praktisi berada."),
            (isSkillAppropriateFor, "is skill-appropriate for", "sesuai tingkat kemahiran bagi", "Dinferensikan via SWRL R12 bila tingkat pengalaman praktisi >= tingkat kesulitan latihan."),
            (isContraindicatedForPractitioner, "is contraindicated for practitioner", "dikontraindikasikan bagi praktisi", "Dinferensikan via Property Chain & SWRL R13 bila latihan membebani sendi yang cedera."),
            (hasContraindicatedExercise, "has contraindicated exercise", "memiliki latihan terkontraindikasi", "Relasi invers dari isContraindicatedForPractitioner."),
            (isCandidateExerciseFor, "is candidate exercise for", "merupakan latihan kandidat bagi", "Dinferensikan via SWRL R14 (tujuan, kemahiran, konteks). PERHATIAN: belum menyaring kontraindikasi cedera; konsumen wajib menyaring hasContraindicatedExercise (SWRL DL-safe tidak mendukung negasi)."),
            (hasCandidateExercise, "has candidate exercise", "memiliki latihan kandidat", "Relasi invers dari isCandidateExerciseFor."),
            (hasTrainingSession, "has training session", "memiliki sesi latihan", "Menghubungkan program latihan dengan sesi-sesinya."),
            (isSessionOfProgram, "is session of program", "merupakan sesi dari program", "Relasi invers dari hasTrainingSession."),
            (hasPrescribedExercise, "has prescribed exercise", "memiliki resep gerakan", "Menghubungkan sesi latihan dengan daftar peresepan FITT-VP."),
            (prescribesExerciseType, "prescribes exercise type", "meresepkan tipe latihan", "Menghubungkan resep FITT-VP dengan tipe gerakan yang dijalankan."),
            (designedForContext, "designed for context", "dirancang untuk konteks", "Menghubungkan sesi latihan dengan konteks targetnya."),
            (sessionContainsExerciseType, "session contains exercise type", "sesi memuat tipe latihan", "Relasi deduktif (property chain) dari sesi menuju tipe gerakan."),
            # Datatype properties
            (requiredFloorAreaSqm, "required floor area (m2)", "kebutuhan luas lantai (m2)", "Luas lantai bebas minimum dalam meter persegi untuk melaksanakan gerakan dengan aman."),
            (requiredCeilingClearanceM, "required ceiling clearance (m)", "kebutuhan tinggi plafon (m)", "Tinggi ruang vertikal minimum dalam meter untuk gerakan."),
            (defaultRPE, "default RPE (1-10)", "RPE bawaan (1-10)", "Estimasi Rating of Perceived Exertion standar gerakan pada skala Borg CR-10."),
            (requiresNoExternalEquipment, "requires no external equipment", "tanpa peralatan eksternal", "Bernilai true bila gerakan murni berat badan tanpa peralatan eksternal."),
            (usableFloorAreaSqm, "usable floor area (m2)", "luas lantai efektif (m2)", "Luas lantai kosong bebas furnitur yang dapat dipakai berlatih dalam m2."),
            (ceilingHeightM, "ceiling height (m)", "tinggi langit-langit (m)", "Ketinggian plafon ruangan dalam meter."),
            (maxAllowedNoiseRank, "max allowed noise rank", "batas peringkat kebisingan", "Batas maksimum peringkat kebisingan ruang (1=Low, 2=Moderate, 3=High)."),
            (maxAllowedImpactRank, "max allowed impact rank", "batas peringkat benturan", "Batas maksimum peringkat benturan lantai ruang (1=Low, 2=Moderate, 3=High)."),
            (isFastingState, "is fasting state", "status berpuasa", "Bernilai true jika praktisi sedang dalam fase puasa kalori."),
            (allowsFluidIntake, "allows fluid intake", "memperbolehkan asupan cairan", "Bernilai false pada puasa kering seperti siang hari bulan Ramadan."),
            (fastingDurationHours, "fasting duration (hours)", "durasi puasa berjalan (jam)", "Lama jam puasa yang telah dijalani pada saat sesi latihan dimulai."),
            (hoursUntilRehydration, "hours until rehydration", "sisa jam menuju rehidrasi", "Sisa waktu dalam jam hingga praktisi dapat minum/berbuka kembali."),
            (recommendedMaxRPE, "recommended max RPE", "batas maksimal RPE anjuran", "Ambang batas intensitas RPE aman untuk konteks fisiologis tersebut."),
            (maxAllowedHydrationRiskRank, "max allowed hydration risk rank", "batas peringkat risiko dehidrasi", "Batas maksimum risiko dehidrasi yang diizinkan (1=Low, 2=Moderate, 3=High)."),
            (recommendedMaxSessionDurationMin, "recommended max session duration (min)", "durasi sesi maksimal anjuran (menit)", "Batas durasi sesi latihan aman dalam menit."),
            (hasSeverityRank, "has severity rank", "memiliki peringkat ordinal", "Nilai numerik ordinal (1-3) bagi tingkat keparahan/intensitas untuk perbandingan SWRL."),
            (hasLevelRank, "has level rank", "memiliki peringkat tingkat kesulitan", "Nilai numerik ordinal (1=Beginner, 2=Intermediate, 3=Advanced)."),
            (prescribedSets, "prescribed sets", "jumlah set diresepkan", "Jumlah set latihan yang diresepkan dalam sesi."),
            (prescribedRepsMin, "prescribed min repetitions", "batas bawah repetisi", "Jumlah repetisi minimum per set."),
            (prescribedRepsMax, "prescribed max repetitions", "batas atas repetisi", "Jumlah repetisi maksimum per set."),
            (prescribedTargetRPE, "prescribed target RPE", "target RPE diresepkan", "Target intensitas RPE untuk resep gerakan."),
            (prescribedRestSec, "prescribed rest interval (sec)", "interval istirahat (detik)", "Durasi jeda istirahat antarset dalam detik."),
            (prescribedTempo, "prescribed tempo", "tempo gerakan diresepkan", "Notasi tempo eksentrik-jeda-konsentrik-jeda (mis. 3-1-1-0)."),
            (hasSessionDurationMin, "session duration (min)", "durasi sesi (menit)", "Total perkiraan durasi satu sesi latihan dalam menit."),
            (hasWeeklyFrequency, "weekly frequency", "frekuensi mingguan", "Jumlah sesi latihan per minggu dalam program."),
        ]
        for prop, en, id_, desc in prop_meta:
            annotate(prop, en, id_, desc)

        # =====================================================================
        # 14. EXPLICIT AllDifferent AXIOMS (Overcoming lack of UNA in OWL)
        # =====================================================================
        AllDifferent(list(exercises.values()))
        AllDifferent(list(muscles.values()))
        AllDifferent(list(joints.values()))
        AllDifferent(list(patterns.values()))
        AllDifferent(list(goals.values()))
        AllDifferent([Region_UpperBody, Region_LowerBody, Region_Core])
        AllDifferent([Level_Low, Level_Moderate, Level_High])
        AllDifferent([Difficulty_Beginner, Difficulty_Intermediate, Difficulty_Advanced])
        AllDifferent([MuscleAction_Isotonic, MuscleAction_Isometric, MuscleAction_Isokinetic])
        AllDifferent([Complexity_MultiJoint, Complexity_SingleJoint])
        AllDifferent([
            Modality_Bodyweight, Modality_ResistanceBand, Modality_FreeWeight,
            Modality_Machine, Modality_Plyometric,
        ])
        AllDifferent([
            Equip_None, Equip_ExerciseMat, Equip_SturdyChairOrBedEdge,
            Equip_DoorframePullUpBar, Equip_ResistanceBand, Equip_AdjustableDumbbell,
            Equip_Kettlebell, Equip_BarbellAndRack, Equip_FlatWeightBench,
            Equip_PlyometricBox, Equip_CableMachine, Equip_LegPressMachine,
        ])
        AllDifferent([
            Injury_KneePatellofemoralPain, Injury_LowerBackLumbarStrain,
            Injury_ShoulderImpingement, Injury_WristTendonitis,
        ])
        AllDifferent([
            Env_CommercialGym, Env_HomeGymGarage, Env_BoardingRoom_Minimal,
            Env_BoardingRoom_BodyweightOnly, Env_HotelRoom_Travel, Env_OutdoorCalisthenicsPark,
        ])
        AllDifferent([
            Phys_NormalFedHydrated, Phys_RamadanDaytime_Midday, Phys_RamadanDaytime_PreIftar,
            Phys_RamadanPostIftar_Evening, Phys_IntermittentFastingHydrated,
        ])
        AllDifferent([
            Ctx_Gym_NormalFed, Ctx_BoardingRoom_NormalFed, Ctx_BoardingRoom_RamadanMidday,
            Ctx_BoardingRoomBodyweight_RamadanPreIftar, Ctx_BoardingRoom_RamadanPostIftar,
        ])
        AllDifferent([
            Practitioner_Budi_GymNormal, Practitioner_Rina_GymKneeInjury,
            Practitioner_Andi_KosRamadanMidday, Practitioner_Fajar_KosRamadanPreIftar,
        ])

    return world, onto


def export_ontology(world: World, onto, owl_path: Path, ttl_path: Path) -> None:
    """Serialize ontology cleanly to both RDF/XML (.owl) and Turtle (.ttl)."""
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    onto.save(file=str(owl_path), format="rdfxml")

    # Re-parse with rdflib to bind clean prefixes and produce crisp RDF/XML & Turtle
    g = Graph()
    g.parse(str(owl_path), format="xml")
    bind_standard_prefixes(g)

    # Ensure owl:versionIRI is explicitly present on ontology node
    onto_ref = URIRef(ONTO_IRI)
    # Owlready2 saves owl:Ontology with BASE_IRI without trailing # or with it; normalize versionIRI
    for s in list(g.subjects(RDF.type, OWL.Ontology)):
        g.add((s, OWL.versionIRI, URIRef(VERSION_IRI)))
    normalize_graph(g)  # [PATCH v1.1]

    g.serialize(destination=str(owl_path), format="pretty-xml")
    g.serialize(destination=str(ttl_path), format="turtle")


def main() -> None:
    world, onto = build_core_ontology()
    owl_out = ARTIFACTS_DIR / "stco.owl"
    ttl_out = ARTIFACTS_DIR / "stco.ttl"
    export_ontology(world, onto, owl_out, ttl_out)
    print(f"[OK] Core OWL 2 DL ontology built:")
    print(f"     RDF/XML -> {owl_out}")
    print(f"     Turtle  -> {ttl_out}")
    print(
        f"     Classes={len(list(onto.classes()))}, "
        f"ObjProps={len(list(onto.object_properties()))}, "
        f"DataProps={len(list(onto.data_properties()))}, "
        f"Individuals={len(list(onto.individuals()))}"
    )


if __name__ == "__main__":
    main()
