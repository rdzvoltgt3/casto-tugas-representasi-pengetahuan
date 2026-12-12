"""Conversation-flow tests."""
from app.dialog import DialogManager, ChatState, ORDER


def dm(kb, parser):
    return DialogManager(kb, parser, "18:00")


def talk(d, st, *msgs):
    out = None
    for m in msgs:
        out = d.handle(st, m)
    return out


def test_one_question_per_turn_in_order(kb, parser):
    d, st = dm(kb, parser), ChatState()
    asked = []
    for msg in ["halo", "kos 3x3", "punya band", "ya", "jam 3 sore", "pemula", "menjaga kekuatan"]:
        out = d.handle(st, msg)
        assert "result" not in out
        assert out["reply"].count("?") == 1          # exactly one question
        asked.append(st.asked)
    assert asked == ["space", "equipment", "fasting", "train_time", "level", "goals", "injuries"]
    out = d.handle(st, "tidak ada cedera")
    assert "result" in out and out["result"]["session"]["items"]
    assert out["result"]["context"]["phys"]["preset"] == "Phys_RamadanDaytime_Midday"


def test_single_sentence_fills_everything(kb, parser):
    d, st = dm(kb, parser), ChatState()
    out = d.handle(st, "kos 3x3, punya band dan dumbbell, puasa, latihan jam 3 sore, pemula, menjaga kekuatan, tidak ada cedera")
    assert "result" in out
    labels = [i["id"] for i in out["result"]["session"]["items"]]
    assert labels and all(out["result"]["recommended"])


def test_correction_reruns_and_changes_result(kb, parser):
    d, st = dm(kb, parser), ChatState()
    out1 = d.handle(st, "kos 3x3, tanpa alat, tidak puasa, pemula, menjaga kekuatan, tidak ada cedera")
    n1 = out1["result"]["counts"]["recommended"]
    out2 = d.handle(st, "ternyata saya punya resistance band")
    assert "Rekomendasi diperbarui" in out2["reply"]
    assert out2["result"]["counts"]["recommended"] > n1


def test_time_after_magrib_means_fed(kb, parser):
    d, st = dm(kb, parser), ChatState()
    out = talk(d, st, "kos 3x3, tanpa alat, puasa, pemula, menjaga kekuatan, tidak ada cedera", "jam 7 malam")
    assert out["result"]["context"]["phys"]["fasting"] is False


def test_menjelang_buka_and_magrib_override(kb, parser):
    d, st = dm(kb, parser), ChatState()
    out = talk(d, st, "kos 3x3, tanpa alat, puasa menjelang buka, pemula, menjaga kekuatan, tidak ada cedera")
    assert out["result"]["context"]["phys"]["preset"] == "Phys_RamadanDaytime_PreIftar"
    out = talk(d, st, "jam 16.45", "magrib jam 17.30")
    assert out["result"]["context"]["phys"]["preset"] == "Phys_RamadanDaytime_PreIftar"   # 0.75 h left
    out = d.handle(st, "magrib jam 18.30")
    assert out["result"]["context"]["phys"]["preset"] == "Phys_RamadanDaytime_Midday"     # 1.75 h left (> 1.5)


def test_after_tarawih_post_iftar_preset(kb, parser):
    d, st = dm(kb, parser), ChatState()
    out = d.handle(st, "kos 3x3, band, setelah tarawih, menengah, membesarkan otot, tidak ada cedera")
    assert out["result"]["context"]["phys"]["preset"] == "Phys_RamadanPostIftar_Evening"


def test_why_not_substitute_avoid(kb, parser):
    d, st = dm(kb, parser), ChatState()
    d.handle(st, "kos 3x3, band dan dumbbell, puasa jam 3 sore, pemula, menjaga kekuatan, nyeri punggung bawah")
    w = d.handle(st, "kenapa barbell back squat tidak muncul?")["reply"]
    assert "R6a" in w and "R13" in w and "Pengganti" in w
    s = d.handle(st, "pengganti deadlift")["reply"]
    assert "Romanian Deadlift Pita Resistensi" in s or "Glute Bridge" in s
    a = d.handle(st, "apa yang harus dihindari?")["reply"]
    assert "Cedera" in a and "Kondisi puasa" in a


def test_reset_and_unknown(kb, parser):
    d, st = dm(kb, parser), ChatState()
    d.handle(st, "kos 3x3, tanpa alat")
    out = d.handle(st, "reset")
    assert st.slots == {} and st.asked == "space"
    out = d.handle(st, "qwerty asdf")
    assert "belum menangkap" in out["reply"] and st.asked == "space"


def test_injury_excludes_and_warns(kb, parser):
    d, st = dm(kb, parser), ChatState()
    out = d.handle(st, "di gym, tidak puasa, pemula, menjaga kekuatan, lutut sakit")
    rec = {r["id"] for r in out["result"]["recommended"]}
    assert "Ex_BodyweightSquat" not in rec                         # knee stress -> R13 (P2)
    ex = {e["id"]: e for e in out["result"]["excluded"]}
    assert "R13" in ex["Ex_BodyweightSquat"]["rules"] and "P2" in ex["Ex_BodyweightSquat"]["rules"]


def test_empty_result_gives_hints(kb, parser):
    d, st = dm(kb, parser), ChatState()
    out = d.handle(st, "lantai kosong 1 m2, tanpa alat, puasa jam 11 siang, pemula, daya ledak, tidak ada cedera")
    assert out["result"]["counts"]["recommended"] == 0
    assert out["result"]["hints"] or "Belum ada" in out["reply"]
