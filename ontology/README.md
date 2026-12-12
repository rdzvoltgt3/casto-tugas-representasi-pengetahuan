# STCO — Strength Training Context-Aware Ontology (Tahap 1: Pengembangan Ontologi)

Repositori ini merupakan implementasi **Tahap 1** Tugas Besar *Knowledge Representation & Reasoning (KRR)* berupa pengembangan ontologi formal domain **latihan kekuatan (*strength training*)** berbasis **OWL 2 DL** ($\mathcal{SROIQ}^{(D)}$) dan aturan inferensi **DL-Safe SWRL**, mengikuti metodologi **Ontology Development 101 (OD101 — Noy & McGuinness, 2001)** serta standar dokumentasi kebutuhan **LOT ORSD (OEG-UPM)**.

Ontologi **STCO** (`https://purl.org/stco/ontology#`, prefiks `stco:`) dirancang secara **general dan tidak terbiaskan konteks**, namun secara deduktif mampu menangani dua tantangan kontekstual utama beserta kondisi latihan normal:
1. **Kendala Spasial, Akustik, & Keterbatasan Alat** pada ruang domestik terbatas seperti **kamar kos** (luas lantai efektif $\text{m}^2$, tinggi plafon $\text{m}$, batas benturan lantai & kebisingan, ketersediaan alat minimal, dan substitusi otomatis dari latihan gym).
2. **Kendala Fisiologis & Temporal** pada kondisi **puasa kering siang hari bulan Ramadan** (tanpa asupan cairan/kalori, batas RPE subjektif, risiko dehidrasi, serta adaptasi otomatis parameter FITT-VP berdasarkan sisa waktu menuju rehidrasi/*Iftar*).

---

## Panduan Cepat (*Start Here*)

- **Panduan Pemahaman, Alur Pengerjaan & Alur Run Lengkap:** [`docs/GUIDE-TAHAP-1.md`](docs/GUIDE-TAHAP-1.md)
- **Spesifikasi Tugas Besar:** [`docs/01-context/01-requirements.md`](docs/01-context/01-requirements.md)
- **Tinjauan Literatur & *Gap Analysis* 4 Ontologi Referensi (LiFT, OPE, PACO, EXMO):** [`docs/01-context/02-literature-review.md`](docs/01-context/02-literature-review.md)
- **Dokumen Lengkap Pembangunan Ontologi (OD101 Tahap 1–7, SWRL, Implementasi, Evaluasi):** [`docs/02-abstractions/01-ontology.md`](docs/02-abstractions/01-ontology.md)
- **Ontology Requirements Specification Document (ORSD — Templat Resmi LOT OEG-UPM):**
  - Markdown: [`docs/02-abstractions/01a-orsd.md`](docs/02-abstractions/01a-orsd.md)
  - LaTeX Resmi: [`docs/03-reports/ORSD-STCO.tex`](docs/03-reports/ORSD-STCO.tex)
  - PDF Cetak: [`docs/03-reports/ORSD-STCO.pdf`](docs/03-reports/ORSD-STCO.pdf)
- **Laporan Utama Terstruktur Tahap 1 (PDF):** [`docs/03-reports/Laporan-Utama-Tahap1-Ontologi-STCO.pdf`](docs/03-reports/Laporan-Utama-Tahap1-Ontologi-STCO.pdf)
- **Bukti Evaluasi Otomatis:**
  - Verifikasi (HermiT, Pellet, 5 Uji Kontradiksi Negatif, Audit Pitfall OOPS!): [`docs/03-reports/01-verification-report.md`](docs/03-reports/01-verification-report.md)
  - Validasi (18 SPARQL Competency Questions & SHACL): [`docs/03-reports/02-validation-cq-report.md`](docs/03-reports/02-validation-cq-report.md)

---

## Artefak Ontologi (`src/ontology/`)

| Artefak | Serialisasi | Peruntukan |
| :--- | :--- | :--- |
| [`stco.owl`](src/ontology/artifacts/stco.owl) / [`stco.ttl`](src/ontology/artifacts/stco.ttl) | RDF/XML & Turtle | Ontologi inti **OWL 2 DL** murni (TBox, RBox, 21 *Defined Classes*, 3 *Property Chains*, ABox) — **100% kompatibel dengan HermiT & Protégé**. |
| [`stco-with-rules.owl`](src/ontology/artifacts/stco-with-rules.owl) / [`stco-with-rules.ttl`](src/ontology/artifacts/stco-with-rules.ttl) | RDF/XML & Turtle | Ontologi lengkap + **20 klausa aturan *DL-Safe SWRL*** (`swrlb:*`) — dievaluasi oleh **Pellet** / Protégé SWRLTab. |
| [`stco-inferred.owl`](src/ontology/artifacts/stco-inferred.owl) / [`stco-inferred.ttl`](src/ontology/artifacts/stco-inferred.ttl) | RDF/XML & Turtle | Graf pengetahuan termaterialisasi penuh (*asserted + inferred*) — **siap konsumsi SPARQL 1.1 & SHACL untuk Sistem Rekomendasi Tahap 2**. |
| [`stco_rules.swrl`](src/ontology/rules/stco_rules.swrl) | SWRL Text | Spesifikasi aturan *human-readable* (Grup R1–R14). |
| [`stco_shapes.shacl.ttl`](src/ontology/evaluation/shapes/stco_shapes.shacl.ttl) | SHACL Turtle | Kontrak validasi *Closed-World Assumption (CWA)* untuk menjamin integritas data Tahap 2. |
| [`sparql/cq01.rq`–`cq18.rq`](src/ontology/evaluation/sparql/) | SPARQL 1.1 | 18 kueri validasi *Competency Questions* (termasuk 10 *Gap CQs* yang tidak terjawab oleh 4 ontologi rujukan). |

---

## Menjalankan Seluruh Pipeline Secara Reprodusibel (Windows PowerShell)

Prasyarat: **Python 3.10+** dan **Java (JRE/JDK 11+)** pada `PATH`.

```powershell
# 1. Buat virtual environment dan instal dependensi (jika belum)
python -m venv .venv
.\.venv\Scripts\pip.exe install -r src\ontology\requirements.txt

# 2. Jalankan seluruh pipeline end-to-end (Build -> SWRL/Pellet -> Verify -> Validate -> PDF)
.\.venv\Scripts\python.exe src\ontology\run_all.py --with-pdfs
```

Untuk panduan teknis lengkap—termasuk cara membuka dan menguji `stco.owl` serta `stco-with-rules.owl` pada **Protégé Desktop**—silakan baca [`docs/GUIDE-TAHAP-1.md`](docs/GUIDE-TAHAP-1.md).
