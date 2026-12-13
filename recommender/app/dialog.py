"""Chat dialogue manager: slot filling with ONE question per turn, slot correction at any time, and the
intents recommend / avoid / substitute / why_not / reset. Fully rule-based: no LLM is used anywhere."""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field

from .kb import KB
from .nlu import Parser
from .render import avoid_text, recommendation_text, substitute_text, why_not_text
from .service import UserInput, recommend

QUESTIONS = {
    "space": ("Kamu latihan di mana, dan berapa luas lantai kosong yang bisa dipakai? (contoh: “kamar kos 3x3”, “lantai kosong 2 m²”, “di gym”)",
              ["Kamar kos 3x3 m", "Lantai kosong 2 m²", "Di gym", "Di rumah, ruang luas"]),
    "equipment": ("Alat apa saja yang kamu punya?", ["Tanpa alat", "Resistance band", "Dumbbell", "Band dan dumbbell", "Matras dan kursi"]),
    "fasting": ("Apakah kamu sedang berpuasa saat jam latihan?", ["Ya, puasa", "Tidak puasa"]),
    "train_time": ("Jam berapa kamu berencana latihan? (Magrib bawaan 18:00, bisa diubah: “magrib 17.55”)",
                   ["Jam 10 pagi", "Jam 3 sore", "Menjelang buka", "Setelah tarawih"]),
    "level": ("Bagaimana pengalaman latihan kekuatanmu?", ["Pemula", "Menengah", "Lanjut"]),
    "goals": ("Apa tujuan utamamu?", ["Menjaga kekuatan", "Membesarkan otot", "Kekuatan maksimal", "Daya tahan otot"]),
    "injuries": ("Ada cedera atau nyeri sendi yang perlu diperhatikan?", ["Tidak ada cedera", "Nyeri lutut", "Nyeri punggung bawah", "Nyeri bahu", "Pergelangan tangan"]),
}
ORDER = ["space", "equipment", "fasting", "train_time", "level", "goals", "injuries"]
SLOT_LABEL = {"place": "tempat", "floor_area_m2": "lantai bebas", "room_area_m2": "luas kamar", "ceiling_m": "plafon",
              "noise_tolerance": "toleransi bising", "equipment": "alat", "fasting": "puasa", "fluid_allowed": "boleh minum",
              "ramadan_evening": "malam Ramadan", "train_time": "jam latihan", "magrib": "Magrib", "hours_until_rehydration": "jam ke berbuka",
              "level": "level", "goals": "tujuan", "injuries": "cedera", "duration_min": "durasi"}


@dataclass
class ChatState:
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    slots: dict = field(default_factory=dict)
    asked: str | None = None
    result: dict | None = None
    updated: float = field(default_factory=time.time)


def missing(slots: dict) -> str | None:
    for q in ORDER:
        if q == "space" and slots.get("place") not in ("gym", "luar", "rumah") and slots.get("floor_area_m2") is None and slots.get("room_area_m2") is None:
            return q
        if q == "equipment" and slots.get("equipment") is None and slots.get("place") != "gym":
            return q
        if q == "fasting" and slots.get("fasting") is None:
            return q
        if q == "train_time" and slots.get("fasting") and not slots.get("fluid_allowed") and slots.get("train_time") is None \
                and slots.get("hours_until_rehydration") is None:
            return q
        if q in ("level", "goals", "injuries") and slots.get(q) is None:
            return q
    return None


def merge(state: ChatState, new: dict) -> list[str]:
    s, changed = state.slots, []
    for k, v in new.items():
        if k == "equipment_add":
            cur = set(s.get("equipment") or []); nv = sorted(cur | set(v))
            if nv != s.get("equipment"):
                s["equipment"] = nv; changed.append("equipment")
        elif k == "equipment_remove":
            if s.get("equipment") is not None or v:
                nv = sorted(set(s.get("equipment") or []) - set(v))
                if nv != s.get("equipment"):
                    s["equipment"] = nv; changed.append("equipment")
        elif k == "injuries_add":
            nv = sorted(set(s.get("injuries") or []) | set(v))
            if nv != s.get("injuries"):
                s["injuries"] = nv; changed.append("injuries")
        elif k == "injuries_remove":
            nv = sorted(set(s.get("injuries") or []) - set(v))
            if nv != s.get("injuries"):
                s["injuries"] = nv; changed.append("injuries")
        else:
            if k == "floor_area_m2":
                s.pop("room_area_m2", None)
            if k == "room_area_m2":
                s.pop("floor_area_m2", None)
            if k == "fasting" and v is False:
                s.pop("hours_until_rehydration", None)
            if k == "train_time":
                s.pop("hours_until_rehydration", None)
            if k == "hours_until_rehydration":
                s.pop("train_time", None)
            if s.get(k) != v:
                s[k] = v; changed.append(k)
    return sorted(set(changed))


def describe(kb: KB, slots: dict, keys: list[str]) -> str:
    parts = []
    for k in keys:
        v = slots.get(k)
        if k in ("equipment", "goals", "injuries"):
            v = ", ".join(kb.label(x) for x in v) if v else ("tanpa alat" if k == "equipment" else "tidak ada")
        elif k == "level":
            v = kb.label(v)
        elif k == "fasting":
            v = "ya" if v else "tidak"
        elif k in ("floor_area_m2", "room_area_m2"):
            v = f"{v:g} m²"
        elif k == "ceiling_m":
            v = f"{v:g} m"
        elif k == "hours_until_rehydration":
            v = f"±{v:g} jam"
        elif k in ("fluid_allowed", "ramadan_evening"):
            if not v:
                continue
            v = "ya"
        parts.append(f"{SLOT_LABEL.get(k, k)}: {v}")
    return "Dicatat — " + "; ".join(parts) + "." if parts else ""


class DialogManager:
    def __init__(self, kb: KB, parser: Parser, magrib_default: str):
        self.kb, self.parser, self.magrib = kb, parser, magrib_default

    def _ask(self, state: ChatState, q: str, prefix: str = "") -> dict:
        state.asked = q
        text, qr = QUESTIONS[q]
        return {"reply": (prefix + "\n" if prefix else "") + text, "quick_replies": qr}

    def _run(self, state: ChatState) -> dict:
        u = UserInput(**{k: v for k, v in state.slots.items() if k in UserInput.model_fields})
        state.result = recommend(self.kb, u, self.magrib)
        return state.result

    def handle(self, state: ChatState, message: str) -> dict:
        state.updated = time.time()
        pr = self.parser.parse(message, state.asked)
        if pr.intent == "reset":
            state.slots, state.result, state.asked = {}, None, None
            return {**self._ask(state, "space", "Profil dihapus. Kita mulai lagi.")}
        slots = pr.slots
        changed = merge(state, slots)
        ack = describe(self.kb, state.slots, changed)
        if pr.intent in ("why_not", "substitute", "avoid"):
            res = self._run(state)
            note = "" if missing(state.slots) is None else " (sebagian profil belum lengkap; asumsi ditampilkan di panel)"
            if pr.intent == "why_not":
                text = why_not_text(self.kb, res, pr.exercise)
            elif pr.intent == "substitute":
                text = substitute_text(self.kb, res, pr.exercise)
            else:
                text = avoid_text(res)
            return {"reply": (ack + "\n" if ack else "") + text + note, "quick_replies": self._followups(res), "result": res}
        if pr.intent == "help":
            return {"reply": "Ceritakan ruang, alat, status puasa, level, tujuan, dan cedera. Kamu bisa bertanya “kenapa push up tidak muncul?”, "
                             "“pengganti barbell squat”, “apa yang harus dihindari?”, atau mengoreksi data kapan saja (“ternyata saya punya dumbbell”).",
                    "quick_replies": ["Mulai", "Reset"]}
        nxt = missing(state.slots)
        if nxt and not (pr.intent == "recommend" and "langsung" in message.lower()):
            if pr.empty and not slots:
                return {**self._ask(state, nxt, "Maaf, saya belum menangkap maksudmu.")}
            prefix = ack or ("Halo! Saya bantu menyusun latihan kekuatan sesuai ruang, alat, dan kondisimu." if pr.intent in ("greeting", "recommend", None) and not state.slots else "")
            return {**self._ask(state, nxt, prefix)}
        if state.result is not None and not changed and pr.intent not in ("recommend",):
            if pr.intent == "thanks":
                return {"reply": "Sama-sama! Semoga latihannya lancar.", "quick_replies": self._followups(state.result)}
            if pr.empty:
                return {"reply": "Maaf, saya belum menangkap maksudmu. Coba tanyakan alasan, pengganti, atau koreksi datamu.",
                        "quick_replies": self._followups(state.result)}
        state.asked = None
        had_result = state.result is not None
        res = self._run(state)
        head = (ack + "\n" if ack else "") + ("Rekomendasi diperbarui." if changed and had_result else "")
        text = recommendation_text(res)
        return {"reply": (head + "\n" if head.strip() else "") + text, "quick_replies": self._followups(res), "result": res}

    def _followups(self, res: dict) -> list[str]:
        q = ["Apa yang harus dihindari?"]
        exc = [e for e in res["excluded"] if e["substitutes"]]
        if exc:
            q.append(f"Pengganti {exc[0]['label']}?")
        if res["excluded"]:
            q.append(f"Kenapa {res['excluded'][0]['label']} tidak muncul?")
        owned = {e["id"] for e in res["context"]["space"]["equipment"]}
        for eid, txt in (("Equip_ResistanceBand", "Ternyata saya punya resistance band"), ("Equip_AdjustableDumbbell", "Ternyata saya punya dumbbell"),
                         ("Equip_SturdyChairOrBedEdge", "Ternyata ada kursi kokoh")):
            if eid not in owned:
                q.append(txt); break
        q.append("Reset")
        return q[:5]


class SessionStore:
    def __init__(self, ttl_s: int = 3600, max_sessions: int = 2000):
        self.ttl, self.max, self._d = ttl_s, max_sessions, {}

    def get(self, sid: str | None) -> ChatState:
        now = time.time()
        for k in [k for k, v in self._d.items() if now - v.updated > self.ttl]:
            self._d.pop(k, None)
        if sid and sid in self._d:
            return self._d[sid]
        if len(self._d) >= self.max:
            self._d.pop(min(self._d, key=lambda k: self._d[k].updated))
        st = ChatState()
        self._d[st.id] = st
        return st
