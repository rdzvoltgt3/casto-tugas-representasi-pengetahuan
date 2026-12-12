# Pengembangan Ontologi Latihan Kekuatan Sadar-Konteks (*Strength Training Context-Aware Ontology* — STCO)

> **Identitas Ontologi:** `stco:` — `https://purl.org/stco/ontology#` (Versi `1.0.0`)  
> **Formalisme:** OWL 2 DL ($\mathcal{SROIQ}^{(D)}$) + 20 Klausa Aturan *DL-Safe SWRL*  
> **Metodologi:** *Ontology Development 101* (OD101 — Noy & McGuinness, 2001) & *LOT ORSD* (OEG-UPM)  
> **Dokumen Terkait:** [ORSD Resmi (`01a-orsd.md`)](./01a-orsd.md) | [Tinjauan Literatur (`02-literature-review.md`)](../01-context/02-literature-review.md) | [Panduan Eksekusi (`GUIDE-TAHAP-1.md`)](../GUIDE-TAHAP-1.md)

---

## Pendahuluan

### Latar Belakang
Latihan kekuatan (*strength training* / *resistance training*) merupakan intervensi utama untuk meningkatkan kekuatan otot, hipertrofi, stabilitas inti, dan kepadatan tulang (ACSM, 2009; Haff & Triplett, 2016). Meskipun literatur Web Semantik telah menghasilkan beberapa ontologi kebugaran dan kedokteran olahraga—yaitu **LiFT** (Coladangelo, 2022), **OPE** (Foust, 2013), **PACO** (Kim et al., 2019), dan **EXMO** (Liu et al., 2024)—hasil inspeksi dan analisis kesenjangan pada [`02-literature-review.md`](../01-context/02-literature-review.md) membuktikan bahwa **tidak satu pun dari keempat ontologi rujukan tersebut mampu menalar secara deduktif interaksi antara biomekanika latihan kekuatan dengan kendala operasional kontekstual**.

Secara konkret, praktisi di dunia nyata kerap menghadapi kondisi batas yang menuntut adaptasi presisi:
1. **Keterbatasan Ruang, Akustik, dan Peralatan (*Constrained Indoor Space*):** Misalnya latihan di **kamar kos** berukuran $2{,}5\times 3\text{ m}$ hingga $3\times 3\text{ m}$ dengan luas lantai bebas efektif hanya $2{,}0\text{–}2{,}5\text{ m}^2$, tinggi plafon terbatas, larangan benturan keras/kebisingan lantai, dan hanya memiliki peralatan portabel minimal (*resistance band*, *adjustable dumbbell*, atau murni berat badan).
2. **Keterbatasan Fisiologis-Temporal (*Dry Fasting Daytime*):** Misalnya latihan pada **siang hari bulan Ramadan** tanpa asupan cairan maupun kalori selama 12–14 jam, yang meningkatkan risiko hipohidrasi, kelelahan sistem saraf pusat, serta menuntut pembatasan intensitas subjektif ($\text{RPE} \le 6{,}5\text{–}7{,}0$), pengurangan volume set, dan perpanjangan jeda istirahat antarset.

Menjawab tantangan tersebut tanpa membiasakan ontologi ke skenario sempit, **Strength Training Context-Aware Ontology (STCO)** dirancang dengan prinsip **pemisahan lapisan (*separation of concerns*)**: memodelkan esensi domain latihan kekuatan secara **general**, lalu melengkapinya dengan **lapisan konteks modular** (`SpatialEnvironmentContext` dan `PhysiologicalTemporalContext`) serta **aturan deduktif *DL-Safe SWRL*** agar kamar kos, kamar hotel, puasa siang Ramadan, maupun fasilitas gym komersial normal seluruhnya dapat dinalar secara seragam dan siap dikonsumsi oleh Sistem Rekomendasi pada Tahap 2.

### Kebutuhan Fungsional
Ringkasan kebutuhan fungsional (spesifikasi rinci dan *Pre-Glossary* tersedia pada [ORSD STCO](./01a-orsd.md)):
1. **Representasi Biomekanika & Anatomi Inti:** Memodelkan tipe latihan kekuatan, peran otot (*agonist*, *synergist*, *antagonist*), regio tubuh (melalui *property chain*), sendi terdampak, pola gerak, tipe kontraksi (*isotonic*/*isometric*/*isokinetic*), kompleksitas sendi (*compound*/*isolation*), modalitas, dan peralatan.
2. **Pemrograman FITT-VP & Keselamatan Cedera:** Memodelkan struktur program, sesi, resep FITT-VP (*sets*, *reps*, *RPE*, *rest*, *tempo*), kesesuaian tingkat pengalaman praktisi, serta inferensi otomatis kontraindikasi latihan akibat cedera sendi.
3. **Penalaran Konteks Spasial & Substitusi Otomatis:** Menalar kecocokan luas lantai ($\text{m}^2$), tinggi plafon ($\text{m}$), batas kebisingan/benturan, dan ketersediaan alat pada ruang terbatas (termasuk kamar kos), mendeteksi ketidakcocokan spasial, serta menginferensikan latihan substitusi yang mempertahankan pola gerak dan otot primer yang sama.
4. **Penalaran Konteks Fisiologis Puasa Kering & Adaptasi FITT-VP:** Menalar batas RPE dan risiko dehidrasi pada puasa tanpa cairan (termasuk siang hari Ramadan), menandai latihan terkontraindikasi, serta merekomendasikan strategi adaptasi FITT-VP yang peka terhadap sisa waktu menuju rehidrasi (*midday* $>3\text{ jam}$ vs. *pre-iftar* $\le 1{,}5\text{ jam}$).
5. **Integrasi Multi-Konteks & Keterpakaian Tahap 2:** Menginferensikan irisan aman kendala ganda (`MultiConstraintSafeExercise`, `isSuitableForContext`, `isCandidateExerciseFor`) yang langsung dapat dikueri via SPARQL 1.1.

### Kebutuhan Nonfungsional
1. **Generalitas Tanpa Bias Konteks (*Non-Biased Design*):** Tidak ada kelas TBox inti yang dikhususkan secara statis untuk "KamarKos" atau "Ramadan"; keduanya dimodelkan sebagai instansiasi dari abstraksi konteks general.
2. **Konsistensi Logis & *Decidability* OWL 2 DL:** Ontologi inti (`stco.owl`) wajib konsisten pada **HermiT** (0 kelas *unsatisfiable*), dan ontologi beraturan (`stco-with-rules.owl`) wajib konsisten pada **Pellet 2.3.1** dengan seluruh aturan *DL-Safe SWRL* aktif.
3. **Penggunaan Kembali Terkendali (*Soft Reuse*) & Interoperabilitas:** Penyelarasan semantik eksplisit ke LiFT, OPE, PACO, EXMO, NCIt, UBERON, dan GO melalui predikat `skos:exactMatch` dan `skos:closeMatch`.
4. **Kualitas Struktural & Anotasi Dwibahasa:** 100% kelas dan properti beranotasi `rdfs:label` (`@en`, `@id`), `skos:prefLabel`, dan `schema:description`; 0 temuan *pitfall* OOPS! (P04, P08, P11, P22, P36).
5. **Serialisasi Ganda & Kontrak Integritas Tahap 2:** Tersedia dalam format **RDF/XML** (`.owl`) dan **Turtle** (`.ttl`), serta 100% konforman terhadap kontrak *Closed-World Assumption* **SHACL** (0 pelanggaran).

---

## Pengembangan Ontologi Menggunakan Metodologi OD101

Pengembangan STCO menerapkan tujuh langkah iteratif metodologi **Ontology Development 101 (OD101 — Noy & McGuinness, 2001)**.

### Tahap 1—Mendefinisikan Domain dan Ruang Lingkup

#### Domain
Domain utama ontologi ini adalah **Ilmu Latihan Kekuatan (*Strength & Resistance Training*)** dalam lingkup representasi pengetahuan *Computer Science*, mencakup anatomi muskuloskeletal fungsional, biomekanika gerakan, peralatan resistensi, pemrograman FITT-VP, keselamatan cedera muskuloskeletal, serta lapisan konteks spasial dan fisiologis-temporal yang memengaruhi kelayakan pelaksanaan latihan.

#### Ruang Lingkup (*Scope*)
- **Di dalam ruang lingkup (*In-Scope*):** Katalog tipe gerakan latihan kekuatan (30 gerakan lintas 10 pola gerak fundamental), 18 kelompok otot utama, 3 regio tubuh, 7 sendi biomekanis, 12 kategori peralatan berdasarkan portabilitas, parameter geometris-akustik lingkungan latihan, parameter fisiologis-temporal (normal, puasa terhidrasi, puasa kering siang hari), profil praktisi & cedera sendi, strategi adaptasi FITT-VP, serta struktur program/sesi/resep latihan.
- **Di luar ruang lingkup (*Out-of-Scope*):** Cabang olahraga non-kekuatan (olahraga air, salju, permainan bola), perencanaan gizi makro/mikro rinci, diagnosis medis klinis non-muskuloskeletal, akuisisi sinyal sensor IoT *real-time*, serta algoritma pemeringkatan rekomendasi/UI aplikasi (yang menjadi fokus Tahap 2 dan Tahap 3).

#### Pengguna dan Pemelihara
- **Pengguna Utama (*End-Users*):** (1) Sistem Rekomendasi Berbasis Ontologi (Tahap 2) dan Aplikasi Akhir (Tahap 3) sebagai konsumen SPARQL otomatis; (2) Praktisi latihan kekuatan umum maupun berkendala (mahasiswa kos, praktisi saat Ramadan, pelancong); (3) Pelatih kebugaran (*Strength & Conditioning Coach*); (4) Peneliti *Semantic Web / Knowledge Engineering*.
- **Pemelihara (*Maintainers*):** Tim *Ontology Engineer* KRR yang memelihara skema TBox/RBox, aturan SWRL, serta katalog ABox secara terversi menggunakan pipeline Python (`src/ontology/build_ontology.py`) maupun Protégé Desktop.

#### Tujuan Pembuatan Ontologi
1. Membangun kosakata formal dan *machine-actionable* untuk latihan kekuatan yang mengisi kesenjangan penalaran kontekstual pada LiFT, OPE, PACO, dan EXMO.
2. Memampukan klasifikasi otomatis gerakan, deteksi kontraindikasi, substitusi kontekstual, dan rekomendasi adaptasi FITT-VP melalui *reasoner* OWL 2 DL dan SWRL.
3. Menyediakan basis pengetahuan terverifikasi dan tervalidasi SHACL yang siap dikonsumsi pada Tahap 2.

#### Pertanyaan Kompetensi (*Competency Questions* / CQs)
Sebanyak **18 *Competency Questions*** dirumuskan ke dalam 5 grup (**CQG1–CQG5**), mencakup **8 CQ kondisi normal & interoperabilitas** serta **10 *Gap CQs*** (`[GAP]`) yang **tidak dapat dijawab oleh keempat ontologi referensi (LiFT, OPE, PACO, EXMO)**:

| ID | Grup | Kategori | Rumusan Pertanyaan Kompetensi (*Competency Question*) |
| :--- | :---: | :---: | :--- |
| **CQ01** | CQG1 | Normal | Latihan kekuatan apa saja yang menargetkan otot primer tertentu (*Pectoralis Major*) beserta otot sinergis dan pola geraknya? |
| **CQ02** | CQG1 | Normal | Latihan mana yang terklasifikasi otomatis sebagai *Compound*, *Isolation*, atau *Isometric* melalui *Defined Classes* OWL 2 DL? |
| **CQ03** | CQG1 | Normal | Regio tubuh apa saja yang ditargetkan setiap latihan melalui inferensi *property chain*, dan peralatan utama apa yang diperlukan? |
| **CQ04** | CQG1 | Normal | Bagaimana rincian struktur program dan peresepan FITT-VP (*sets*, *reps*, *RPE*, *rest*, *tempo*) untuk sesi normal dan adaptif? |
| **CQ05** | CQG2 | Normal | Berapa banyak latihan yang sesuai dengan tingkat kemahiran masing-masing praktisi (*Beginner* vs. *Intermediate*)? |
| **CQ06** | CQG2 | Normal | Latihan mana yang secara otomatis dikontraindikasikan bagi praktisi dengan cedera sendi tertentu (lutut / punggung bawah)? |
| **CQ07** | CQG2 | Normal | Pada gym normal, kandidat latihan aman apa saja bagi praktisi pemula dengan nyeri lutut (*Rina*) setelah menapis kontraindikasi? |
| **CQ08** | CQG3 | **`[GAP]`** | Latihan apa yang terklasifikasi otomatis sebagai `CompactSpaceExercise` ($\le 2{,}5\text{ m}^2$, plafon $\le 2{,}2\text{ m}$, rendah benturan & kebisingan)? |
| **CQ09** | CQG3 | **`[GAP]`** | Latihan apa yang kompatibel secara spasial, akustik, dan ketersediaan alat pada kamar kos $3\times 3\text{ m}$ (alat minimal) vs. kamar kos tanpa alat ($2{,}0\text{ m}^2$)? |
| **CQ10** | CQG3 | **`[GAP]`** | Latihan pengganti (*contextual substitute*) apa yang otomatis diinferensikan saat latihan gym tidak muat di kamar kos dengan tetap menjaga pola gerak dan otot primer sama? |
| **CQ11** | CQG3 | **`[GAP]`** | Latihan kekuatan mana yang terdeteksi secara deduktif tidak kompatibel secara spasial (*spatially incompatible*) terhadap kamar kos? |
| **CQ12** | CQG4 | **`[GAP]`** | Latihan kekuatan apa saja yang aman secara fisiologis (`FastingFriendlyExercise` & *compatible*) pada puasa kering siang hari Ramadan ($\text{RPE}\le 6{,}5$, risiko dehidrasi rendah)? |
| **CQ13** | CQG4 | **`[GAP]`** | Latihan mana yang dikontraindikasikan secara fisiologis pada siang hari Ramadan akibat risiko dehidrasi melampaui batas? |
| **CQ14** | CQG4 | **`[GAP]`** | Strategi adaptasi FITT-VP apa yang otomatis direkomendasikan saat puasa kering, termasuk perbedaan jendela tengah hari ($>3\text{ jam}$) vs. pra-berbuka ($\le 1{,}5\text{ jam}$)? |
| **CQ15** | CQG4 | **`[GAP]`** | Bagaimana perbandingan jumlah latihan yang layak di kamar kos yang sama antara siang hari Ramadan (*dry fasting*) vs. malam pasca-berbuka (*fed & rehydrated*)? |
| **CQ16** | CQG5 | **`[GAP]`** | Latihan apa yang memenuhi kendala ganda sekaligus—terklasifikasi `MultiConstraintSafeExercise` dan layak pada konteks kamar kos + siang Ramadan? |
| **CQ17** | CQG5 | **`[GAP]`** | Untuk profil lengkap *Andi* (pemula, nyeri punggung bawah, kamar kos 3×3 m, siang Ramadan), kandidat latihan aman apa beserta atribut lengkapnya yang siap dikonsumsi Tahap 2? |
| **CQ18** | CQG5 | Interop | Bagaimana pemetaan semantik SKOS (`exactMatch` / `closeMatch`) entitas STCO ke LiFT, OPE, PACO, EXMO, NCIt, UBERON, dan GO? |

---

### Tahap 2—Pertimbangan Penggunaan Kembali Ontologi yang Sudah Ada

Sesuai praktik terbaik rekayasa ontologi (*ontology reuse*), empat ontologi rujukan pada [`docs/04-references/`](../04-references/) telah diinspeksi secara menyeluruh. Mengingat keempat ontologi memiliki fondasi *upper ontology* dan tujuan yang berbeda (EXMO terikat penuh pada BFO dengan 657 *object properties* OBO/RO; OPE menggunakan OWL/XML dengan ratusan kelas anatomi umum/penyakit tanpa ABox; PACO mencakup olahraga air/salju dan kuesioner aktivitas fisik umum; LiFT tersedia dalam bentuk spesifikasi desain slide), **impor monolitik (`owl:imports`) terhadap seluruh berkas akan menimbulkan *ontology bloat*, ketidakselarasan *upper ontology*, dan penurunan performa *reasoner***.

Oleh karena itu, STCO menerapkan strategi ***Soft Reuse* (Adopsi Pola Konseptual + Penyelarasan Semantik SKOS)** dengan total **84 pemetaan eksternal** (`skos:exactMatch` & `skos:closeMatch`):

| Ontologi Referensi | Pola & Konsep yang Diadopsi / Diinspirasi | Penyelarasan Semantik pada STCO |
| :--- | :--- | :--- |
| **LiFT** (Coladangelo, 2022) | Pemisahan `ExerciseType` vs. resep latihan; peran otot (`agonist`/`synergist`/`antagonist`); `MovementPattern`, `MuscleAction`, `Modality`, `Difficulty`, `Program/Session`; konsep substitusi `alternativeFor` (ditingkatkan dari manual menjadi deduktif SWRL); konvensi anotasi `skos:prefLabel` & `schema:description`. | `skos:closeMatch` pada `ExerciseType`, `BodyRegion`, `MuscleGroup`, `ExerciseEquipment`, `MovementPattern`, `MuscleActionType`, `ExerciseModality`, `DifficultyLevel`, `TrainingProgram`, `TrainingSession`; `skos:exactMatch` pada `Ex_DumbbellHammerCurl`. |
| **OPE** (Foust, 2013) | Taksonomi tipe kontraksi (`Isotonic`, `Isometric`, `Isokinetic`); pembedaan peralatan portabel vs. mesin stasioner (`PersonalGearEquipment` vs. `StationaryMachineEquipment`); orientasi klinis `StrengthFitnessHealthOutcome` dan `Injury`. | `skos:closeMatch` pada `AnatomicalStructure`, `MuscleGroup`, `IsotonicStrengthExercise`, `IsometricStrengthExercise`, `PortableEquipment`, `HeavyOrStationaryEquipment`, `HealthOutcome`, `StrengthTrainingOutcome`, `InjuryCondition`. |
| **PACO** (Kim et al., 2019) | Pola *Defined Class* berbasis `owl:equivalentClass` untuk `StrengthExercise` dan penggunaan *XSD datatype facets* pada kelas terdefinisi; pola `Modifier` (`Intensity`, `Location`: `Indoor`/`Outdoor`); pasangan *inverse properties*. | `skos:exactMatch` pada `Outcome_IncreasedMuscleStrength` & `Outcome_IncreasedBoneDensity`; `skos:closeMatch` pada `StrengthExercise`, `ExerciseEquipment`, `BiomechanicalAttribute`, `SeverityOrIntensityLevel`, `SpatialEnvironmentContext`, `IndoorEnvironment`, `OutdoorEnvironment`. |
| **EXMO** (Liu et al., 2024/2025) | Kerangka peresepan latihan **FITT-VP** (`EXMO_0000015`), katalog alat kekuatan (`barbell`, `dumbbell`, `kettlebell`, `resistance band`, `pull-up bar`, `weight machine`), `bodyweight exercise`, `home exercise`, cedera muskuloskeletal (`EXMO_0000361`, `EXMO_0000365`). | `skos:exactMatch` / `skos:closeMatch` ke IRI OBO `EXMO_0000013`, `EXMO_0000015`, `EXMO_0000017`, `EXMO_0000088`, `EXMO_0000091`, `EXMO_0000153`, `EXMO_0000207`, `EXMO_0000221`–`0000235`, `EXMO_0000361`, `EXMO_0000365`, `EXMO_0000379`, `EXMO_0000396`, ditambah anchor biomedis **NCIt**, **UBERON**, dan **GO**. |

---

### Tahap 3—Penyebutan Istilah-Istilah Penting

Berdasarkan ekstraksi *Pre-Glossary* dari ORSD, domain latihan kekuatan, dan kedua tantangan kontekstual, istilah-istilah inti dikelompokkan menjadi tujuh kelompok semantik bersih:
1. **Gerakan & Klasifikasi Latihan:** *ExerciseType*, *StrengthExercise*, *Bodyweight*, *Weighted*, *Compound*, *Isolation*, *Isotonic*, *Isometric*, *CompactSpaceExercise*, *HighImpactOrNoisyExercise*, *FastingFriendlyExercise*, *HighHydrationRiskExercise*, *MultiConstraintSafeExercise*.
2. **Anatomi & Biomekanika:** *BodyRegion* (*UpperBody*, *LowerBody*, *Core*), *MuscleGroup* (18 otot rangka utama), *AnatomicalJoint* (7 sendi utama), *Agonist*, *Synergist*, *Antagonist*, *MovementPattern* (10 pola), *MuscleActionType*, *MovementComplexity*, *ExerciseModality*.
3. **Peralatan:** *NoEquipment*, *PortableEquipment* (*ExerciseMat*, *SturdyChairOrBedEdge*, *DoorframePullUpBar*, *ResistanceBand*, *AdjustableDumbbell*, *Kettlebell*), *HeavyOrStationaryEquipment* (*BarbellAndRack*, *FlatWeightBench*, *PlyometricBox*, *CableMachine*, *LegPressMachine*).
4. **Konteks Spasial & Akustik:** *SpatialEnvironmentContext*, *IndoorEnvironment*, *ConstrainedIndoorEnvironment*, *SpaciousIndoorEnvironment*, *OutdoorEnvironment*, *usableFloorAreaSqm*, *ceilingHeightM*, *NoiseLevel*, *ImpactLevel*.
5. **Konteks Fisiologis-Temporal & Adaptasi:** *PhysiologicalTemporalContext*, *FedPhysiologicalContext*, *FastingPhysiologicalContext*, *DryFastingDaytimeContext*, *HydratedFastingContext*, *isFastingState*, *allowsFluidIntake*, *fastingDurationHours*, *hoursUntilRehydration*, *defaultRPE*, *recommendedMaxRPE*, *MetabolicDemand*, *HydrationRisk*, *AdaptationStrategy*.
6. **Praktisi & Keselamatan:** *Practitioner*, *DifficultyLevel* / *ExperienceLevel*, *TrainingGoal*, *InjuryCondition*, *placesHighStressOnJoint*, *isContraindicatedForPractitioner*.
7. **Pemrograman FITT-VP:** *TrainingProgram*, *TrainingSession*, *ExercisePrescription*, *Sets*, *RepsMin/Max*, *TargetRPE*, *RestSec*, *Tempo*, *WeeklyFrequency*, *SessionDurationMin*.

---

### Tahap 4–Pendefinisian Kelas dan Hierarki Kelas

STCO mengadopsi pendekatan **kombinasi (*middle-out*)**: merumuskan konsep inti domain latihan kekuatan terlebih dahulu, lalu menggeneralisasinya ke dalam **7 modul kelas tingkat atas yang saling disjoin secara eksplisit (`owl:AllDisjointClasses`)** dengan total **59 kelas OWL** (**38 *primitive classes*** dan **21 *defined classes*** berbasis `owl:equivalentClass`).

```mermaid
flowchart TD
    Thing["owl:Thing"]
    Thing --> M1["1. ExerciseType (Domain Inti)"]
    Thing --> M2["2. AnatomicalStructure"]
    Thing --> M3["3. ExerciseEquipment"]
    Thing --> M4["4. BiomechanicalAttribute"]
    Thing --> M5["5. TrainingContextEntity (Konteks General)"]
    Thing --> M6["6. PractitionerEntity"]
    Thing --> M7["7. TrainingProgramEntity"]

    M1 --> SE["StrengthExercise [Defined]"]
    SE --> SE1["Bodyweight / Weighted [Defined]"]
    SE --> SE2["Compound / Isolation [Defined]"]
    SE --> SE3["Isotonic / Isometric [Defined]"]
    SE --> SE4["CompactSpaceExercise [Defined]"]
    SE --> SE5["FastingFriendlyExercise [Defined]"]
    SE4 --> SE6["MultiConstraintSafeExercise [Defined]"]
    SE5 --> SE6

    M2 --> A1["BodyRegion | MuscleGroup | AnatomicalJoint"]
    M3 --> E1["NoEquipment | PortableEquipment | HeavyOrStationaryEquipment"]
    M4 --> B1["MovementPattern | MuscleActionType | Modality | Difficulty | Severity | Goal | Outcome"]

    M5 --> C1["SpatialEnvironmentContext (Indoor / Constrained / Spacious / Outdoor)"]
    M5 --> C2["PhysiologicalTemporalContext (Fed / Fasting / DryFastingDaytime / HydratedFasting)"]
    M5 --> C3["TrainingContext (HighSpatial / HighPhysiological / DualConstraint)"]
    M5 --> C4["AdaptationStrategy"]

    M6 --> P1["Practitioner | InjuryCondition"]
    M7 --> PR1["TrainingProgram | TrainingSession | ExercisePrescription"]
```

#### Daftar Ringkas 21 *Defined Classes* (`owl:equivalentClass`) untuk Klasifikasi Otomatis OWL 2 DL
| Kelas Terdefinisi | Aksioma Logika Deskripsi (*Manchester / DL Notation*) |
| :--- | :--- |
| `StrengthExercise` | $\text{ExerciseType} \sqcap \exists\text{hasIntendedOutcome}.\text{StrengthTrainingOutcome}$ |
| `BodyweightStrengthExercise` | $\text{StrengthExercise} \sqcap (\text{requiresNoExternalEquipment} \ni \text{true})$ |
| `WeightedStrengthExercise` | $\text{StrengthExercise} \sqcap (\text{requiresNoExternalEquipment} \ni \text{false})$ |
| `CompoundStrengthExercise` | $\text{StrengthExercise} \sqcap (\text{hasMovementComplexity} \ni \text{Complexity\_MultiJoint})$ |
| `IsolationStrengthExercise` | $\text{StrengthExercise} \sqcap (\text{hasMovementComplexity} \ni \text{Complexity\_SingleJoint})$ |
| `IsotonicStrengthExercise` | $\text{StrengthExercise} \sqcap (\text{hasMuscleAction} \ni \text{MuscleAction\_Isotonic})$ |
| `IsometricStrengthExercise` | $\text{StrengthExercise} \sqcap (\text{hasMuscleAction} \ni \text{MuscleAction\_Isometric})$ |
| `CompactSpaceExercise` | $\text{StrengthExercise} \sqcap \exists\text{requiredFloorAreaSqm}.(\le 2.5) \sqcap \exists\text{requiredCeilingClearanceM}.(\le 2.2) \sqcap (\text{hasImpactLevel} \ni \text{Level\_Low}) \sqcap (\text{hasNoiseLevel} \ni \text{Level\_Low})$ |
| `HighImpactOrNoisyExercise` | $\text{StrengthExercise} \sqcap ((\text{hasImpactLevel} \ni \text{Level\_High}) \sqcup (\text{hasNoiseLevel} \ni \text{Level\_High}))$ |
| `FastingFriendlyExercise` | $\text{StrengthExercise} \sqcap (\text{hasHydrationRisk} \ni \text{Level\_Low}) \sqcap \exists\text{defaultRPE}.(\le 7.0) \sqcap ((\text{hasMetabolicDemand} \ni \text{Level\_Low}) \sqcup (\text{hasMetabolicDemand} \ni \text{Level\_Moderate}))$ |
| `HighHydrationRiskExercise` | $\text{StrengthExercise} \sqcap ((\text{hasHydrationRisk} \ni \text{Level\_High}) \sqcup (\text{hasMetabolicDemand} \ni \text{Level\_High}))$ |
| `MultiConstraintSafeExercise` | $\text{CompactSpaceExercise} \sqcap \text{FastingFriendlyExercise}$ |
| `ConstrainedIndoorEnvironment` | $\text{IndoorEnvironment} \sqcap \exists\text{usableFloorAreaSqm}.(\le 6.0)$ |
| `SpaciousIndoorEnvironment` | $\text{IndoorEnvironment} \sqcap \exists\text{usableFloorAreaSqm}.(> 6.0)$ |
| `FedPhysiologicalContext` | $\text{PhysiologicalTemporalContext} \sqcap (\text{isFastingState} \ni \text{false})$ |
| `FastingPhysiologicalContext` | $\text{PhysiologicalTemporalContext} \sqcap (\text{isFastingState} \ni \text{true})$ |
| `DryFastingDaytimeContext` | $\text{PhysiologicalTemporalContext} \sqcap (\text{isFastingState} \ni \text{true}) \sqcap (\text{allowsFluidIntake} \ni \text{false})$ |
| `HydratedFastingContext` | $\text{PhysiologicalTemporalContext} \sqcap (\text{isFastingState} \ni \text{true}) \sqcap (\text{allowsFluidIntake} \ni \text{true})$ |
| `HighSpatialConstraintContext` | $\text{TrainingContext} \sqcap \exists\text{hasSpatialContext}.\text{ConstrainedIndoorEnvironment}$ |
| `HighPhysiologicalConstraintContext` | $\text{TrainingContext} \sqcap \exists\text{hasPhysiologicalContext}.\text{DryFastingDaytimeContext}$ |
| `DualConstraintTrainingContext` | $\text{HighSpatialConstraintContext} \sqcap \text{HighPhysiologicalConstraintContext}$ |

---

### Tahap 5—Pendefinisian Properti dari Kelas (*Slots*)

STCO mendefinisikan **54 *Object Properties*** (mencakup 9 pasang *inverse properties* / 18 properti berelasi *inverse*, 16 properti fungsional, dan 3 *OWL 2 Property Chains*) serta **25 *Datatype Properties*** (seluruhnya `owl:FunctionalProperty`).

#### A. Ringkasan *Object Properties* Utama (RBox)
| Kategori | Properti (*Object Property*) | Domain $\rightarrow$ Range | Karakteristik / Invers |
| :--- | :--- | :--- | :--- |
| **Anatomi** | `targetsMuscle` (`targetsPrimaryMuscle`, `targetsSynergistMuscle`, `targetsAntagonistMuscle`) | `ExerciseType` $\rightarrow$ `MuscleGroup` | Invers: `isTargetedByExercise` |
| **Anatomi** | `isPartOfBodyRegion` / `targetsBodyRegion` | `MuscleGroup`/`ExerciseType` $\rightarrow$ `BodyRegion` | `Functional`; `targetsBodyRegion` via *Property Chain 1* |
| **Anatomi** | `placesHighStressOnJoint` | `ExerciseType` $\rightarrow$ `AnatomicalJoint` | Invers: `isStressedByExercise` |
| **Biomekanika** | `hasMovementPattern`, `hasMuscleAction`, `hasMovementComplexity`, `hasModality`, `hasDifficultyLevel` | `ExerciseType` $\rightarrow$ atribut terkait | `FunctionalProperty` |
| **Kualifikasi** | `hasImpactLevel`, `hasNoiseLevel`, `hasMetabolicDemand`, `hasHydrationRisk` | `ExerciseType` $\rightarrow$ `SeverityOrIntensityLevel` | `FunctionalProperty` |
| **Alat & Tujuan** | `requiresPrimaryEquipment`, `supportsTrainingGoal`, `hasIntendedOutcome` | `ExerciseType` $\rightarrow$ `Equipment`/`Goal`/`Outcome` | Invers alat: `isPrimaryEquipmentFor` |
| **Konteks** | `hasAvailableEquipment`, `hasSpatialContext`, `hasPhysiologicalContext`, `recommendsAdaptation` | `Env`/`Context` $\rightarrow$ `Equipment`/`Env`/`Phys`/`Adaptation` | `hasSpatialContext` & `hasPhysiologicalContext` fungsional |
| **Deduktif Spasial** | `satisfiesSpatialDimensionsOf`, `satisfiesEquipmentOf`, `satisfiesAcousticImpactOf`, `isSpatiallyCompatibleWith`, `isSpatiallyIncompatibleWith` | `ExerciseType` $\rightarrow$ `SpatialEnvironmentContext` | Diinferensikan via SWRL R1–R6b |
| **Deduktif Fisiologi** | `isPhysiologicallyCompatibleWith`, `isPhysiologicallyContraindicatedIn` | `ExerciseType` $\rightarrow$ `PhysiologicalTemporalContext` | Diinferensikan via SWRL R7–R8 |
| **Deduktif Gabungan** | `isSuitableForContext`, `hasContextualSubstitute` | `ExerciseType` $\rightarrow$ `TrainingContext` / `ExerciseType` | Invers: `hasSuitableExercise`, `isContextualSubstituteFor` (SWRL R9, R11) |
| **Praktisi & Cedera** | `hasExperienceLevel`, `hasTrainingGoal`, `hasInjuryCondition`, `affectsAnatomicalJoint`, `operatesInContext` | `Practitioner`/`Injury` $\rightarrow$ atribut terkait | `hasExperienceLevel`, `operatesInContext` fungsional |
| **Deduktif Praktisi** | `isSkillAppropriateFor`, `isContraindicatedForPractitioner`, `isCandidateExerciseFor` | `ExerciseType` $\rightarrow$ `Practitioner` | Invers: `hasContraindicatedExercise` (*Property Chain 2* + R13), `hasCandidateExercise` (R14) |
| **FITT-VP Program** | `hasTrainingSession`, `hasPrescribedExercise`, `prescribesExerciseType`, `designedForContext`, `sessionContainsExerciseType` | `Program`/`Session`/`Prescription` $\rightarrow$ target | Invers: `isSessionOfProgram`; `sessionContainsExerciseType` via *Property Chain 3* |

#### B. Ringkasan *Datatype Properties* Kuantitatif (Seluruhnya `FunctionalProperty`)
| Entitas Domain | Properti (*Datatype Property*) | Tipe XSD | Makna & Satuan |
| :--- | :--- | :---: | :--- |
| `ExerciseType` | `requiredFloorAreaSqm`, `requiredCeilingClearanceM`, `defaultRPE`, `requiresNoExternalEquipment` | `float`, `float`, `float`, `boolean` | Luas lantai ($\text{m}^2$), tinggi plafon ($\text{m}$), RPE skala 1–10, tanpa alat |
| `SpatialEnvironmentContext` | `usableFloorAreaSqm`, `ceilingHeightM`, `maxAllowedNoiseRank`, `maxAllowedImpactRank` | `float`, `float`, `int`, `int` | Dimensi ruang bebas & ambang kebisingan/benturan (1–3) |
| `PhysiologicalTemporalContext` | `isFastingState`, `allowsFluidIntake`, `fastingDurationHours`, `hoursUntilRehydration`, `recommendedMaxRPE`, `maxAllowedHydrationRiskRank`, `recommendedMaxSessionDurationMin` | `bool`, `bool`, `float`, `float`, `float`, `int`, `int` | Status puasa, akses cairan, durasi puasa/rehidrasi (jam), ambang RPE, risiko hidrasi (1–3), durasi sesi (menit) |
| `SeverityOrIntensityLevel` / `DifficultyLevel` | `hasSeverityRank`, `hasLevelRank` | `int`, `int` | Peringkat ordinal numerik (1–3) untuk komparasi SWRL |
| `ExercisePrescription` / `Session` / `Program` | `prescribedSets`, `prescribedRepsMin`, `prescribedRepsMax`, `prescribedTargetRPE`, `prescribedRestSec`, `prescribedTempo`, `hasSessionDurationMin`, `hasWeeklyFrequency` | `int`, `int`, `int`, `float`, `int`, `string`, `int`, `int` | Parameter operasional resep FITT-VP lengkap |

---

### Tahap 6–Pendefinisian Batasan/Faset dari Properti/*Slots*

Integritas semantik STCO ditegakkan melalui **dua lapisan faset komplementer**:
1. **Faset *Open-World* pada OWL 2 DL (TBox & RBox):**
   - **Kardinalitas Fungsional (`owl:FunctionalProperty`):** Menjamin setiap latihan hanya memiliki tepat satu `hasMovementPattern`, `hasMuscleAction`, `hasMovementComplexity`, `hasModality`, `hasDifficultyLevel`, `requiredFloorAreaSqm`, `defaultRPE`, dsb.
   - **Batasan Rentang XSD (*Datatype Facets*):** `xsd:float[<= 2.5]` (`CompactSpaceExercise`), `xsd:float[<= 2.2]` (plafon kompak), `xsd:float[<= 7.0]` (`FastingFriendlyExercise`), `xsd:float[<= 6.0]` vs. `xsd:float[> 6.0]` (`ConstrainedIndoorEnvironment` vs. `SpaciousIndoorEnvironment`).
   - **Eksklusivitas Disjoin (`owl:AllDisjointClasses` — 7 grup utama & 9 grup subkelas):** Menjamin tidak ada tumpang-tindih ilegal (mis. `ExerciseType` $\sqcap$ `MuscleGroup` $\equiv \bot$; `IndoorEnvironment` $\sqcap$ `OutdoorEnvironment` $\equiv \bot$; `DryFastingDaytimeContext` $\sqcap$ `HydratedFastingContext` $\equiv \bot$).
   - **Pembedaan Individu Eksplisit (`owl:AllDifferent` — 17 aksioma):** Mengatasi ketiadaan *Unique Name Assumption (UNA)* pada OWL sehingga pelanggaran *FunctionalProperty* (seperti dua pola gerak berbeda pada satu gerakan) langsung terdeteksi sebagai inkonsistensi oleh HermiT.
2. **Faset *Closed-World* pada SHACL (`src/ontology/evaluation/shapes/stco_shapes.shacl.ttl`):**
   - Menegakkan `sh:minCount 1`, `sh:maxCount 1`, `sh:minExclusive 0.0` (luas lantai $> 0$), `sh:minInclusive 1.0` & `sh:maxInclusive 10.0` (skala RPE Borg CR-10), `sh:minInclusive 1` & `sh:maxInclusive 3` (peringkat ordinal), serta kelengkapan anotasi untuk seluruh entitas ABox demi keamanan konsumsi Tahap 2.

---

### Tahap 7—Pembuatan Instansiasi

ABox STCO berisi **146 *Named Individuals*** yang terkalibrasi berdasarkan literatur ilmu latihan kekuatan (NSCA/ACSM) dan fisiologi puasa Ramadan:
- **30 Latihan Kekuatan (`ExerciseType`):** Mencakup seluruh 10 pola gerak — 10 latihan gym/barbel/mesin/pliometrik (seperti `Ex_BarbellBackSquat`, `Ex_ConventionalBarbellDeadlift`, `Ex_BarbellBenchPress`, `Ex_StandingBarbellOverheadPress`, `Ex_BarbellBentOverRow`, `Ex_LatPulldownMachine`, `Ex_LegPressMachine`, `Ex_PlyometricBoxJump`, `Ex_HighIntensityBurpee`, `Ex_JumpSquat`), 11 latihan berat badan & isometrik hemat ruang (`Ex_StandardPushUp`, `Ex_InclinePushUp`, `Ex_PikePushUp`, `Ex_BodyweightSquat`, `Ex_IsometricWallSit`, `Ex_GluteBridge`, `Ex_SingleLegGluteBridge`, `Ex_BulgarianSplitSquat`, `Ex_ForearmPlank`, `Ex_DeadBugCoreHold`, `Ex_DoorframePullUp`), serta 9 latihan peralatan portabel minimal (`Ex_ResistanceBandSeatedRow`, `Ex_ResistanceBandChestPress`, `Ex_ResistanceBandRomanianDeadlift`, `Ex_ResistanceBandBicepsCurl`, `Ex_HalfKneelingBandOverheadPress`, `Ex_DumbbellGobletSquat`, `Ex_DumbbellFloorPress`, `Ex_DumbbellHammerCurl`, `Ex_DumbbellOneArmRow`). *Catatan penting:* seluruhnya hanya diasersikan sebagai `ExerciseType` di ABox mentah agar klasifikasi ke `StrengthExercise`, `CompactSpaceExercise`, `FastingFriendlyExercise`, dan `MultiConstraintSafeExercise` 100% dibuktikan oleh *reasoner*!
- **Anatomi & Peralatan:** 3 `BodyRegion`, 18 `MuscleGroup` (seluruhnya terhubung `skos:exactMatch` ke NCIt/UBERON), 7 `AnatomicalJoint`, dan 12 `ExerciseEquipment`.
- **Konteks General & Tantangan:** 6 `SpatialEnvironmentContext` (Gym Komersial, Home Gym, **Kamar Kos 3×3 m beralat minimal**, **Kamar Kos 2,5×3 m tanpa alat**, Kamar Hotel, Taman Kalistenik), 5 `PhysiologicalTemporalContext` (Normal Terhidrasi, **Siang Ramadan Tengah Hari**, **Sore Pra-Berbuka Ramadan**, Malam Pasca-Berbuka Ramadan, Puasa Intermiten 16:8 Terhidrasi), 5 `TrainingContext` gabungan, dan 6 `AdaptationStrategy` FITT-VP.
- **Praktisi, Cedera, & Program FITT-VP:** 4 `Practitioner` (*Budi* gym normal, *Rina* gym + nyeri lutut, *Andi* kamar kos + siang Ramadan + nyeri punggung bawah, *Fajar* kamar kos tanpa alat + sore pra-berbuka), 4 `InjuryCondition`, 2 `TrainingProgram`, 2 `TrainingSession`, dan 7 `ExercisePrescription`.

---

## Perumusan Aturan/*Rules* Ontologi

Penalaran deduktif pada STCO dibangun atas dua lapis yang saling melengkapi:

### 1. Rantai Properti OWL 2 DL (*Property Chain Axioms*)
1. **PC1 (Inferensi Regio Tubuh):** $\text{targetsPrimaryMuscle} \circ \text{isPartOfBodyRegion} \sqsubseteq \text{targetsBodyRegion}$
2. **PC2 (Inferensi Kontraindikasi Cedera):** $\text{hasInjuryCondition} \circ \text{affectsAnatomicalJoint} \circ \text{isStressedByExercise} \sqsubseteq \text{hasContraindicatedExercise}$
3. **PC3 (Kandungan Latihan dalam Sesi):** $\text{hasPrescribedExercise} \circ \text{prescribesExerciseType} \sqsubseteq \text{sessionContainsExerciseType}$

### 2. Aturan *DL-Safe SWRL* (Grup R1–R14 — 20 Klausa Formal)
Aturan SWRL diperlukan untuk membandingkan nilai numerik antar dua variabel individu berbeda (yang berada di luar ekspresivitas OWL 2 DL murni) sambil tetap menjaga *decidability* melalui semantik *DL-Safe* (Motik et al., 2005). Katalog lengkap tersedia pada [`src/ontology/rules/stco_rules.swrl`](../../src/ontology/rules/stco_rules.swrl):

| ID Aturan | Grup | Ringkasan Logika Deduktif (*Antecedent $\rightarrow$ Consequent*) | Tujuan Domain |
| :--- | :---: | :--- | :--- |
| **R1** | Spasial | $\text{reqArea} \le \text{availArea} \land \text{reqCeil} \le \text{availCeil} \rightarrow \text{satisfiesSpatialDimensionsOf}(e, env)$ | Validasi geometri ruang lantai & plafon |
| **R2** | Alat | $\text{requiresNoExternalEquipment}(e, \text{true}) \rightarrow \text{satisfiesEquipmentOf}(e, env)$ | Latihan berat badan kompatibel di semua ruang |
| **R3** | Alat | $\text{requiresPrimaryEquipment}(e, eq) \land \text{hasAvailableEquipment}(env, eq) \rightarrow \text{satisfiesEquipmentOf}(e, env)$ | Pencocokan ketersediaan peralatan |
| **R4** | Akustik | $\text{noiseRank}(e) \le \text{maxNoise}(env) \land \text{impactRank}(e) \le \text{maxImpact}(env) \rightarrow \text{satisfiesAcousticImpactOf}(e, env)$ | Kepatuhan kebisingan & benturan lantai hunian |
| **R5** | Spasial | $\text{R1} \land \text{R2/R3} \land \text{R4} \rightarrow \text{isSpatiallyCompatibleWith}(e, env)$ | Kompatibilitas spasial penuh |
| **R6a–R6b** | Spasial | $(\text{reqArea} > \text{availArea}) \lor (\text{impactRank} > \text{maxImpact}) \rightarrow \text{isSpatiallyIncompatibleWith}(e, env)$ | Deteksi pelanggaran ruang/benturan |
| **R7** | Fisiologi | $\text{defaultRPE}(e) \le \text{maxRPE}(phys) \land \text{hydRank}(e) \le \text{maxHyd}(phys) \rightarrow \text{isPhysiologicallyCompatibleWith}(e, phys)$ | Kelayakan fisiologis (normal & puasa) |
| **R8** | Fisiologi | $\text{isFasting}(phys, \text{true}) \land \text{allowsFluid}(phys, \text{false}) \land \text{hydRank}(e) > \text{maxHyd}(phys) \rightarrow \text{isPhysiologicallyContraindicatedIn}(e, phys)$ | Kontraindikasi risiko dehidrasi puasa kering |
| **R9** | Gabungan | $\text{isSpatiallyCompatibleWith}(e, env) \land \text{isPhysiologicallyCompatibleWith}(e, phys) \rightarrow \text{isSuitableForContext}(e, ctx)$ | Kelayakan konteks gabungan (normal & ganda) |
| **R10a–R10c** | Adaptasi | $\text{DryFasting}(phys) \rightarrow \text{recommendsAdaptation}(ctx, \{\text{ReduceVolume30Pct, CapRPEAt7, ExtendRest120s}\})$ | Modulasi FITT-VP dasar saat puasa kering |
| **R10d–R10e** | Adaptasi | $\text{DryFasting}(phys) \land (\text{hrsRehyd} > 3.0 \rightarrow \text{AvoidHighSweatMidday} \mid \text{hrsRehyd} \le 1.5 \rightarrow \text{PreIftarModerate})$ | Adaptasi peka jendela waktu menuju *Iftar* |
| **R10f** | Adaptasi | $\text{Indoor}(env) \land \text{availArea} \le 6.0 \rightarrow \text{recommendsAdaptation}(ctx, \text{ControlledTempoLowNoise})$ | Adaptasi tempo & akustik ruang terbatas |
| **R11** | Substitusi | $\text{isSpatiallyIncompatibleWith}(e_1, env) \land \text{isSuitableForContext}(e_2, ctx) \land \text{samePattern} \land \text{samePrimaryMuscle} \rightarrow \text{hasContextualSubstitute}(e_1, e_2)$ | Substitusi otomatis latihan gym $\rightarrow$ ruang sempit |
| **R12** | Praktisi | $\text{expRank}(p) \ge \text{diffRank}(e) \rightarrow \text{isSkillAppropriateFor}(e, p)$ | Kesesuaian tingkat kemahiran praktisi |
| **R13** | Cedera | $\text{hasInjury}(p, inj) \land \text{affectsJoint}(inj, j) \land \text{stressesJoint}(e, j) \rightarrow \text{isContraindicatedForPractitioner}(e, p)$ | Kontraindikasi cedera sendi praktisi |
| **R14** | Kandidat | $\text{sameGoal}(p, e) \land \text{isSuitableForContext}(e, ctx) \land \text{isSkillAppropriateFor}(e, p) \rightarrow \text{isCandidateExerciseFor}(e, p)$ | Relasi siap konsumsi Sistem Rekomendasi Tahap 2 |

---

## Implementasi Ontologi

Implementasi kode ontologi dibangun secara modular dan 100% reprodusibel pada direktori [`src/ontology/`](../../src/ontology/) menggunakan **Owlready2**, **RDFLib**, **HermiT**, **Pellet 2.3.1**, dan **pySHACL**:

1. **Arsitektur Artefak Tiga Lapis (Serialisasi Ganda RDF/XML & Turtle):**
   - `artifacts/stco.owl` & `artifacts/stco.ttl` (**4.092 tripel**): Ontologi inti OWL 2 DL murni — dirancang tanpa atom `swrlb:*` agar 100% kompatibel dibuka dan dinalar pada **HermiT** dan **Protégé**.
   - `artifacts/stco-with-rules.owl` & `artifacts/stco-with-rules.ttl` (**5.046 tripel**): Ontologi lengkap beserta 20 klausa aturan *DL-Safe SWRL* — dievaluasi oleh **Pellet 2.3.1** / Protégé SWRLTab.
   - `artifacts/stco-inferred.owl` & `artifacts/stco-inferred.ttl` (**6.961 tripel**, mencakup **+1.915 tripel inferensi baru** & penutupan taksonomi `rdfs:subClassOf*`): Graf termaterialisasi penuh yang siap dikonsumsi secara instan oleh kueri SPARQL 1.1 dan validator SHACL.
2. **Desain Keterpakaian (*Consumability*) untuk Tahap 2 (Sistem Rekomendasi):**
   - Sistem rekomendasi pada Tahap 2 tidak perlu menanamkan ulang logika biomekanika atau aturan puasa di kode aplikasi; cukup memuat `stco-inferred.ttl`, mengeksekusi kueri SPARQL (pola [`cq17.rq`](../../src/ontology/evaluation/sparql/cq17.rq)), menapis `hasContraindicatedExercise`, membaca `recommendsAdaptation`, serta memanfaatkan `hasContextualSubstitute` untuk rekomendasi alternatif.
   - Integritas seluruh atribut numerik & objek dijamin sebelum konsumsi oleh [`stco_shapes.shacl.ttl`](../../src/ontology/evaluation/shapes/stco_shapes.shacl.ttl).

---

## Evaluasi Ontologi

Evaluasi STCO dilakukan secara otomatis melalui `python src/ontology/run_all.py` mengikuti prinsip dua pilar rekayasa ontologi: **Verifikasi** (*"Building the ontology right"*) dan **Validasi** (*"Building the right ontology"*). Laporan rinci tersedia pada [`01-verification-report.md`](../03-reports/01-verification-report.md) dan [`02-validation-cq-report.md`](../03-reports/02-validation-cq-report.md).

### 1. Ringkasan Hasil Verifikasi (*Verification*)
| Dimensi Verifikasi | Perangkat / Metode | Hasil Aktual | Status |
| :--- | :--- | :--- | :---: |
| **Konsistensi & Satisfiabilitas OWL 2 DL Inti** | **HermiT** pada `stco.owl` | Konsisten, **0 kelas *unsatisfiable***, 21 *Defined Classes* terrealisasi otomatis (3,09 dtk) | **PASS** |
| **Konsistensi & Materialisasi OWL 2 DL + SWRL** | **Pellet 2.3.1** pada `stco-with-rules.owl` | Konsisten, **0 kelas *unsatisfiable***, **+1.915 tripel baru** diinferensikan; seluruh 15 relasi deduktif aktif | **PASS** |
| **Uji Kontradiksi Negatif (*Non-Vacuous Check*)** | 5 skenario injeksi pelanggaran (`NEG-01`–`NEG-05`) | **5/5 terdeteksi inkonsisten** oleh HermiT (`AllDisjoint`, *datatype facet*, `FunctionalProperty`+`AllDifferent`, `DryFasting`) | **PASS** |
| **Audit Kualitas Struktural (OOPS!)** | Pemindaian otomatis `P04, P08, P11, P22, P36` | **0 temuan *pitfall*** di seluruh 5 kategori (100% anotasi, domain/range, konvensi penamaan, dan IRI bersih) | **PASS** |

### 2. Ringkasan Hasil Validasi (*Validation*)
| Dimensi Validasi | Perangkat / Metode | Hasil Aktual | Status |
| :--- | :--- | :--- | :---: |
| **Pemenuhan 18 *Competency Questions*** | **SPARQL 1.1** (`cq01.rq`–`cq18.rq`) pada `stco.ttl` vs. `stco-inferred.ttl` | **18/18 PASS (100%)**, termasuk **10/10 *Gap CQs*** (`CQ08`–`CQ17`). **16/18 CQ** bergantung penuh pada penalaran OWL 2 DL + SWRL (0 baris pada graf mentah $\rightarrow$ hasil presisi pasca-Pellet). | **PASS** |
| **Validasi Integritas Data *Closed-World*** | **pySHACL** terhadap `stco_shapes.shacl.ttl` | **`Conforms: True` (0 pelanggaran)** pada seluruh 30 latihan, 6 ruang, 5 konteks fisiologis, 5 konteks gabungan, 4 praktisi, & 7 resep; **Uji Negatif SHACL = PASS** (menangkap data cacat `defaultRPE=15.0`). | **PASS** |

### 3. Sorotan Bukti Inferensi Kunci
- **Kamar Kos (CQ08–CQ11):** 19 latihan otomatis terklasifikasi sebagai `CompactSpaceExercise`; 10 latihan gym/pliometrik (termasuk `Barbell Back Squat`, `Conventional Deadlift`, `Jump Squat`, `High-Intensity Burpee`) terdeteksi `isSpatiallyIncompatibleWith` kamar kos 3×3 m; dan 16 pasangan substitusi kontekstual otomatis terbentuk (mis. `Barbell Back Squat` $\rightarrow$ `Dumbbell Goblet Squat`, `Isometric Wall Sit`, `Tempo Bodyweight Squat`).
- **Siang Hari Bulan Ramadan (CQ12–CQ15):** 17 latihan lolos aman secara fisiologis pada tengah hari Ramadan ($\text{RPE}\le 6{,}5$), 11 latihan berisiko dehidrasi tinggi dikontraindikasikan, 5 strategi adaptasi FITT-VP otomatis diinferensikan untuk tengah hari (termasuk `AvoidHighSweatMiddayWindow`) dan 5 strategi berbeda untuk pra-berbuka (termasuk `PreIftarModerateWindow`), serta perbandingan pada ruang kamar kos yang sama menunjukkan peningkatan dari **17 latihan layak (siang Ramadan)** menjadi **19 latihan layak (pasca-berbuka)**.
- **Integrasi Kendala Ganda & Keterpakaian Tahap 2 (CQ16–CQ17):** Untuk profil *Andi* (pemula, nyeri punggung bawah lumbal, kamar kos 3×3 m, siang hari Ramadan), sistem menapis seluruh gerakan pembeban lumbal dan menghasilkan tepat **16 latihan kandidat aman** lintas tubuh atas, tubuh bawah, dan inti yang langsung siap diproses oleh Sistem Rekomendasi Tahap 2.
