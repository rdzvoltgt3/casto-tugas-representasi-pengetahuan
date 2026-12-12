"""A5: Independent answer key. Re-implements the ontology semantics (defined classes, property chains,
SWRL R1-R14) in plain Python over the ASSERTED ABox (stco.ttl), then (1) compares every derived relation
with the Pellet-materialised graph (stco-inferred.ttl) and (2) runs every CQ .rq file on the inferred
graph and compares its answer set with the independently derived expected set.
Usage: python a5_answer_key.py <artifacts_dir> <sparql_dir>
"""
import os
import sys, json
from pathlib import Path
from collections import defaultdict
from rdflib import Graph, Namespace, RDF, RDFS, Literal
art, sq = Path(sys.argv[1]), Path(sys.argv[2])
V11 = len(sys.argv) > 3 and sys.argv[3] == "--v11"  # patched semantics: R6c, R6d, R8b, R10d>1.5
S = Namespace("https://purl.org/stco/ontology#")
raw = Graph().parse(art / "stco.ttl")
inf = Graph().parse(art / "stco-inferred.ttl")
L = lambda u: str(u).split("#")[-1]
def objs(s, p): return [o for o in raw.objects(s, S[p])]
def one(s, p):
    v = objs(s, p); return v[0] if v else None
def num(s, p):
    v = one(s, p); return float(v) if v is not None else None
def boolv(s, p):
    v = one(s, p); return None if v is None else (str(v).lower() == "true")
def inds(cls): return set(raw.subjects(RDF.type, S[cls]))
rank = {L(l): int(one(l, "hasSeverityRank")) for l in inds("SeverityOrIntensityLevel")}
lvl = {L(l): int(one(l, "hasLevelRank")) for l in inds("DifficultyLevel")}
outcome_strength = {L(o) for o in inds("StrengthTrainingOutcome")}
EX = sorted(inds("ExerciseType"), key=L)
ex = {}
for e in EX:
    d = dict(
        floor=num(e,"requiredFloorAreaSqm"), ceil=num(e,"requiredCeilingClearanceM"), rpe=num(e,"defaultRPE"),
        noeq=boolv(e,"requiresNoExternalEquipment"), eq=L(one(e,"requiresPrimaryEquipment")),
        noise=rank[L(one(e,"hasNoiseLevel"))], impact=rank[L(one(e,"hasImpactLevel"))],
        metab=rank[L(one(e,"hasMetabolicDemand"))], hyd=rank[L(one(e,"hasHydrationRisk"))],
        pattern=L(one(e,"hasMovementPattern")), action=L(one(e,"hasMuscleAction")), comp=L(one(e,"hasMovementComplexity")),
        diff=lvl[L(one(e,"hasDifficultyLevel"))], prim={L(m) for m in objs(e,"targetsPrimaryMuscle")},
        stress={L(j) for j in objs(e,"placesHighStressOnJoint")}, goals={L(g) for g in objs(e,"supportsTrainingGoal")},
        outcomes={L(o) for o in objs(e,"hasIntendedOutcome")})
    ex[L(e)] = d
# ---- defined classes (independent re-statement of the equivalentClass axioms)
cls = defaultdict(set)
for n, d in ex.items():
    if not (d["outcomes"] & outcome_strength): continue
    cls["StrengthExercise"].add(n)
    cls["BodyweightStrengthExercise" if d["noeq"] else "WeightedStrengthExercise"].add(n)
    if d["comp"] == "Complexity_MultiJoint": cls["CompoundStrengthExercise"].add(n)
    if d["comp"] == "Complexity_SingleJoint": cls["IsolationStrengthExercise"].add(n)
    if d["action"] == "MuscleAction_Isotonic": cls["IsotonicStrengthExercise"].add(n)
    if d["action"] == "MuscleAction_Isometric": cls["IsometricStrengthExercise"].add(n)
    compact = d["floor"] <= 2.5 and d["ceil"] <= 2.2 and d["impact"] == 1 and d["noise"] == 1
    fast = d["hyd"] == 1 and d["rpe"] <= 7.0 and d["metab"] in (1, 2)
    if compact: cls["CompactSpaceExercise"].add(n)
    if d["impact"] == 3 or d["noise"] == 3: cls["HighImpactOrNoisyExercise"].add(n)
    if fast: cls["FastingFriendlyExercise"].add(n)
    if d["hyd"] == 3 or d["metab"] == 3: cls["HighHydrationRiskExercise"].add(n)
    if compact and fast: cls["MultiConstraintSafeExercise"].add(n)
SE = cls["StrengthExercise"]
ENV = {}
for e in inds("SpatialEnvironmentContext") | inds("IndoorEnvironment") | inds("OutdoorEnvironment"):
    ENV[L(e)] = dict(area=num(e,"usableFloorAreaSqm"), ceil=num(e,"ceilingHeightM"), noise=int(one(e,"maxAllowedNoiseRank")),
                     impact=int(one(e,"maxAllowedImpactRank")), equip={L(q) for q in objs(e,"hasAvailableEquipment")},
                     indoor=(e, RDF.type, S.IndoorEnvironment) in raw)
PHY = {}
for p in inds("PhysiologicalTemporalContext"):
    PHY[L(p)] = dict(fast=boolv(p,"isFastingState"), fluid=boolv(p,"allowsFluidIntake"), hrs=num(p,"hoursUntilRehydration"),
                     maxrpe=num(p,"recommendedMaxRPE"), maxhyd=int(one(p,"maxAllowedHydrationRiskRank")))
CTX = {L(c): dict(env=L(one(c,"hasSpatialContext")), phys=L(one(c,"hasPhysiologicalContext"))) for c in inds("TrainingContext")}
PR = {}
for p in inds("Practitioner"):
    PR[L(p)] = dict(lvl=lvl[L(one(p,"hasExperienceLevel"))], goals={L(g) for g in objs(p,"hasTrainingGoal")},
                    ctx=L(one(p,"operatesInContext")), joints={L(j) for i in objs(p,"hasInjuryCondition") for j in objs(i,"affectsAnatomicalJoint")})
for c in ["ConstrainedIndoorEnvironment","SpaciousIndoorEnvironment"]:
    pass
for n, v in ENV.items():
    if v["indoor"]: cls["ConstrainedIndoorEnvironment" if v["area"] <= 6.0 else "SpaciousIndoorEnvironment"].add(n)
for n, v in PHY.items():
    cls["FastingPhysiologicalContext" if v["fast"] else "FedPhysiologicalContext"].add(n)
    if v["fast"] and v["fluid"] is False: cls["DryFastingDaytimeContext"].add(n)
    if v["fast"] and v["fluid"] is True: cls["HydratedFastingContext"].add(n)
for n, v in CTX.items():
    hs = v["env"] in cls["ConstrainedIndoorEnvironment"]; hp = v["phys"] in cls["DryFastingDaytimeContext"]
    if hs: cls["HighSpatialConstraintContext"].add(n)
    if hp: cls["HighPhysiologicalConstraintContext"].add(n)
    if hs and hp: cls["DualConstraintTrainingContext"].add(n)
# ---- rules
R = defaultdict(set)
for e in SE:
    d = ex[e]
    for en, v in ENV.items():
        if d["floor"] <= v["area"] and d["ceil"] <= v["ceil"]: R["satisfiesSpatialDimensionsOf"].add((e, en))
        if d["noeq"] or d["eq"] in v["equip"]: R["satisfiesEquipmentOf"].add((e, en))
        if d["noise"] <= v["noise"] and d["impact"] <= v["impact"]: R["satisfiesAcousticImpactOf"].add((e, en))
        if d["floor"] > v["area"] or d["impact"] > v["impact"] or (V11 and (d["ceil"] > v["ceil"] or d["noise"] > v["noise"])): R["isSpatiallyIncompatibleWith"].add((e, en))
    for pn, v in PHY.items():
        if d["rpe"] <= v["maxrpe"] and d["hyd"] <= v["maxhyd"]: R["isPhysiologicallyCompatibleWith"].add((e, pn))
        if v["fast"] and v["fluid"] is False and (d["hyd"] > v["maxhyd"] or (V11 and d["rpe"] > v["maxrpe"])): R["isPhysiologicallyContraindicatedIn"].add((e, pn))
R["isSpatiallyCompatibleWith"] = R["satisfiesSpatialDimensionsOf"] & R["satisfiesEquipmentOf"] & R["satisfiesAcousticImpactOf"]
for cn, c in CTX.items():
    for e in SE:
        if (e, c["env"]) in R["isSpatiallyCompatibleWith"] and (e, c["phys"]) in R["isPhysiologicallyCompatibleWith"]:
            R["isSuitableForContext"].add((e, cn))
    p = PHY[c["phys"]]
    if p["fast"] and p["fluid"] is False:
        for a in ["Adapt_ReduceVolume30Pct","Adapt_CapRPEAt7","Adapt_ExtendRestInterval120s"]: R["recommendsAdaptation"].add((cn, a))
        if p["hrs"] > (1.5 if V11 else 3.0): R["recommendsAdaptation"].add((cn, "Adapt_AvoidHighSweatMiddayWindow"))
        if p["hrs"] <= 1.5: R["recommendsAdaptation"].add((cn, "Adapt_PreIftarModerateWindow"))
    if ENV[c["env"]]["indoor"] and ENV[c["env"]]["area"] <= 6.0: R["recommendsAdaptation"].add((cn, "Adapt_ControlledTempoLowNoise"))
for cn, c in CTX.items():
    for e1 in SE:
        if (e1, c["env"]) not in R["isSpatiallyIncompatibleWith"]: continue
        for e2 in SE:
            if (e2, cn) in R["isSuitableForContext"] and ex[e1]["pattern"] == ex[e2]["pattern"] and ex[e1]["prim"] & ex[e2]["prim"]:
                R["hasContextualSubstitute"].add((e1, e2))
for pn, p in PR.items():
    for e in SE:
        if p["lvl"] >= ex[e]["diff"]: R["isSkillAppropriateFor"].add((e, pn))
        if p["joints"] & ex[e]["stress"]: R["isContraindicatedForPractitioner"].add((e, pn))
        if (p["goals"] & ex[e]["goals"]) and (e, p["ctx"]) in R["isSuitableForContext"] and (e, pn) in R["isSkillAppropriateFor"]:
            R["isCandidateExerciseFor"].add((e, pn))
# property chains (over ALL ExerciseType individuals, as in OWL)
region = {L(m): L(one(m, "isPartOfBodyRegion")) for m in inds("MuscleGroup")}
for n, d in ex.items():
    for m in d["prim"]: R["targetsBodyRegion"].add((n, region[m]))
for pn, p in PR.items():
    for n, d in ex.items():
        if p["joints"] & d["stress"]: R["hasContraindicatedExercise_chain"].add((pn, n))
# ---- (1) compare with Pellet materialisation
report = {"class_diff": {}, "relation_diff": {}}
for c, members in cls.items():
    got = {L(s) for s in inf.subjects(RDF.type, S[c])}
    report["class_diff"][c] = dict(expected=len(members), pellet=len(got), missing=sorted(members - got), extra=sorted(got - members))
for rel, pairs in R.items():
    if rel.endswith("_chain"):
        got = {(L(s), L(o)) for s, o in inf.subject_objects(S.hasContraindicatedExercise)}
    else:
        got = {(L(s), L(o)) for s, o in inf.subject_objects(S[rel])}
    report["relation_diff"][rel] = dict(expected=len(pairs), pellet=len(got), missing=sorted(pairs - got)[:20], extra=sorted(got - pairs)[:20])
ok = all(not v["missing"] and not v["extra"] for v in list(report["class_diff"].values()) + list(report["relation_diff"].values()))
print("PELLET vs INDEPENDENT KEY identical:", ok)
for k, v in report["relation_diff"].items():
    flag = "" if not v["missing"] and not v["extra"] else "  <-- DIFF"
    print(f"  {k:40s} key={v['expected']:4d} pellet={v['pellet']:4d}{flag}")
for k, v in report["class_diff"].items():
    if v["missing"] or v["extra"]: print("  CLASS DIFF", k, v)
# ---- gaps (neither compatible nor incompatible etc.)
gaps = {}
gaps["spatial_undecided"] = sorted((e, en) for e in SE for en in ENV if (e, en) not in R["isSpatiallyCompatibleWith"] and (e, en) not in R["isSpatiallyIncompatibleWith"])
gaps["phys_undecided"] = sorted((e, pn) for e in SE for pn in PHY if (e, pn) not in R["isPhysiologicallyCompatibleWith"] and (e, pn) not in R["isPhysiologicallyContraindicatedIn"])
gaps["candidate_but_contraindicated"] = sorted(set(R["isCandidateExerciseFor"]) & set(R["isContraindicatedForPractitioner"]))
gaps["fastingfriendly_but_not_phys_compatible_midday"] = sorted(e for e in cls["FastingFriendlyExercise"] if (e, "Phys_RamadanDaytime_Midday") not in R["isPhysiologicallyCompatibleWith"])
gaps["context_hours_window_unhandled_(1.5,3]"] = [p for p, v in PHY.items() if v["fast"] and v["fluid"] is False and 1.5 < v["hrs"] <= 3.0]
gaps["weighted_but_bodyweight_modality"] = sorted(n for n in cls["WeightedStrengthExercise"] if ex[n]["eq"] in ("Equip_SturdyChairOrBedEdge","Equip_DoorframePullUpBar"))
gaps["noise_only_violations_not_flagged"] = sorted((e, en) for e in SE for en, v in ENV.items() if ex[e]["noise"] > v["noise"] and ex[e]["impact"] <= v["impact"] and ex[e]["floor"] <= v["area"])
gaps["ceiling_only_violations_not_flagged"] = sorted((e, en) for e in SE for en, v in ENV.items() if ex[e]["ceil"] > v["ceil"] and ex[e]["floor"] <= v["area"] and ex[e]["impact"] <= v["impact"])
gaps["equipment_only_violations_not_flagged"] = sorted((e, en) for e in SE for en, v in ENV.items() if not (ex[e]["noeq"] or ex[e]["eq"] in v["equip"]) and ex[e]["floor"] <= v["area"] and ex[e]["impact"] <= v["impact"])
print("\nGAPS:")
for k, v in gaps.items(): print(f"  {k}: {len(v)}", v[:12])
report["gaps"] = gaps
# ---- (2) CQ answer comparison
def lab(n):
    for o in raw.objects(S[n], RDFS.label):
        if o.language == "en": return str(o)
def q(fname):
    return list(inf.query((sq / fname).read_text()))
cq = {}
def cmp(cqid, got, exp):
    got, exp = set(got), set(exp)
    cq[cqid] = dict(expected=len(exp), sparql=len(got), missing=sorted(map(str, exp - got))[:15], extra=sorted(map(str, got - exp))[:15], match=(got == exp))
EXL = {n: lab(n) for n in ex}
cmp("CQ01", [str(r[0]) for r in q("cq01.rq")], [EXL[n] for n in SE if "Muscle_PectoralisMajor" in ex[n]["prim"]])
cmp("CQ02", [(str(r[0]), str(r[1])) for r in q("cq02.rq")],
    [("Compound (Multi-Joint)", EXL[n]) for n in cls["CompoundStrengthExercise"]] + [("Isolation (Single-Joint)", EXL[n]) for n in cls["IsolationStrengthExercise"]] + [("Isometric Contraction", EXL[n]) for n in cls["IsometricStrengthExercise"]])
cmp("CQ03", [(str(r[0]), str(r[1])) for r in q("cq03.rq")], [(lab(rg), EXL[n]) for (n, rg) in R["targetsBodyRegion"] if n in SE])
cmp("CQ04", [str(r[4]) for r in q("cq04.rq")], [EXL[L(o)] for rx in inds("ExercisePrescription") for o in raw.objects(rx, S.prescribesExerciseType)])
cmp("CQ05", [(str(r[0]), int(r[2])) for r in q("cq05.rq")], [(lab(p), sum(1 for e in SE if (e, p) in R["isSkillAppropriateFor"])) for p in PR])
cmp("CQ06", [(str(r[0]), str(r[3])) for r in q("cq06.rq")], [(lab(p), EXL[e]) for (e, p) in R["isContraindicatedForPractitioner"]])
rina = "Practitioner_Rina_GymKneeInjury"; andi = "Practitioner_Andi_KosRamadanMidday"
cmp("CQ07", [str(r[0]) for r in q("cq07.rq")], [EXL[e] for (e, p) in R["isCandidateExerciseFor"] if p == rina and (e, p) not in R["isContraindicatedForPractitioner"]])
cmp("CQ08", [str(r[0]) for r in q("cq08.rq")], [EXL[n] for n in cls["CompactSpaceExercise"]])
cmp("CQ09", [(str(r[0]), str(r[1])) for r in q("cq09.rq")], [(lab(en), EXL[e]) for (e, en) in R["isSpatiallyCompatibleWith"] if en in ("Env_BoardingRoom_Minimal","Env_BoardingRoom_BodyweightOnly")])
cmp("CQ10", [(str(r[0]), str(r[2])) for r in q("cq10.rq")], [(EXL[a], EXL[b]) for (a, b) in R["hasContextualSubstitute"] if (a, "Env_BoardingRoom_Minimal") in R["isSpatiallyIncompatibleWith"] and (b, "Ctx_BoardingRoom_RamadanMidday") in R["isSuitableForContext"]])
cmp("CQ11", [str(r[0]) for r in q("cq11.rq")], [EXL[e] for (e, en) in R["isSpatiallyIncompatibleWith"] if en == "Env_BoardingRoom_Minimal"])
cmp("CQ12", [str(r[0]) for r in q("cq12.rq")], [EXL[e] for e in cls["FastingFriendlyExercise"] if (e, "Phys_RamadanDaytime_Midday") in R["isPhysiologicallyCompatibleWith"]])
cmp("CQ13", [str(r[0]) for r in q("cq13.rq")], [EXL[e] for (e, p) in R["isPhysiologicallyContraindicatedIn"] if p == "Phys_RamadanDaytime_Midday"])
cmp("CQ14", [(str(r[0]), str(r[2])) for r in q("cq14.rq")], [(lab(c), lab(a)) for (c, a) in R["recommendsAdaptation"] if c in ("Ctx_BoardingRoom_RamadanMidday","Ctx_BoardingRoomBodyweight_RamadanPreIftar")])
cmp("CQ15", [(str(r[0]), int(r[2])) for r in q("cq15.rq")], [(lab(c), sum(1 for (e, cc) in R["isSuitableForContext"] if cc == c)) for c in ("Ctx_BoardingRoom_RamadanMidday","Ctx_BoardingRoom_RamadanPostIftar")])
cmp("CQ16", [str(r[0]) for r in q("cq16.rq")], [EXL[e] for e in cls["MultiConstraintSafeExercise"] if (e, "Ctx_BoardingRoom_RamadanMidday") in R["isSuitableForContext"]])
cmp("CQ17", [str(r[0]) for r in q("cq17.rq")], [EXL[e] for (e, p) in R["isCandidateExerciseFor"] if p == andi and (e, p) not in R["isContraindicatedForPractitioner"]])
print("\nCQ COMPARISON (SPARQL on stco-inferred.ttl vs independent key):")
for k, v in cq.items(): print(f"  {k}: match={v['match']} key={v['expected']} sparql={v['sparql']} missing={v['missing']} extra={v['extra']}")
report["cq"] = cq
# details for later use
report["details"] = {
  "CQ15_midday": sorted(EXL[e] for (e, c) in R["isSuitableForContext"] if c == "Ctx_BoardingRoom_RamadanMidday"),
  "CQ15_postiftar": sorted(EXL[e] for (e, c) in R["isSuitableForContext"] if c == "Ctx_BoardingRoom_RamadanPostIftar"),
  "CQ17_andi": sorted(EXL[e] for (e, p) in R["isCandidateExerciseFor"] if p == andi and (e, p) not in R["isContraindicatedForPractitioner"]),
  "candidates_per_practitioner": {p: sorted(e for (e, pp) in R["isCandidateExerciseFor"] if pp == p) for p in PR},
  "substitutes": sorted(R["hasContextualSubstitute"]),
}
json.dump(report, open(os.environ.get("OUT_DIR", ".") + "/out_a5" + ("_v11" if V11 else "") + ".json", "w"), indent=1, default=list)
