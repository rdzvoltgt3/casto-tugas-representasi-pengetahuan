"""A1: consistency checks on the SUBMITTED artifact files (not an in-memory rebuild).
Usage: python a1_reasoners.py <artifacts_dir>
"""
import os
import sys, time, json
from pathlib import Path
from owlready2 import World, sync_reasoner_hermit, sync_reasoner_pellet, OwlReadyInconsistentOntologyError

art = Path(sys.argv[1])
out = {}

def run(fname, reasoner):
    w = World()
    onto = w.get_ontology(str((art / fname).resolve())).load()
    t0 = time.perf_counter()
    ok, err = True, None
    try:
        if reasoner == "hermit":
            sync_reasoner_hermit(w, infer_property_values=True)
        else:
            sync_reasoner_pellet(w, infer_property_values=True, infer_data_property_values=True)
    except OwlReadyInconsistentOntologyError as e:
        ok, err = False, str(e)[:300]
    dt = time.perf_counter() - t0
    unsat = [c.name for c in w.inconsistent_classes()]
    ns = onto.get_namespace("https://purl.org/stco/ontology#")
    real = {}
    for cname in ["StrengthExercise","BodyweightStrengthExercise","WeightedStrengthExercise","CompoundStrengthExercise",
                  "IsolationStrengthExercise","IsotonicStrengthExercise","IsometricStrengthExercise","CompactSpaceExercise",
                  "HighImpactOrNoisyExercise","FastingFriendlyExercise","HighHydrationRiskExercise","MultiConstraintSafeExercise",
                  "ConstrainedIndoorEnvironment","SpaciousIndoorEnvironment","FedPhysiologicalContext","FastingPhysiologicalContext",
                  "DryFastingDaytimeContext","HydratedFastingContext","HighSpatialConstraintContext",
                  "HighPhysiologicalConstraintContext","DualConstraintTrainingContext"]:
        c = ns[cname]
        real[cname] = sorted(i.name for i in c.instances()) if c is not None else None
    n_rules = len(list(onto.rules())) if hasattr(onto, "rules") else None
    return dict(file=fname, reasoner=reasoner, consistent=ok and not unsat, error=err,
                unsatisfiable=unsat, seconds=round(dt, 2), swrl_rules_loaded=n_rules,
                realization_counts={k: (len(v) if v is not None else None) for k, v in real.items()},
                realizations=real)

out["hermit_core"] = run("stco.owl", "hermit")
out["pellet_rules"] = run("stco-with-rules.owl", "pellet")
json.dump(out, open(os.environ.get("OUT_DIR", ".") + "/out_a1.json", "w"), indent=1)
for k, v in out.items():
    print(k, {x: v[x] for x in ["file","consistent","unsatisfiable","seconds","swrl_rules_loaded"]})
    print("  counts:", v["realization_counts"])
