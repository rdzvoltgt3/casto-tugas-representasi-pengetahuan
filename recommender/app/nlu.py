"""Rule-based Indonesian parser. Extracts an intent and slot values from one utterance.
Equipment synonyms are built from the ontology labels (rdfs:label @id/@en, skos:altLabel) plus a small
colloquial synonym list; values are always ontology individual ids."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .kb import KB

NEG = r"(?:tidak|tdk|nggak|ngga|nggk|gak|ga|enggak|engga|ndak|tak|bukan|tanpa|belum|no)"
NUMW = {"satu": 1, "dua": 2, "tiga": 3, "empat": 4, "lima": 5, "enam": 6, "tujuh": 7, "delapan": 8, "sembilan": 9, "sepuluh": 10,
        "setengah": 0.5}

EQUIP_EXTRA = {
    "Equip_ResistanceBand": ["resistance band", "band", "karet", "pita resistensi", "elastic band", "tali karet", "loop band", "mini band"],
    "Equip_AdjustableDumbbell": ["dumbbell", "dumbell", "dumbel", "dambel", "halter", "barbel kecil"],
    "Equip_Kettlebell": ["kettlebell", "kettle bell", "ketel bel"],
    "Equip_ExerciseMat": ["matras", "yoga mat", "mat yoga", "alas yoga", "karpet"],
    "Equip_SturdyChairOrBedEdge": ["kursi", "tepi kasur", "pinggir kasur", "kasur", "ranjang", "dipan", "bangku kecil", "sofa"],
    "Equip_DoorframePullUpBar": ["pull up bar", "pullup bar", "palang pull up", "palang pintu", "palang", "bar pintu", "tiang pull up"],
    "Equip_BarbellAndRack": ["barbell", "barbel", "squat rack", "rak squat", "rack"],
    "Equip_FlatWeightBench": ["bench", "bangku beban", "bangku bench"],
    "Equip_PlyometricBox": ["plyo box", "box lompat", "kotak lompat", "kotak pliometrik"],
    "Equip_CableMachine": ["mesin kabel", "cable machine", "lat pulldown", "kabel"],
    "Equip_LegPressMachine": ["leg press", "mesin leg press"],
}
EX_EXTRA = {
    "Ex_BarbellBackSquat": ["back squat", "squat barbel", "squat barbell", "barbell squat"],
    "Ex_ConventionalBarbellDeadlift": ["deadlift barbel", "deadlift barbell", "deadlift konvensional", "deadlift"],
    "Ex_BarbellBenchPress": ["bench press"],
    "Ex_StandingBarbellOverheadPress": ["overhead press barbel", "overhead press barbell", "ohp", "military press"],
    "Ex_BarbellBentOverRow": ["bent over row", "barbell row", "row barbel"],
    "Ex_LatPulldownMachine": ["lat pulldown", "pulldown", "lat pull down"],
    "Ex_LegPressMachine": ["leg press"],
    "Ex_PlyometricBoxJump": ["box jump"],
    "Ex_HighIntensityBurpee": ["burpee", "burpees"],
    "Ex_JumpSquat": ["jump squat", "squat lompat", "squat jump"],
    "Ex_StandardPushUp": ["push up", "pushup", "push up biasa"],
    "Ex_InclinePushUp": ["incline push up", "push up incline", "push up miring"],
    "Ex_PikePushUp": ["pike push up", "pike pushup"],
    "Ex_BodyweightSquat": ["bodyweight squat", "squat biasa", "air squat", "squat"],
    "Ex_IsometricWallSit": ["wall sit", "duduk di dinding"],
    "Ex_GluteBridge": ["glute bridge", "bridge"],
    "Ex_SingleLegGluteBridge": ["single leg glute bridge", "glute bridge satu kaki"],
    "Ex_BulgarianSplitSquat": ["bulgarian split squat", "split squat", "bulgarian"],
    "Ex_ForearmPlank": ["plank"],
    "Ex_DeadBugCoreHold": ["dead bug", "deadbug"],
    "Ex_DoorframePullUp": ["pull up", "pullup", "chin up"],
    "Ex_ResistanceBandSeatedRow": ["band row", "seated row", "row band"],
    "Ex_ResistanceBandChestPress": ["band chest press", "chest press band", "chest press"],
    "Ex_ResistanceBandRomanianDeadlift": ["romanian deadlift", "rdl"],
    "Ex_ResistanceBandBicepsCurl": ["band curl", "biceps curl", "bicep curl", "curl"],
    "Ex_HalfKneelingBandOverheadPress": ["band overhead press", "overhead press band", "overhead press"],
    "Ex_DumbbellGobletSquat": ["goblet squat"],
    "Ex_DumbbellFloorPress": ["floor press"],
    "Ex_DumbbellHammerCurl": ["hammer curl"],
    "Ex_DumbbellOneArmRow": ["dumbbell row", "one arm row", "row dumbbell"],
}
INJURY_PAT = {
    "Injury_KneePatellofemoralPain": r"lutut|dengkul|patella",
    "Injury_LowerBackLumbarStrain": r"punggung bawah|pinggang|lumbal|lumbar|boyok|low back",
    "Injury_ShoulderImpingement": r"bahu|pundak|shoulder|rotator",
    "Injury_WristTendonitis": r"pergelangan tangan|pergelangan|wrist",
}
GOAL_PAT = {
    "Goal_MaximalStrength": r"kekuatan maksimal|kuat maksimal|angkat berat|strength|powerlift|lebih kuat|kekuatan otot|jadi kuat|makin kuat",
    "Goal_MuscleHypertrophy": r"hipertrofi|hypertrophy|otot besar|membesarkan otot|besarin otot|massa otot|bulking|membentuk otot|bentuk badan|kekar",
    "Goal_MuscularEndurance": r"daya tahan|endurance|tahan lama|stamina otot|ketahanan otot",
    "Goal_ExplosivePower": r"daya ledak|eksplosif|explosive|power|lompat lebih tinggi",
    "Goal_StrengthMaintenance": r"menjaga|jaga otot|mempertahankan|pertahankan|maintain|maintenance|pemeliharaan|tetap bugar|biar tetap|tidak hilang otot|jaga kebugaran",
}
LEVEL_PAT = {
    "Difficulty_Beginner": r"pemula|newbie|baru mulai|baru belajar|belum pernah|jarang latihan|beginner|awam",
    "Difficulty_Intermediate": r"menengah|intermediate|sudah rutin|lumayan rutin|setahun|1 tahun|sudah biasa",
    "Difficulty_Advanced": r"mahir|advanced|lanjut|bertahun|sudah lama|atlet|expert",
}
PLACE_PAT = [("luar", r"taman|lapangan|outdoor|luar ruang|halaman|pantai"),
             ("rumah", r"home gym|garasi|rumah|teras|ruang tamu"), ("hotel", r"hotel|penginapan|homestay|villa"),
             ("kos", r"kos(?:t|an|-kosan)?\b|indekos|asrama|kamar"), ("gym", r"\bgym\b|fitness|pusat kebugaran|tempat fitnes"),
             ]
INTENTS = [
    ("reset", r"\b(reset|ulang dari awal|mulai (?:lagi|ulang|dari awal)|dari awal|hapus semua|ganti profil)\b"),
    ("help", r"\b(bantuan|help|bisa apa|cara pakai|panduan)\b"),
]


@dataclass
class ParseResult:
    intent: str | None = None
    exercise: str | None = None
    slots: dict = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    @property
    def empty(self) -> bool:
        return not self.slots and self.intent is None and self.exercise is None


def normalize(text: str) -> str:
    t = text.lower()
    t = t.replace("m²", "m2").replace("²", "2").replace("–", "-").replace("’", "'")
    t = re.sub(r"(\d),(\d)", r"\1.\2", t)
    t = re.sub(r"(?<=[a-z])-(?=[a-z])", " ", t)           # push-up -> push up
    t = re.sub(r"[!?;\"()]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _num(s: str) -> float:
    return float(NUMW.get(s, s))


def is_negated(t: str, start: int, window: int = 22) -> bool:
    pre = t[max(0, start - window):start]
    return re.search(rf"\b{NEG}\b[^.,]*$", pre) is not None


class Parser:
    def __init__(self, kb: KB):
        self.kb = kb
        self.equip_alias: list[tuple[str, str]] = []
        for eid, v in kb.equipment.items():
            if eid == "Equip_None":
                continue
            names = {v.label_id.lower(), v.label_en.lower(), *[a.lower() for a in v.extra.get("alt", [])], *EQUIP_EXTRA.get(eid, [])}
            for n in names:
                n = normalize(re.sub(r"\(.*?\)", "", n)).strip()
                if len(n) >= 3:
                    self.equip_alias.append((n, eid))
        self.equip_alias.sort(key=lambda x: -len(x[0]))
        self.ex_alias: list[tuple[str, str]] = []
        for eid, x in kb.exercises.items():
            names = {normalize(re.sub(r"\(.*?\)", "", x.label_id)), normalize(re.sub(r"\(.*?\)", "", x.label_en)), *EX_EXTRA.get(eid, [])}
            for n in names:
                if len(n) >= 3:
                    self.ex_alias.append((normalize(n), eid))
        self.ex_alias.sort(key=lambda x: -len(x[0]))

    # ---------------------------------------------------------------- helpers
    def find_exercise(self, t: str) -> str | None:
        hit = self.find_exercise_span(t)
        return hit[0] if hit else None

    def find_exercise_span(self, t: str):
        for alias, eid in self.ex_alias:
            m = re.search(rf"\b{re.escape(alias)}\b", t)
            if m:
                return eid, m.start(), m.end()
        return None

    def _equipment(self, t: str, out: dict) -> str:
        if re.search(rf"\b(?:tanpa alat|{NEG} (?:punya|ada) alat(?: apa ?apa)?|cuma (?:badan|berat badan)|hanya berat badan|bodyweight saja|alat (?:tidak|nggak|ga) ada)\b", t):
            out["equipment"] = []
        add, rem, taken = set(), set(), []
        for alias, eid in self.equip_alias:
            for m in re.finditer(rf"\b{re.escape(alias)}\b", t):
                if any(a <= m.start() < b for a, b in taken):
                    continue
                taken.append((m.start(), m.end()))
                (rem if is_negated(t, m.start()) else add).add(eid)
        if add:
            out["equipment_add"] = sorted(add)
        if rem:
            out["equipment_remove"] = sorted(rem - add)
        for a, b in sorted(taken, reverse=True):          # blank out equipment words (e.g. 'lat pulldown')
            t = t[:a] + " " * (b - a) + t[b:]
        return t

    def _space(self, t: str, out: dict, expect: str | None) -> str:
        m = re.search(r"(?:plafon|langit langit|langit2|atap)\D{0,14}?(\d+(?:\.\d+)?)\s*(cm|m|meter)?", t)
        if m:
            v = float(m.group(1)); v = v / 100 if (m.group(2) == "cm" or v > 20) else v
            if 1.0 < v <= 20:
                out["ceiling_m"] = v
            t = t[:m.start()] + " " * (m.end() - m.start()) + t[m.end():]
        elif re.search(r"plafon(?:nya)? (?:rendah|pendek)", t):
            out["ceiling_m"] = 2.2; out.setdefault("_notes", []).append("plafon rendah -> 2.2 m")
        free_ctx = r"(?:lantai|area|ruang|space)\s*(?:yang\s*)?(?:kosong|bebas|gerak|latihan|tersisa)"
        nums = r"(\d+(?:\.\d+)?|satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|sepuluh|setengah)"
        m = re.search(rf"{nums}\s*(?:m|meter|mtr)?\s*(?:x|×|\*|kali)\s*{nums}\s*(?:m\b|meter|mtr)?", t)
        if m:
            a, b = _num(m.group(1)), _num(m.group(2))
            if 0 < a <= 30 and 0 < b <= 30:
                key = "floor_area_m2" if re.search(free_ctx, t[max(0, m.start() - 30):m.start()]) else "room_area_m2"
                out[key] = round(a * b, 2)
            t = t[:m.start()] + " " * (m.end() - m.start()) + t[m.end():]
        m = re.search(rf"{nums}\s*(?:m2|meter persegi|meter2|mtr2|m\^2|meter kuadrat)", t)
        if m:
            v = _num(m.group(1))
            before = t[max(0, m.start() - 30):m.start()]
            room = re.search(r"(?:luas )?(?:kamar|ruangan|kos|rumah)\w*\s*(?:saya|aku|ku)?\s*(?:luas(?:nya)?)?\s*$", before) and not re.search(free_ctx, before)
            out["room_area_m2" if room else "floor_area_m2"] = v
        elif expect == "space":
            m2 = re.fullmatch(r"\s*(?:sekitar|kira kira|±)?\s*(\d+(?:\.\d+)?)\s*(?:m|meter)?\s*", t)
            if m2:
                out["floor_area_m2"] = float(m2.group(1))
        return t

    def _time(self, t: str, out: dict):
        m = re.search(r"(?:magrib|maghrib|buka puasa|berbuka|waktu buka)\D{0,15}?(\d{1,2})[.:](\d{2})", t)
        if m and 0 <= int(m.group(1)) <= 23:
            out["magrib"] = f"{int(m.group(1)):02d}:{m.group(2)}"
            t = t[:m.start()] + " " * (m.end() - m.start()) + t[m.end():]
        if re.search(r"(?:setelah|habis|sesudah|selesai|abis) (?:sholat |salat |shalat )?tarawih", t):
            out.update(fasting=False, ramadan_evening=True, train_time="20:30"); return
        if re.search(r"(?:setelah|habis|sesudah|abis) (?:buka|berbuka|iftar|magrib|maghrib)|malam (?:hari|setelah buka)", t):
            out.update(fasting=False, ramadan_evening=True); return
        m = re.search(r"(\d+(?:\.\d+)?|satu|dua|tiga|setengah)\s*jam sebelum (?:buka|berbuka|magrib|maghrib|iftar)", t)
        if m:
            out.update(hours_until_rehydration=_num(m.group(1)), fasting=True); return
        if re.search(r"menjelang (?:buka|berbuka|magrib|maghrib)|jelang buka|sebelum (?:buka|berbuka|magrib|maghrib)|ngabuburit", t):
            out.update(hours_until_rehydration=1.0, fasting=True); return
        m = re.search(r"(?:jam|pukul)\s*(\d{1,2})(?:[.:](\d{2}))?\s*(pagi|siang|sore|petang|malam|subuh)?", t) or \
            re.search(r"\b(\d{1,2}):(\d{2})\b\s*(pagi|siang|sore|petang|malam)?", t)
        if m:
            h, mi, part = int(m.group(1)), int(m.group(2) or 0), m.group(3)
            if part in ("siang",) and h < 11: h += 12
            if part in ("sore", "petang") and h < 12: h += 12
            if part == "malam" and h < 12: h = 0 if h == 12 else h + 12
            if part == "pagi" and h == 12: h = 0
            if 0 <= h <= 23 and 0 <= mi <= 59:
                out["train_time"] = f"{h:02d}:{mi:02d}"
            return
        if re.search(r"(?:setelah|habis|sesudah) (?:sahur|subuh)", t):
            out["train_time"] = "05:30"
        elif re.search(r"\b(?:siang hari|tengah hari|siang)\b", t) and not re.search(r"selamat siang", t):
            out["train_time"] = "12:00"
        elif re.search(r"\bsore\b", t):
            out["train_time"] = "16:00"

    # ---------------------------------------------------------------- main
    def parse(self, text: str, expect: str | None = None) -> ParseResult:
        t = normalize(text)
        res = ParseResult()
        out: dict = {}
        for name, pat in INTENTS:
            if re.search(pat, t):
                res.intent = name
                break
        if res.intent == "reset":
            return res
        hit = self.find_exercise_span(t)
        if hit:   # an equipment phrase that contains an exercise alias ("pull up bar") is equipment, not an exercise
            for alias, _ in self.equip_alias:
                for m in re.finditer(rf"\b{re.escape(alias)}\b", t):
                    if m.start() <= hit[1] and hit[2] <= m.end() and (m.end() - m.start()) > (hit[2] - hit[1]):
                        hit = None
                        break
                if hit is None:
                    break
        ex = hit[0] if hit else None
        if ex and re.search(r"\b(?:kenapa|mengapa|kok)\b", t):
            res.intent, res.exercise = "why_not", ex
        elif ex and re.search(r"\b(?:pengganti|penggantinya|ganti|gantinya|alternatif|substitusi|selain)\b", t):
            res.intent, res.exercise = "substitute", ex
        elif re.search(r"\b(?:hindari|dihindari|menghindari|tidak boleh dilakukan|dilarang|berbahaya|bahaya|tidak cocok)\b", t) \
                or re.search(r"(?:latihan|gerakan) (?:apa|mana) (?:saja )?yang (?:jangan|tidak boleh|harus dihindari)", t):
            res.intent = res.intent or "avoid"
        elif re.search(r"\b(?:rekomendasi|rekomendasikan|sarankan|saran|latihan apa|program|buatkan|bikinkan|susun|jadwal|menu latihan|kasih latihan|mau latihan|ingin latihan|pengen latihan|mulai)\b", t):
            res.intent = res.intent or "recommend"
        elif re.search(r"^(?:hai|halo|hallo|hi|hello|hey|assalamualaikum|selamat (?:pagi|siang|sore|malam))\b", t):
            res.intent = res.intent or "greeting"
        elif re.search(r"^(?:terima kasih|makasih|thanks|thx)", t):
            res.intent = "thanks"
        if ex and res.intent not in ("why_not", "substitute"):
            res.exercise = ex
        base = t if not hit else t[:hit[1]] + " " * (hit[2] - hit[1]) + t[hit[2]:]   # exercise names are not equipment ownership
        work = self._equipment(base, out)
        work = self._space(work, out, expect)
        for place, pat in PLACE_PAT:
            if re.search(pat, work):
                out["place"] = place
                break
        if re.search(rf"(?:{NEG} boleh (?:berisik|bising|gaduh)|takut berisik|tetangga|dinding tipis|harus (?:tenang|senyap)|jangan berisik|lantai (?:atas|kayu))", work):
            out["noise_tolerance"] = 1
        elif re.search(r"(?:boleh berisik|bebas berisik|tidak masalah berisik|gak masalah berisik|boleh bising)", work):
            out["noise_tolerance"] = 3
        # fasting
        if re.search(rf"\b(?:{NEG}\s+(?:sedang\s+|lagi\s+)?(?:puasa|berpuasa|shaum)|bukan bulan puasa|lagi libur puasa)\b", work):
            out["fasting"] = False
        elif re.search(r"\b(?:puasa|berpuasa|shaum|saum|ramadan|ramadhan)\b", work):
            out["fasting"] = True
            out["fluid_allowed"] = bool(re.search(r"intermittent|\bif\b|16[:.]8|boleh minum|tetap minum|masih minum", work))
        elif expect == "fasting":
            if re.fullmatch(r"(?:ya|iya|iyaa|yes|y|betul|benar|lagi|sedang|yup)\b.*", work):
                out["fasting"] = True; out["fluid_allowed"] = False
            elif re.fullmatch(rf"{NEG}\b.*", work):
                out["fasting"] = False
        self._time(work, out)
        # level, goals
        for lvl, pat in LEVEL_PAT.items():
            if re.search(pat, work):
                out["level"] = lvl
                break
        goals = [g for g, pat in GOAL_PAT.items() if (mm := re.search(pat, work)) and not is_negated(work, mm.start())]
        if goals:
            out["goals"] = goals
        # injuries (with negation)
        if re.search(rf"\b(?:{NEG} (?:ada )?(?:cedera|cidera|keluhan|sakit)|tanpa cedera|sehat walafiat|bebas cedera)\b", work) or \
                (expect == "injuries" and re.fullmatch(rf"(?:{NEG}|aman|sehat|none|nihil|-)\b.*", work)):
            out["injuries"] = []
        inj_add, inj_rem = [], []
        for iid, pat in INJURY_PAT.items():
            m = re.search(pat, work)
            if m:
                post = work[m.end():m.end() + 25]
                if is_negated(work, m.start()) or re.search(r"^\s*(?:saya |ku |aku )?(?:(?:sudah|udah)\s+)?(?:sembuh|tidak sakit|ga sakit|gak sakit|nggak sakit|aman|baik|sehat|oke|ok)\b", post):
                    inj_rem.append(iid)
                else:
                    inj_add.append(iid)
        if inj_add:
            out["injuries_add"] = inj_add
            out.pop("injuries", None)   # "tidak ada cedera lain selain lutut" -> the positive mention wins
        if inj_rem:
            out["injuries_remove"] = inj_rem
        if expect == "equipment" and "equipment" not in out and "equipment_add" not in out and re.fullmatch(rf"(?:{NEG}|nihil|none|-)\b.*", work):
            out["equipment"] = []
        m = re.search(r"(\d{2,3})\s*(?:menit|mnt|min)\b", work)
        if m and 10 <= int(m.group(1)) <= 180:
            out["duration_min"] = int(m.group(1))
        res.notes = out.pop("_notes", [])
        res.slots = out
        return res
