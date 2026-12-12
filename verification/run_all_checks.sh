#!/usr/bin/env bash
# Independent verification suite (Tugas A). Usage:
#   ./run_all_checks.sh <path-to-ontology-repo> <output-dir> [--v11]
# Needs: Python venv with rdflib owlready2==0.47 pyshacl (owlready2 0.51's bundled Pellet needs Java >=25),
#        Java 11-21, and ROBOT (robot.jar, downloaded automatically from GitHub releases if missing).
set -uo pipefail
REPO=$(cd "$1" && pwd); OUT=$(mkdir -p "$2" && cd "$2" && pwd); FLAG=${3:-}
HERE=$(cd "$(dirname "$0")" && pwd); A=$REPO/src/ontology/artifacts; PY=${PYTHON:-python}
ROBOT=${ROBOT_JAR:-$HERE/robot.jar}
[ -f "$ROBOT" ] || curl -sSL -o "$ROBOT" https://github.com/ontodev/robot/releases/download/v1.9.7/robot.jar
export OUT_DIR=$OUT
log() { echo; echo "===== $*"; }
{
log "A12 format: RDF/XML parse + isomorphism with .ttl"; $PY -I "$HERE/a12_format.py" "$A"
log "A1a OWL 2 DL profile (OWL API / ROBOT)"
for f in stco.owl stco-with-rules.owl stco-inferred.owl; do java -jar "$ROBOT" validate-profile --input "$A/$f" --profile DL --output "$OUT/profile_$f.txt" >/dev/null 2>&1; echo "$f: $(head -1 "$OUT/profile_$f.txt") ($(($(wc -l < "$OUT/profile_$f.txt")-1)) violations)"; done
log "A1b HermiT via OWL API (same reasoner stack as Protege), 2 runs"
for i in 1 2; do s=$(date +%s.%N); java -jar "$ROBOT" reason --reasoner HermiT --input "$A/stco.owl" --dump-unsatisfiable "$OUT/unsat.txt" --output "$OUT/hermit_reasoned.owl" >/dev/null 2>&1; rc=$?; e=$(date +%s.%N); echo "exit=$rc wall=$(echo "$e - $s" | bc)s unsatisfiable=$(cat "$OUT/unsat.txt" 2>/dev/null | wc -l)"; done
log "A1c HermiT (stco.owl) + Pellet with SWRL (stco-with-rules.owl) via owlready2, on the FILES"; $PY -I "$HERE/a1_reasoners.py" "$A" 2>&1 | grep -E "^(hermit|pellet|  counts)"
log "A2 negative tests (injected contradictions)"; $PY -I "$HERE/a2_negative.py" "$A/stco.owl" 2>&1 | grep -E "PASS|FAIL|ALL"
log "A3 SHACL raw vs inferred + negative SHACL"; $PY -I "$HERE/a3_shacl.py" "$A" "$REPO/src/ontology/evaluation/shapes/stco_shapes.shacl.ttl"
log "A4 structure / OD101 checks"; $PY -I "$HERE/a4_structure.py" "$A/stco.ttl"
log "A5 independent answer key vs Pellet and vs CQ SPARQL"; $PY -I "$HERE/a5_answer_key.py" "$A" "$REPO/src/ontology/evaluation/sparql" $FLAG
log "A6 reference-ontology keyword evidence (needs ../refs/*.ttl produced by ROBOT from docs/04-references)"
mkdir -p "$OUT/refs"
for f in PACO exmo; do java -jar "$ROBOT" convert --input "$REPO/docs/04-references/$f.owl" --format ttl --output "$OUT/refs/$f.ttl" >/dev/null 2>&1; done
sed 's#<Import>[^<]*</Import>##' "$REPO/docs/04-references/OPE.owl" > "$OUT/refs/OPE_noimport.owl"
java -jar "$ROBOT" convert --input "$OUT/refs/OPE_noimport.owl" --format ttl --output "$OUT/refs/OPE.ttl" >/dev/null 2>&1
$PY -I "$HERE/a6_index.py" "$OUT/refs" && $PY -I "$HERE/a6_search.py" "$OUT/ref_index.json" > "$OUT/a6_search.txt"; echo "keyword evidence -> a6_search.txt"
log "A7 external mapping IRIs"; $PY -I "$HERE/a7_mappings.py" "$A/stco.ttl" "$OUT/ref_index.json"
log "A13 data coverage"; $PY -I "$HERE/a13_coverage.py" "$A/stco-inferred.ttl"
} 2>&1 | grep -v -E "JAVA_TOOL_OPTIONS|_JAVA_OPTIONS|^\* Owlready|java -Xmx" | tee "$OUT/run_log.txt"
