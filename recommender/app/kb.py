"""Knowledge base loader: reads the Pellet-materialised STCO graph (stco-inferred.ttl) with rdflib.
Nothing about exercises, equipment, muscles, contexts or thresholds is hard-coded in the engine:
everything comes from the ontology individuals loaded here."""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import SKOS

S = Namespace("https://purl.org/stco/ontology#")
SCHEMA = Namespace("https://schema.org/")


def local(u) -> str:
    return str(u).split("#")[-1]


@dataclass
class Exercise:
    id: str
    label_id: str
    label_en: str
    description: str
    pattern: str
    action: str
    complexity: str
    modality: str
    equipment: str
    no_equipment: bool
    difficulty: str
    difficulty_rank: int
    floor_m2: float
    ceiling_m: float
    noise: int
    impact: int
    metabolic: int
    hydration: int
    rpe: float
    primary: list[str]
    synergist: list[str]
    stress_joints: list[str]
    goals: list[str]
    regions: list[str]
    classes: list[str]

    @property
    def isometric(self) -> bool:
        return self.action == "MuscleAction_Isometric"


@dataclass
class Vocab:
    id: str
    label_id: str
    label_en: str
    description: str = ""
    extra: dict = field(default_factory=dict)


@dataclass
class KB:
    graph: Graph
    exercises: dict[str, Exercise]
    equipment: dict[str, Vocab]
    muscles: dict[str, Vocab]
    regions: dict[str, Vocab]
    patterns: dict[str, Vocab]
    goals: dict[str, Vocab]
    levels: dict[str, Vocab]          # extra: rank
    injuries: dict[str, Vocab]        # extra: joints
    joints: dict[str, Vocab]
    adaptations: dict[str, Vocab]
    envs: dict[str, Vocab]            # extra: area, ceiling, noise, impact, equipment, indoor
    phys: dict[str, Vocab]            # extra: fasting, fluid, hours, max_rpe, max_hyd, max_min, fast_hours
    contexts: dict[str, Vocab]        # extra: env, phys
    practitioners: dict[str, Vocab]   # extra: level, goals, injuries, ctx
    triples: int

    def label(self, iri_local: str, lang: str = "id") -> str:
        for table in (self.exercises, self.equipment, self.muscles, self.regions, self.patterns, self.goals,
                      self.levels, self.injuries, self.joints, self.adaptations, self.envs, self.phys):
            if iri_local in table:
                obj = table[iri_local]
                return obj.label_id if lang == "id" else obj.label_en
        return iri_local


def _lbl(g: Graph, s, lang: str) -> str:
    for o in g.objects(s, RDFS.label):
        if isinstance(o, Literal) and o.language == lang:
            return str(o)
    return local(s)


def _desc(g: Graph, s) -> str:
    for o in g.objects(s, SCHEMA.description):
        return str(o)
    return ""


def _one(g: Graph, s, p):
    return g.value(s, S[p])


def _num(g: Graph, s, p):
    v = _one(g, s, p)
    return None if v is None else float(v)


def _bool(g: Graph, s, p):
    v = _one(g, s, p)
    return None if v is None else str(v).lower() == "true"


def _vocab(g: Graph, cls: str, **extra_fn) -> dict[str, Vocab]:
    out = {}
    for s in sorted(set(g.subjects(RDF.type, S[cls])), key=local):
        v = Vocab(local(s), _lbl(g, s, "id"), _lbl(g, s, "en"), _desc(g, s))
        for k, fn in extra_fn.items():
            v.extra[k] = fn(s)
        out[v.id] = v
    return out


def load_kb(path: Path) -> KB:
    g = Graph()
    g.parse(str(path), format="turtle")
    rank = {local(l): int(_one(g, l, "hasSeverityRank")) for l in g.subjects(RDF.type, S.SeverityOrIntensityLevel)}
    levels = _vocab(g, "DifficultyLevel", rank=lambda s: int(_one(g, s, "hasLevelRank")))
    exercises: dict[str, Exercise] = {}
    for e in sorted(set(g.subjects(RDF.type, S.StrengthExercise)), key=local):
        diff = local(_one(g, e, "hasDifficultyLevel"))
        exercises[local(e)] = Exercise(
            id=local(e), label_id=_lbl(g, e, "id"), label_en=_lbl(g, e, "en"), description=_desc(g, e),
            pattern=local(_one(g, e, "hasMovementPattern")), action=local(_one(g, e, "hasMuscleAction")),
            complexity=local(_one(g, e, "hasMovementComplexity")), modality=local(_one(g, e, "hasModality")),
            equipment=local(_one(g, e, "requiresPrimaryEquipment")), no_equipment=bool(_bool(g, e, "requiresNoExternalEquipment")),
            difficulty=diff, difficulty_rank=levels[diff].extra["rank"],
            floor_m2=_num(g, e, "requiredFloorAreaSqm"), ceiling_m=_num(g, e, "requiredCeilingClearanceM"),
            noise=rank[local(_one(g, e, "hasNoiseLevel"))], impact=rank[local(_one(g, e, "hasImpactLevel"))],
            metabolic=rank[local(_one(g, e, "hasMetabolicDemand"))], hydration=rank[local(_one(g, e, "hasHydrationRisk"))],
            rpe=_num(g, e, "defaultRPE"),
            primary=sorted(local(m) for m in g.objects(e, S.targetsPrimaryMuscle)),
            synergist=sorted(local(m) for m in g.objects(e, S.targetsSynergistMuscle)),
            stress_joints=sorted(local(j) for j in g.objects(e, S.placesHighStressOnJoint)),
            goals=sorted(local(x) for x in g.objects(e, S.supportsTrainingGoal)),
            regions=sorted(local(r) for r in g.objects(e, S.targetsBodyRegion)),
            classes=sorted(local(c) for c in g.objects(e, RDF.type) if str(c).startswith(str(S))),
        )
    equipment = _vocab(g, "ExerciseEquipment",
                       alt=lambda s: [str(o) for o in g.objects(s, SKOS.altLabel)],
                       kind=lambda s: sorted(local(c) for c in g.objects(s, RDF.type) if str(c).startswith(str(S))))
    envs = _vocab(g, "SpatialEnvironmentContext",
                  area=lambda s: _num(g, s, "usableFloorAreaSqm"), ceiling=lambda s: _num(g, s, "ceilingHeightM"),
                  noise=lambda s: int(_one(g, s, "maxAllowedNoiseRank")), impact=lambda s: int(_one(g, s, "maxAllowedImpactRank")),
                  equipment=lambda s: sorted(local(q) for q in g.objects(s, S.hasAvailableEquipment)),
                  indoor=lambda s: (s, RDF.type, S.IndoorEnvironment) in g)
    phys = _vocab(g, "PhysiologicalTemporalContext",
                  fasting=lambda s: _bool(g, s, "isFastingState"), fluid=lambda s: _bool(g, s, "allowsFluidIntake"),
                  hours=lambda s: _num(g, s, "hoursUntilRehydration"), fast_hours=lambda s: _num(g, s, "fastingDurationHours"),
                  max_rpe=lambda s: _num(g, s, "recommendedMaxRPE"), max_hyd=lambda s: int(_one(g, s, "maxAllowedHydrationRiskRank")),
                  max_min=lambda s: int(_one(g, s, "recommendedMaxSessionDurationMin")))
    contexts = _vocab(g, "TrainingContext", env=lambda s: local(_one(g, s, "hasSpatialContext")),
                      phys=lambda s: local(_one(g, s, "hasPhysiologicalContext")))
    practitioners = _vocab(g, "Practitioner", level=lambda s: local(_one(g, s, "hasExperienceLevel")),
                           goals=lambda s: sorted(local(x) for x in g.objects(s, S.hasTrainingGoal)),
                           injuries=lambda s: sorted(local(x) for x in g.objects(s, S.hasInjuryCondition)),
                           ctx=lambda s: local(_one(g, s, "operatesInContext")))
    return KB(
        graph=g, exercises=exercises, equipment=equipment,
        muscles=_vocab(g, "MuscleGroup", region=lambda s: local(_one(g, s, "isPartOfBodyRegion"))),
        regions=_vocab(g, "BodyRegion"), patterns=_vocab(g, "MovementPattern"), goals=_vocab(g, "TrainingGoal"),
        levels=levels,
        injuries=_vocab(g, "InjuryCondition", joints=lambda s: sorted(local(j) for j in g.objects(s, S.affectsAnatomicalJoint))),
        joints=_vocab(g, "AnatomicalJoint"), adaptations=_vocab(g, "AdaptationStrategy"),
        envs=envs, phys=phys, contexts=contexts, practitioners=practitioners, triples=len(g),
    )


@lru_cache(maxsize=4)
def get_kb(path: str) -> KB:
    return load_kb(Path(path))
