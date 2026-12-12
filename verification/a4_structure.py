"""A4/A8: structural metrics + OD101 checks (single-subclass, hierarchy depth, label/comment language, IRI).
Usage: python a4_structure.py <stco.ttl>"""
import os
import sys
from collections import defaultdict
from rdflib import Graph, RDF, RDFS, OWL, URIRef, BNode, Literal
from rdflib.namespace import SKOS
g = Graph().parse(sys.argv[1]); B = "https://purl.org/stco/ontology#"
L = lambda u: str(u).split("#")[-1]
st = lambda u: isinstance(u, URIRef) and str(u).startswith(B)
classes = {c for c in g.subjects(RDF.type, OWL.Class) if st(c)}
op = {p for p in g.subjects(RDF.type, OWL.ObjectProperty) if st(p)}
dp = {p for p in g.subjects(RDF.type, OWL.DatatypeProperty) if st(p)}
ind = {i for i in g.subjects(RDF.type, OWL.NamedIndividual) if st(i)}
defined = {c for c in classes if (c, OWL.equivalentClass, None) in g}
sub = defaultdict(set)
for c in classes:
    for s in g.objects(c, RDFS.subClassOf):
        if st(s): sub[s].add(c)
print(f"classes={len(classes)} defined={len(defined)} primitive={len(classes)-len(defined)} objprops={len(op)} dataprops={len(dp)} named_individuals={len(ind)}")
print("AllDisjointClasses:", len(set(g.subjects(RDF.type, OWL.AllDisjointClasses))), " AllDifferent:", len(set(g.subjects(RDF.type, OWL.AllDifferent))),
      " disjointWith pairs:", len(list(g.triples((None, OWL.disjointWith, None)))))
print("inverseOf axioms:", len(list(g.triples((None, OWL.inverseOf, None)))), " propertyChainAxiom:", len(list(g.triples((None, OWL.propertyChainAxiom, None)))))
print("Ontology IRI(s):", [str(o) for o in g.subjects(RDF.type, OWL.Ontology)], "versionIRI:", [str(v) for v in g.objects(None, OWL.versionIRI)])
print("\nOD101 single-subclass check (class with exactly 1 direct asserted subclass):")
for p, cs in sorted(sub.items(), key=lambda x: L(x[0])):
    if len(cs) == 1: print("  ", L(p), "->", [L(c) for c in cs])
roots = [c for c in classes if not any(st(s) for s in g.objects(c, RDFS.subClassOf))]
def depth(c, d=0): return max([depth(s, d+1) for s in sub[c]] or [d])
print("\nroots:", sorted(L(r) for r in roots), " max depth:", max(depth(r) for r in roots))
# individuals per class (asserted)
cnt = defaultdict(int)
for i in ind:
    for t in g.objects(i, RDF.type):
        if st(t): cnt[L(t)] += 1
print("asserted individuals per class:", dict(sorted(cnt.items())))
# languages of annotations
langs = defaultdict(set)
for e in classes | op | dp:
    for p in (RDFS.label, RDFS.comment):
        for o in g.objects(e, p):
            if isinstance(o, Literal): langs[(L(p))].add(o.language)
print("annotation languages on classes/props:", {k: sorted(map(str, v)) for k, v in langs.items()})
no_en_def = [L(e) for e in classes if not any(o.language == "en" for o in g.objects(e, RDFS.comment))]
print("classes without English definition/comment:", len(no_en_def), "of", len(classes))
# domain/range: properties whose domain is a defined class or very generic
print("\nproperties with multiple domains/ranges:", [L(p) for p in op | dp if len(set(g.objects(p, RDFS.domain))) > 1 or len(set(g.objects(p, RDFS.range))) > 1])
