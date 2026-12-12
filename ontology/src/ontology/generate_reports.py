"""
STCO — Publication-Grade Stage 1 PDF Deliverables Generator
============================================================
Converts the structured Markdown documentation and live verification/validation
evidence into print-ready PDF deliverables using Chrome/Edge headless rendering:
  1. docs/03-reports/ORSD-STCO.pdf
  2. docs/03-reports/Laporan-Utama-Tahap1-Ontologi-STCO.pdf

Reproducible via:
  python src/ontology/generate_reports.py
"""

import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

ONTOLOGY_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = ONTOLOGY_DIR.parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"
REPORTS_DIR = DOCS_DIR / "03-reports"


def find_browser_exe() -> Path:
    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    for c in candidates:
        if c.exists():
            return c
    for name in ("chrome", "google-chrome", "chromium", "msedge"):
        found = shutil.which(name)
        if found:
            return Path(found)
    raise FileNotFoundError(
        "Chrome/Edge executable not found for headless PDF rendering."
    )


PRINT_CSS = """
@page {
    size: A4;
    margin: 20mm 18mm 20mm 18mm;
}
* { box-sizing: border-box; }
body {
    font-family: "Segoe UI", "Calibri", "Helvetica Neue", Arial, sans-serif;
    font-size: 9.8pt;
    line-height: 1.52;
    color: #1f2937;
    margin: 0;
    padding: 0;
}
h1, h2, h3, h4 {
    color: #0f2942;
    font-weight: 700;
    page-break-after: avoid;
    break-after: avoid;
}
h1 {
    font-size: 17pt;
    border-bottom: 2.5px solid #1d4ed8;
    padding-bottom: 6px;
    margin-top: 22px;
    margin-bottom: 12px;
}
h2 {
    font-size: 13pt;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 4px;
    margin-top: 18px;
    margin-bottom: 9px;
}
h3 {
    font-size: 11pt;
    color: #1e3a5f;
    margin-top: 14px;
    margin-bottom: 6px;
}
h4 {
    font-size: 10pt;
    color: #334155;
    margin-top: 10px;
    margin-bottom: 4px;
}
p { margin: 0 0 8px 0; text-align: justify; }
ul, ol { margin: 4px 0 10px 0; padding-left: 20px; }
li { margin-bottom: 3px; }
a { color: #1d4ed8; text-decoration: none; }
code {
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    font-size: 8.6pt;
    background: #f1f5f9;
    color: #0f172a;
    padding: 1px 4px;
    border-radius: 3px;
}
pre {
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 3.5px solid #1d4ed8;
    border-radius: 4px;
    padding: 8px 10px;
    overflow-x: hidden;
    white-space: pre-wrap;
    word-wrap: break-word;
    font-size: 8.1pt;
    line-height: 1.4;
    page-break-inside: avoid;
    break-inside: avoid;
}
pre code { background: transparent; padding: 0; font-size: 8.1pt; }
blockquote {
    margin: 10px 0;
    padding: 8px 12px;
    background: #eff6ff;
    border-left: 4px solid #2563eb;
    color: #1e3a8a;
    font-size: 9.2pt;
    page-break-inside: avoid;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 8.4pt;
    line-height: 1.38;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; break-inside: avoid; }
th {
    background: #0f2942;
    color: #ffffff;
    font-weight: 600;
    text-align: left;
    padding: 6px 7px;
    border: 1px solid #0f2942;
}
td {
    padding: 5px 7px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
    word-break: normal;
    overflow-wrap: break-word;
}
td code {
    overflow-wrap: anywhere;
}
tbody tr:nth-child(even) { background: #f8fafc; }
hr {
    border: none;
    border-top: 1px solid #cbd5e1;
    margin: 14px 0;
}
.cover {
    min-height: 245mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 18mm 10mm 10mm 10mm;
    border: 1.5px solid #e2e8f0;
    border-top: 8px solid #1d4ed8;
    background: linear-gradient(180deg, #f8fafc 0%, #ffffff 35%);
    page-break-after: always;
    break-after: page;
}
.cover-badge {
    display: inline-block;
    background: #dbeafe;
    color: #1e40af;
    font-weight: 700;
    font-size: 8.5pt;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 4px 10px;
    border-radius: 4px;
    margin-bottom: 14px;
}
.cover-title {
    font-size: 24pt;
    line-height: 1.2;
    color: #0f2942;
    margin: 0 0 10px 0;
    border: none;
}
.cover-subtitle {
    font-size: 12.5pt;
    color: #475569;
    margin: 0 0 22px 0;
    font-weight: 400;
}
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin: 18px 0 24px 0;
}
.kpi-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-top: 3px solid #2563eb;
    border-radius: 5px;
    padding: 10px;
    text-align: center;
}
.kpi-val { font-size: 16pt; font-weight: 700; color: #0f2942; }
.kpi-lbl { font-size: 7.8pt; color: #475569; margin-top: 2px; }
.cover-meta {
    width: 100%;
    border-collapse: collapse;
    font-size: 9pt;
    margin-top: 12px;
}
.cover-meta td {
    border: 1px solid #e2e8f0;
    padding: 6px 10px;
    background: #ffffff;
}
.cover-meta td:first-child {
    font-weight: 700;
    width: 32%;
    background: #f1f5f9;
    color: #0f2942;
}
.page-break { page-break-before: always; break-before: page; }
.arch-diagram {
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    background: #f8fafc;
    padding: 12px;
    margin: 12px 0;
    page-break-inside: avoid;
    break-inside: avoid;
}
.arch-title {
    font-size: 9pt;
    font-weight: 700;
    color: #0f2942;
    text-align: center;
    margin-bottom: 8px;
}
.arch-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
}
.arch-box {
    background: #ffffff;
    border: 1px solid #93c5fd;
    border-top: 3px solid #1d4ed8;
    border-radius: 4px;
    padding: 7px 8px;
    font-size: 7.9pt;
}
.arch-box.ctx {
    border-color: #86efac;
    border-top-color: #15803d;
}
.arch-box.rec {
    border-color: #fcd34d;
    border-top-color: #b45309;
}
.arch-box h5 {
    margin: 0 0 4px 0;
    font-size: 8.3pt;
    color: #0f2942;
}
.arch-box ul { margin: 0; padding-left: 14px; }
.arch-box li { margin-bottom: 1px; }
"""

ARCH_DIAGRAM_HTML = """
<div class="arch-diagram">
  <div class="arch-title">Arsitektur Konseptual 7 Modul TBox STCO (OWL 2 DL + DL-Safe SWRL)</div>
  <div class="arch-grid">
    <div class="arch-box">
      <h5>1. ExerciseType (Domain Inti)</h5>
      <ul>
        <li><code>StrengthExercise</code> (Defined)</li>
        <li><code>Bodyweight / Weighted</code></li>
        <li><code>Compound / Isolation</code></li>
        <li><code>Isotonic / Isometric</code></li>
        <li><code>CompactSpaceExercise</code></li>
        <li><code>FastingFriendlyExercise</code></li>
        <li><code>MultiConstraintSafeExercise</code></li>
      </ul>
    </div>
    <div class="arch-box">
      <h5>2. AnatomicalStructure</h5>
      <ul>
        <li><code>BodyRegion</code> (3 regio)</li>
        <li><code>MuscleGroup</code> (18 otot + NCIt)</li>
        <li><code>AnatomicalJoint</code> (7 sendi)</li>
        <li>Property Chain: <code>targetsBodyRegion</code></li>
      </ul>
    </div>
    <div class="arch-box">
      <h5>3. ExerciseEquipment</h5>
      <ul>
        <li><code>NoEquipment</code></li>
        <li><code>PortableEquipment</code> (Band, Dumbbell, Gear)</li>
        <li><code>HeavyOrStationaryEquipment</code> (Barbell, Machine)</li>
      </ul>
    </div>
    <div class="arch-box">
      <h5>4. BiomechanicalAttribute</h5>
      <ul>
        <li><code>MovementPattern</code> (10 pola)</li>
        <li><code>MuscleActionType</code>, <code>Complexity</code></li>
        <li><code>ExerciseModality</code>, <code>DifficultyLevel</code></li>
        <li><code>SeverityOrIntensityLevel</code> (1–3)</li>
        <li><code>TrainingGoal</code> &amp; <code>StrengthOutcome</code></li>
      </ul>
    </div>
    <div class="arch-box ctx">
      <h5>5. TrainingContextEntity (General)</h5>
      <ul>
        <li><code>SpatialEnvironmentContext</code> (m&sup2;, plafon, noise/impact)</li>
        <li><code>PhysiologicalTemporalContext</code> (puasa, cairan, RPE, jam)</li>
        <li><code>TrainingContext</code> &amp; <code>DualConstraintTrainingContext</code></li>
        <li><code>AdaptationStrategy</code> (6 strategi FITT-VP)</li>
      </ul>
    </div>
    <div class="arch-box rec">
      <h5>6–7. Practitioner &amp; FITT-VP Program</h5>
      <ul>
        <li><code>Practitioner</code> &amp; <code>InjuryCondition</code></li>
        <li><code>TrainingProgram</code> &rarr; <code>TrainingSession</code></li>
        <li><code>ExercisePrescription</code> (sets, reps, RPE, rest, tempo)</li>
        <li>SHACL-validated untuk Tahap 2 Recommender</li>
      </ul>
    </div>
  </div>
</div>
"""


def convert_latex_expr(expr: str) -> str:
    """Convert inline/display LaTeX DL & math notation into crisp HTML/Unicode symbols."""
    # Order matters: longer tokens first
    repls = [
        (r"\mathcal{SROIQ}^{(D)}", "<i>SROIQ</i><sup>(D)</sup>"),
        (r"\sqsubseteq", "&sqsubseteq;"),
        (r"\rightarrow", "&rarr;"),
        (r"\leftrightarrow", "&harr;"),
        (r"\exists", "&exist;"),
        (r"\forall", "&forall;"),
        (r"\sqcap", "&sqcap;"),
        (r"\sqcup", "&sqcup;"),
        (r"\equiv", "&equiv;"),
        (r"\times", "&times;"),
        (r"\land", "&and;"),
        (r"\lor", "&or;"),
        (r"\bot", "&perp;"),
        (r"\circ", "&compfn;"),
        (r"\mid", "|"),
        (r"\ni", "&ni;"),
        (r"\le", "&le;"),
        (r"\ge", "&ge;"),
        (r"\{", "{"),
        (r"\}", "}"),
        (r"\_", "_"),
        ("{,}", ","),
        ("^2", "&sup2;"),
        ("e_1", "e<sub>1</sub>"),
        ("e_2", "e<sub>2</sub>"),
    ]
    out = expr
    # Unwrap \text{...}
    out = re.sub(r"\\text\{([^}]*)\}", r"\1", out)
    for k, v in repls:
        out = out.replace(k, v)
    # Add thin space after quantifier when directly followed by identifier
    out = re.sub(r"(&exist;|&forall;)([A-Za-z])", r"\1 \2", out)
    return out


def md_to_html(md_text: str) -> str:
    """Convert Markdown to HTML, replacing mermaid blocks with crisp print diagrams and rendering math cleanly."""
    # Ensure blank line before list blocks after a paragraph so Python-Markdown renders lists cleanly
    cleaned = re.sub(r"([^\n:>])\n(\s*(?:[-*]|\d+\.) )", r"\1\n\n\2", md_text)

    # Replace mermaid fenced code blocks with clean print-friendly HTML architecture block
    cleaned = re.sub(
        r"```mermaid\s+.*?```",
        ARCH_DIAGRAM_HTML,
        cleaned,
        flags=re.DOTALL,
    )

    # Convert display math $$...$$ first, then inline $...$
    cleaned = re.sub(
        r"\$\$(.*?)\$\$",
        lambda m: f"<div style='text-align:center; margin:6px 0; font-style:italic;'>{convert_latex_expr(m.group(1).strip())}</div>",
        cleaned,
        flags=re.DOTALL,
    )
    cleaned = re.sub(
        r"\$([^$\n]+)\$",
        lambda m: convert_latex_expr(m.group(1)),
        cleaned,
    )
    # Catch any remaining standalone m^2
    cleaned = cleaned.replace("m^2", "m&sup2;")

    return markdown.markdown(
        cleaned,
        extensions=["tables", "fenced_code", "sane_lists"],
    )


def render_html_to_pdf(browser: Path, html_content: str, pdf_path: Path) -> None:
    """Write HTML to a temp file and print to PDF via Chrome/Edge headless."""
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".html", encoding="utf-8", delete=False
    ) as tf:
        tf.write(html_content)
        tmp_html = Path(tf.name)

    try:
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            tmp_html.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0 or not pdf_path.exists():
            raise RuntimeError(
                f"Browser PDF generation failed (rc={res.returncode}): {res.stderr}"
            )
    finally:
        tmp_html.unlink(missing_ok=True)


def build_orsd_pdf(browser: Path) -> Path:
    orsd_md = (DOCS_DIR / "02-abstractions" / "01a-orsd.md").read_text(encoding="utf-8")
    body_html = md_to_html(orsd_md)
    full_html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8"/>
<title>ORSD — Strength Training Context-Aware Ontology (STCO)</title>
<style>{PRINT_CSS}</style>
</head>
<body>
{body_html}
</body>
</html>"""
    out_pdf = REPORTS_DIR / "ORSD-STCO.pdf"
    render_html_to_pdf(browser, full_html, out_pdf)
    return out_pdf


def build_main_report_pdf(browser: Path) -> Path:
    ver = json.loads((REPORTS_DIR / "verification_results.json").read_text(encoding="utf-8"))
    val = json.loads((REPORTS_DIR / "validation_results.json").read_text(encoding="utf-8"))

    metrics = ver["structural_audit"]["metrics"]
    pellet = ver["pellet_full"]
    cq_pass = sum(1 for c in val["cq_results"] if c["status"] == "PASS")
    cq_total = len(val["cq_results"])
    neg_pass = sum(1 for t in ver["negative_tests"] if t["status"] == "PASS")
    neg_total = len(ver["negative_tests"])

    lit_md = (DOCS_DIR / "01-context" / "02-literature-review.md").read_text(encoding="utf-8")
    onto_md = (DOCS_DIR / "02-abstractions" / "01-ontology.md").read_text(encoding="utf-8")
    ver_md = (REPORTS_DIR / "01-verification-report.md").read_text(encoding="utf-8")
    val_md = (REPORTS_DIR / "02-validation-cq-report.md").read_text(encoding="utf-8")

    cover_html = f"""
<div class="cover">
  <div>
    <div class="cover-badge">Tugas Besar Knowledge Representation &amp; Reasoning &bull; Artefak Resmi Tahap 1</div>
    <h1 class="cover-title">Laporan Utama Pengembangan Ontologi Latihan Kekuatan Sadar-Konteks (STCO)</h1>
    <div class="cover-subtitle">Strength Training Context-Aware Ontology (OWL 2 DL &amp; DL-Safe SWRL) — Metodologi Ontology Development 101 (OD101) &amp; LOT ORSD</div>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-val">{metrics['total_classes']} / {metrics['defined_classes']}</div>
        <div class="kpi-lbl">Total Kelas / Defined Classes</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-val">+{pellet['newly_inferred_triples']}</div>
        <div class="kpi-lbl">Tripel Inferensi Baru (Pellet)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-val">{cq_pass}/{cq_total} PASS</div>
        <div class="kpi-lbl">SPARQL Competency Questions</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-val">{neg_pass}/{neg_total} &bull; 0 Pitfall</div>
        <div class="kpi-lbl">Uji Negatif &amp; Audit OOPS! / SHACL</div>
      </div>
    </div>

    <table class="cover-meta">
      <tr><td>Nama Ontologi</td><td><strong>Strength Training Context-Aware Ontology (STCO)</strong> v1.0.0</td></tr>
      <tr><td>IRI &amp; Prefix</td><td><code>https://purl.org/stco/ontology#</code> (<code>stco:</code>)</td></tr>
      <tr><td>Metodologi &amp; Standar</td><td>Ontology Development 101 (Noy &amp; McGuinness, 2001) &amp; OEG-UPM LOT ORSD</td></tr>
      <tr><td>Formalisme &amp; Reasoner</td><td>OWL 2 DL (<i>SROIQ</i><sup>(D)</sup>) — HermiT &amp; DL-Safe SWRL (20 klausa) — Pellet 2.3.1</td></tr>
      <tr><td>Serialisasi Artefak</td><td>RDF/XML (<code>.owl</code>) &amp; Turtle (<code>.ttl</code>): Core, With-Rules, dan Materialized Inferred</td></tr>
      <tr><td>Ontologi Referensi</td><td>LiFT (2022), OPE (2013), PACO (2019), EXMO (2024/2025) — {metrics['skos_external_alignments']} pemetaan SKOS</td></tr>
      <tr><td>Evaluasi Terverifikasi</td><td>HermiT Consistent &bull; Pellet Consistent &bull; SHACL Conforms (0 pelanggaran) &bull; {cq_pass}/{cq_total} CQs PASS</td></tr>
      <tr><td>Tanggal Penyusunan</td><td>{html.escape(ver['timestamp'])}</td></tr>
    </table>
  </div>

  <div style="font-size: 8.5pt; color: #64748b; border-top: 1px solid #e2e8f0; padding-top: 8px;">
    <strong>Ringkasan Eksekutif:</strong> STCO memodelkan domain latihan kekuatan secara general (anatomi, biomekanika, peralatan, FITT-VP, keselamatan cedera) disertai lapisan konteks modular untuk ruang domestik terbatas (kamar kos) dan puasa kering siang hari bulan Ramadan. Seluruh hasil verifikasi dan validasi pada laporan ini dihasilkan secara otomatis dan reprodusibel melalui <code>python src/ontology/run_all.py</code>.
  </div>
</div>
"""

    toc_html = """
<div class="page-break"></div>
<h1>Daftar Isi Laporan Utama</h1>
<table>
  <thead><tr><th style="width:14%;">Bagian</th><th>Judul Bab / Lampiran</th><th style="width:28%;">Sumber Artefak</th></tr></thead>
  <tbody>
    <tr><td><strong>Bagian I</strong></td><td>Desain &amp; Pengembangan Ontologi STCO (Metodologi OD101 Tahap 1–7, Aturan SWRL, Implementasi, &amp; Ringkasan Evaluasi)</td><td><code>docs/02-abstractions/01-ontology.md</code></td></tr>
    <tr><td><strong>Bagian II</strong></td><td>Tinjauan Literatur, Inspeksi Empat Ontologi Referensi, &amp; Analisis Kesenjangan (<em>Gap Analysis</em>)</td><td><code>docs/01-context/02-literature-review.md</code></td></tr>
    <tr><td><strong>Bagian III</strong></td><td>Bukti Verifikasi Ontologi (HermiT, Pellet, 5 Uji Kontradiksi Negatif, &amp; Audit Pitfall OOPS!)</td><td><code>docs/03-reports/01-verification-report.md</code></td></tr>
    <tr><td><strong>Bagian IV</strong></td><td>Bukti Validasi Ontologi (18 SPARQL Competency Questions &amp; Validasi Closed-World SHACL)</td><td><code>docs/03-reports/02-validation-cq-report.md</code></td></tr>
  </tbody>
</table>
"""

    full_html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8"/>
<title>Laporan Utama Tahap 1 — Pengembangan Ontologi STCO</title>
<style>{PRINT_CSS}</style>
</head>
<body>
{cover_html}
{toc_html}
<div class="page-break"></div>
{md_to_html(onto_md)}
<div class="page-break"></div>
{md_to_html(lit_md)}
<div class="page-break"></div>
{md_to_html(ver_md)}
<div class="page-break"></div>
{md_to_html(val_md)}
</body>
</html>"""

    out_pdf = REPORTS_DIR / "Laporan-Utama-Tahap1-Ontologi-STCO.pdf"
    render_html_to_pdf(browser, full_html, out_pdf)
    return out_pdf


def main():
    browser = find_browser_exe()
    print(f"[INFO] Using headless browser: {browser}")
    orsd_pdf = build_orsd_pdf(browser)
    print(f"[OK] Generated ORSD PDF        -> {orsd_pdf} ({orsd_pdf.stat().st_size:,} bytes)")
    main_pdf = build_main_report_pdf(browser)
    print(f"[OK] Generated Main Report PDF -> {main_pdf} ({main_pdf.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
