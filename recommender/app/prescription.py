"""Set/rep/rest prescription per goal and level, then adapted by the ontology's AdaptationStrategy individuals.

Base ranges follow the ACSM (2009) position stand "Progression models in resistance training for healthy adults"
(Med Sci Sports Exerc 41(3):687-708): e.g. 8-12 reps and 1-2 min rest for hypertrophy, heavier loads with longer
rest for strength, >15 reps with <90 s rest for local muscular endurance. ACSM published an updated position stand
in 2026 that relaxes several of these specifics. ALL numbers here are parameters that a fitness instructor must
validate; they are not medical advice."""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

from .engine import PhysCtx, SpaceCtx
from .kb import Exercise

# goal -> level -> (sets, reps_min, reps_max, rest_s, target_rpe)
BASE = {
    "Goal_MaximalStrength": {"Difficulty_Beginner": (2, 8, 12, 120, 7.0), "Difficulty_Intermediate": (3, 4, 6, 180, 8.0), "Difficulty_Advanced": (4, 3, 5, 180, 8.5)},
    "Goal_MuscleHypertrophy": {"Difficulty_Beginner": (2, 8, 12, 90, 7.0), "Difficulty_Intermediate": (3, 8, 12, 90, 8.0), "Difficulty_Advanced": (4, 6, 12, 120, 8.5)},
    "Goal_MuscularEndurance": {"Difficulty_Beginner": (2, 15, 20, 60, 6.5), "Difficulty_Intermediate": (3, 15, 20, 60, 7.0), "Difficulty_Advanced": (3, 15, 25, 45, 7.5)},
    "Goal_ExplosivePower": {"Difficulty_Beginner": (2, 3, 5, 120, 7.0), "Difficulty_Intermediate": (3, 3, 6, 150, 7.5), "Difficulty_Advanced": (4, 3, 6, 180, 8.0)},
    "Goal_StrengthMaintenance": {"Difficulty_Beginner": (2, 8, 12, 90, 6.5), "Difficulty_Intermediate": (2, 8, 12, 90, 7.0), "Difficulty_Advanced": (3, 8, 12, 90, 7.5)},
}
GOAL_PRIORITY = ["Goal_MaximalStrength", "Goal_MuscleHypertrophy", "Goal_ExplosivePower", "Goal_StrengthMaintenance", "Goal_MuscularEndurance"]
ISO_HOLD = {"Difficulty_Beginner": (20, 30), "Difficulty_Intermediate": (30, 45), "Difficulty_Advanced": (40, 60)}


@dataclass
class Rx:
    exercise: str
    sets: int
    reps_min: int
    reps_max: int
    unit: str            # "rep" or "detik" (isometric hold)
    rest_s: int
    target_rpe: float
    tempo: str
    applied: list[str]   # AdaptationStrategy ids applied
    basis: str

    def to_dict(self) -> dict:
        return asdict(self)

    def est_minutes(self) -> float:
        work = (self.reps_max if self.unit == "detik" else self.reps_max * 3.5)  # ~3.5 s per controlled rep
        return round((self.sets * (work + self.rest_s) + 60) / 60.0, 1)       # +60 s set-up/transition


def primary_goal(goals: set[str]) -> str:
    for g in GOAL_PRIORITY:
        if g in goals:
            return g
    return "Goal_StrengthMaintenance"


def prescribe(ex: Exercise, goals: set[str], level: str, sp: SpaceCtx, ph: PhysCtx, adaptations: list[str]) -> Rx:
    goal = primary_goal(set(goals) & set(ex.goals) or set(goals))
    sets, rmin, rmax, rest, rpe = BASE[goal][level]
    unit, tempo, applied = "rep", "2-0-1-0", []
    if ex.isometric:
        unit, (rmin, rmax) = "detik", ISO_HOLD[level]
        tempo = "tahan statis"
    if "Adapt_ReduceVolume30Pct" in adaptations:
        sets = max(1, math.floor(sets * 0.7 + 0.5))   # ~30% fewer sets: 2->1, 3->2, 4->3
        applied.append("Adapt_ReduceVolume30Pct")
    if "Adapt_CapRPEAt7" in adaptations:
        rpe = min(rpe, 7.0); applied.append("Adapt_CapRPEAt7")
    if "Adapt_ExtendRestInterval120s" in adaptations:
        rest = max(rest, 120); applied.append("Adapt_ExtendRestInterval120s")
    if "Adapt_ControlledTempoLowNoise" in adaptations and not ex.isometric:
        tempo = "3-1-1-0"; applied.append("Adapt_ControlledTempoLowNoise")
    rpe = min(rpe, ph.max_rpe)                                   # policy P7
    basis = f"{goal.replace('Goal_', '')} / {level.replace('Difficulty_', '')} (ACSM 2009, parameter perlu validasi instruktur)"
    return Rx(ex.id, int(sets), int(rmin), int(rmax), unit, int(rest), float(rpe), tempo, applied, basis)
