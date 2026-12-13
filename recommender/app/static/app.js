"use strict";
// All text is inserted with textContent (no innerHTML with server or user strings).
const $ = (s) => document.querySelector(s);
const el = (tag, attrs = {}, ...kids) => {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") n.className = v; else if (k.startsWith("on")) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v);
  }
  for (const k of kids) if (k !== null && k !== undefined) n.append(k.nodeType ? k : document.createTextNode(String(k)));
  return n;
};

let sessionId = null, lastResult = null, selected = null;

// ---------------- tabs
for (const [btn, pane] of [["#tab-chat", "#pane-chat"], ["#tab-form", "#pane-form"]]) {
  $(btn).addEventListener("click", () => {
    for (const b of ["#tab-chat", "#tab-form"]) $(b).setAttribute("aria-selected", b === btn ? "true" : "false");
    for (const p of ["#pane-chat", "#pane-form"]) $(p).hidden = p !== pane;
  });
}

// ---------------- chat
function addMsg(text, who, meta) {
  const li = el("li", { class: who }, text);
  if (meta) li.append(el("div", { class: "meta" }, meta));
  $("#log").append(li); $("#log").scrollTop = $("#log").scrollHeight;
}
function setQuick(list) {
  const q = $("#quick"); q.replaceChildren();
  for (const t of list || []) q.append(el("button", { type: "button", onclick: () => send(t) }, t));
}
async function send(text) {
  if (!text.trim()) return;
  addMsg(text, "me");
  $("#msg").value = "";
  try {
    const r = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message: text }) });
    if (r.status === 429) { addMsg("Terlalu banyak pesan dalam satu menit. Tunggu sebentar lalu kirim lagi.", "bot"); return; }
    const d = await r.json();
    sessionId = d.session_id;
    addMsg(d.reply, "bot");
    setQuick(d.quick_replies);
    if (d.result) render(d.result);
  } catch (e) { addMsg("Server tidak merespons. Periksa apakah aplikasi masih berjalan.", "bot"); }
}
$("#chatform").addEventListener("submit", (e) => { e.preventDefault(); send($("#msg").value); });

// ---------------- form
async function loadMeta() {
  const m = await (await fetch("/api/meta")).json();
  const place = $("#f-place");
  for (const p of m.places) place.append(el("option", { value: p.id }, p.label));
  const lvl = $("#f-level");
  for (const l of m.levels) lvl.append(el("option", { value: l.id }, l.label));
  const checks = (box, items, name) => { for (const it of items) box.append(el("label", {}, el("input", { type: "checkbox", name, value: it.id }), " " + it.label)); };
  checks($("#f-equipment"), m.equipment.filter((e) => !/Machine|Barbell|Bench|Plyometric/.test(e.id)).concat(m.equipment.filter((e) => /Machine|Barbell|Bench|Plyometric/.test(e.id))), "equipment");
  checks($("#f-goals"), m.goals, "goals");
  checks($("#f-injuries"), m.injuries, "injuries");
  $("#f-goals input[value='Goal_StrengthMaintenance']").checked = true;
  $("#manual [name=magrib]").value = m.magrib_default;
  addMsg("Halo! Ceritakan tempat latihanmu, alat yang ada, apakah sedang puasa, pengalaman, tujuan, dan cedera. Satu kalimat juga boleh.", "bot");
  setQuick(["Kos 3x3, tanpa alat, puasa, latihan jam 3 sore", "Saya di gym, tidak puasa", "Bantuan"]);
}
$("#manual").addEventListener("submit", async (e) => {
  e.preventDefault();
  const f = new FormData(e.target), body = {};
  const num = (k) => { const v = f.get(k); if (v !== null && v !== "") body[k] = Number(v); };
  body.place = f.get("place"); ["floor_area_m2", "room_area_m2", "ceiling_m", "noise_tolerance", "duration_min"].forEach(num);
  body.fasting = f.get("fasting") === "true"; body.fluid_allowed = false;
  if (body.fasting && f.get("train_time")) body.train_time = f.get("train_time");
  if (f.get("magrib")) body.magrib = f.get("magrib");
  body.level = f.get("level"); body.equipment = f.getAll("equipment"); body.goals = f.getAll("goals"); body.injuries = f.getAll("injuries");
  if (!body.goals.length) { $("#formerr").textContent = "Pilih minimal satu tujuan."; return; }
  $("#formerr").textContent = "";
  const r = await fetch("/api/recommend", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const d = await r.json();
  if (!r.ok) { $("#formerr").textContent = "Data belum valid: " + JSON.stringify(d.detail); return; }
  render(d);
});

// ---------------- results
function rxText(rx) {
  return `${rx.sets} set × ${rx.reps_min}–${rx.reps_max} ${rx.unit === "detik" ? "detik" : "repetisi"} , istirahat ${rx.rest_s} dtk, RPE ≤ ${rx.target_rpe}, tempo ${rx.tempo}`;
}
function render(res) {
  lastResult = res; $("#empty").hidden = true; $("#results").hidden = false;
  const c = res.context;
  const ctx = $("#ctx"); ctx.replaceChildren();
  const row = (k, v) => ctx.append(el("dt", {}, k), el("dd", {}, v));
  row("Lantai bebas", `${c.space.floor_m2} m²`); row("Plafon", `${c.space.ceiling_m} m`);
  row("Alat", c.space.equipment.length ? c.space.equipment.map((e) => e.label).join(", ") : "tanpa alat");
  row("Kondisi", c.phys.preset_label); row("Batas RPE", c.phys.max_rpe); row("Sesi maks.", `${c.phys.max_minutes} menit`);
  row("Pengalaman", c.profile.level_label); row("Tujuan", c.profile.goals.map((g) => g.label).join(", "));
  row("Cedera", c.profile.injuries.length ? c.profile.injuries.map((i) => i.label).join(", ") : "tidak ada");

  const a = $("#assume"); a.replaceChildren();
  if (res.assumptions.length) { a.append(el("p", {}, "Asumsi yang dipakai (koreksi lewat chat atau formulir):")); res.assumptions.forEach((t) => a.append(el("p", {}, "• " + t))); }

  const s = res.session;
  $("#sess-title").textContent = s.items.length ? `Sesi latihan — ±${s.estimated_minutes} menit (termasuk pemanasan ${s.warmup_minutes} menit)` : "Belum ada latihan yang lolos";
  const ol = $("#session"); ol.replaceChildren();
  for (const it of s.items) {
    const li = el("li", { tabindex: "0", "data-id": it.id },
      el("div", {}, el("h3", {}, it.label), el("div", { class: "rx" }, rxText(it.rx)),
        el("p", { class: "why" }, it.why.join("; ") + "."),
        ...it.warnings.map((w) => el("p", { class: "warn" }, "Perhatian: " + w))),
      el("div", { class: "foot" }, `${it.floor_m2} m², plafon ${it.ceiling_m} m`, el("br"), it.equipment));
    li.addEventListener("click", () => select(it)); li.addEventListener("keydown", (e) => { if (e.key === "Enter") select(it); });
    ol.append(li);
  }
  if (!s.items.length && res.hints.length) ol.append(el("li", {}, el("div"), el("div", {}, res.hints.join(" ")), el("div")));

  const ad = $("#adapt"); ad.replaceChildren();
  if (res.adaptations.length) { const ul = el("ul"); res.adaptations.forEach((x) => ul.append(el("li", { title: x.description }, x.label))); ad.append(el("strong", {}, "Penyesuaian dari ontologi"), ul); }

  const inSess = new Set(s.items.map((i) => i.id));
  const more = res.recommended.filter((r) => !inSess.has(r.id));
  $("#more-sum").textContent = `Latihan lain yang juga lolos (${more.length})`;
  const mu = $("#more"); mu.replaceChildren(); more.forEach((r) => { const li = el("li", { tabindex: "0" }, `${r.label} — ${r.floor_m2} m², ${r.equipment}`); li.addEventListener("click", () => select(r)); mu.append(li); });

  $("#excl-sum").textContent = `Tidak direkomendasikan (${res.excluded.length})`;
  const ex = $("#excluded"); ex.replaceChildren();
  for (const e of res.excluded) {
    const li = el("li", { tabindex: "0" }, el("b", {}, e.label), el("div", { class: "reasons" }, e.reasons.join("; ")),
      el("div", { class: "rules" }, "Aturan: " + e.rules.join(", ") + (e.substitutes.length ? "; pengganti: " + e.substitutes.map((x) => x.label).join(", ") : "")));
    li.addEventListener("click", () => select(e)); ex.append(li);
  }
  const pol = $("#policies"); pol.replaceChildren(); res.policies.forEach((p) => pol.append(el("li", {}, `${p.id}: ${p.text}`)));
  $("#disclaimer").textContent = res.disclaimer;
  select(s.items[0] || null);
}

// ---------------- space fit: floor area and ceiling requirement as text only
function select(ex) {
  selected = ex;
  document.querySelectorAll(".session li").forEach((li) => li.setAttribute("aria-current", ex && li.dataset.id === ex.id ? "true" : "false"));
  drawPlan();
}
function drawPlan() {
  const dl = $("#fit"); dl.replaceChildren();
  if (!lastResult) return;
  const area = lastResult.context.space.floor_m2, ceil = lastResult.context.space.ceiling_m;
  const row = (k, need, have, ok, okText, badText) => {
    dl.append(el("dt", {}, k));
    dl.append(el("dd", {}, `butuh ${need}, tersedia ${have} `, el("span", { class: ok ? "ok" : "bad" }, ok ? okText : badText)));
  };
  if (!selected) {
    $("#fit-title").textContent = "Ruang yang tersedia";
    dl.append(el("dt", {}, "Lantai bebas"), el("dd", {}, `${area} m²`), el("dt", {}, "Plafon"), el("dd", {}, `${ceil} m`));
    $("#plancap").textContent = "Pilih latihan di daftar sesi untuk melihat kebutuhan lantai dan plafonnya.";
    return;
  }
  const fits = selected.floor_m2 <= area, tall = selected.ceiling_m <= ceil;
  $("#fit-title").textContent = selected.label;
  row("Lantai", `${selected.floor_m2} m²`, `${area} m²`, fits, "(muat)", "(tidak muat)");
  row("Plafon", `${selected.ceiling_m} m`, `${ceil} m`, tall, "(cukup)", "(terlalu rendah)");
  $("#plancap").textContent = `${selected.label} ${fits && tall ? "bisa dilakukan" : "tidak bisa dilakukan"} di ruang ini.`;
}
loadMeta();
