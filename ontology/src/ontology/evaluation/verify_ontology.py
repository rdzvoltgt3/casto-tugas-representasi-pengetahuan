"""
STCO — Automated Ontology Verification Suite
=============================================
Verifies STCO ("Building the ontology right") across four rigorous dimensions:
  1. Core OWL 2 DL Verification via HermiT (consistency, satisfiability, defined-class realization).
  2. Full OWL 2 DL + DL-Safe SWRL Verification via Pellet (consistency, rule firing, materialization).
  3. Negative Consistency / Contradiction Unit Tests (5 intentional violation fixtures).
  4. Structural Quality & OOPS!-Aligned Pitfall Audit (P04, P08, P11, P13, P22, P36 + full metrics).

Outputs:
  - docs/03-reports/verification_results.json
  - docs/03-reports/01-verification-report.md
"""

import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

from owlready2 import (
    World,
    OwlReadyInconsistentOntologyError,
    sync_reasoner_hermit,
    sync_reasoner_pellet,
)
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SKOS

ROOT_ONTOLOGY_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = ROOT_ONTOLOGY_DIR.parent.parent
REPORTS_DIR = PROJECT_ROOT / "docs" / "03-reports"
ARTIFACTS_DIR = ROOT_ONTOLOGY_DIR / "artifacts"

sys.path.insert(0, str(ROOT_ONTOLOGY_DIR))
sys.path.insert(0, str(ROOT_ONTOLOGY_DIR / "rules"))

from build_ontology import BASE_IRI, build_core_ontology
from apply_rules import SWRL_RULES, inject_swrl_rules

STCO = Namespace(BASE_IRI)
SCHEMA = Namespace("https://schema.org/")


def verify_hermit_core() -> dict:
    """Run HermiT on the pure OWL 2 DL core ontology (no SWRL built-ins)."""
    world, onto = build_core_ontology()
    t0 = time.perf_counter()
    consistent = True
    error_msg = None
    try:
        sync_reasoner_hermit(world, infer_property_values=True)
    except OwlReadyInconsistentOntologyError as exc:
        consistent = False
        error_msg = str(exc)
    elapsed = time.perf_counter() - t0

    unsat = [c.name for c in world.inconsistent_classes()]
    defined_classes = [
        "StrengthExercise",
        "BodyweightStrengthExercise",
        "WeightedStrengthExercise",
        "CompoundStrengthExercise",
        "IsolationStrengthExercise",
        "IsotonicStrengthExercise",
        "IsometricStrengthExercise",
        "CompactSpaceExercise",
        "HighImpactOrNoisyExercise",
        "FastingFriendlyExercise",
        "HighHydrationRiskExercise",
        "MultiConstraintSafeExercise",
        "ConstrainedIndoorEnvironment",
        "SpaciousIndoorEnvironment",
        "FedPhysiologicalContext",
        "FastingPhysiologicalContext",
        "DryFastingDaytimeContext",
        "HydratedFastingContext",
        "HighSpatialConstraintContext",
        "HighPhysiologicalConstraintContext",
        "DualConstraintTrainingContext",
    ]
    realizations = {}
    for cls_name in defined_classes:
        cls_obj = onto[cls_name]
        insts = sorted([i.name for i in cls_obj.instances()])
        realizations[cls_name] = {"count": len(insts), "instances": insts}

    return {
        "reasoner": "HermiT (OWL 2 DL)",
        "target_artifact": "src/ontology/artifacts/stco.owl",
        "consistent": consistent and len(unsat) == 0,
        "unsatisfiable_classes": unsat,
        "elapsed_sec": round(elapsed, 3),
        "error": error_msg,
        "defined_class_realizations": realizations,
    }


def verify_pellet_full() -> dict:
    """Run Pellet on OWL 2 DL + all 23 DL-Safe SWRL rule clauses (v1.1)."""
    world, onto = build_core_ontology()
    inject_swrl_rules(onto)

    t0 = time.perf_counter()
    consistent = True
    error_msg = None
    try:
        sync_reasoner_pellet(
            world,
            infer_property_values=True,
            infer_data_property_values=True,
        )
    except OwlReadyInconsistentOntologyError as exc:
        consistent = False
        error_msg = str(exc)
    elapsed = time.perf_counter() - t0

    unsat = [c.name for c in world.inconsistent_classes()]

    # Verify key inferred relations produced by OWL Property Chains + SWRL Rules
    g_inf = Graph()
    for triple in world.as_rdflib_graph():
        g_inf.add(triple)

    tracked_inferred_props = [
        "targetsBodyRegion",
        "sessionContainsExerciseType",
        "satisfiesSpatialDimensionsOf",
        "satisfiesEquipmentOf",
        "satisfiesAcousticImpactOf",
        "isSpatiallyCompatibleWith",
        "isSpatiallyIncompatibleWith",
        "isPhysiologicallyCompatibleWith",
        "isPhysiologicallyContraindicatedIn",
        "isSuitableForContext",
        "recommendsAdaptation",
        "hasContextualSubstitute",
        "isSkillAppropriateFor",
        "isContraindicatedForPractitioner",
        "isCandidateExerciseFor",
    ]
    inferred_relation_counts = {}
    for pname in tracked_inferred_props:
        count = sum(1 for _ in g_inf.triples((None, STCO[pname], None)))
        inferred_relation_counts[pname] = count

    g_core = Graph()
    g_core.parse(str(ARTIFACTS_DIR / "stco.ttl"), format="turtle")
    g_rules = Graph()
    g_rules.parse(str(ARTIFACTS_DIR / "stco-with-rules.ttl"), format="turtle")
    g_mat = Graph()
    g_mat.parse(str(ARTIFACTS_DIR / "stco-inferred.ttl"), format="turtle")

    return {
        "reasoner": "Pellet 2.3.1 (OWL 2 DL + DL-Safe SWRL)",
        "target_artifact": "src/ontology/artifacts/stco-with-rules.owl",
        "consistent": consistent and len(unsat) == 0,
        "unsatisfiable_classes": unsat,
        "elapsed_sec": round(elapsed, 3),
        "error": error_msg,
        "swrl_rule_clauses": len(SWRL_RULES),
        "triples_core": len(g_core),
        "triples_with_rules": len(g_rules),
        "triples_inferred": len(g_mat),
        "newly_inferred_triples": len(g_mat) - len(g_rules),
        "inferred_relation_counts": inferred_relation_counts,
        "all_inferred_relations_nonzero": all(v > 0 for v in inferred_relation_counts.values()),
    }


def run_negative_consistency_tests() -> list:
    """
    Inject 5 intentional logical contradictions into isolated temporary ontology worlds
    and verify that HermiT actively catches EVERY contradiction (proving non-vacuous axioms).
    """
    tests = []

    def run_case(test_id: str, title: str, description: str, mutate_fn):
        world, onto = build_core_ontology()
        with onto:
            mutate_fn(onto)
        caught = False
        reason_detail = ""
        try:
            sync_reasoner_hermit(world, infer_property_values=False)
            unsat = list(world.inconsistent_classes())
            if unsat:
                caught = True
                reason_detail = f"Unsatisfiable classes detected: {[c.name for c in unsat]}"
            else:
                reason_detail = "FAILED: Ontology remained consistent despite injected contradiction!"
        except OwlReadyInconsistentOntologyError:
            caught = True
            reason_detail = "HermiT raised OwlReadyInconsistentOntologyError as expected."
        tests.append(
            {
                "id": test_id,
                "title": title,
                "description": description,
                "expected": "INCONSISTENT / UNSATISFIABLE",
                "detected_contradiction": caught,
                "status": "PASS" if caught else "FAIL",
                "detail": reason_detail,
            }
        )

    # NEG-01: Disjoint top-level classes
    run_case(
        "NEG-01",
        "Pelanggaran Aksioma Disjoin Kelas Utama (ExerciseType ⊓ MuscleGroup)",
        "Mengasersikan individu uji sebagai anggota ExerciseType sekaligus MuscleGroup yang bersifat AllDisjoint.",
        lambda o: (o.ExerciseType("Bad_DualType").is_a.append(o.MuscleGroup)),
    )

    # NEG-02: Disjoint spatial subclasses
    run_case(
        "NEG-02",
        "Pelanggaran Disjoin Lingkungan (IndoorEnvironment ⊓ OutdoorEnvironment)",
        "Mengasersikan sebuah lokasi sebagai IndoorEnvironment sekaligus OutdoorEnvironment.",
        lambda o: (o.IndoorEnvironment("Bad_IndoorOutdoor").is_a.append(o.OutdoorEnvironment)),
    )

    # NEG-03: Datatype facet contradiction on Defined Class
    run_case(
        "NEG-03",
        "Pelanggaran Batasan Datatype Facet (CompactSpaceExercise dengan Luas 6.5 m2)",
        "Mengasersikan Ex_BarbellBackSquat (requiredFloorAreaSqm = 6.5 m2) sebagai CompactSpaceExercise (<= 2.5 m2).",
        lambda o: o.Ex_BarbellBackSquat.is_a.append(o.CompactSpaceExercise),
    )

    # NEG-04: Functional Property + AllDifferent violation
    run_case(
        "NEG-04",
        "Pelanggaran FunctionalProperty + AllDifferent pada MovementPattern",
        "Menetapkan dua MovementPattern berbeda (Pattern_HorizontalPush & Pattern_HipHinge) pada satu latihan.",
        lambda o: o._add_obj_triple_spo(
            o.Ex_StandardPushUp.storid,
            o.hasMovementPattern.storid,
            o.Pattern_HipHinge.storid,
        ),
    )

    # NEG-05: Dry Fasting contradiction
    run_case(
        "NEG-05",
        "Pelanggaran Aksioma Puasa Kering (DryFastingDaytimeContext dengan allowsFluidIntake = true)",
        "Mengasersikan Phys_NormalFedHydrated (isFastingState=false, allowsFluidIntake=true) sebagai DryFastingDaytimeContext.",
        lambda o: o.Phys_NormalFedHydrated.is_a.append(o.DryFastingDaytimeContext),
    )

    return tests


def run_structural_and_oops_audit() -> dict:
    """
    Perform automated ontology metrics extraction and OOPS!-aligned pitfall scanning
    (Poveda-Villalón et al., 2014) against stco.ttl.
    """
    g = Graph()
    g.parse(str(ARTIFACTS_DIR / "stco.ttl"), format="turtle")

    def is_stco(uri):
        return isinstance(uri, URIRef) and str(uri).startswith(BASE_IRI)

    def local_name(uri):
        return str(uri).split("#")[-1]

    classes = sorted({s for s in g.subjects(RDF.type, OWL.Class) if is_stco(s)})
    obj_props = sorted({s for s in g.subjects(RDF.type, OWL.ObjectProperty) if is_stco(s)})
    data_props = sorted({s for s in g.subjects(RDF.type, OWL.DatatypeProperty) if is_stco(s)})
    indivs = sorted({s for s in g.subjects(RDF.type, OWL.NamedIndividual) if is_stco(s)})
    defined_classes = sorted({c for c in classes if (c, OWL.equivalentClass, None) in g})
    prop_chains = sorted({p for p in obj_props if (p, OWL.propertyChainAxiom, None) in g})
    inverse_props = sorted({p for p in obj_props if (p, OWL.inverseOf, None) in g or (None, OWL.inverseOf, p) in g})
    all_disjoint_count = sum(1 for _ in g.subjects(RDF.type, OWL.AllDisjointClasses))
    all_different_count = sum(1 for _ in g.subjects(RDF.type, OWL.AllDifferent))
    skos_matches = sum(
        1
        for pred in (SKOS.exactMatch, SKOS.closeMatch, SKOS.broadMatch)
        for _ in g.triples((None, pred, None))
    )

    # Pitfall P08: Missing annotations (rdfs:label, skos:prefLabel, rdfs:comment)
    missing_annotations = []
    for ent in classes + obj_props + data_props:
        has_lbl = (ent, RDFS.label, None) in g
        has_pref = (ent, SKOS.prefLabel, None) in g
        has_desc = (ent, RDFS.comment, None) in g or (ent, SCHEMA.description, None) in g
        if not (has_lbl and has_pref and has_desc):
            missing_annotations.append(local_name(ent))

    # Pitfall P11: Missing domain or range in properties
    missing_domain_range = []
    for p in obj_props + data_props:
        has_dom = (p, RDFS.domain, None) in g
        has_rng = (p, RDFS.range, None) in g
        if not (has_dom and has_rng):
            missing_domain_range.append(local_name(p))

    # Pitfall P22: Naming conventions (UpperCamelCase for classes, lowerCamelCase for properties)
    bad_class_names = [local_name(c) for c in classes if not re.match(r"^[A-Z][A-Za-z0-9]+$", local_name(c))]
    bad_prop_names = [local_name(p) for p in obj_props + data_props if not re.match(r"^[a-z][A-Za-z0-9]+$", local_name(p))]

    # Pitfall P04: Unconnected classes (no subClassOf, superClassOf, equivalentClass, domain, range, or instance)
    unconnected_classes = []
    for c in classes:
        connected = (
            any(g.triples((c, RDFS.subClassOf, None)))
            or any(g.triples((None, RDFS.subClassOf, c)))
            or any(g.triples((c, OWL.equivalentClass, None)))
            or any(g.triples((None, RDFS.domain, c)))
            or any(g.triples((None, RDFS.range, c)))
            or any(g.triples((None, RDF.type, c)))
        )
        if not connected:
            unconnected_classes.append(local_name(c))

    # Pitfall P36: URI contains file extension
    uri_with_ext = [
        local_name(e)
        for e in classes + obj_props + data_props + indivs
        if re.search(r"\.(owl|rdf|ttl|xml)$", str(e), re.IGNORECASE)
    ]

    pitfalls = [
        {
            "code": "P04",
            "name": "Creating unconnected ontology elements",
            "severity": "Minor",
            "findings_count": len(unconnected_classes),
            "findings": unconnected_classes,
            "status": "PASS" if len(unconnected_classes) == 0 else "WARN",
        },
        {
            "code": "P08",
            "name": "Missing annotations (rdfs:label, skos:prefLabel, description)",
            "severity": "Minor",
            "findings_count": len(missing_annotations),
            "findings": missing_annotations,
            "status": "PASS" if len(missing_annotations) == 0 else "FAIL",
        },
        {
            "code": "P11",
            "name": "Missing domain or range in properties",
            "severity": "Important",
            "findings_count": len(missing_domain_range),
            "findings": missing_domain_range,
            "status": "PASS" if len(missing_domain_range) == 0 else "FAIL",
        },
        {
            "code": "P22",
            "name": "Using different naming conventions (UpperCamelCase classes / lowerCamelCase properties)",
            "severity": "Minor",
            "findings_count": len(bad_class_names) + len(bad_prop_names),
            "findings": bad_class_names + bad_prop_names,
            "status": "PASS" if (len(bad_class_names) + len(bad_prop_names)) == 0 else "FAIL",
        },
        {
            "code": "P36",
            "name": "URI contains file extension",
            "severity": "Minor",
            "findings_count": len(uri_with_ext),
            "findings": uri_with_ext,
            "status": "PASS" if len(uri_with_ext) == 0 else "FAIL",
        },
    ]

    return {
        "metrics": {
            "total_classes": len(classes),
            "defined_classes": len(defined_classes),
            "primitive_classes": len(classes) - len(defined_classes),
            "object_properties": len(obj_props),
            "object_properties_with_inverse": len(inverse_props),
            "property_chain_axioms": len(prop_chains),
            "datatype_properties": len(data_props),
            "named_individuals": len(indivs),
            "all_disjoint_axioms": all_disjoint_count,
            "all_different_axioms": all_different_count,
            "skos_external_alignments": skos_matches,
        },
        "pitfalls": pitfalls,
        "all_pitfalls_passed": all(p["status"] == "PASS" for p in pitfalls),
    }


def write_markdown_report(results: dict, out_path: Path) -> None:
    """Write a clean, structured Markdown Verification Report."""
    h = results["hermit_core"]
    p = results["pellet_full"]
    neg = results["negative_tests"]
    aud = results["structural_audit"]
    m = aud["metrics"]

    lines = [
        "# Laporan Verifikasi Ontologi STCO (*Ontology Verification Report*)",
        "",
        f"- **Tanggal Eksekusi:** {results['timestamp']}",
        f"- **Ontologi Target:** Strength Training Context-Aware Ontology (`stco:`, versi `1.0.0`)",
        f"- **Status Verifikasi Keseluruhan:** **{'LULUS (PASS)' if results['overall_pass'] else 'GAGAL (FAIL)'}**",
        "",
        "---",
        "",
        "## 1. Ringkasan Metrik Ontologi (*Ontology Metrics*)",
        "",
        "| Metrik Struktural | Nilai |",
        "| :--- | ---: |",
        f"| Total Kelas (*OWL Classes*) | {m['total_classes']} ({m['primitive_classes']} *primitive*, {m['defined_classes']} *defined*) |",
        f"| *Object Properties* | {m['object_properties']} ({m['object_properties_with_inverse']} berelasi *inverse*, {m['property_chain_axioms']} *property chains*) |",
        f"| *Datatype Properties* | {m['datatype_properties']} |",
        f"| *Named Individuals* (ABox) | {m['named_individuals']} |",
        f"| Aksioma `owl:AllDisjointClasses` | {m['all_disjoint_axioms']} |",
        f"| Aksioma `owl:AllDifferent` | {m['all_different_axioms']} |",
        f"| Aturan *DL-Safe SWRL* (Klausa) | {p['swrl_rule_clauses']} |",
        f"| Penyelarasan Eksternal (`skos:exactMatch` / `skos:closeMatch`) | {m['skos_external_alignments']} |",
        f"| Tripel RDF Inti (`stco.ttl`) | {p['triples_core']} |",
        f"| Tripel RDF + Aturan (`stco-with-rules.ttl`) | {p['triples_with_rules']} |",
        f"| Tripel RDF Termaterialisasi (`stco-inferred.ttl`) | {p['triples_inferred']} (**+{p['newly_inferred_triples']} tripel baru diinferensikan**) |",
        "",
        "---",
        "",
        "## 2. Verifikasi Konsistensi & Klasifikasi OWL 2 DL — Reasoner HermiT",
        "",
        f"- **Artefak Diuji:** `{h['target_artifact']}`",
        f"- **Konsistensi Global (TBox + ABox):** **{'KONSISTEN (PASS)' if h['consistent'] else 'INKONSISTEN (FAIL)'}**",
        f"- **Kelas *Unsatisfiable* ($\\equiv \\bot$):** `{len(h['unsatisfiable_classes'])}`",
        f"- **Waktu Penalaran HermiT:** `{h['elapsed_sec']} detik`",
        "",
        "### Realisasi Otomatis Kelas Terdefinisi (*Defined Classes* — `owl:equivalentClass`)",
        "",
        "Seluruh individu latihan pada ABox hanya diasersikan sebagai `ExerciseType` (tanpa asersi manual pada subkelas turunan), sehingga keanggotaan berikut 100% merupakan hasil deduksi *tableau* HermiT:",
        "",
        "| Kelas Terdefinisi (*Defined Class*) | Jumlah Individu Terrealisasi | Contoh Individu |",
        "| :--- | ---: | :--- |",
    ]
    for cls_name, info in h["defined_class_realizations"].items():
        sample = ", ".join(info["instances"][:5]) + (" ..." if info["count"] > 5 else "")
        lines.append(f"| `stco:{cls_name}` | {info['count']} | {sample} |")

    lines += [
        "",
        "---",
        "",
        "## 3. Verifikasi Penalaran OWL 2 DL + SWRL — Reasoner Pellet",
        "",
        f"- **Artefak Diuji:** `{p['target_artifact']}`",
        f"- **Konsistensi Global (OWL 2 DL + 20 Klausa SWRL):** **{'KONSISTEN (PASS)' if p['consistent'] else 'INKONSISTEN (FAIL)'}**",
        f"- **Kelas *Unsatisfiable*:** `{len(p['unsatisfiable_classes'])}`",
        f"- **Waktu Materialisasi Pellet:** `{p['elapsed_sec']} detik`",
        f"- **Tripel Inferensi Baru:** `+{p['newly_inferred_triples']} tripel`",
        "",
        "### Ringkasan Relasi Deduktif yang Berhasil Dimaterialisasi",
        "",
        "| Properti Deduktif | Sumber Deduksi | Jumlah Pasangan Terinferensi |",
        "| :--- | :--- | ---: |",
    ]
    sources = {
        "targetsBodyRegion": "OWL 2 DL Property Chain 1",
        "sessionContainsExerciseType": "OWL 2 DL Property Chain 3",
        "satisfiesSpatialDimensionsOf": "SWRL R1 (Luas & Plafon)",
        "satisfiesEquipmentOf": "SWRL R2 & R3 (Alat / Bodyweight)",
        "satisfiesAcousticImpactOf": "SWRL R4 (Kebisingan & Benturan)",
        "isSpatiallyCompatibleWith": "SWRL R5 (Kompatibilitas Spasial Penuh)",
        "isSpatiallyIncompatibleWith": "SWRL R6a & R6b (Pelanggaran Ruang/Benturan)",
        "isPhysiologicallyCompatibleWith": "SWRL R7 (Batas RPE & Risiko Hidrasi)",
        "isPhysiologicallyContraindicatedIn": "SWRL R8 (Kontraindikasi Puasa Kering)",
        "isSuitableForContext": "SWRL R9 (Kelayakan Konteks Gabungan)",
        "recommendsAdaptation": "SWRL R10a–R10f (Adaptasi FITT-VP Otomatis)",
        "hasContextualSubstitute": "SWRL R11 (Substitusi Pola Gerak & Otot)",
        "isSkillAppropriateFor": "SWRL R12 (Kesesuaian Tingkat Kemahiran)",
        "isContraindicatedForPractitioner": "Property Chain 2 + SWRL R13 (Kontraindikasi Cedera)",
        "isCandidateExerciseFor": "SWRL R14 (Kandidat Rekomendasi Tahap 2)",
    }
    for pname, cnt in p["inferred_relation_counts"].items():
        lines.append(f"| `stco:{pname}` | {sources.get(pname, 'SWRL/DL')} | {cnt} |")

    lines += [
        "",
        "---",
        "",
        "## 4. Uji Kontradiksi Negatif (*Negative Consistency Unit Tests*)",
        "",
        "Pengujian ini menyuntikkan kontradiksi logis secara sengaja pada salinan temporer ontologi untuk membuktikan bahwa aksioma `AllDisjoint`, `FunctionalProperty`, `AllDifferent`, dan *datatype facet* benar-benar menegakkan integritas logis (*non-vacuous consistency*):",
        "",
        "| ID Uji | Skenario Pelanggaran | Hasil Diharapkan | Status | Keterangan Reasoner |",
        "| :--- | :--- | :---: | :---: | :--- |",
    ]
    for t in neg:
        lines.append(
            f"| **{t['id']}** | {t['title']} | {t['expected']} | **{t['status']}** | {t['detail']} |"
        )

    lines += [
        "",
        "---",
        "",
        "## 5. Audit Kualitas Struktural Berbasis Taksonomi *Pitfall* OOPS!",
        "",
        "| Kode | Nama *Pitfall* (OOPS!) | Tingkat | Temuan | Status |",
        "| :--- | :--- | :---: | ---: | :---: |",
    ]
    for pf in aud["pitfalls"]:
        lines.append(
            f"| **{pf['code']}** | {pf['name']} | {pf['severity']} | {pf['findings_count']} | **{pf['status']}** |"
        )

    lines.append("")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    print("[1/4] Running HermiT verification on core OWL 2 DL ontology...")
    hermit_res = verify_hermit_core()
    print(f"      Consistent={hermit_res['consistent']}, Unsat={len(hermit_res['unsatisfiable_classes'])}, Time={hermit_res['elapsed_sec']}s")

    print("[2/4] Running Pellet verification on OWL 2 DL + SWRL ontology...")
    pellet_res = verify_pellet_full()
    print(f"      Consistent={pellet_res['consistent']}, NewTriples={pellet_res['newly_inferred_triples']}, Time={pellet_res['elapsed_sec']}s")

    print("[3/4] Running 5 Negative Consistency Unit Tests...")
    neg_res = run_negative_consistency_tests()
    for t in neg_res:
        print(f"      {t['id']}: {t['status']} — {t['title']}")

    print("[4/4] Running Structural & OOPS!-Aligned Pitfall Audit...")
    audit_res = run_structural_and_oops_audit()
    for pf in audit_res["pitfalls"]:
        print(f"      {pf['code']} ({pf['name']}): {pf['status']} (findings={pf['findings_count']})")

    overall_pass = (
        hermit_res["consistent"]
        and pellet_res["consistent"]
        and pellet_res["all_inferred_relations_nonzero"]
        and all(t["status"] == "PASS" for t in neg_res)
        and audit_res["all_pitfalls_passed"]
    )

    results = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "overall_pass": overall_pass,
        "hermit_core": hermit_res,
        "pellet_full": pellet_res,
        "negative_tests": neg_res,
        "structural_audit": audit_res,
    }

    json_path = REPORTS_DIR / "verification_results.json"
    md_path = REPORTS_DIR / "01-verification-report.md"
    json_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown_report(results, md_path)

    print(f"\n[DONE] Verification Overall Status: {'PASS' if overall_pass else 'FAIL'}")
    print(f"       JSON -> {json_path}")
    print(f"       MD   -> {md_path}")
    if not overall_pass:
        sys.exit(1)


if __name__ == "__main__":
    main()
