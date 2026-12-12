"""Corpus test for the rule-based Indonesian parser (>= 50 utterances). Expected slots are a subset check."""
import json
from pathlib import Path

import pytest

CORPUS = [json.loads(l) for l in (Path(__file__).parent / "corpus_id.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]


def test_corpus_size():
    assert len(CORPUS) >= 50


@pytest.mark.parametrize("item", CORPUS, ids=[c["text"][:40] for c in CORPUS])
def test_utterance(parser, item):
    r = parser.parse(item["text"], item.get("expect"))
    for k, v in item.get("slots", {}).items():
        got = r.slots.get(k)
        if isinstance(v, list):
            got = sorted(got or [])
            v = sorted(v)
        assert got == v, f"{k}: got {r.slots}"
    if "intent" in item:
        assert r.intent == item["intent"], r
        assert r.exercise == item.get("exercise")
