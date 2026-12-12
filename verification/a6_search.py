"""A6b: keyword evidence per concept in PACO/EXMO/OPE (local name + all literal annotations).
Usage: python a6_search.py <ref_index.json>"""
import os
import sys, json, re
idx = json.load(open(sys.argv[1]))
concepts = {
 "space/room/floor area": r"floor.?area|room size|square met|\bm2\b|spatial|dimension|small space|limited space|confined",
 "ceiling/height clearance": r"ceiling|clearance|overhead space",
 "noise/impact/neighbour": r"\bnoise|noisy|acoustic|impact level|floor impact|quiet",
 "home/indoor environment": r"\bhome\b|indoor|dormitor|boarding|apartment|hotel",
 "fasting/Ramadan": r"fasting|ramadan|\bfast\b|iftar|sahur|suhoor",
 "hydration/dehydration": r"hydrat|fluid intake|water intake|sweat",
 "RPE / perceived exertion": r"perceived exertion|\brpe\b|borg",
 "intensity": r"intensit",
 "contraindication": r"contraindicat",
 "injury": r"injur",
 "joint stress": r"joint",
 "substitute/alternative exercise": r"substitut|alternative",
 "compound/multi-joint": r"compound|multi.?joint",
 "isolation/single-joint": r"isolation|single.?joint",
 "isometric": r"isometric",
 "movement pattern (push/pull/hinge/squat)": r"movement pattern|\bhinge|\bpush\b|\bpull\b|squat|lunge",
 "agonist/synergist/antagonist": r"agonist|synergist|antagonist",
 "set/repetition prescription": r"\bsets?\b|repetition|\breps?\b",
 "rest interval": r"rest interval|rest period|\brest\b",
 "difficulty/experience level": r"difficult|beginner|novice|intermediate|advanced|experience level",
 "equipment": r"equipment|dumbbell|barbell|band|kettlebell",
 "time of day/temporal window": r"time of day|afternoon|evening|morning|daytime|timing",
}
res = {}
for c, pat in concepts.items():
    res[c] = {}
    for onto, ents in idx.items():
        hits = []
        for iri, v in ents.items():
            local = re.split(r"[#/]", iri)[-1]
            labels = [t.split("=", 1)[1] for t in v["text"] if t.split("=")[0] in ("label", "prefLabel", "hasExactSynonym", "altLabel")]
            blob = local + " " + " ".join(labels)
            if re.search(pat, blob, re.I):
                hits.append(f"{local}" + (f" [{labels[0][:40]}]" if labels and labels[0].lower().replace(' ','_') != local.lower() else ""))
        res[c][onto] = hits
    print(f"\n## {c}")
    for onto in idx:
        h = res[c][onto]
        print(f"  {onto:5s} ({len(h):3d}): {', '.join(h[:14])}{' ...' if len(h) > 14 else ''}")
json.dump(res, open(os.environ.get("OUT_DIR", ".") + "/out_a6.json", "w"), indent=1)
