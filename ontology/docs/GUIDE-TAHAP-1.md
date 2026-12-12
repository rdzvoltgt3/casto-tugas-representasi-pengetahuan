# Panduan Pemahaman, Alur Pengerjaan, dan Alur Eksekusi (*Explainable Guide*) — Tahap 1 Ontologi STCO

Dokumen ini merupakan panduan *explainable* yang dirancang agar pengembang, dosen penguji, maupun pembaca dengan latar belakang Ilmu Komputer dapat memahami **arsitektur konseptual**, **alasan di balik setiap keputusan desain rekayasa ontologi**, **alur pengerjaan Tahap 1 secara utuh**, serta **langkah eksekusi (*run*) lengkap** dari awal hingga pengujian di CLI maupun **Protégé**.

---

## 1. Peta Mental (*Conceptual Mental Model*): Memahami STCO dalam 5 Menit

### 1.1 Apa yang Dibangun pada Tahap 1?
Kita membangun **STCO — Strength Training Context-Aware Ontology** (`https://purl.org/stco/ontology#`, prefiks `stco:`), sebuah ontologi formal berprofil **OWL 2 DL** ($\mathcal{SROIQ}^{(D)}$) yang diperkaya dengan **aturan *DL-Safe SWRL*** untuk merepresentasikan domain **latihan kekuatan (*strength training*)**.

Secara keilmuan *Knowledge Representation & Reasoning (KRR)*, basis pengetahuan STCO tersusun atas empat komponen formal:

| Komponen Formal | Makna Keilmuan (*Ontology Engineering*) | Perwujudan Nyata pada STCO |
| :--- | :--- | :--- |
| **TBox** (*Terminological Box*) | Skema konsep, taksonomi kelas (`rdfs:subClassOf`), kelas terdefinisi (`owl:equivalentClass`), serta aksioma disjoin (`owl:AllDisjointClasses`). | 7 modul ortogonal (59 kelas: 38 *primitive classes* & 21 *defined classes*) seperti `StrengthExercise`, `CompactSpaceExercise`, `FastingFriendlyExercise`, `SpatialEnvironmentContext`, `PhysiologicalTemporalContext`. |
| **RBox** (*Role Box*) | Hierarki properti (`ObjectProperty`, `DatatypeProperty`), domain & range, karakteristik relasi (*functional*, *inverse*), serta rantai properti (`owl:propertyChainAxiom`). | 54 *object properties* (termasuk 11 pasang *inverse* dan 3 *property chains*) serta 25 *datatype properties* kuantitatif (luas lantai $\text{m}^2$, plafon $\text{m}$, RPE, durasi puasa, dsb.). |
| **ABox** (*Assertional Box*) | Instansiasi individu nyata (*Named Individuals*) beserta fakta awal (*asserted facts*) dan aksioma pembedaan individu (`owl:AllDifferent`). | 30 gerakan latihan kekuatan terkalibrasi, 18 otot, 7 sendi, 12 kategori alat, 6 lingkungan fisik, 5 konteks fisiologis, 5 konteks gabungan, 4 profil praktisi, 4 cedera, 6 strategi adaptasi, dan 2 program FITT-VP. |
| **Rule Base** (*DL-Safe SWRL*) | Aturan implikasi Horn *antecedent $\rightarrow$ consequent* yang mendukung perbandingan numerik antar dua variabel individu via atom *built-in* (`swrlb:*`). | 20 klausa aturan (Grup R1–R14) yang mendeduksi kecocokan ruang, alat, akustik/benturan, fisiologi puasa, substitusi gerakan, strategi adaptasi FITT-VP, kontraindikasi cedera, dan kandidat rekomendasi. |

### 1.2 Mengapa STCO Tetap *General* Tanpa Terbias oleh "Kamar Kos" dan "Ramadan"?
Salah satu prinsip tersulit sekaligus terpenting dalam spesifikasi proyek ([`01-requirements.md`](./01-context/01-requirements.md)) adalah:
> *Ontologi wajib menangani kamar kos dan siang hari bulan Ramadan, tetapi wajib tetap general tanpa terlalu terbiaskan oleh konteks.*

Dalam rekayasa ontologi, kesalahan umum (*anti-pattern*) adalah membuat kelas seperti `LatihanKamarKos` atau `LatihanPuasaRamadan` sebagai cabang statis di bawah `ExerciseType`. Cara itu rapuh karena:
1. Mencampuradukkan **sifat intrinsik gerakan** (*endurant/intrinsic biomechanics*) dengan **situasi kontekstual** (*extrinsic situational constraints*).
2. Jika suatu hari pengguna berlatih di **kamar hotel** atau menjalani **puasa kering selain Ramadan**, taksonomi yang di-*hardcode* menjadi tidak relevan.

**Solusi Arsitektural STCO (Pemisahan Lapisan — *Separation of Concerns*):**
- **Lapisan Inti (*Core Strength Training TBox*):** Setiap gerakan hanya menyimpan fakta biomekanis & fisik objektif yang melekat padanya (`targetsPrimaryMuscle`, `hasMovementPattern`, `requiredFloorAreaSqm`, `requiredCeilingClearanceM`, `hasNoiseLevel`, `hasImpactLevel`, `defaultRPE`, `hasHydrationRisk`, `placesHighStressOnJoint`).
- **Lapisan Konteks General (*Modular Context Layer*):**
  - `SpatialEnvironmentContext` memodelkan **ruang latihan apa pun** melalui parameter numerik universal (`usableFloorAreaSqm`, `ceilingHeightM`, `maxAllowedNoiseRank`, `maxAllowedImpactRank`, `hasAvailableEquipment`). **Kamar kos** (`Env_BoardingRoom_Minimal`, `Env_BoardingRoom_BodyweightOnly`) hanyalah individu biasa — setara dengan `Env_CommercialGym`, `Env_HomeGymGarage`, `Env_HotelRoom_Travel`, dan `Env_OutdoorCalisthenicsPark`!
  - `PhysiologicalTemporalContext` memodelkan **status fisiologis-temporal apa pun** melalui parameter universal (`isFastingState`, `allowsFluidIntake`, `fastingDurationHours`, `hoursUntilRehydration`, `recommendedMaxRPE`, `maxAllowedHydrationRiskRank`). **Siang hari bulan Ramadan** (`Phys_RamadanDaytime_Midday`, `Phys_RamadanDaytime_PreIftar`) secara otomatis terklasifikasi ke dalam abstraksi umum `DryFastingDaytimeContext` (`isFastingState = true` $\sqcap$ `allowsFluidIntake = false`) — setara dengan `Phys_NormalFedHydrated`, `Phys_RamadanPostIftar_Evening`, dan `Phys_IntermittentFastingHydrated`!
- **Lapisan Penalaran Deduktif (*OWL 2 DL + SWRL*):** Keterhubungan antara gerakan dengan konteks **tidak pernah di-hardcode secara manual**, melainkan **dihitung secara otomatis oleh *reasoner*** melalui *defined classes* dan aturan SWRL!

### 1.3 Mengapa Ada 3 Pasang Artefak Ontologi (`stco`, `stco-with-rules`, `stco-inferred`)?
Keputusan modularisasi ini didasari prinsip fundamental ekosistem *reasoner* OWL 2 DL:

1. **`stco.owl` & `stco.ttl` (Core OWL 2 DL — Murni $\mathcal{SROIQ}^{(D)}$):**
   - Tidak mengandung atom `swrlb:*` sehingga **100% kompatibel dengan *reasoner* HermiT** (karena HermiT secara arsitektural tidak mendukung SWRL *built-in atoms* seperti `swrlb:lessThanOrEqual`).
   - Sudah mengeksekusi klasifikasi otomatis seluruh **21 *Defined Classes*** (`StrengthExercise`, `CompactSpaceExercise`, `FastingFriendlyExercise`, `MultiConstraintSafeExercise`, `ConstrainedIndoorEnvironment`, `DryFastingDaytimeContext`, `DualConstraintTrainingContext`, dll.) dan 3 *Property Chains*.
2. **`stco-with-rules.owl` & `stco-with-rules.ttl` (Full OWL 2 DL + 20 Klausa DL-Safe SWRL):**
   - Menambahkan seluruh aturan perbandingan numerik & relasional antar dua individu (`requiredFloorAreaSqm(?e, ?a) <= usableFloorAreaSqm(?env, ?b)`, dsb.).
   - Dievaluasi penuh oleh *reasoner* **Pellet 2.3.1** (baik via CLI maupun Protégé).
3. **`stco-inferred.owl` & `stco-inferred.ttl` (Materialized Knowledge Graph):**
   - Merupakan hasil materialisasi penuh (*asserted triples + inferred triples* dari Pellet).
   - **Mengapa dimaterialisasi?** Agar mesin kueri **SPARQL 1.1** (`rdflib`), validator **SHACL** (`pyshacl`), dan **Sistem Rekomendasi Tahap 2** dapat membaca seluruh hasil inferensi secara instan (milidetik) tanpa harus memanggil *Java tableau reasoner* setiap kali ada permintaan pengguna!

### 1.4 Memahami OWA, No-UNA, dan CWA pada STCO
- **Open-World Assumption (OWA) pada OWL 2 DL:** Ketiadaan suatu fakta tidak berarti fakta tersebut salah (*unknown $\neq$ false*). Karena itu, untuk kelas terdefinisi seperti `BodyweightStrengthExercise`, kita menggunakan properti fungsional eksplisit `requiresNoExternalEquipment = true` agar *reasoner* HermiT/Pellet dapat mengklasifikasikan gerakan tanpa terjebak keterbatasan OWA.
- **Ketiadaan *Unique Name Assumption* (No-UNA):** Dua IRI berbeda di OWL bisa dianggap merujuk entitas yang sama kecuali dinyatakan berbeda. STCO menambahkan aksioma `owl:AllDifferent` pada seluruh kelompok individu (termasuk `MovementPattern`, `ExerciseType`, `MuscleGroup`, dsb.), yang terbukti efektif pada uji kontradiksi negatif **NEG-04**!
- **Closed-World Assumption (CWA) pada SHACL & SPARQL:** Untuk menjamin integritas data bagi sistem rekomendasi Tahap 2 (misalnya memastikan setiap latihan *pasti* punya `requiredFloorAreaSqm > 0` dan `defaultRPE` dalam `[1, 10]`) serta menyaring latihan terkontraindikasi (`FILTER NOT EXISTS`), kita memadukan **SHACL** (CWA) dan **SPARQL `FILTER NOT EXISTS`** di atas graf hasil deduksi OWL/SWRL!

---

## 2. Alur Pengerjaan End-to-End Tahap 1 (*Methodology Workflow*)

Seluruh pengerjaan Tahap 1 mengikuti **Ontology Development 101 (OD101 — Noy & McGuinness, 2001)** yang dipadukan dengan standar dokumentasi kebutuhan **LOT ORSD (OEG-UPM)** serta kerangka evaluasi **Verifikasi & Validasi**:

```text
[1. Studi Literatur & Inspeksi 4 Ontologi Referensi]
    docs/04-references/{LiFT.pdf, OPE.owl, PACO.owl, exmo.owl}
    ==> docs/01-context/02-literature-review.md (Gap Analysis)
                        │
                        ▼
[2. Spesifikasi Kebutuhan — LOT ORSD & OD101 Tahap 1]
    Domain, Scope, NFRs, 18 CQs (CQG1–CQG5, termasuk 10 Gap CQs), Pre-Glossary
    ==> docs/02-abstractions/01a-orsd.md & docs/03-reports/ORSD-STCO.{tex,pdf}
                        │
                        ▼
[3. Konseptualisasi & Implementasi OWL 2 DL (OD101 Tahap 2–7)]
    Soft Reuse + SKOS Alignment + TBox (7 Modul) + RBox + 21 Defined Classes + ABox (30 Latihan)
    ==> src/ontology/build_ontology.py  -->  artifacts/stco.{owl,ttl}
                        │
                        ▼
[4. Formulasi & Materialisasi Aturan DL-Safe SWRL]
    20 Klausa SWRL (R1–R14: Spasial, Alat, Akustik, Puasa, Adaptasi, Substitusi, Cedera, Kandidat)
    ==> src/ontology/rules/stco_rules.swrl + apply_rules.py
        --> artifacts/stco-with-rules.{owl,ttl} & stco-inferred.{owl,ttl}
                        │
                        ▼
[5. Verifikasi Ontologi ("Building the Ontology Right")]
    HermiT (Core) + Pellet (Full+SWRL) + 5 Uji Kontradiksi Negatif + Audit Pitfall OOPS!
    ==> src/ontology/evaluation/verify_ontology.py
        --> docs/03-reports/01-verification-report.md & verification_results.json
                        │
                        ▼
[6. Validasi Ontologi ("Building the Right Ontology")]
    18 Kueri SPARQL 1.1 (Unreasoned vs Reasoned) + Validasi Closed-World SHACL (+ Uji Negatif SHACL)
    ==> src/ontology/evaluation/validate_ontology.py
        --> docs/03-reports/02-validation-cq-report.md & validation_results.json
                        │
                        ▼
[7. Penyusunan Dokumentasi Lengkap & Generasi Laporan Utama PDF]
    docs/02-abstractions/01-ontology.md + src/ontology/generate_reports.py
    ==> docs/03-reports/Laporan-Utama-Tahap1-Ontologi-STCO.pdf & ORSD-STCO.pdf
```

---

## 3. Peta Lengkap Struktur Direktori & Artefak Tahap 1

```text
TUBES_KRR_ONTOLOGY-DEVELOPMENT/
├── README.md                                        # Ringkasan eksekutif & quick-start proyek
├── docs/
│   ├── GUIDE-TAHAP-1.md                             # Panduan pemahaman, alur kerja & alur run (dokumen ini)
│   ├── 01-context/
│   │   ├── 01-requirements.md                       # Spesifikasi asli Tugas Besar
│   │   └── 02-literature-review.md                  # Tinjauan literatur & gap analysis 4 ontologi rujukan
│   ├── 02-abstractions/
│   │   ├── 01-ontology.md                           # Dokumen lengkap pembangunan ontologi berbasis OD101
│   │   ├── 01a-orsd.md                              # ORSD format resmi LOT-resources (Markdown)
│   │   ├── 02-recommender.md                        # (Cadangan Tahap 2)
│   │   └── 03-application.md                        # (Cadangan Tahap 3)
│   ├── 03-reports/
│   │   ├── 01-verification-report.md                # Laporan verifikasi HermiT, Pellet, 5 Uji Negatif & OOPS!
│   │   ├── 02-validation-cq-report.md               # Laporan validasi 18 SPARQL CQs & SHACL
│   │   ├── verification_results.json                # Bukti mesin (JSON) hasil verifikasi
│   │   ├── validation_results.json                  # Bukti mesin (JSON) hasil validasi
│   │   ├── ORSD-STCO.tex                            # Sumber LaTeX ORSD berbasis templat resmi OEG-UPM
│   │   ├── ORSD-STCO.pdf                            # Artefak PDF resmi ORSD
│   │   └── Laporan-Utama-Tahap1-Ontologi-STCO.pdf   # Artefak PDF Laporan Utama terstruktur Tahap 1
│   └── 04-references/                               # 4 Ontologi referensi asli (LiFT, OPE, PACO, EXMO)
└── src/
    └── ontology/
        ├── requirements.txt                         # Dependensi Python (rdflib, owlready2, pyshacl, markdown)
        ├── build_ontology.py                        # Pembangun ontologi inti OWL 2 DL (stco.owl & stco.ttl)
        ├── run_all.py                               # Orkestrator 1-perintah seluruh pipeline Tahap 1
        ├── generate_reports.py                      # Generator PDF ORSD & Laporan Utama (Chrome/Edge headless)
        ├── artifacts/
        │   ├── stco.owl / stco.ttl                  # Ontologi inti OWL 2 DL (RDF/XML & Turtle)
        │   ├── stco-with-rules.owl / .ttl           # Ontologi + 20 klausa SWRL (RDF/XML & Turtle)
        │   └── stco-inferred.owl / .ttl             # Graf termaterialisasi Pellet (RDF/XML & Turtle)
        ├── rules/
        │   ├── stco_rules.swrl                      # Katalog aturan DL-Safe SWRL human-readable
        │   └── apply_rules.py                       # Injeksi SWRL & materialisasi via Pellet
        └── evaluation/
            ├── verify_ontology.py                   # Suite verifikasi (HermiT, Pellet, 5 Negative Tests, OOPS!)
            ├── validate_ontology.py                 # Suite validasi (18 SPARQL CQs + pySHACL)
            ├── shapes/stco_shapes.shacl.ttl         # Kontrak SHACL Closed-World untuk Tahap 2
            └── sparql/cq01.rq ... cq18.rq           # 18 berkas kueri SPARQL 1.1 untuk seluruh CQ
```

---

## 4. Alur *Run* Lengkap (Cara Menjalankan & Mereproduksi Seluruh Hasil)

### 4.1 Prasyarat Sistem
1. **Python 3.10+** (terverifikasi pada Python 3.14.3).
2. **Java Runtime Environment (JRE/JDK 11+)** tersedia pada `PATH` (`java -version`) — diperlukan oleh `owlready2` untuk mengeksekusi *reasoner* **HermiT** dan **Pellet**.
3. **Google Chrome atau Microsoft Edge** (hanya jika ingin meregenerasi berkas `.pdf` via `generate_reports.py`).

### 4.2 Menyiapkan Lingkungan Virtual (Windows PowerShell)
Buka PowerShell pada direktori akar repositori (`d:\TUBES_KRR_ONTOLOGY-DEVELOPMENT`):

```powershell
# 1. Buat virtual environment (lewati jika folder .venv sudah ada)
python -m venv .venv

# 2. Instal dependensi Web Semantik
.\.venv\Scripts\pip.exe install -r src\ontology\requirements.txt
```

### 4.3 Eksekusi Otomatis 1-Perintah (*Recommended*)
Menjalankan seluruh alur: **Build Core OWL 2 DL $\rightarrow$ Injeksi SWRL & Materialisasi Pellet $\rightarrow$ Verifikasi (HermiT + Pellet + 5 Uji Negatif + Audit OOPS!) $\rightarrow$ Validasi (18 SPARQL CQs + SHACL) $\rightarrow$ Generasi PDF**:

```powershell
.\.venv\Scripts\python.exe src\ontology\run_all.py --with-pdfs
```
*(Hilangkan flag `--with-pdfs` jika hanya ingin menjalankan build, reasoning, verifikasi, dan validasi tanpa meregenerasi PDF.)*

### 4.4 Eksekusi Per Tahap (Modular)
Jika ingin menjalankan atau men-*debug* tiap komponen secara terpisah:

```powershell
# Langkah 1: Bangun ontologi inti OWL 2 DL -> artifacts/stco.{owl,ttl}
.\.venv\Scripts\python.exe src\ontology\build_ontology.py

# Langkah 2: Sisipkan 20 klausa SWRL & materialisasi via Pellet -> stco-with-rules & stco-inferred
.\.venv\Scripts\python.exe src\ontology\rules\apply_rules.py

# Langkah 3: Jalankan Verifikasi (HermiT, Pellet, 5 Uji Negatif, Audit OOPS!)
.\.venv\Scripts\python.exe src\ontology\evaluation\verify_ontology.py

# Langkah 4: Jalankan Validasi (18 SPARQL CQs & SHACL Shapes)
.\.venv\Scripts\python.exe src\ontology\evaluation\validate_ontology.py

# Langkah 5: Regenerasi PDF ORSD dan Laporan Utama Tahap 1
.\.venv\Scripts\python.exe src\ontology\generate_reports.py
```

### 4.5 Panduan Inspeksi Interaktif di **Protégé Desktop**
Bagi dosen penguji atau pengguna yang ingin memverifikasi ontologi secara visual di **Protégé 5.6+**:

1. **Menguji Ontologi Inti dengan HermiT:**
   - Buka `File -> Open...` $\rightarrow$ pilih `src/ontology/artifacts/stco.owl`.
   - Pilih menu `Reasoner -> HermiT` $\rightarrow$ klik `Reasoner -> Start reasoner`.
   - Buka tab **Entities -> Classes (Inferred)**: perhatikan bahwa `StrengthExercise`, `CompactSpaceExercise`, `FastingFriendlyExercise`, `MultiConstraintSafeExercise`, `ConstrainedIndoorEnvironment`, `DryFastingDaytimeContext`, dan `DualConstraintTrainingContext` otomatis berisi individu yang terrealisasi (ditandai warna kuning muda di Protégé) dengan **0 kelas berwarna merah (*unsatisfiable*)**.
   - Coba tab **DL Query**: ketik `CompactSpaceExercise and FastingFriendlyExercise` (centang *Instances*) $\rightarrow$ akan menampilkan 18 gerakan aman kendala ganda!
2. **Menguji Ontologi + Aturan SWRL dengan Pellet / SWRLTab:**
   - Buka `src/ontology/artifacts/stco-with-rules.owl` di Protégé.
   - Aktifkan plugin *reasoner* **Pellet** (`Reasoner -> Pellet -> Start reasoner`) atau jalankan **SWRLTab (Drools)** (`Window -> Tabs -> SWRLTab`).
   - Buka tab **Individuals** $\rightarrow$ klik `Ctx_BoardingRoom_RamadanMidday` $\rightarrow$ lihat *Property assertions* berlatar kuning (hasil inferensi) untuk `hasSuitableExercise` dan `recommendsAdaptation`.
   - Klik `Ex_BarbellBackSquat` $\rightarrow$ lihat `hasContextualSubstitute` yang otomatis menunjuk `Ex_BodyweightSquat`, `Ex_IsometricWallSit`, dan `Ex_DumbbellGobletSquat`!
3. **Menjalankan Kueri SPARQL di Protégé:**
   - Buka `src/ontology/artifacts/stco-inferred.owl` (atau `.ttl`).
   - Buka tab **SPARQL Query** $\rightarrow$ salin isi berkas mana pun dari `src/ontology/evaluation/sparql/cq01.rq` hingga `cq18.rq` $\rightarrow$ klik **Execute** untuk melihat hasil tabel langsung!

---

## 5. Kontrak Keterpakaian (*Consumability Contract*) untuk Tahap 2 (Sistem Rekomendasi)

Untuk memastikan transisi mulus ke **Tahap 2 (Sistem Rekomendasi Berbasis Ontologi)** tanpa melanggar pemisahan tanggung jawab Tahap 1, STCO menyediakan antarmuka pengetahuan siap-pakai:

1. **Sumber Kebenaran Tunggal (*Single Source of Truth*):** Sistem rekomendasi Tahap 2 cukup memuat `src/ontology/artifacts/stco-inferred.ttl` ke `rdflib.Graph` (atau *triplestore* seperti Apache Jena Fuseki / GraphDB).
2. **Jaminan Integritas Data (*SHACL Contract*):** Setiap `StrengthExercise`, `SpatialEnvironmentContext`, `PhysiologicalTemporalContext`, `Practitioner`, dan `ExercisePrescription` telah dijamin lolos 100% validasi `stco_shapes.shacl.ttl` (tidak ada nilai numerik hilang atau RPE di luar skala 1–10).
3. **Pola Kueri Rekomendasi Utama (Lihat [`cq17.rq`](../src/ontology/evaluation/sparql/cq17.rq)):**
   - Ambil kandidat positif dari `stco:hasCandidateExercise` (sudah mempertimbangkan kecocokan tujuan, tingkat pengalaman, ruang lantai, plafon, ketersediaan alat, akustik/benturan, batas RPE, dan risiko dehidrasi).
   - Saring cedera sendi dengan `FILTER NOT EXISTS { ?p stco:hasContraindicatedExercise ?ex }`.
   - Ambil modifikasi FITT-VP dari `stco:recommendsAdaptation` pada `TrainingContext` aktif.
   - Bila pengguna memasukkan latihan favorit gym yang tidak cocok dengan ruang kos, tawarkan substitusi otomatis melalui `stco:hasContextualSubstitute`.
