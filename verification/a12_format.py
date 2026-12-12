"""A12: each .owl parses as RDF/XML and is graph-isomorphic to its .ttl twin. Also checks the
skos mapping objects (IRI vs string literal). Usage: python a12_format.py <artifacts_dir>"""
import os
import sys
from pathlib import Path
from rdflib import Graph, URIRef, Literal
from rdflib.compare import isomorphic, to_isomorphic, graph_diff
from rdflib.namespace import SKOS
art = Path(sys.argv[1])
for stem in ["stco", "stco-with-rules", "stco-inferred"]:
    go = Graph().parse(art / f"{stem}.owl", format="xml")
    gt = Graph().parse(art / f"{stem}.ttl", format="turtle")
    iso = isomorphic(go, gt)
    line = f"{stem}: owl_triples={len(go)} ttl_triples={len(gt)} isomorphic={iso}"
    if not iso:
        _, a, b = graph_diff(to_isomorphic(go), to_isomorphic(gt))
        line += f" only_in_owl={len(a)} only_in_ttl={len(b)}"
    print(line)
g = Graph().parse(art / "stco.ttl")
lit = sum(1 for p in (SKOS.exactMatch, SKOS.closeMatch) for _, _, o in g.triples((None, p, None)) if isinstance(o, Literal))
iri = sum(1 for p in (SKOS.exactMatch, SKOS.closeMatch) for _, _, o in g.triples((None, p, None)) if isinstance(o, URIRef))
print(f"skos mapping objects: literal={lit} iri={iri}")
