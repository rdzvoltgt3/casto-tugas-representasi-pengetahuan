"""
STCO — End-to-End Stage 1 Ontology Pipeline Runner
===================================================
Executes the full reproducible Stage 1 ontology engineering workflow:
  1. Build core OWL 2 DL ontology        -> artifacts/stco.owl & stco.ttl
  2. Inject 20 DL-Safe SWRL clauses &    -> artifacts/stco-with-rules.{owl,ttl}
     materialize via Pellet                 artifacts/stco-inferred.{owl,ttl}
  3. Run Verification Suite              -> HermiT + Pellet + 5 Negative Tests + OOPS! Audit
  4. Run Validation Suite                -> 18 SPARQL CQs + pySHACL Validation
  5. (Optional --with-pdfs) Build PDFs   -> docs/03-reports/*.pdf

Usage:
  python src/ontology/run_all.py
  python src/ontology/run_all.py --with-pdfs
"""

import argparse
import subprocess
import sys
from pathlib import Path

ONTOLOGY_DIR = Path(__file__).resolve().parent


def run_step(title: str, script_path: Path) -> None:
    print("\n" + "=" * 72)
    print(f"STEP: {title}")
    print("=" * 72)
    res = subprocess.run([sys.executable, str(script_path)], check=False)
    if res.returncode != 0:
        print(f"[ERROR] Step failed with exit code {res.returncode}: {script_path}")
        sys.exit(res.returncode)


def main():
    parser = argparse.ArgumentParser(description="Run end-to-end STCO Stage 1 ontology pipeline.")
    parser.add_argument(
        "--with-pdfs",
        action="store_true",
        help="Also regenerate ORSD and Main Report PDFs in docs/03-reports/.",
    )
    args = parser.parse_args()

    run_step("1. Build Core OWL 2 DL Ontology (RDF/XML & Turtle)", ONTOLOGY_DIR / "build_ontology.py")
    run_step("2. Inject DL-Safe SWRL Rules & Materialize via Pellet", ONTOLOGY_DIR / "rules" / "apply_rules.py")
    run_step("3. Verify Ontology (HermiT + Pellet + Negative Tests + OOPS! Audit)", ONTOLOGY_DIR / "evaluation" / "verify_ontology.py")
    run_step("4. Validate Ontology (18 SPARQL CQs + SHACL Shapes)", ONTOLOGY_DIR / "evaluation" / "validate_ontology.py")

    if args.with_pdfs:
        pdf_script = ONTOLOGY_DIR / "generate_reports.py"
        if pdf_script.exists():
            run_step("5. Generate Official Stage 1 PDF Deliverables", pdf_script)
        else:
            print(f"[WARN] PDF generator not found at {pdf_script}")

    print("\n" + "=" * 72)
    print("ALL STCO STAGE 1 PIPELINE STEPS COMPLETED SUCCESSFULLY!")
    print("=" * 72)


if __name__ == "__main__":
    main()
