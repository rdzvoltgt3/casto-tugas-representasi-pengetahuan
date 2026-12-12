"""A2: negative (injected-contradiction) tests on the SUBMITTED stco.owl, each in a fresh World, HermiT.
Also writes mutated files to /tmp/neg_*.owl so they can be re-checked with ROBOT/Protégé.
Usage: python a2_negative.py <stco.owl>"""
import os
import sys, json
from pathlib import Path
from owlready2 import World, sync_reasoner_hermit, OwlReadyInconsistentOntologyError
src = str(Path(sys.argv[1]).resolve())
def case(cid, desc, mutate, expect_inconsistent=True):
    w = World(); o = w.get_ontology(src).load(); ns = o.get_namespace("https://purl.org/stco/ontology#")
    with o: mutate(ns, o)
    o.save(file=f"/tmp/neg_{cid}.owl", format="rdfxml")
    caught = False
    try:
        sync_reasoner_hermit(w, infer_property_values=False)
        caught = bool(list(w.inconsistent_classes()))
    except OwlReadyInconsistentOntologyError:
        caught = True
    ok = caught == expect_inconsistent
    print(f"{cid}: expected={'INCONSISTENT' if expect_inconsistent else 'CONSISTENT'} got={'INCONSISTENT' if caught else 'CONSISTENT'} -> {'PASS' if ok else 'FAIL'} | {desc}")
    return dict(id=cid, desc=desc, expected_inconsistent=expect_inconsistent, detected=caught, pass_=ok)
R = []
R.append(case("CTRL", "kontrol positif: tanpa mutasi", lambda n, o: None, expect_inconsistent=False))
R.append(case("NEG01", "ExerciseType sekaligus MuscleGroup (AllDisjoint modul)", lambda n, o: n.ExerciseType("Bad1").is_a.append(n.MuscleGroup)))
R.append(case("NEG02", "Indoor sekaligus Outdoor", lambda n, o: n.IndoorEnvironment("Bad2").is_a.append(n.OutdoorEnvironment)))
R.append(case("NEG03", "BarbellBackSquat (6.5 m2) dipaksa CompactSpaceExercise (<=2.5)", lambda n, o: n.Ex_BarbellBackSquat.is_a.append(n.CompactSpaceExercise)))
R.append(case("NEG04", "PushUp diberi pola gerak kedua (Functional + AllDifferent)", lambda n, o: o._add_obj_triple_spo(n.Ex_StandardPushUp.storid, n.hasMovementPattern.storid, n.Pattern_HipHinge.storid)))
R.append(case("NEG05", "Kondisi normal (minum boleh) dipaksa DryFastingDaytimeContext", lambda n, o: n.Phys_NormalFedHydrated.is_a.append(n.DryFastingDaytimeContext)))
# additional independent cases
R.append(case("NEG06", "Kamar kos 2.5 m2 dipaksa SpaciousIndoorEnvironment (>6.0)", lambda n, o: n.Env_BoardingRoom_Minimal.is_a.append(n.SpaciousIndoorEnvironment)))
R.append(case("NEG07", "Praktisi diberi 2 tingkat pengalaman (Functional + AllDifferent)", lambda n, o: o._add_obj_triple_spo(n.Practitioner_Andi_KosRamadanMidday.storid, n.hasExperienceLevel.storid, n.Difficulty_Advanced.storid)))
R.append(case("NEG08", "Latihan isolasi dipaksa Compound (disjoint Compound/Isolation)", lambda n, o: n.Ex_DumbbellHammerCurl.is_a.append(n.CompoundStrengthExercise)))
R.append(case("NEG09", "Burpee (impact High) dipaksa MultiConstraintSafeExercise", lambda n, o: n.Ex_HighIntensityBurpee.is_a.append(n.MultiConstraintSafeExercise)))
R.append(case("NEG10", "Konteks diberi 2 lingkungan spasial berbeda (Functional + AllDifferent)", lambda n, o: o._add_obj_triple_spo(n.Ctx_Gym_NormalFed.storid, n.hasSpatialContext.storid, n.Env_HotelRoom_Travel.storid)))
# a case the axioms do NOT catch (documents a limitation; expected CONSISTENT)
R.append(case("LIM01", "RPE bawaan 15 pada skala 1-10 (tidak ada facet range di OWL) -> tidak terdeteksi OWL, hanya SHACL", lambda n, o: setattr(n.Ex_GluteBridge, "defaultRPE", 15.0), expect_inconsistent=False))
json.dump(R, open(os.environ.get("OUT_DIR", ".") + "/out_a2.json", "w"), indent=1)
print("ALL PASS:", all(r["pass_"] for r in R))
