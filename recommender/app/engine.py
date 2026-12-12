"""Rule engine. It re-executes the STCO rules R1-R14 (same semantics as the DL-safe SWRL rules that Pellet
materialises in stco-inferred.ttl) over a *dynamic* user context, and adds explicit, documented policies
(P1-P7) for the cases the ontology rules cannot decide. Every excluded exercise carries a rule trace.

Equivalence with the reasoner is checked by tests/test_golden.py on every ABox context and practitioner."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

from .kb import KB, Exercise

# Policies applied where the ontology rules are silent (shown to the user as assumptions/notes).
POLICIES = {
    "P1": "Ketersediaan alat diperiksa secara closed-world oleh kode: SWRL DL-safe tidak bisa menyimpulkan 'alat tidak ada'.",
    "P2": "Kandidat R14 yang terkontraindikasi cedera (R13) digugurkan: R14 tidak bisa menyaring negasi.",
    "P3": "Kondisi fisiologis pengguna dipetakan ke individu konteks fisiologis ontologi (batas RPE, risiko hidrasi, durasi sesi diambil dari ontologi).",
    "P4": "Pola engsel pinggul (hip hinge) untuk pengguna dengan cedera punggung bawah diberi peringatan walau ontologi tidak mencatat beban lumbal.",
    "P5": "Nilai ruang yang tidak diketahui memakai asumsi eksplisit (ditampilkan) dan bisa dikoreksi pengguna.",
    "P6": "Batas kebisingan/benturan default mengikuti tipe tempat (kos/hotel rendah, rumah sedang, gym/luar ruang tinggi).",
    "P7": "RPE bawaan latihan adalah heuristik ontologi; target RPE resep dibatasi oleh batas konteks.",
}

RULE_TEXT = {
    "R1": "luas lantai dan tinggi plafon memenuhi",
    "R2": "latihan tanpa alat eksternal",
    "R3": "alat utama tersedia",
    "R4": "kebisingan dan benturan dalam batas ruang",
    "R5": "kompatibel secara spasial",
    "R7": "RPE dan risiko dehidrasi dalam batas kondisi fisiologis",
    "R9": "layak untuk konteks gabungan",
    "R12": "sesuai tingkat pengalaman",
    "R14": "mendukung tujuan latihan",
}


@dataclass
class SpaceCtx:
    floor_m2: float
    ceiling_m: float
    max_noise: int
    max_impact: int
    equipment: set[str]
    indoor: bool = True


@dataclass
class PhysCtx:
    preset: str               # id of the ontology PhysiologicalTemporalContext individual used for thresholds
    fasting: bool
    fluid_allowed: bool
    hours_until_rehydration: float
    max_rpe: float
    max_hyd: int
    max_minutes: int

    @property
    def dry_fasting(self) -> bool:
        return self.fasting and not self.fluid_allowed


@dataclass
class Profile:
    level: str                # DifficultyLevel id
    goals: set[str]           # TrainingGoal ids
    injuries: set[str]        # InjuryCondition ids


@dataclass
class ExerciseEval:
    id: str
    checks: dict[str, bool]
    status: str               # "recommended" | "excluded"
    reasons: list[str]        # human-readable (Indonesian) reasons
    trace: list[str]          # rule / policy ids, in evaluation order
    warnings: list[str] = field(default_factory=list)


@dataclass
class EngineResult:
    evals: dict[str, ExerciseEval]
    adaptations: list[str]
    substitutes: dict[str, list[str]]      # excluded-for-space exercise -> suitable substitutes
    space: SpaceCtx
    phys: PhysCtx
    profile: Profile

    @property
    def recommended(self) -> list[str]:
        return [k for k, v in self.evals.items() if v.status == "recommended"]

    def to_dict(self) -> dict:
        d = {
            "evals": {k: asdict(v) for k, v in self.evals.items()},
            "adaptations": self.adaptations, "substitutes": self.substitutes,
            "space": {**asdict(self.space), "equipment": sorted(self.space.equipment)},
            "phys": asdict(self.phys),
            "profile": {"level": self.profile.level, "goals": sorted(self.profile.goals), "injuries": sorted(self.profile.injuries)},
        }
        return d


# ---------------------------------------------------------------------------------------------------
# Physiological context selection (policy P3): thresholds are read from ontology individuals.
# ---------------------------------------------------------------------------------------------------
def select_phys(kb: KB, fasting: bool, fluid_allowed: bool = False, hours_until_rehydration: float | None = None,
                ramadan_evening: bool = False) -> PhysCtx:
    if not fasting:
        preset = "Phys_RamadanPostIftar_Evening" if ramadan_evening else "Phys_NormalFedHydrated"
        hrs = 0.0
    elif fluid_allowed:
        preset, hrs = "Phys_IntermittentFastingHydrated", 0.0
    else:
        hrs = 5.0 if hours_until_rehydration is None else max(0.0, float(hours_until_rehydration))
        # same boundary as patched rule R10d/R10e: <= 1.5 h -> pre-iftar window, otherwise midday window
        preset = "Phys_RamadanDaytime_PreIftar" if hrs <= 1.5 else "Phys_RamadanDaytime_Midday"
    p = kb.phys[preset].extra
    return PhysCtx(preset=preset, fasting=bool(p["fasting"]), fluid_allowed=bool(p["fluid"]), hours_until_rehydration=hrs,
                   max_rpe=float(p["max_rpe"]), max_hyd=int(p["max_hyd"]), max_minutes=int(p["max_min"]))


def phys_from_individual(kb: KB, phys_id: str) -> PhysCtx:
    p = kb.phys[phys_id].extra
    return PhysCtx(preset=phys_id, fasting=bool(p["fasting"]), fluid_allowed=bool(p["fluid"]),
                   hours_until_rehydration=float(p["hours"] or 0.0), max_rpe=float(p["max_rpe"]),
                   max_hyd=int(p["max_hyd"]), max_minutes=int(p["max_min"]))


def space_from_individual(kb: KB, env_id: str) -> SpaceCtx:
    e = kb.envs[env_id].extra
    return SpaceCtx(floor_m2=e["area"], ceiling_m=e["ceiling"], max_noise=e["noise"], max_impact=e["impact"],
                    equipment=set(e["equipment"]), indoor=e["indoor"])


# ---------------------------------------------------------------------------------------------------
# Rules
# ---------------------------------------------------------------------------------------------------
def spatial_checks(ex: Exercise, sp: SpaceCtx) -> dict[str, bool]:
    c = {
        "R1": ex.floor_m2 <= sp.floor_m2 and ex.ceiling_m <= sp.ceiling_m,
        "R2": ex.no_equipment,
        "R3": ex.equipment in sp.equipment,
        "R4": ex.noise <= sp.max_noise and ex.impact <= sp.max_impact,
        "R6a": ex.floor_m2 > sp.floor_m2,
        "R6b": ex.impact > sp.max_impact,
        "R6c": ex.ceiling_m > sp.ceiling_m,
        "R6d": ex.noise > sp.max_noise,
    }
    c["R5"] = c["R1"] and (c["R2"] or c["R3"]) and c["R4"]
    c["R6"] = c["R6a"] or c["R6b"] or c["R6c"] or c["R6d"]         # isSpatiallyIncompatibleWith (v1.1)
    c["P1"] = not (c["R2"] or c["R3"])                              # equipment missing (closed world)
    return c


def phys_checks(ex: Exercise, ph: PhysCtx) -> dict[str, bool]:
    c = {"R7": ex.rpe <= ph.max_rpe and ex.hydration <= ph.max_hyd}
    c["R8a"] = ph.dry_fasting and ex.hydration > ph.max_hyd
    c["R8b"] = ph.dry_fasting and ex.rpe > ph.max_rpe
    c["R8"] = c["R8a"] or c["R8b"]
    return c


def adaptations(kb: KB, sp: SpaceCtx, ph: PhysCtx) -> list[str]:
    out = []
    if ph.dry_fasting:                                                      # R10a-c
        out += ["Adapt_ReduceVolume30Pct", "Adapt_CapRPEAt7", "Adapt_ExtendRestInterval120s"]
        if ph.hours_until_rehydration > 1.5:                                # R10d (v1.1 boundary)
            out.append("Adapt_AvoidHighSweatMiddayWindow")
        if ph.hours_until_rehydration <= 1.5:                               # R10e
            out.append("Adapt_PreIftarModerateWindow")
    if sp.indoor and sp.floor_m2 <= 6.0:                                    # R10f
        out.append("Adapt_ControlledTempoLowNoise")
    return [a for a in out if a in kb.adaptations]


def evaluate(kb: KB, sp: SpaceCtx, ph: PhysCtx, pr: Profile) -> EngineResult:
    level_rank = kb.levels[pr.level].extra["rank"]
    injured_joints = {j for i in pr.injuries for j in kb.injuries[i].extra["joints"]}
    evals: dict[str, ExerciseEval] = {}
    for ex in kb.exercises.values():
        c = {**spatial_checks(ex, sp), **phys_checks(ex, ph)}
        c["R9"] = c["R5"] and c["R7"]
        c["R12"] = level_rank >= ex.difficulty_rank
        c["R13"] = bool(injured_joints & set(ex.stress_joints))
        c["GOAL"] = bool(pr.goals & set(ex.goals))
        c["R14"] = c["GOAL"] and c["R9"] and c["R12"]
        reasons, trace, warns = [], [], []
        L = lambda x: kb.label(x)
        # explain every failed condition in a fixed order (trace = rule ids)
        if c["R6a"]:
            trace.append("R6a"); reasons.append(f"butuh lantai {ex.floor_m2:g} m², tersedia {sp.floor_m2:g} m²")
        if c["R6c"]:
            trace.append("R6c"); reasons.append(f"butuh tinggi plafon {ex.ceiling_m:g} m, tersedia {sp.ceiling_m:g} m")
        if c["R6b"]:
            trace.append("R6b"); reasons.append("benturan lantai melebihi toleransi ruang")
        if c["R6d"]:
            trace.append("R6d"); reasons.append("kebisingan melebihi toleransi ruang")
        if c["P1"]:
            trace.append("P1"); reasons.append(f"alat '{L(ex.equipment)}' tidak tersedia")
        if c["R8a"]:
            trace.append("R8a"); reasons.append("risiko dehidrasi terlalu tinggi saat puasa tanpa minum")
        if c["R8b"]:
            trace.append("R8b"); reasons.append(f"RPE bawaan {ex.rpe:g} melebihi batas {ph.max_rpe:g} saat puasa")
        if not c["R7"] and not c["R8"]:
            trace.append("R7"); reasons.append(f"intensitas (RPE {ex.rpe:g}) atau risiko dehidrasi melebihi batas kondisi saat ini")
        if not c["R12"]:
            trace.append("R12"); reasons.append(f"tingkat kesulitan {L(ex.difficulty)} di atas tingkat pengalamanmu")
        if not c["GOAL"]:
            trace.append("R14"); reasons.append("tidak mendukung tujuan latihan yang dipilih")
        if c["R13"]:
            joints = ", ".join(L(j) for j in sorted(injured_joints & set(ex.stress_joints)))
            trace.append("R13" if c["R14"] else "R13"); reasons.append(f"membebani sendi yang cedera ({joints})")
            if c["R14"]:
                trace.append("P2")
        status = "recommended" if (c["R14"] and not c["R13"]) else "excluded"
        if status == "recommended":
            trace = ["R5", "R7", "R9", "R12", "R14"]
            reasons = [RULE_TEXT["R5"], RULE_TEXT["R7"], RULE_TEXT["R12"], RULE_TEXT["R14"]]
            if "Joint_LumbarSpine" in injured_joints and ex.pattern == "Pattern_HipHinge" and not ex.no_equipment:
                warns.append("Pola hip hinge dengan riwayat nyeri punggung bawah: gunakan beban ringan, jaga punggung netral, hentikan bila nyeri (perlu validasi instruktur).")
                trace.append("P4")
            if ex.stress_joints:
                warns.append("Membebani: " + ", ".join(L(j) for j in ex.stress_joints) + ". Hentikan bila muncul nyeri.")
        evals[ex.id] = ExerciseEval(ex.id, c, status, reasons, trace, warns)
    subs = substitutes(kb, sp, evals)
    return EngineResult(evals, adaptations(kb, sp, ph), subs, sp, ph, pr)


def substitutes(kb: KB, sp: SpaceCtx, evals: dict[str, ExerciseEval]) -> dict[str, list[str]]:
    """R11: e1 spatially incompatible (or, by P1, missing equipment) -> e2 suitable (R9), same pattern, shared primary muscle."""
    out: dict[str, list[str]] = {}
    for e1, v1 in evals.items():
        if not (v1.checks["R6"] or v1.checks["P1"]):
            continue
        x1 = kb.exercises[e1]
        cands = [e2 for e2, v2 in evals.items() if e2 != e1 and v2.checks["R9"]
                 and kb.exercises[e2].pattern == x1.pattern and set(kb.exercises[e2].primary) & set(x1.primary)]
        if cands:
            out[e1] = sorted(cands)
    return out


def substitutes_strict_r11(kb: KB, sp: SpaceCtx, evals: dict[str, ExerciseEval]) -> dict[str, list[str]]:
    """Exactly the SWRL R11 antecedent (only isSpatiallyIncompatibleWith, no P1) — used by the golden test."""
    out: dict[str, list[str]] = {}
    for e1, v1 in evals.items():
        if not v1.checks["R6"]:
            continue
        x1 = kb.exercises[e1]
        cands = [e2 for e2, v2 in evals.items() if v2.checks["R9"]
                 and kb.exercises[e2].pattern == x1.pattern and set(kb.exercises[e2].primary) & set(x1.primary)]
        if cands:
            out[e1] = sorted(cands)
    return out
