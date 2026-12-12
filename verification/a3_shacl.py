"""A3: SHACL validation on raw vs inferred graphs + focus-node counting + negative tests.
Usage: python a3_shacl.py <artifacts_dir> <shapes.ttl>
"""
import os
import sys, json
from pathlib import Path
from rdflib import Graph, Namespace, Literal, URIRef, RDF, XSD
from pyshacl import validate
art, shapes_p = Path(sys.argv[1]), Path(sys.argv[2])
STCO = Namespace("https://purl.org/stco/ontology#")
SH = Namespace("http://www.w3.org/ns/shacl#")
shapes = Graph().parse(shapes_p)
targets = [(s, o) for s, o in shapes.subject_objects(SH.targetClass)]
res = {}
def focus_counts(g):
    # SHACL instance semantics: rdf:type/rdfs:subClassOf* inside the DATA graph
    from rdflib import RDFS
    def subs(c):
        out, st = {c}, [c]
        while st:
            x = st.pop()
            for y in g.subjects(RDFS.subClassOf, x):
                if y not in out: out.add(y); st.append(y)
        return out
    return {str(s).split("#")[-1]: len({i for c in subs(o) for i in g.subjects(RDF.type, c)}) for s, o in targets}
def run(g, name):
    conforms, rg, txt = validate(g, shacl_graph=shapes, inference="none", abort_on_first=False)
    n = len(list(rg.subjects(RDF.type, SH.ValidationResult)))
    res[name] = dict(conforms=bool(conforms), violations=n, focus_nodes=focus_counts(g))
    print(name, res[name])
    return rg
raw = Graph().parse(art / "stco.ttl")
inf = Graph().parse(art / "stco-inferred.ttl")
run(raw, "raw_stco.ttl")
run(inf, "inferred_stco-inferred.ttl")
# Negative 1: exercise with RPE 15, missing floor area — but asserted only as ExerciseType (as the ABox convention!)
g1 = Graph(); [g1.add(t) for t in inf]
bad = STCO["Ex_NegTest_TypeOnly"]
g1.add((bad, RDF.type, STCO.ExerciseType)); g1.add((bad, STCO.defaultRPE, Literal(15.0, datatype=XSD.float)))
run(g1, "neg1_ExerciseType_RPE15_noDims")
# Negative 2: same but typed StrengthExercise (the repo's own negative test)
g2 = Graph(); [g2.add(t) for t in inf]
bad2 = STCO["Ex_NegTest_Strength"]
g2.add((bad2, RDF.type, STCO.StrengthExercise)); g2.add((bad2, STCO.defaultRPE, Literal(15.0, datatype=XSD.float)))
run(g2, "neg2_StrengthExercise_RPE15")
# Negative 3: reps min > reps max on an existing prescription (logical inconsistency not covered)
g3 = Graph(); [g3.add(t) for t in inf]
g3.remove((STCO.Rx_KosRamadan_FloorPress, STCO.prescribedRepsMin, None))
g3.add((STCO.Rx_KosRamadan_FloorPress, STCO.prescribedRepsMin, Literal(20)))
run(g3, "neg3_repsMin_gt_repsMax")
# Negative 4: env with floor area as string
g4 = Graph(); [g4.add(t) for t in inf]
g4.remove((STCO.Env_HotelRoom_Travel, STCO.usableFloorAreaSqm, None))
g4.add((STCO.Env_HotelRoom_Travel, STCO.usableFloorAreaSqm, Literal("dua")))
run(g4, "neg4_floorArea_string")
json.dump(res, open(os.environ.get("OUT_DIR", ".") + "/out_a3.json", "w"), indent=1)
