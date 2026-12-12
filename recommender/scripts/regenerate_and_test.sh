#!/usr/bin/env bash
# Full pipeline (needs Java 11-21): rebuild ontology -> SWRL + Pellet materialisation -> repo verification &
# validation -> recommender golden tests against the fresh reasoner output.
set -euo pipefail
cd "$(dirname "$0")/../.."
python ontology/src/ontology/build_ontology.py
python ontology/src/ontology/rules/apply_rules.py
python ontology/src/ontology/evaluation/verify_ontology.py
python ontology/src/ontology/evaluation/validate_ontology.py
python -m pytest -q recommender/tests
