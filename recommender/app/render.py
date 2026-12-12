"""All exercise names, numbers, warnings and the disclaimer shown to users are rendered here by code from the
engine output."""
from __future__ import annotations

from .kb import KB


def fmt_rx(rx: dict) -> str:
    reps = f"{rx['reps_min']}–{rx['reps_max']} {'detik' if rx['unit'] == 'detik' else 'repetisi'}"
    return f"{rx['sets']} set × {reps}, istirahat {rx['rest_s']} dtk, RPE ≤ {rx['target_rpe']:g}, tempo {rx['tempo']}"


def recommendation_text(res: dict) -> str:
    c = res["context"]; s = res["session"]
    lines = []
    lines.append(f"Konteks: lantai bebas {c['space']['floor_m2']:g} m², plafon {c['space']['ceiling_m']:g} m, "
                 f"kondisi '{c['phys']['preset_label']}' (batas RPE {c['phys']['max_rpe']:g}, sesi ≤ {c['phys']['max_minutes']} menit).")
    if not s["items"]:
        lines.append("Belum ada latihan yang lolos semua aturan untuk kondisi ini.")
        for h in res["hints"]:
            lines.append(f"• Saran: {h}")
        return "\n".join(lines)
    lines.append(f"Sesi ({s['estimated_minutes']:g} menit termasuk pemanasan {s['warmup_minutes']} menit):")
    for i, it in enumerate(s["items"], 1):
        lines.append(f"{i}. {it['label']} — {fmt_rx(it['rx'])}")
    if res["adaptations"]:
        lines.append("Penyesuaian dari ontologi: " + "; ".join(a["label"] for a in res["adaptations"]) + ".")
    nwarn = sum(1 for it in s["items"] if it["warnings"])
    if nwarn:
        lines.append(f"⚠ {nwarn} latihan punya peringatan (lihat kartu).")
    lines.append(f"{res['counts']['recommended']} latihan lolos, {res['counts']['excluded']} tidak direkomendasikan (alasan tersedia).")
    if res["hints"]:
        lines.append("Saran: " + " ".join(res["hints"]))
    lines.append("Catatan: bukan nasihat medis; angka perlu divalidasi instruktur.")
    return "\n".join(lines)


def why_not_text(kb: KB, res: dict, ex_id: str) -> str:
    label = kb.exercises[ex_id].label_id
    sess_ids = [it["id"] for it in res["session"]["items"]]
    rec = {r["id"]: (i, r) for i, r in enumerate(res["recommended"], 1)}
    if ex_id in sess_ids:
        return f"{label} sudah ada di sesimu."
    if ex_id in rec:
        i, _ = rec[ex_id]
        return (f"{label} lolos semua aturan (peringkat {i} dari {len(rec)}), tetapi tidak masuk sesi karena batas durasi "
                f"{res['session']['budget_minutes']} menit dan penyeimbangan pola gerak.")
    for e in res["excluded"]:
        if e["id"] == ex_id:
            txt = f"{label} tidak direkomendasikan karena: " + "; ".join(e["reasons"]) + f". (aturan: {', '.join(e['rules'])})"
            if e["substitutes"]:
                txt += " Penggantinya: " + ", ".join(s["label"] for s in e["substitutes"]) + "."
            return txt
    return f"Saya tidak menemukan {label} di katalog."


def substitute_text(kb: KB, res: dict, ex_id: str) -> str:
    x = kb.exercises[ex_id]
    for e in res["excluded"]:
        if e["id"] == ex_id:
            if e["substitutes"]:
                return (f"Pengganti {x.label_id} (pola gerak dan otot utama sama, layak di kondisimu): "
                        + ", ".join(s["label"] for s in e["substitutes"]) + ".")
            same = [r["label"] for r in res["recommended"] if kb.exercises[r["id"]].pattern == x.pattern]
            if same:
                return f"Tidak ada pengganti dengan otot utama sama; latihan berpola gerak sama yang layak: {', '.join(same)}."
            return (f"Belum ada pengganti untuk {x.label_id} di kondisimu (pola '{kb.label(x.pattern)}' tidak tersedia). "
                    + (" ".join(res["hints"]) if res["hints"] else ""))
    others = [r["label"] for r in res["recommended"] if kb.exercises[r["id"]].pattern == x.pattern and r["id"] != ex_id]
    return f"{x.label_id} sudah layak untukmu." + (f" Alternatif berpola sama: {', '.join(others)}." if others else "")


def avoid_text(res: dict) -> str:
    groups = {"Ruang/alat": [], "Kondisi puasa": [], "Cedera": [], "Level/tujuan": []}
    for e in res["excluded"]:
        r = set(e["rules"])
        if "R13" in r:
            groups["Cedera"].append(e["label"])
        elif r & {"R8a", "R8b", "R7"}:
            groups["Kondisi puasa"].append(e["label"])
        elif r & {"R6a", "R6b", "R6c", "R6d", "P1"}:
            groups["Ruang/alat"].append(e["label"])
        else:
            groups["Level/tujuan"].append(e["label"])
    lines = ["Yang sebaiknya dihindari pada kondisimu (alasan per latihan ada di daftar 'Tidak direkomendasikan'):"]
    for k, v in groups.items():
        if v:
            lines.append(f"• {k}: {', '.join(v[:8])}{' …' if len(v) > 8 else ''}")
    return "\n".join(lines)
