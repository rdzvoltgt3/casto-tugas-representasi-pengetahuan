# Laporan Validasi Ontologi STCO (*Competency Questions & SHACL Validation Report*)

- **Tanggal Eksekusi:** 2026-12-12 09:59:41
- **Pemenuhan *Competency Questions* (SPARQL 1.1):** **18/18 LULUS (100%)** *(termasuk 12/12 Gap CQs yang tidak terjawab oleh 4 ontologi referensi)*
- **Ketergantungan pada Penalaran OWL 2 DL + SWRL:** **16/18 CQs** secara eksklusif mendapatkan hasil/tambahan hasil dari inferensi *reasoner* (0 baris pada graf mentah tanpa penalaran untuk mayoritas CQ deduktif).
- **Konformansi SHACL (*Closed-World Data Integrity*):** **CONFORMS (PASS — 0 Pelanggaran)**

---

## 1. Rekapitulasi Pengujian 18 *Competency Questions* (SPARQL 1.1)

| ID | Grup | Gap CQ? | Deskripsi Singkat | Baris (Tanpa Reasoning) | Baris (Setelah Pellet) | Status |
| :--- | :---: | :---: | :--- | ---: | ---: | :---: |
| **CQ01** | CQG1 | Normal | Latihan yang menargetkan otot primer Pectoralis Major beserta sinergis & pola gerak | 0 | **6** | **PASS** |
| **CQ02** | CQG1 | Normal | Klasifikasi otomatis Compound vs Isolation & Isometric melalui OWL 2 DL Defined Classes | 0 | **33** | **PASS** |
| **CQ03** | CQG1 | Normal | Inferensi regio tubuh (Property Chain targetsPrimaryMuscle o isPartOfBodyRegion) & peralatan | 0 | **31** | **PASS** |
| **CQ04** | CQG1 | Normal | Struktur program latihan dan peresepan FITT-VP (sets, reps, RPE, rest, tempo) | 7 | **7** | **PASS** |
| **CQ05** | CQG2 | Normal | Kesesuaian latihan terhadap tingkat kemahiran praktisi (SWRL R12: Beginner vs Intermediate) | 0 | **4** | **PASS** |
| **CQ06** | CQG2 | **YA** | [GAP v1.1] Inferensi otomatis kontraindikasi latihan akibat cedera sendi praktisi (Property Chain + SWRL R13) | 0 | **13** | **PASS** |
| **CQ07** | CQG2 | **YA** | [GAP v1.1] Kandidat latihan aman di gym normal bagi praktisi dengan cedera lutut (Rina) | 0 | **14** | **PASS** |
| **CQ08** | CQG3 | **YA** | [GAP] Klasifikasi otomatis CompactSpaceExercise (<= 2.5 m2, plafon <= 2.2 m, low noise & impact) | 0 | **19** | **PASS** |
| **CQ09** | CQG3 | **YA** | [GAP] Kompatibilitas spasial, akustik, & ketersediaan alat pada dua varian kamar kos | 0 | **28** | **PASS** |
| **CQ10** | CQG3 | **YA** | [GAP] Substitusi kontekstual otomatis dari latihan gym tak kompatibel ke pengganti kamar kos (SWRL R11) | 0 | **16** | **PASS** |
| **CQ11** | CQG3 | **YA** | [GAP] Deteksi otomatis latihan tidak kompatibel secara spasial dengan kamar kos (SWRL R6a/R6b) | 0 | **10** | **PASS** |
| **CQ12** | CQG4 | **YA** | [GAP] Latihan ramah puasa kering siang hari Ramadan (FastingFriendlyExercise + SWRL R7, RPE <= 6.5) | 0 | **17** | **PASS** |
| **CQ13** | CQG4 | **YA** | [GAP] Kontraindikasi fisiologis pada puasa kering siang Ramadan akibat risiko dehidrasi (SWRL R8) | 0 | **13** | **PASS** |
| **CQ14** | CQG4 | **YA** | [GAP] Inferensi strategi adaptasi FITT-VP otomatis (tengah hari >3j vs pra-berbuka <=1.5j) | 0 | **10** | **PASS** |
| **CQ15** | CQG4 | **YA** | [GAP] Perbandingan jumlah latihan layak di kamar kos saat siang Ramadan vs malam pasca-berbuka | 0 | **2** | **PASS** |
| **CQ16** | CQG5 | **YA** | [GAP] Irisan kendala ganda (MultiConstraintSafeExercise & layak di kamar kos + siang Ramadan) | 0 | **17** | **PASS** |
| **CQ17** | CQG5 | **YA** | [GAP] Kueri rekomendasi siap-pakai Tahap 2 bagi Andi (kamar kos + siang Ramadan + nyeri punggung bawah) | 0 | **16** | **PASS** |
| **CQ18** | CQG5 | Normal | Penyelarasan semantik SKOS (exactMatch/closeMatch) ke LiFT, OPE, PACO, EXMO, NCIt, UBERON, GO | 70 | **70** | **PASS** |

---

## 2. Cuplikan Bukti Keluaran Kueri SPARQL pada Graf Termaterialisasi (`stco-inferred.ttl`)

### CQ01 (CQG1) — Latihan yang menargetkan otot primer Pectoralis Major beserta sinergis & pola gerak
- Berkas kueri: `src/ontology/evaluation/sparql/cq01.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`6`** | Status: **PASS**

| exerciseLabel | patternLabel | synergists |
| --- | --- | --- |
| Barbell Bench Press | Horizontal Push | Anterior Deltoid, Triceps Brachii |
| Dumbbell Floor Press | Horizontal Push | Anterior Deltoid, Triceps Brachii |
| High-Intensity Burpee | Explosive Plyometric | Anterior Deltoid, Rectus Abdominis |
| Incline Push-Up (Elevated Surface) | Horizontal Push | Anterior Deltoid, Triceps Brachii |
| Resistance Band Chest Press | Horizontal Push | Anterior Deltoid, Triceps Brachii |

*... menampilkan 5 dari 6 total baris hasil.*

### CQ02 (CQG1) — Klasifikasi otomatis Compound vs Isolation & Isometric melalui OWL 2 DL Defined Classes
- Berkas kueri: `src/ontology/evaluation/sparql/cq02.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`33`** | Status: **PASS**

| category | exerciseLabel |
| --- | --- |
| Compound (Multi-Joint) | 45-Degree Leg Press |
| Compound (Multi-Joint) | Barbell Back Squat |
| Compound (Multi-Joint) | Barbell Bench Press |
| Compound (Multi-Joint) | Barbell Bent-Over Row |
| Compound (Multi-Joint) | Bodyweight Glute Bridge |

*... menampilkan 5 dari 33 total baris hasil.*

### CQ03 (CQG1) — Inferensi regio tubuh (Property Chain targetsPrimaryMuscle o isPartOfBodyRegion) & peralatan
- Berkas kueri: `src/ontology/evaluation/sparql/cq03.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`31`** | Status: **PASS**

| regionLabel | exerciseLabel | equipLabel |
| --- | --- | --- |
| Core / Trunk Region | Dead Bug Isometric Hold | No External Equipment (Bodyweight Only) |
| Core / Trunk Region | Forearm Plank | No External Equipment (Bodyweight Only) |
| Lower Body Region | 45-Degree Leg Press | Leg Press Machine |
| Lower Body Region | Barbell Back Squat | Barbell & Squat Rack |
| Lower Body Region | Bodyweight Glute Bridge | No External Equipment (Bodyweight Only) |

*... menampilkan 5 dari 31 total baris hasil.*

### CQ04 (CQG1) — Struktur program latihan dan peresepan FITT-VP (sets, reps, RPE, rest, tempo)
- Berkas kueri: `src/ontology/evaluation/sparql/cq04.rq` | Baris tanpa penalaran: `7` → Setelah penalaran Pellet: **`7`** | Status: **PASS**

| programLabel | freq | sessionLabel | durationMin | exerciseLabel | sets | repsMin | repsMax | rpe | restSec | tempo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Constrained-Space Ramadan Maintenance Program | 3 | Boarding Room Ramadan Midday Maintenance Session | 30 | Bodyweight Glute Bridge | 2 | 12 | 15 | 5.5 | 120 | 3-1-1-1 |
| Constrained-Space Ramadan Maintenance Program | 3 | Boarding Room Ramadan Midday Maintenance Session | 30 | Dead Bug Isometric Hold | 2 | 1 | 1 | 5.5 | 90 | isometric-30s |
| Constrained-Space Ramadan Maintenance Program | 3 | Boarding Room Ramadan Midday Maintenance Session | 30 | Dumbbell Floor Press | 2 | 8 | 10 | 6.5 | 120 | 3-1-1-0 |
| Constrained-Space Ramadan Maintenance Program | 3 | Boarding Room Ramadan Midday Maintenance Session | 30 | Resistance Band Seated Row | 2 | 10 | 12 | 6.0 | 120 | 3-1-1-1 |
| General Full-Body Strength Program (Normal Fed) | 3 | Normal Gym Session — Day A (Compound Focus) | 60 | Barbell Back Squat | 4 | 6 | 8 | 8.0 | 150 | 2-0-1-0 |

*... menampilkan 5 dari 7 total baris hasil.*

### CQ05 (CQG2) — Kesesuaian latihan terhadap tingkat kemahiran praktisi (SWRL R12: Beginner vs Intermediate)
- Berkas kueri: `src/ontology/evaluation/sparql/cq05.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`4`** | Status: **PASS**

| practitionerLabel | expLabel | appropriateExerciseCount |
| --- | --- | --- |
| Andi (Student in 3x3m Boarding Room, Ramadan Midday, Lumbar Strain) | Beginner | 18 |
| Budi (Intermediate Gym Practitioner, Normal State) | Intermediate | 29 |
| Fajar (Intermediate Student, Bodyweight Kos, Ramadan Pre-Iftar) | Intermediate | 29 |
| Rina (Beginner Gym Practitioner with Knee Pain) | Beginner | 18 |

### CQ06 (CQG2) — [GAP v1.1] Inferensi otomatis kontraindikasi latihan akibat cedera sendi praktisi (Property Chain + SWRL R13)
- Berkas kueri: `src/ontology/evaluation/sparql/cq06.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`13`** | Status: **PASS**

| practitionerLabel | injuryLabel | jointLabel | exerciseLabel |
| --- | --- | --- | --- |
| Andi (Student in 3x3m Boarding Room, Ramadan Midday, Lumbar Strain) | Lumbar Lower Back Strain | Lumbar Spine | Barbell Back Squat |
| Andi (Student in 3x3m Boarding Room, Ramadan Midday, Lumbar Strain) | Lumbar Lower Back Strain | Lumbar Spine | Barbell Bent-Over Row |
| Andi (Student in 3x3m Boarding Room, Ramadan Midday, Lumbar Strain) | Lumbar Lower Back Strain | Lumbar Spine | Conventional Barbell Deadlift |
| Andi (Student in 3x3m Boarding Room, Ramadan Midday, Lumbar Strain) | Lumbar Lower Back Strain | Lumbar Spine | Standing Barbell Overhead Press |
| Rina (Beginner Gym Practitioner with Knee Pain) | Patellofemoral Knee Pain | Knee Joint (Tibiofemoral/Patellofemoral) | 45-Degree Leg Press |

*... menampilkan 5 dari 13 total baris hasil.*

### CQ07 (CQG2) — [GAP v1.1] Kandidat latihan aman di gym normal bagi praktisi dengan cedera lutut (Rina)
- Berkas kueri: `src/ontology/evaluation/sparql/cq07.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`14`** | Status: **PASS**

| exerciseLabel | patternLabel | equipLabel | rpe |
| --- | --- | --- | --- |
| Resistance Band Biceps Curl | Arm Isolation | Resistance Band | 5.5 |
| Standing Dumbbell Hammer Curl | Arm Isolation | Adjustable Dumbbell | 5.5 |
| Dead Bug Isometric Hold | Core Stability | No External Equipment (Bodyweight Only) | 5.0 |
| Forearm Plank | Core Stability | No External Equipment (Bodyweight Only) | 6.0 |
| Bodyweight Glute Bridge | Hip Hinge | No External Equipment (Bodyweight Only) | 5.5 |

*... menampilkan 5 dari 14 total baris hasil.*

### CQ08 (CQG3) — [GAP] Klasifikasi otomatis CompactSpaceExercise (<= 2.5 m2, plafon <= 2.2 m, low noise & impact)
- Berkas kueri: `src/ontology/evaluation/sparql/cq08.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`19`** | Status: **PASS**

| exerciseLabel | floorArea | ceilingM | noiseLabel | impactLabel |
| --- | --- | --- | --- | --- |
| Isometric Wall Sit | 1.2 | 2.0 | Low Level | Low Level |
| Resistance Band Biceps Curl | 1.2 | 2.0 | Low Level | Low Level |
| Standing Dumbbell Hammer Curl | 1.2 | 2.1 | Low Level | Low Level |
| Tempo Bodyweight Squat | 1.5 | 2.1 | Low Level | Low Level |
| Half-Kneeling Band Overhead Press | 1.6 | 2.0 | Low Level | Low Level |

*... menampilkan 5 dari 19 total baris hasil.*

### CQ09 (CQG3) — [GAP] Kompatibilitas spasial, akustik, & ketersediaan alat pada dua varian kamar kos
- Berkas kueri: `src/ontology/evaluation/sparql/cq09.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`28`** | Status: **PASS**

| envLabel | exerciseLabel | equipLabel | floorArea |
| --- | --- | --- | --- |
| Constrained Boarding Room (3x3m, Minimal Portable Gear) | Bodyweight Glute Bridge | No External Equipment (Bodyweight Only) | 1.8 |
| Constrained Boarding Room (3x3m, Minimal Portable Gear) | Bulgarian Split Squat | Sturdy Chair or Elevated Surface | 2.2 |
| Constrained Boarding Room (3x3m, Minimal Portable Gear) | Dead Bug Isometric Hold | No External Equipment (Bodyweight Only) | 1.8 |
| Constrained Boarding Room (3x3m, Minimal Portable Gear) | Dumbbell Floor Press | Adjustable Dumbbell | 2.0 |
| Constrained Boarding Room (3x3m, Minimal Portable Gear) | Dumbbell Goblet Squat | Adjustable Dumbbell | 1.8 |

*... menampilkan 5 dari 28 total baris hasil.*

### CQ10 (CQG3) — [GAP] Substitusi kontekstual otomatis dari latihan gym tak kompatibel ke pengganti kamar kos (SWRL R11)
- Berkas kueri: `src/ontology/evaluation/sparql/cq10.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`16`** | Status: **PASS**

| incompatibleLabel | patternLabel | substituteLabel | subEquipLabel |
| --- | --- | --- | --- |
| 45-Degree Leg Press | Squat / Knee-Dominant | Dumbbell Goblet Squat | Adjustable Dumbbell |
| 45-Degree Leg Press | Squat / Knee-Dominant | Isometric Wall Sit | No External Equipment (Bodyweight Only) |
| 45-Degree Leg Press | Squat / Knee-Dominant | Tempo Bodyweight Squat | No External Equipment (Bodyweight Only) |
| Barbell Back Squat | Squat / Knee-Dominant | Dumbbell Goblet Squat | Adjustable Dumbbell |
| Barbell Back Squat | Squat / Knee-Dominant | Isometric Wall Sit | No External Equipment (Bodyweight Only) |

*... menampilkan 5 dari 16 total baris hasil.*

### CQ11 (CQG3) — [GAP] Deteksi otomatis latihan tidak kompatibel secara spasial dengan kamar kos (SWRL R6a/R6b)
- Berkas kueri: `src/ontology/evaluation/sparql/cq11.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`10`** | Status: **PASS**

| exerciseLabel | floorArea | impactLabel | noiseLabel |
| --- | --- | --- | --- |
| Barbell Back Squat | 6.5 | Moderate Level | Moderate Level |
| Conventional Barbell Deadlift | 6.0 | High Level | High Level |
| Barbell Bench Press | 5.5 | Low Level | Moderate Level |
| 45-Degree Leg Press | 5.0 | Low Level | Moderate Level |
| Barbell Bent-Over Row | 5.0 | Low Level | Moderate Level |

*... menampilkan 5 dari 10 total baris hasil.*

### CQ12 (CQG4) — [GAP] Latihan ramah puasa kering siang hari Ramadan (FastingFriendlyExercise + SWRL R7, RPE <= 6.5)
- Berkas kueri: `src/ontology/evaluation/sparql/cq12.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`17`** | Status: **PASS**

| exerciseLabel | rpe | metabLabel | hydLabel |
| --- | --- | --- | --- |
| Dead Bug Isometric Hold | 5.0 | Low Level | Low Level |
| Bodyweight Glute Bridge | 5.5 | Low Level | Low Level |
| Incline Push-Up (Elevated Surface) | 5.5 | Low Level | Low Level |
| Resistance Band Biceps Curl | 5.5 | Low Level | Low Level |
| Standing Dumbbell Hammer Curl | 5.5 | Low Level | Low Level |

*... menampilkan 5 dari 17 total baris hasil.*

### CQ13 (CQG4) — [GAP] Kontraindikasi fisiologis pada puasa kering siang Ramadan akibat risiko dehidrasi (SWRL R8)
- Berkas kueri: `src/ontology/evaluation/sparql/cq13.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`13`** | Status: **PASS**

| exerciseLabel | rpe | hydLabel | metabLabel |
| --- | --- | --- | --- |
| High-Intensity Burpee | 9.0 | High Level | High Level |
| Barbell Back Squat | 8.5 | High Level | High Level |
| Bodyweight Jump Squat | 8.5 | High Level | High Level |
| Conventional Barbell Deadlift | 8.5 | High Level | High Level |
| Plyometric Box Jump | 8.5 | High Level | High Level |

*... menampilkan 5 dari 13 total baris hasil.*

### CQ14 (CQG4) — [GAP] Inferensi strategi adaptasi FITT-VP otomatis (tengah hari >3j vs pra-berbuka <=1.5j)
- Berkas kueri: `src/ontology/evaluation/sparql/cq14.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`10`** | Status: **PASS**

| contextLabel | hoursUntilRehyd | adaptLabel |
| --- | --- | --- |
| Boarding Room (Minimal Gear) — Ramadan Midday Dry Fasting | 5.0 | Avoid High-Glycolytic / High-Sweat Work (>1.5h Before Rehydration) |
| Boarding Room (Minimal Gear) — Ramadan Midday Dry Fasting | 5.0 | Cap Subjective Intensity at RPE <= 7.0 (3-4 RIR) |
| Boarding Room (Minimal Gear) — Ramadan Midday Dry Fasting | 5.0 | Enforce Controlled Eccentric Tempo (3-1-1) & Zero-Drop Acoustic Control |
| Boarding Room (Minimal Gear) — Ramadan Midday Dry Fasting | 5.0 | Extend Inter-Set Rest to 120-180s |
| Boarding Room (Minimal Gear) — Ramadan Midday Dry Fasting | 5.0 | Reduce Total Set Volume by 25-35% |

*... menampilkan 5 dari 10 total baris hasil.*

### CQ15 (CQG4) — [GAP] Perbandingan jumlah latihan layak di kamar kos saat siang Ramadan vs malam pasca-berbuka
- Berkas kueri: `src/ontology/evaluation/sparql/cq15.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`2`** | Status: **PASS**

| contextLabel | maxRPE | suitableCount |
| --- | --- | --- |
| Boarding Room (Minimal Gear) — Ramadan Midday Dry Fasting | 6.5 | 17 |
| Boarding Room (Minimal Gear) — Ramadan Post-Iftar | 8.5 | 19 |

### CQ16 (CQG5) — [GAP] Irisan kendala ganda (MultiConstraintSafeExercise & layak di kamar kos + siang Ramadan)
- Berkas kueri: `src/ontology/evaluation/sparql/cq16.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`17`** | Status: **PASS**

| exerciseLabel | patternLabel | equipLabel | floorArea | rpe |
| --- | --- | --- | --- | --- |
| Resistance Band Biceps Curl | Arm Isolation | Resistance Band | 1.2 | 5.5 |
| Standing Dumbbell Hammer Curl | Arm Isolation | Adjustable Dumbbell | 1.2 | 5.5 |
| Dead Bug Isometric Hold | Core Stability | No External Equipment (Bodyweight Only) | 1.8 | 5.0 |
| Forearm Plank | Core Stability | No External Equipment (Bodyweight Only) | 1.8 | 6.0 |
| Bodyweight Glute Bridge | Hip Hinge | No External Equipment (Bodyweight Only) | 1.8 | 5.5 |

*... menampilkan 5 dari 17 total baris hasil.*

### CQ17 (CQG5) — [GAP] Kueri rekomendasi siap-pakai Tahap 2 bagi Andi (kamar kos + siang Ramadan + nyeri punggung bawah)
- Berkas kueri: `src/ontology/evaluation/sparql/cq17.rq` | Baris tanpa penalaran: `0` → Setelah penalaran Pellet: **`16`** | Status: **PASS**

| exerciseLabel | regionLabel | patternLabel | equipLabel | floorArea | rpe |
| --- | --- | --- | --- | --- | --- |
| Dead Bug Isometric Hold | Core / Trunk Region | Core Stability | No External Equipment (Bodyweight Only) | 1.8 | 5.0 |
| Forearm Plank | Core / Trunk Region | Core Stability | No External Equipment (Bodyweight Only) | 1.8 | 6.0 |
| Bodyweight Glute Bridge | Lower Body Region | Hip Hinge | No External Equipment (Bodyweight Only) | 1.8 | 5.5 |
| Resistance Band Romanian Deadlift | Lower Body Region | Hip Hinge | Resistance Band | 1.6 | 6.5 |
| Dumbbell Goblet Squat | Lower Body Region | Squat / Knee-Dominant | Adjustable Dumbbell | 1.8 | 6.5 |

*... menampilkan 5 dari 16 total baris hasil.*

### CQ18 (CQG5) — Penyelarasan semantik SKOS (exactMatch/closeMatch) ke LiFT, OPE, PACO, EXMO, NCIt, UBERON, GO
- Berkas kueri: `src/ontology/evaluation/sparql/cq18.rq` | Baris tanpa penalaran: `70` → Setelah penalaran Pellet: **`70`** | Status: **PASS**

| entityLabel | matchType | externalIRI |
| --- | --- | --- |
| Anterior Deltoid | skos:broadMatch | http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C32446 |
| Lateral Deltoid | skos:broadMatch | http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C32446 |
| Posterior Deltoid | skos:broadMatch | http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#C32446 |
| Shoulder Impingement Syndrome | skos:broadMatch | http://purl.obolibrary.org/obo/EXMO_0000361 |
| Adjustable Dumbbell | skos:closeMatch | http://purl.obolibrary.org/obo/EXMO_0000225 |

*... menampilkan 5 dari 70 total baris hasil.*

---

## 3. Validasi Integritas Data Tertutup (*SHACL Validation*) untuk Tahap 2

- **Berkas SHACL Shapes:** `src/ontology/evaluation/shapes/stco_shapes.shacl.ttl`
- **Graf Target:** `src/ontology/artifacts/stco-inferred.ttl`
- **Hasil Konformansi:** **PASS (`Conforms: True`, 0 pelanggaran)**
- **Uji Negatif SHACL (*Malformed Record Injection*):** **PASS** — Menyisipkan Ex_Malformed_Test tanpa atribut wajib dan defaultRPE=15.0 (di luar skala 1-10).

```text
Validation Report
Conforms: True
```
