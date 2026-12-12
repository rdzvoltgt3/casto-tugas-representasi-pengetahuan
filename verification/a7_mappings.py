"""A7: check every external skos:exactMatch/closeMatch target against the local copies of PACO/EXMO/OPE.
Usage: python a7_mappings.py <stco.ttl> <ref_index.json>"""
import os
import sys, json
from rdflib import Graph, RDFS
from rdflib.namespace import SKOS
g = Graph().parse(sys.argv[1]); idx = json.load(open(sys.argv[2]))
allents = {}
for name, ents in idx.items():
    for iri, v in ents.items(): allents[iri] = (name, v)
rows = []
for p in (SKOS.exactMatch, SKOS.closeMatch, SKOS.broadMatch, SKOS.narrowMatch, SKOS.relatedMatch):
    for s, o in g.subject_objects(p):
        lab = next((str(l) for l in g.objects(s, RDFS.label) if l.language == "en"), "")
        tgt = str(o)
        if tgt in allents:
            name, v = allents[tgt]
            tl = [t for t in v["text"] if t.startswith(("label=", "prefLabel="))][:1]
            defs = [t for t in v["text"] if "IAO_0000115" in t or t.startswith(("definition=", "comment="))][:1]
            status = f"FOUND in {name} ({v['kind']})"
            rows.append((p.split("#")[-1], str(s).split("#")[-1], lab, tgt, status, (tl or [""])[0][:70], (defs or [""])[0][:110]))
        else:
            ns = "LiFT" if "lift" in tgt else "NCIt" if "ncicb" in tgt else "UBERON" if "UBERON" in tgt else "GO" if "GO_" in tgt else "?"
            known_local = any(tgt.startswith(pref) for pref in ("http://www.semanticweb.org/hyk038", "http://www.semanticweb.org/ontologies/2013/2/OPE", "http://purl.obolibrary.org/obo/EXMO_"))
            rows.append((p.split("#")[-1], str(s).split("#")[-1], lab, tgt, "NOT FOUND in local file" if known_local else f"external ({ns}) - needs web check", "", ""))
rows.sort(key=lambda r: (r[4], r[3]))
for r in rows: print(" | ".join(r))
print("\nSUMMARY:", {k: sum(1 for r in rows if r[4].startswith(k)) for k in ["FOUND", "NOT FOUND", "external"]}, "total", len(rows))
