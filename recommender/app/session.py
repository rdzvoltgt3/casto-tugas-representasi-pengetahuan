"""Ranking of recommended exercises and composition of one session, balanced by movement pattern and capped by
the session duration of the physiological context (recommendedMaxSessionDurationMin from the ontology)."""
from __future__ import annotations

from dataclasses import dataclass

from .engine import EngineResult
from .kb import KB
from .prescription import Rx, prescribe

PATTERN_ORDER = ["Pattern_SquatKneeDominant", "Pattern_HipHinge", "Pattern_HorizontalPush", "Pattern_HorizontalPull",
                 "Pattern_VerticalPush", "Pattern_VerticalPull", "Pattern_UnilateralLunge", "Pattern_CoreStability",
                 "Pattern_ArmIsolation", "Pattern_ExplosivePlyometric"]
WARMUP_MIN = 5
MAX_EXERCISES = 6


@dataclass
class Ranked:
    id: str
    score: float
    why: list[str]


def rank(kb: KB, res: EngineResult) -> list[Ranked]:
    lvl = kb.levels[res.profile.level].extra["rank"]
    out = []
    for eid in res.recommended:
        ex = kb.exercises[eid]
        why, score = [], 0.0
        g = len(res.profile.goals & set(ex.goals)); score += 3 * g
        why.append(f"mendukung {g} tujuan pilihanmu")
        if ex.complexity == "Complexity_MultiJoint":
            score += 1; why.append("gerakan multi-sendi (efisien waktu)")
        if ex.difficulty_rank == lvl:
            score += 1; why.append("tingkat kesulitan pas dengan pengalamanmu")
        margin = res.phys.max_rpe - ex.rpe
        score += min(margin, 2.0) * 0.25
        if res.space.floor_m2 > 0:
            score += max(0.0, 1 - ex.floor_m2 / res.space.floor_m2) * 0.5
        if res.phys.dry_fasting and "MultiConstraintSafeExercise" in ex.classes:
            score += 0.5; why.append("terklasifikasi ontologi sebagai aman ruang sempit + puasa")
        out.append(Ranked(eid, round(score, 2), why))
    out.sort(key=lambda r: (-r.score, kb.exercises[r.id].label_id))
    return out


def compose(kb: KB, res: EngineResult, ranked: list[Ranked], minutes: int | None = None) -> dict:
    budget_total = min(minutes, res.phys.max_minutes) if minutes else res.phys.max_minutes
    budget = max(5, budget_total - WARMUP_MIN)
    by_pattern: dict[str, list[Ranked]] = {}
    for r in ranked:
        by_pattern.setdefault(kb.exercises[r.id].pattern, []).append(r)
    order = sorted(by_pattern, key=lambda p: (-(by_pattern[p][0].score), PATTERN_ORDER.index(p) if p in PATTERN_ORDER else 99))
    picked: list[tuple[Ranked, Rx]] = []
    used = 0.0
    round_ = 0
    while len(picked) < MAX_EXERCISES:
        added = False
        for p in order:
            lst = by_pattern[p]
            if round_ < len(lst):
                r = lst[round_]
                rx = prescribe(kb.exercises[r.id], res.profile.goals, res.profile.level, res.space, res.phys, res.adaptations)
                t = rx.est_minutes()
                if used + t <= budget or not picked:
                    picked.append((r, rx)); used += t; added = True
                if len(picked) >= MAX_EXERCISES:
                    break
        if not added:
            break
        round_ += 1
    picked.sort(key=lambda t: PATTERN_ORDER.index(kb.exercises[t[0].id].pattern) if kb.exercises[t[0].id].pattern in PATTERN_ORDER else 99)
    return {
        "budget_minutes": budget_total, "warmup_minutes": WARMUP_MIN, "estimated_minutes": round(used + WARMUP_MIN, 1),
        "items": [{"exercise": r.id, "score": r.score, "why": r.why, "rx": rx.to_dict(), "est_minutes": rx.est_minutes()} for r, rx in picked],
        "patterns_covered": sorted({kb.exercises[r.id].pattern for r, _ in picked}),
        "patterns_missing": [p for p in PATTERN_ORDER if p not in by_pattern and p != "Pattern_ExplosivePlyometric"],
    }
