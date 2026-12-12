"""Turns a (possibly partial) user profile into engine contexts, applies explicit assumptions (P5/P6),
runs the engine and builds the structured response that the UI and the chat renderer use."""
from __future__ import annotations

from collections import Counter
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from .engine import POLICIES, Profile, SpaceCtx, evaluate, select_phys
from .kb import KB
from .session import compose, rank

DISCLAIMER = ("Rekomendasi ini dihasilkan otomatis dari aturan ontologi CASTO untuk orang dewasa sehat dan bukan nasihat medis. "
              "Semua angka (set, repetisi, istirahat, batas RPE, ambang puasa) adalah parameter yang perlu divalidasi instruktur kebugaran. "
              "Hentikan latihan bila nyeri, pusing, atau sangat haus; konsultasikan ke tenaga kesehatan bila punya kondisi medis.")

PLACE_PRESET = {"kos": "Env_BoardingRoom_Minimal", "hotel": "Env_HotelRoom_Travel", "rumah": "Env_HomeGymGarage",
                "gym": "Env_CommercialGym", "luar": "Env_OutdoorCalisthenicsPark"}
USABLE_FRACTION = 0.28   # P5: calibrated to the ontology's example (3x3 m room -> 2.5 m2 usable floor)


def hhmm_to_h(s: str) -> float:
    h, m = s.split(":")
    return int(h) + int(m) / 60.0


class UserInput(BaseModel):
    place: Literal["kos", "rumah", "gym", "hotel", "luar"] | None = None
    floor_area_m2: float | None = Field(None, gt=0, le=500)
    room_area_m2: float | None = Field(None, gt=0, le=1000)
    ceiling_m: float | None = Field(None, gt=1.0, le=20)
    noise_tolerance: int | None = Field(None, ge=1, le=3)
    equipment: list[str] | None = None
    fasting: bool | None = None
    fluid_allowed: bool = False
    ramadan_evening: bool = False
    train_time: str | None = Field(None, pattern=r"^\d{1,2}:\d{2}$")
    magrib: str | None = Field(None, pattern=r"^\d{1,2}:\d{2}$")
    hours_until_rehydration: float | None = Field(None, ge=0, le=24)
    level: str | None = None
    goals: list[str] | None = None
    injuries: list[str] | None = None
    duration_min: int | None = Field(None, ge=10, le=180)

    @field_validator("train_time", "magrib")
    @classmethod
    def _valid_time(cls, v):
        if v is not None:
            h, m = map(int, v.split(":"))
            if not (0 <= h <= 23 and 0 <= m <= 59):
                raise ValueError("jam tidak valid")
        return v


def validate_vocab(kb: KB, u: UserInput) -> list[str]:
    errs = []
    for q in u.equipment or []:
        if q not in kb.equipment:
            errs.append(f"alat tidak dikenal: {q}")
    if u.level and u.level not in kb.levels:
        errs.append(f"level tidak dikenal: {u.level}")
    for g in u.goals or []:
        if g not in kb.goals:
            errs.append(f"tujuan tidak dikenal: {g}")
    for i in u.injuries or []:
        if i not in kb.injuries:
            errs.append(f"cedera tidak dikenal: {i}")
    return errs


def build_contexts(kb: KB, u: UserInput, magrib_default: str):
    A: list[str] = []
    preset = kb.envs[PLACE_PRESET.get(u.place or "kos")].extra
    # floor area
    if u.floor_area_m2 is not None:
        area = u.floor_area_m2
    elif u.room_area_m2 is not None:
        area = round(u.room_area_m2 * USABLE_FRACTION, 1)
        A.append(f"Luas lantai bebas diperkirakan {area:g} m² (≈{int(USABLE_FRACTION*100)}% dari luas kamar {u.room_area_m2:g} m², sisanya kasur/lemari). Koreksi bila berbeda. [P5]")
    else:
        area = preset["area"]
        A.append(f"Luas lantai bebas belum diketahui; dipakai {area:g} m² dari contoh '{kb.envs[PLACE_PRESET.get(u.place or 'kos')].label_id}'. [P5]")
    ceiling = u.ceiling_m if u.ceiling_m is not None else preset["ceiling"]
    if u.ceiling_m is None:
        A.append(f"Tinggi plafon diasumsikan {ceiling:g} m. [P5]")
    noise = u.noise_tolerance if u.noise_tolerance is not None else preset["noise"]
    if u.noise_tolerance is None:
        A.append(f"Toleransi kebisingan/benturan diasumsikan {'rendah' if noise == 1 else 'sedang' if noise == 2 else 'tinggi'} untuk tipe tempat '{u.place or 'kos'}'. [P6]")
    if u.equipment is None:
        if u.place == "gym":
            equipment = set(preset["equipment"]); A.append("Alat gym dianggap lengkap (sesuai contoh gym komersial di ontologi).")
        else:
            equipment = set(); A.append("Alat belum disebutkan; dianggap tanpa alat.")
    else:
        equipment = set(u.equipment)
    sp = SpaceCtx(floor_m2=float(area), ceiling_m=float(ceiling), max_noise=int(noise), max_impact=int(noise),
                  equipment=equipment, indoor=(u.place != "luar"))
    # physiology
    fasting = bool(u.fasting)
    if u.fasting is None:
        A.append("Status puasa belum disebutkan; dianggap tidak berpuasa.")
    hours = u.hours_until_rehydration
    magrib = u.magrib or magrib_default
    ramadan_evening = u.ramadan_evening
    if fasting and not u.fluid_allowed and hours is None:
        if u.train_time:
            diff = hhmm_to_h(magrib) - hhmm_to_h(u.train_time)
            if diff <= 0:
                fasting, ramadan_evening = False, True
                A.append(f"Jam latihan {u.train_time} sudah lewat Magrib ({magrib}); dianggap sudah berbuka dan terhidrasi.")
            else:
                hours = round(diff, 2)
                A.append(f"Sisa waktu menuju berbuka {hours:g} jam (Magrib {magrib}{'' if u.magrib else ', bawaan; bisa diubah'}).")
        else:
            hours = 5.0
            A.append("Jam latihan saat puasa belum disebutkan; diasumsikan siang hari (±5 jam sebelum berbuka).")
    ph = select_phys(kb, fasting, u.fluid_allowed, hours, ramadan_evening)
    level = u.level or "Difficulty_Beginner"
    if u.level is None:
        A.append("Tingkat pengalaman dianggap pemula (pilihan paling aman).")
    goals = set(u.goals or []) or {"Goal_StrengthMaintenance"}
    if not u.goals:
        A.append("Tujuan latihan dianggap 'pemeliharaan kekuatan'.")
    injuries = set(u.injuries or [])
    if u.injuries is None:
        A.append("Riwayat cedera belum disebutkan; dianggap tidak ada. Beri tahu bila ada nyeri sendi.")
    return sp, ph, Profile(level, goals, injuries), A


def hints_for(kb: KB, res) -> list[str]:
    H = []
    excl = [v for v in res.evals.values() if v.status == "excluded"]
    missing_eq = Counter(kb.exercises[v.id].equipment for v in excl
                         if v.checks["P1"] and v.checks["R1"] and v.checks["R4"] and v.checks["R7"] and v.checks["R12"] and v.checks["GOAL"] and not v.checks["R13"])
    if missing_eq:
        eq, n = missing_eq.most_common(1)[0]
        H.append(f"Menambah '{kb.label(eq)}' akan membuka {n} latihan lagi.")
    if res.phys.dry_fasting and sum(1 for v in excl if v.checks["R8"]) >= 3:
        H.append("Beberapa latihan digugurkan karena puasa; latihan setelah berbuka (±3 jam setelah iftar) membuka pilihan yang lebih berat.")
    if sum(1 for v in excl if not v.checks["GOAL"] and v.checks["R9"]) >= 3:
        H.append("Beberapa latihan yang layak di ruanganmu tidak cocok dengan tujuan yang dipilih; coba tambahkan tujuan 'pemeliharaan kekuatan'.")
    if sum(1 for v in excl if v.checks["R6a"]) >= 5 and res.space.floor_m2 < 2.0:
        H.append("Ruang gerak di bawah 2 m² sangat membatasi; menggeser kursi/kasur agar tersedia ±2 m² membuka lebih banyak gerakan.")
    return H


def recommend(kb: KB, u: UserInput, magrib_default: str = "18:00", minutes: int | None = None) -> dict:
    sp, ph, pr, A = build_contexts(kb, u, magrib_default)
    res = evaluate(kb, sp, ph, pr)
    ranked = rank(kb, res)
    sess = compose(kb, res, ranked, minutes or u.duration_min)
    L = kb.label
    def ex_card(eid: str) -> dict:
        x = kb.exercises[eid]
        return {"id": eid, "label": x.label_id, "label_en": x.label_en, "description": x.description,
                "pattern": L(x.pattern), "equipment": L(x.equipment), "equipment_id": x.equipment,
                "primary_muscles": [L(m) for m in x.primary], "regions": [L(r) for r in x.regions],
                "floor_m2": x.floor_m2, "ceiling_m": x.ceiling_m, "rpe": x.rpe, "difficulty": L(x.difficulty)}
    rec_cards = []
    for r in ranked:
        e = res.evals[r.id]
        rec_cards.append({**ex_card(r.id), "score": r.score, "why": r.why, "rules": e.trace, "warnings": e.warnings})
    sess_items = [{**ex_card(it["exercise"]), **it, "warnings": res.evals[it["exercise"]].warnings} for it in sess["items"]]
    excluded = []
    for eid, e in res.evals.items():
        if e.status == "excluded":
            excluded.append({**ex_card(eid), "reasons": e.reasons, "rules": e.trace,
                             "substitutes": [{"id": s, "label": L(s)} for s in res.substitutes.get(eid, []) if res.evals[s].status == "recommended"]})
    excluded.sort(key=lambda d: d["label"])
    policies = sorted({t for e in res.evals.values() for t in e.trace if t.startswith("P")} | {"P3"} | ({"P5"} if any("[P5]" in a for a in A) else set()) | ({"P6"} if any("[P6]" in a for a in A) else set()))
    return {
        "context": {
            "space": {"floor_m2": sp.floor_m2, "ceiling_m": sp.ceiling_m, "max_noise": sp.max_noise, "max_impact": sp.max_impact,
                      "indoor": sp.indoor, "equipment": [{"id": q, "label": L(q)} for q in sorted(sp.equipment)]},
            "phys": {"preset": ph.preset, "preset_label": L(ph.preset), "fasting": ph.fasting, "fluid_allowed": ph.fluid_allowed,
                     "hours_until_rehydration": ph.hours_until_rehydration, "max_rpe": ph.max_rpe, "max_hydration_rank": ph.max_hyd,
                     "max_minutes": ph.max_minutes},
            "profile": {"level": pr.level, "level_label": L(pr.level), "goals": [{"id": g, "label": L(g)} for g in sorted(pr.goals)],
                        "injuries": [{"id": i, "label": L(i)} for i in sorted(pr.injuries)]},
        },
        "assumptions": A,
        "policies": [{"id": p, "text": POLICIES[p]} for p in policies],
        "adaptations": [{"id": a, "label": L(a), "description": kb.adaptations[a].description} for a in res.adaptations],
        "session": {**sess, "items": sess_items},
        "recommended": rec_cards,
        "excluded": excluded,
        "hints": hints_for(kb, res) if len(rec_cards) < 4 else [],
        "counts": {"recommended": len(rec_cards), "excluded": len(excluded), "total": len(res.evals)},
        "disclaimer": DISCLAIMER,
    }
