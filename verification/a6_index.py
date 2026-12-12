"""A6: index the 3 downloadable reference ontologies (PACO, EXMO, OPE) -> entities, labels, synonyms, definitions.
Usage: python a6_index.py <refs_dir>"""
import os
import sys, json
from pathlib import Path
from rdflib import Graph, RDF, RDFS, OWL, URIRef, Literal
refs = Path(sys.argv[1])
TEXT_PROPS = None
out = {}
for name in ["PACO", "exmo", "OPE"]:
    g = Graph().parse(refs / f"{name}.ttl")
    ents = {}
    kinds = {OWL.Class: "class", OWL.ObjectProperty: "objprop", OWL.DatatypeProperty: "dataprop", OWL.NamedIndividual: "individual", OWL.AnnotationProperty: "annprop"}
    for k, kn in kinds.items():
        for s in g.subjects(RDF.type, k):
            if isinstance(s, URIRef):
                ents.setdefault(str(s), {"kind": kn, "text": []})
    for s in list(ents):
        for p, o in g.predicate_objects(URIRef(s)):
            if isinstance(o, Literal) and len(str(o)) < 2000:
                ents[s]["text"].append(f"{str(p).split('#')[-1].split('/')[-1]}={o}")
    counts = {}
    for v in ents.values(): counts[v["kind"]] = counts.get(v["kind"], 0) + 1
    print(name, "triples", len(g), counts)
    out[name] = ents
json.dump(out, open(os.environ.get("OUT_DIR", ".") + "/ref_index.json", "w"))
