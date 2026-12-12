"""A13: ABox coverage for CQs and for a recommender. Usage: python a13_coverage.py <stco-inferred.ttl>"""
import os
import sys
from collections import Counter, defaultdict
from rdflib import Graph, RDF, Namespace
S = Namespace("https://purl.org/stco/ontology#")
g = Graph().parse(sys.argv[1]); L = lambda u: str(u).split("#")[-1]
EX = sorted(set(g.subjects(RDF.type, S.StrengthExercise)), key=L)
pat = Counter(L(g.value(e, S.hasMovementPattern)) for e in EX)
lvl = Counter(L(g.value(e, S.hasDifficultyLevel)) for e in EX)
eq = Counter(L(g.value(e, S.requiresPrimaryEquipment)) for e in EX)
prim = Counter(L(m) for e in EX for m in g.objects(e, S.targetsPrimaryMuscle))
muscles = sorted(L(m) for m in g.subjects(RDF.type, S.MuscleGroup))
equips = sorted(L(q) for q in g.subjects(RDF.type, S.ExerciseEquipment))
print("exercises:", len(EX)); print("by pattern:", dict(pat)); print("by level:", dict(lvl)); print("by equipment:", dict(eq))
print("muscles never PRIMARY target:", [m for m in muscles if m not in prim])
print("equipment never required by any exercise:", [q for q in equips if q not in eq])
goal = Counter(L(gl) for e in EX for gl in g.objects(e, S.supportsTrainingGoal)); print("by goal:", dict(goal))
# per spatial env: compatible exercises per pattern
for env in ["Env_BoardingRoom_Minimal", "Env_BoardingRoom_BodyweightOnly", "Env_HotelRoom_Travel"]:
    comp = [e for e in EX if (e, S.isSpatiallyCompatibleWith, S[env]) in g]
    c = Counter(L(g.value(e, S.hasMovementPattern)) for e in comp)
    missing = [p for p in pat if p not in c]
    print(f"{env}: compatible={len(comp)} patterns_missing={missing}")
for ctx in ["Ctx_BoardingRoom_RamadanMidday", "Ctx_BoardingRoomBodyweight_RamadanPreIftar"]:
    s = [e for e in EX if (e, S.isSuitableForContext, S[ctx]) in g]
    c = Counter(L(g.value(e, S.hasMovementPattern)) for e in s)
    print(f"{ctx}: suitable={len(s)} by pattern={dict(c)}")
inj = Counter(L(j) for e in EX for j in g.objects(e, S.placesHighStressOnJoint)); print("joint stress coverage:", dict(inj))
print("exercises with NO joint stress listed:", sum(1 for e in EX if not list(g.objects(e, S.placesHighStressOnJoint))))
