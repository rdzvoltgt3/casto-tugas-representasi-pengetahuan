# Ontology Requirements Specification Document (ORSD) — STCO

> **Templat Acuan Resmi:** Diadaptasi penuh dari templat ORSD resmi *Ontology Engineering Group (OEG-UPM)* — [`oeg-upm/LOT-resources/templates for ORSD`](https://github.com/oeg-upm/LOT-resources/tree/master/templates%20for%20ORSD) (Santana & Poveda; Poveda-Villalón et al., 2022). Berkas sumber LaTeX resmi tersedia pada [`ORSD-STCO.tex`](../03-reports/ORSD-STCO.tex) dan versi PDF pada [`ORSD-STCO.pdf`](../03-reports/ORSD-STCO.pdf).

| Metadata Dokumen | Keterangan |
| :--- | :--- |
| **Nama Ontologi** | Strength Training Context-Aware Ontology (**STCO**) |
| **IRI & Prefix** | `https://purl.org/stco/ontology#` (`stco:`) — Versi `1.0.0` |
| **Author(s)** | Tim Pengembang Ontologi KRR — STCO |
| **Creation Date** | 2026-12-07 |
| **Modification Date** | 2026-12-07 |
| **Project(s) Related** | Tugas Besar *Knowledge Representation & Reasoning (KRR)* — Tahap 1: Pengembangan Ontologi Latihan Kekuatan (Fondasi Sistem Rekomendasi Tahap 2 & Aplikasi Tahap 3) |

---

## 1. Purpose (*Tujuan*)

Tujuan utama pengembangan **Strength Training Context-Aware Ontology (STCO)** adalah membangun model pengetahuan formal berbasis logika deskripsi (*Description Logic*) dan aturan inferensi (*DL-Safe SWRL*) untuk merepresentasikan domain **latihan kekuatan (*strength training*) secara general**, lengkap dengan lapisan abstraksi konteks modular yang mencakup **lingkungan spasial-akustik-peralatan** serta **kondisi fisiologis-temporal praktisi**.

Ontologi ini secara khusus dirancang untuk:
1. Menyediakan kosakata terstandarisasi dan *machine-interpretable* bagi biomekanika latihan kekuatan (pola gerak, otot *agonist/synergist/antagonist*, sendi, kontraksi, modalitas, peralatan, dan peresepan FITT-VP).
2. Memungkinkan **penalaran deduktif otomatis** mengenai kelayakan latihan, deteksi kontraindikasi cedera/spasial/fisiologis, substitusi gerakan berbasis kesamaan pola gerak & otot primer, serta rekomendasi strategi adaptasi FITT-VP — termasuk pada dua skenario tantangan utama: **(a) latihan di ruang domestik sangat terbatas seperti kamar kos** dan **(b) latihan pada siang hari bulan Ramadan (*dry fasting daytime*)** — tanpa membiasakan arsitektur inti terhadap kedua skenario tersebut.
3. Menjadi basis pengetahuan (*Knowledge Base*) yang bersih, tervalidasi SHACL, dan langsung dapat dikonsumsi (*consumable*) melalui SPARQL 1.1 oleh **Sistem Rekomendasi Berbasis Ontologi (Tahap 2)** dan **Aplikasi Akhir (Tahap 3)**.

---

## 2. Scope (*Ruang Lingkup*)

### 2.1 Cakupan Domain (*Domain Coverage*)
- **Termasuk dalam cakupan (*In-Scope*):**
  - Entitas inti latihan kekuatan: `ExerciseType`, `StrengthExercise` (dan subkelas terdefinisi: *bodyweight/weighted*, *compound/isolation*, *isotonic/isometric*, *compact-space*, *fasting-friendly*, *multi-constraint-safe*).
  - Struktur anatomi muskuloskeletal relevan: `BodyRegion`, `MuscleGroup` (18 kelompok otot utama), dan `AnatomicalJoint` (7 sendi utama).
  - Taksonomi peralatan berdasarkan jejak ruang & portabilitas: `NoEquipment`, `PortableEquipment` (*bodyweight gear*, *elastic resistance*, *compact free weights*), dan `HeavyOrStationaryEquipment` (*barbell rack*, *stationary machines*).
  - Atribut biomekanika & kualitatif: `MovementPattern`, `MuscleActionType`, `MovementComplexity`, `ExerciseModality`, `DifficultyLevel`, `SeverityOrIntensityLevel` (kebisingan, benturan lantai, beban metabolik, risiko dehidrasi), `TrainingGoal`, dan `StrengthTrainingOutcome`.
  - Lapisan konteks general: `SpatialEnvironmentContext` (luas lantai efektif $\text{m}^2$, tinggi plafon $\text{m}$, batas kebisingan & benturan, daftar peralatan tersedia), `PhysiologicalTemporalContext` (status puasa, akses asupan cairan, durasi puasa, sisa jam menuju rehidrasi, batas maksimal RPE, batas risiko dehidrasi, durasi sesi maksimal), `TrainingContext` gabungan, serta `AdaptationStrategy` FITT-VP.
  - Keselamatan & pemrograman: `Practitioner`, `InjuryCondition`, `TrainingProgram`, `TrainingSession`, dan `ExercisePrescription` (FITT-VP: *sets*, *reps*, *RPE*, *rest*, *tempo*).
- **Di luar cakupan (*Out-of-Scope*):**
  - Olahraga non-kekuatan murni (seperti olahraga air, olahraga musim dingin, permainan bola beregu, atau *endurance* maraton).
  - Resep nutrisi/kalori/suplementasi klinis rinci, diagnosis medis patologis mendalam, maupun data telemetri sensor real-time (*wearable streaming*).
  - Algoritma pemeringkatan (*ranking/scoring*) maupun antarmuka pengguna aplikasi (menjadi cakupan Tahap 2 dan Tahap 3).

### 2.2 Tingkat Granularitas (*Granularity*)
- **Tingkat TBox:** Konseptualisasi menengah-halus (*mid-to-fine granularity*) pada level kelompok otot fungsional, sendi biomekanis utama, kategori portabilitas alat, serta atribut kuantitatif ruang dan fisiologi yang langsung dibutuhkan untuk penalaran SWRL.
- **Tingkat ABox:** Instansiasi prototipe realistis dan seimbang mencakup 30 gerakan latihan kekuatan lintas 10 pola gerak, 6 lingkungan spasial (mencakup gym, *home gym*, 2 varian kamar kos, kamar hotel, dan taman), 5 konteks fisiologis-temporal (normal, siang Ramadan tengah hari, sore pra-berbuka, malam pasca-berbuka, dan puasa intermiten terhidrasi), 5 konteks gabungan, 4 profil praktisi, 4 kondisi cedera, 6 strategi adaptasi, dan 2 program FITT-VP.

---

## 3. Implementation Language (*Bahasa Implementasi*)

- **Bahasa Formal Inti:** **OWL 2 DL** (ekspresivitas Description Logic $\mathcal{SROIQ}^{(D)}$) yang menjamin *decidability* penuh pada *tableau reasoner*.
- **Bahasa Aturan Deduktif:** **DL-Safe SWRL** (*Semantic Web Rule Language*) dengan atom *built-in* numerik (`swrlb:lessThanOrEqual`, `swrlb:greaterThan`, `swrlb:greaterThanOrEqual`).
- **Format Serialisasi Wajib:** **RDF/XML** (`.owl`) dan **Turtle** (`.ttl`), masing-masing tersedia untuk artefak inti (`stco`), artefak dengan aturan (`stco-with-rules`), dan artefak termaterialisasi (`stco-inferred`).
- **Bahasa Kueri & Validasi Data:** **SPARQL 1.1** untuk validasi *Competency Questions* dan **SHACL** (*Shapes Constraint Language*) untuk validasi integritas data *closed-world*.

---

## 4. Intended End-Users (*Pengguna Akhir yang Dituju*)

- **User 1 — Pengembang Sistem Rekomendasi (Tahap 2) & Aplikasi (Tahap 3):** Memanfaatkan graf RDF/OWL termaterialisasi melalui SPARQL 1.1 untuk menyaring kandidat latihan aman, substitusi kontekstual, dan adaptasi FITT-VP.
- **User 2 — Praktisi Latihan Kekuatan Umum & Kontekstual (Mahasiswa Kos / Praktisi saat Ramadan / Pelancong):** Memperoleh pengetahuan terstruktur mengenai gerakan aman, target otot, kebutuhan ruang, serta penyesuaian intensitas.
- **User 3 — Pelatih Kebugaran (*Strength & Conditioning Coach*) & Pakar Domain:** Meninjau, memelihara, dan memperluas katalog gerakan, aksioma cedera, serta resep FITT-VP menggunakan Protégé atau skrip pembangun Python.
- **User 4 — Peneliti & Pengembang Web Semantik / *Knowledge Engineering*:** Menggunakan kembali kelas-kelas STCO serta pemetaan SKOS-nya ke LiFT, OPE, PACO, EXMO, dan NCIt/UBERON.

---

## 5. Intended Uses (*Kegunaan yang Dituju*)

- **Use 1 — Klasifikasi & Realisasi Otomatis Gerakan:** Mengklasifikasikan gerakan secara otomatis ke dalam kelas terdefinisi (`StrengthExercise`, `CompactSpaceExercise`, `FastingFriendlyExercise`, `MultiConstraintSafeExercise`, `CompoundStrengthExercise`, `IsometricStrengthExercise`, dll.) tanpa pelabelan manual.
- **Use 2 — Penilaian Kelayakan Multi-Konteks & Kontraindikasi:** Menentukan kecocokan gerakan terhadap dimensi ruang, akustik/benturan, ketersediaan alat, batas RPE/hidrasi puasa kering, tingkat pengalaman, dan kontraindikasi cedera sendi.
- **Use 3 — Substitusi Latihan & Adaptasi FITT-VP Otomatis:** Menginferensikan latihan pengganti yang mempertahankan pola gerak dan otot primer saat gerakan gym tidak layak di ruang terbatas, serta menyarankan modifikasi volume/RPE/istirahat/tempo.
- **Use 4 — Basis Pengetahuan *Consumable* untuk Sistem Rekomendasi Tahap 2:** Menyediakan antarmuka kueri SPARQL yang konsisten dan terjamin kelengkapan atributnya lewat SHACL.
- **Use 5 — Interoperabilitas Semantik:** Menyelaraskan konsep inti latihan kekuatan dengan empat ontologi referensi (LiFT, OPE, PACO, EXMO) dan kosakata biomedis standar (NCIt, UBERON, GO).

---

## 6. Ontology Requirements (*Kebutuhan Ontologi*)

### 6a. Non-Functional Requirements (*Kebutuhan Nonfungsional*)

| ID | Kebutuhan Nonfungsional | Kriteria Pemenuhan |
| :--- | :--- | :--- |
| **NFR1** | **Generalitas Arsitektur (*Non-Biased Design*)** | Tidak ada kelas TBox inti yang di-*hardcode* khusus "KamarKos" atau "Ramadan"; kedua tantangan ditangani sebagai instansiasi/spesialisasi dari abstraksi umum `SpatialEnvironmentContext` dan `PhysiologicalTemporalContext`. |
| **NFR2** | **Konsistensi Logis & *Decidability* OWL 2 DL** | Profil OWL 2 DL murni pada `stco.owl` lulus **HermiT** (0 inkonsistensi, 0 kelas *unsatisfiable*), dan `stco-with-rules.owl` lulus **Pellet** (0 inkonsistensi, seluruh aturan DL-Safe SWRL aktif). |
| **NFR3** | **Penggunaan Kembali Terkendali (*Soft Reuse* & Interoperabilitas)** | Terinspirasi secara selektif dari LiFT, OPE, PACO, dan EXMO tanpa *import bloat* atau konflik *upper ontology*, dilengkapi pemetaan eksplisit `skos:exactMatch` / `skos:closeMatch`. |
| **NFR4** | **Dokumentasi Dwibahasa & Konvensi Penamaan Bersih** | 100% kelas dan properti STCO memiliki `rdfs:label` (`@en`, `@id`), `skos:prefLabel`, dan `schema:description`; penamaan mematuhi `UpperCamelCase` (kelas) dan `lowerCamelCase` (properti); 0 *pitfall* OOPS! (P04, P08, P11, P22, P36). |
| **NFR5** | **Serialisasi Ganda Standar W3C** | Seluruh artefak ontologi tersedia dalam format **RDF/XML** (`.owl`) dan **Turtle** (`.ttl`) yang valid dan dapat dibuka di Protégé maupun RDFLib. |
| **NFR6** | **Keterpakaian Sistem Rekomendasi Tahap 2 (*Consumability*)** | Seluruh individu ABox memenuhi kontrak *closed-world* **SHACL** (`Conforms: True`, 0 pelanggaran) sehingga tidak ada atribut *null* atau nilai numerik di luar rentang saat dikueri oleh mesin rekomendasi. |
| **NFR7** | **Reprodusibilitas Penuh (*Automated Pipeline*)** | Pembangunan ontologi, materialisasi SWRL, verifikasi HermiT/Pellet, uji kontradiksi negatif, audit OOPS!, validasi 18 SPARQL CQ, dan validasi SHACL dapat dijalankan ulang dengan satu perintah (`python src/ontology/run_all.py`). |

### 6b. Functional Requirements: Competency Questions (CQs)

Kebutuhan fungsional dirumuskan ke dalam **5 *Competency Question Groups* (CQG1–CQG5)** yang terdiri atas **18 *Competency Questions* (CQ1–CQ18)**. Pertanyaan bertanda **`[GAP]`** merupakan pertanyaan kompetensi yang **tidak atau belum mampu dijawab oleh keempat ontologi referensi (LiFT, OPE, PACO, dan EXMO)** sebagaimana dibuktikan pada analisis kesenjangan di [`02-literature-review.md`](../01-context/02-literature-review.md).

#### CQG1 — Domain Inti Latihan Kekuatan: Anatomi, Biomekanika, & FITT-VP (*Kondisi Normal*)
- **CQ1:** Latihan kekuatan apa saja yang menargetkan otot primer (*agonist*) tertentu (misalnya *Pectoralis Major*) beserta otot sinergis (*synergist*) dan pola gerak (*movement pattern*)-nya?
- **CQ2:** Latihan kekuatan mana yang tergolong gerakan *compound* (multi-sendi) dibandingkan *isolation* (sendi tunggal), serta menggunakan kontraksi *isotonic* dibandingkan *isometric* melalui klasifikasi otomatis OWL 2 DL?
- **CQ3:** Regio tubuh (*body region*) apa saja yang ditargetkan oleh setiap latihan kekuatan berdasarkan inferensi *property chain* (`targetsPrimaryMuscle` $\circ$ `isPartOfBodyRegion`), dan peralatan utama apa yang dibutuhkan?
- **CQ4:** Bagaimana rincian struktur program latihan dan peresepan FITT-VP (*sets*, *reps*, *target RPE*, *rest interval*, *tempo*, durasi sesi, frekuensi mingguan) untuk sesi latihan standar maupun adaptif?

#### CQG2 — Keselamatan Biomekanika, Kontraindikasi Cedera, & Kemahiran (*Kondisi Normal*)
- **CQ5:** Berapa banyak dan apa saja latihan kekuatan yang sesuai dengan tingkat pengalaman praktisi (*Beginner*, *Intermediate*, *Advanced*) berdasarkan perbandingan ordinal tingkat kesulitan?
- **CQ6:** Latihan kekuatan mana yang secara otomatis dikontraindikasikan (*contraindicated*) bagi praktisi dengan cedera muskuloskeletal tertentu (misalnya nyeri lutut patellofemoral atau ketegangan punggung bawah lumbal) akibat beban tinggi pada sendi terdampak?
- **CQ7:** Untuk praktisi pada fasilitas gym normal dengan cedera lutut (*Rina*), latihan kandidat aman apa saja yang dapat direkomendasikan setelah mengecualikan gerakan terkontraindikasi?

#### CQG3 — Tantangan 1: Kendala Spasial, Akustik, & Keterbatasan Alat di Kamar Kos (**GAP CQs**)
- **CQ8 `[GAP]`:** Latihan kekuatan apa saja yang secara otomatis terklasifikasi sebagai `CompactSpaceExercise` karena memenuhi batas luas lantai ($\le 2{,}5\text{ m}^2$), tinggi plafon ($\le 2{,}2\text{ m}$), tingkat benturan rendah, dan tingkat kebisingan rendah?
- **CQ9 `[GAP]`:** Pada ruang kamar kos dengan keterbatasan dimensi dan alat (membandingkan kamar kos $3\times 3\text{ m}$ beralat portabel minimal vs. kamar kos sangat sempit $2{,}0\text{ m}^2$ tanpa alat beban), latihan kekuatan apa saja yang kompatibel secara spasial, akustik/benturan, dan ketersediaan alat?
- **CQ10 `[GAP]`:** Ketika suatu latihan gym standar (misalnya *Barbell Back Squat*, *Barbell Bench Press*, *Conventional Deadlift*, *Standing Barbell Overhead Press*, *Barbell Bent-Over Row*) tidak kompatibel secara spasial dengan kamar kos, latihan pengganti (*contextual substitute*) apa yang secara otomatis diinferensikan dengan tetap mempertahankan pola gerak dan otot primer yang sama?
- **CQ11 `[GAP]`:** Latihan kekuatan mana yang secara deduktif terdeteksi tidak kompatibel secara spasial (*spatially incompatible*) terhadap kamar kos karena melampaui luas lantai efektif atau batas benturan/kebisingan ruang?

#### CQG4 — Tantangan 2: Kendala Fisiologis & Temporal Puasa Siang Hari Ramadan (**GAP CQs**)
- **CQ12 `[GAP]`:** Latihan kekuatan apa saja yang terklasifikasi aman secara fisiologis (*FastingFriendlyExercise* & *physiologically compatible*) untuk dilakukan pada siang hari bulan Ramadan (puasa kering tanpa asupan cairan, batas RPE $\le 6{,}5$, risiko dehidrasi rendah)?
- **CQ13 `[GAP]`:** Latihan kekuatan mana yang secara otomatis dikontraindikasikan secara fisiologis (*physiologically contraindicated*) pada siang hari bulan Ramadan akibat risiko dehidrasi/metabolik melampaui batas aman?
- **CQ14 `[GAP]`:** Strategi adaptasi FITT-VP apa saja yang secara otomatis direkomendasikan pada konteks puasa kering Ramadan, termasuk perbedaan rekomendasi antara jendela tengah hari (`hoursUntilRehydration > 3.0`) dengan jendela sore pra-berbuka (`hoursUntilRehydration <= 1.5`)?
- **CQ15 `[GAP]`:** Bagaimana perbandingan jumlah latihan yang layak dilakukan pada ruang kamar kos yang sama antara siang hari Ramadan (*dry fasting*) dibandingkan malam pasca-berbuka (*fed & rehydrated*)?

#### CQG5 — Integrasi Multi-Konteks, Keterpakaian Tahap 2, & Interoperabilitas
- **CQ16 `[GAP]`:** Latihan kekuatan apa saja yang secara simultan memenuhi kedua tantangan—yakni terklasifikasi `MultiConstraintSafeExercise` (`CompactSpaceExercise` $\sqcap$ `FastingFriendlyExercise`) sekaligus layak (`isSuitableForContext`) di kamar kos 3×3 m pada siang hari Ramadan?
- **CQ17 `[GAP]`:** Untuk profil praktisi lengkap (*Andi*: pemula, tujuan pemeliharaan kekuatan, nyeri punggung bawah lumbal, kamar kos 3×3 m beralat minimal, puasa siang hari Ramadan), latihan kandidat aman apa saja beserta regio tubuh, pola gerak, alat, kebutuhan luas lantai, dan RPE yang siap dikonsumsi sistem rekomendasi Tahap 2?
- **CQ18:** Bagaimana pemetaan semantik (`skos:exactMatch` dan `skos:closeMatch`) kelas serta entitas STCO terhadap keempat ontologi rujukan (LiFT, OPE, PACO, EXMO) dan kosakata biomedis (NCIt, UBERON, GO)?

---

## 7. Pre-Glossary of Terms (*Pra-Glosarium Istilah*)

### 7a. Terms from Competency Questions + Frequency

| Istilah (*Term*) | Frekuensi | Istilah (*Term*) | Frekuensi |
| :--- | :---: | :--- | :---: |
| Latihan kekuatan (*Strength Exercise*) | 17 | Otot / Otot primer / Sinergis | 5 |
| Konteks (*Training / Spatial / Physiological Context*) | 12 | Pola gerak (*Movement Pattern*) | 5 |
| Kamar kos / Ruang terbatas (*Constrained Space*) | 8 | Peralatan (*Equipment*) | 5 |
| Puasa kering / Siang Ramadan (*Dry Fasting*) | 7 | RPE / Intensitas | 5 |
| Kompatibel / Layak (*Suitable / Compatible*) | 7 | Cedera / Sendi (*Injury / Joint*) | 4 |
| Kontraindikasi (*Contraindicated*) | 5 | Adaptasi FITT-VP | 4 |
| Luas lantai / Plafon (*Spatial Dimensions*) | 5 | Kebisingan / Benturan (*Noise / Impact*) | 4 |
| Risiko dehidrasi / Hidrasi (*Hydration Risk*) | 4 | Praktisi / Tingkat pengalaman | 4 |
| Substitusi kontekstual (*Substitute*) | 2 | Regio tubuh (*Body Region*) | 2 |

### 7b. Terms from Expected Answers + Frequency

| Istilah Jawaban (*Answer Term*) | Frekuensi | Istilah Jawaban (*Answer Term*) | Frekuensi |
| :--- | :---: | :--- | :---: |
| *Bodyweight / Resistance Band / Dumbbell* | 10 | *Low Noise / Low Impact / Low Hydration Risk* | 8 |
| *Compound / Isolation / Isometric / Isotonic* | 6 | *Push / Pull / Squat / Hip Hinge / Core* | 8 |
| *Pectoralis / Quadriceps / Gluteus / Latissimus* | 6 | *Upper Body / Lower Body / Core Region* | 4 |
| *Reduce Volume 30% / Cap RPE <= 7 / Rest 120s* | 4 | *Lumbar Spine / Knee / Shoulder / Wrist* | 4 |
| *SKOS exactMatch / closeMatch IRI* | 3 | *Sets / Reps / RestSec / Tempo* | 3 |

### 7c. Objects (*Objek / Instansi Kunci*)

`Ex_BarbellBackSquat`, `Ex_ConventionalBarbellDeadlift`, `Ex_BarbellBenchPress`, `Ex_StandardPushUp`, `Ex_InclinePushUp`, `Ex_PikePushUp`, `Ex_BodyweightSquat`, `Ex_IsometricWallSit`, `Ex_GluteBridge`, `Ex_ForearmPlank`, `Ex_DeadBugCoreHold`, `Ex_ResistanceBandSeatedRow`, `Ex_ResistanceBandChestPress`, `Ex_ResistanceBandRomanianDeadlift`, `Ex_DumbbellGobletSquat`, `Ex_DumbbellFloorPress`, `Ex_DumbbellHammerCurl`, `Ex_HighIntensityBurpee`, `Ex_JumpSquat`, `Env_CommercialGym`, `Env_BoardingRoom_Minimal`, `Env_BoardingRoom_BodyweightOnly`, `Env_HotelRoom_Travel`, `Phys_NormalFedHydrated`, `Phys_RamadanDaytime_Midday`, `Phys_RamadanDaytime_PreIftar`, `Phys_RamadanPostIftar_Evening`, `Ctx_BoardingRoom_RamadanMidday`, `Ctx_BoardingRoomBodyweight_RamadanPreIftar`, `Practitioner_Andi_KosRamadanMidday`, `Practitioner_Rina_GymKneeInjury`, `Injury_LowerBackLumbarStrain`, `Injury_KneePatellofemoralPain`, `Adapt_ReduceVolume30Pct`, `Adapt_CapRPEAt7`, `Adapt_ExtendRestInterval120s`, `Adapt_AvoidHighSweatMiddayWindow`, `Adapt_PreIftarModerateWindow`, `Adapt_ControlledTempoLowNoise`.
