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
const SVGNS = "http://www.w3.org/2000/svg";
const sv = (tag, attrs) => { const n = document.createElementNS(SVGNS, tag); for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v); return n; };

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
  const fast = f.get("fasting"); body.fasting = fast !== "false"; body.fluid_allowed = fast === "if";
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

// ---------------- floor plan: free floor as 30x30 cm ceramic tiles + footprint + ceiling gauge
function select(ex) {
  selected = ex;
  document.querySelectorAll(".session li").forEach((li) => li.setAttribute("aria-current", ex && li.dataset.id === ex.id ? "true" : "false"));
  drawPlan();
}
function drawPlan() {
  const svg = $("#plan"); svg.replaceChildren();
  if (!lastResult) return;
  const area = lastResult.context.space.floor_m2, ceil = lastResult.context.space.ceiling_m;
  const side = Math.sqrt(area), fside = selected ? Math.sqrt(selected.floor_m2) : 0;
  const extent = Math.max(side, fside, 1), px = 250 / extent, ox = 20, oy = 25, tile = 0.3;
  svg.append(sv("rect", { x: ox, y: oy, width: side * px, height: side * px, fill: "#FBFCFC", stroke: "#1D2940", "stroke-width": 2 }));
  for (let t = tile; t < side - 1e-6; t += tile) {
    svg.append(sv("line", { x1: ox + t * px, y1: oy, x2: ox + t * px, y2: oy + side * px, stroke: "#C3CED6", "stroke-width": 1 }));
    svg.append(sv("line", { x1: ox, y1: oy + t * px, x2: ox + side * px, y2: oy + t * px, stroke: "#C3CED6", "stroke-width": 1 }));
  }
  const label = sv("text", { x: ox, y: 16, fill: "#5A677D", "font-size": 12 });
  label.textContent = `Lantai bebas ${area} m² (ubin 30×30 cm)`; svg.append(label);
  let fits = true;
  if (selected) {
    fits = selected.floor_m2 <= area;
    const col = fits ? "#17806F" : "#9C4436";
    svg.append(sv("rect", { class: "fp", x: ox + 3, y: oy + 3, width: Math.max(4, fside * px - 6), height: Math.max(4, fside * px - 6),
      fill: col, "fill-opacity": 0.22, stroke: col, "stroke-width": 2.5, "stroke-dasharray": fits ? "0" : "6 4" }));
    const t = sv("text", { x: ox + 8, y: oy + side * px + 18 > 295 ? oy + 20 : oy + Math.min(side, fside) * px + 18, fill: col, "font-size": 13, "font-weight": 700 });
    t.textContent = `${selected.label}: butuh ${selected.floor_m2} m²`; svg.append(t);
  }
  // ceiling gauge
  const gx = 320, gy = 25, gh = 250, scale = gh / Math.max(3.5, ceil + 0.3);
  svg.append(sv("rect", { x: gx, y: gy, width: 24, height: gh, fill: "#EEF2F5", stroke: "#B7C3CC" }));
  svg.append(sv("rect", { x: gx, y: gy + gh - ceil * scale, width: 24, height: ceil * scale, fill: "#C3CED6" }));
  const cl = sv("text", { x: gx + 30, y: gy + gh - ceil * scale + 4, fill: "#1D2940", "font-size": 12 }); cl.textContent = `plafon ${ceil} m`; svg.append(cl);
  if (selected) {
    const ok = selected.ceiling_m <= ceil, y = gy + gh - selected.ceiling_m * scale, col = ok ? "#17806F" : "#9C4436";
    svg.append(sv("line", { x1: gx - 6, y1: y, x2: gx + 30, y2: y, stroke: col, "stroke-width": 3 }));
    const tl = sv("text", { x: gx + 30, y: y + 16, fill: col, "font-size": 12 }); tl.textContent = `butuh ${selected.ceiling_m} m`; svg.append(tl);
  }
  $("#plancap").textContent = selected
    ? `${selected.label}: ${fits ? "muat" : "tidak muat"} di lantai bebas, ${selected.ceiling_m <= ceil ? "plafon cukup" : "plafon terlalu rendah"}.`
    : "Denah lantai bebas. Pilih latihan untuk melihat jejak ruangnya.";
}
loadMeta();
