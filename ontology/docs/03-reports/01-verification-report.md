# Laporan Verifikasi Ontologi STCO (*Ontology Verification Report*)

- **Tanggal Eksekusi:** 2026-12-12 09:34:16
- **Ontologi Target:** Strength Training Context-Aware Ontology (`stco:`, versi `1.0.0`)
- **Status Verifikasi Keseluruhan:** **LULUS (PASS)**

---

## 1. Ringkasan Metrik Ontologi (*Ontology Metrics*)

| Metrik Struktural | Nilai |
| :--- | ---: |
| Total Kelas (*OWL Classes*) | 59 (38 *primitive*, 21 *defined*) |
| *Object Properties* | 54 (18 berelasi *inverse*, 3 *property chains*) |
| *Datatype Properties* | 25 |
| *Named Individuals* (ABox) | 146 |
| Aksioma `owl:AllDisjointClasses` | 7 |
| Aksioma `owl:AllDifferent` | 17 |
| Aturan *DL-Safe SWRL* (Klausa) | 23 |
| Penyelarasan Eksternal (`skos:exactMatch` / `skos:closeMatch`) | 64 |
| Tripel RDF Inti (`stco.ttl`) | 4103 |
| Tripel RDF + Aturan (`stco-with-rules.ttl`) | 5198 |
| Tripel RDF Termaterialisasi (`stco-inferred.ttl`) | 7105 (**+1907 tripel baru diinferensikan**) |

---

## 2. Verifikasi Konsistensi & Klasifikasi OWL 2 DL — Reasoner HermiT

- **Artefak Diuji:** `src/ontology/artifacts/stco.owl`
- **Konsistensi Global (TBox + ABox):** **KONSISTEN (PASS)**
- **Kelas *Unsatisfiable* ($\equiv \bot$):** `0`
- **Waktu Penalaran HermiT:** `2.3 detik`

### Realisasi Otomatis Kelas Terdefinisi (*Defined Classes* — `owl:equivalentClass`)

Seluruh individu latihan pada ABox hanya diasersikan sebagai `ExerciseType` (tanpa asersi manual pada subkelas turunan), sehingga keanggotaan berikut 100% merupakan hasil deduksi *tableau* HermiT:

| Kelas Terdefinisi (*Defined Class*) | Jumlah Individu Terrealisasi | Contoh Individu |
| :--- | ---: | :--- |
| `stco:StrengthExercise` | 30 | Ex_BarbellBackSquat, Ex_BarbellBenchPress, Ex_BarbellBentOverRow, Ex_BodyweightSquat, Ex_BulgarianSplitSquat ... |
| `stco:BodyweightStrengthExercise` | 10 | Ex_BodyweightSquat, Ex_DeadBugCoreHold, Ex_ForearmPlank, Ex_GluteBridge, Ex_HighIntensityBurpee ... |
| `stco:WeightedStrengthExercise` | 20 | Ex_BarbellBackSquat, Ex_BarbellBenchPress, Ex_BarbellBentOverRow, Ex_BulgarianSplitSquat, Ex_ConventionalBarbellDeadlift ... |
| `stco:CompoundStrengthExercise` | 28 | Ex_BarbellBackSquat, Ex_BarbellBenchPress, Ex_BarbellBentOverRow, Ex_BodyweightSquat, Ex_BulgarianSplitSquat ... |
| `stco:IsolationStrengthExercise` | 2 | Ex_DumbbellHammerCurl, Ex_ResistanceBandBicepsCurl |
| `stco:IsotonicStrengthExercise` | 27 | Ex_BarbellBackSquat, Ex_BarbellBenchPress, Ex_BarbellBentOverRow, Ex_BodyweightSquat, Ex_BulgarianSplitSquat ... |
| `stco:IsometricStrengthExercise` | 3 | Ex_DeadBugCoreHold, Ex_ForearmPlank, Ex_IsometricWallSit |
| `stco:CompactSpaceExercise` | 19 | Ex_BodyweightSquat, Ex_BulgarianSplitSquat, Ex_DeadBugCoreHold, Ex_DumbbellFloorPress, Ex_DumbbellGobletSquat ... |
| `stco:HighImpactOrNoisyExercise` | 4 | Ex_ConventionalBarbellDeadlift, Ex_HighIntensityBurpee, Ex_JumpSquat, Ex_PlyometricBoxJump |
| `stco:FastingFriendlyExercise` | 19 | Ex_BodyweightSquat, Ex_DeadBugCoreHold, Ex_DumbbellFloorPress, Ex_DumbbellGobletSquat, Ex_DumbbellHammerCurl ... |
| `stco:HighHydrationRiskExercise` | 6 | Ex_BarbellBackSquat, Ex_BarbellBentOverRow, Ex_ConventionalBarbellDeadlift, Ex_HighIntensityBurpee, Ex_JumpSquat ... |
| `stco:MultiConstraintSafeExercise` | 18 | Ex_BodyweightSquat, Ex_DeadBugCoreHold, Ex_DumbbellFloorPress, Ex_DumbbellGobletSquat, Ex_DumbbellHammerCurl ... |
| `stco:ConstrainedIndoorEnvironment` | 3 | Env_BoardingRoom_BodyweightOnly, Env_BoardingRoom_Minimal, Env_HotelRoom_Travel |
| `stco:SpaciousIndoorEnvironment` | 2 | Env_CommercialGym, Env_HomeGymGarage |
| `stco:FedPhysiologicalContext` | 2 | Phys_NormalFedHydrated, Phys_RamadanPostIftar_Evening |
| `stco:FastingPhysiologicalContext` | 3 | Phys_IntermittentFastingHydrated, Phys_RamadanDaytime_Midday, Phys_RamadanDaytime_PreIftar |
| `stco:DryFastingDaytimeContext` | 2 | Phys_RamadanDaytime_Midday, Phys_RamadanDaytime_PreIftar |
| `stco:HydratedFastingContext` | 1 | Phys_IntermittentFastingHydrated |
| `stco:HighSpatialConstraintContext` | 4 | Ctx_BoardingRoomBodyweight_RamadanPreIftar, Ctx_BoardingRoom_NormalFed, Ctx_BoardingRoom_RamadanMidday, Ctx_BoardingRoom_RamadanPostIftar |
| `stco:HighPhysiologicalConstraintContext` | 2 | Ctx_BoardingRoomBodyweight_RamadanPreIftar, Ctx_BoardingRoom_RamadanMidday |
| `stco:DualConstraintTrainingContext` | 2 | Ctx_BoardingRoomBodyweight_RamadanPreIftar, Ctx_BoardingRoom_RamadanMidday |

---

## 3. Verifikasi Penalaran OWL 2 DL + SWRL — Reasoner Pellet

- **Artefak Diuji:** `src/ontology/artifacts/stco-with-rules.owl`
- **Konsistensi Global (OWL 2 DL + 20 Klausa SWRL):** **KONSISTEN (PASS)**
- **Kelas *Unsatisfiable*:** `0`
- **Waktu Materialisasi Pellet:** `20.91 detik`
- **Tripel Inferensi Baru:** `+1907 tripel`

### Ringkasan Relasi Deduktif yang Berhasil Dimaterialisasi

| Properti Deduktif | Sumber Deduksi | Jumlah Pasangan Terinferensi |
| :--- | :--- | ---: |
| `stco:targetsBodyRegion` | OWL 2 DL Property Chain 1 | 31 |
| `stco:sessionContainsExerciseType` | OWL 2 DL Property Chain 3 | 7 |
| `stco:satisfiesSpatialDimensionsOf` | SWRL R1 (Luas & Plafon) | 149 |
| `stco:satisfiesEquipmentOf` | SWRL R2 & R3 (Alat / Bodyweight) | 117 |
| `stco:satisfiesAcousticImpactOf` | SWRL R4 (Kebisingan & Benturan) | 149 |
| `stco:isSpatiallyCompatibleWith` | SWRL R5 (Kompatibilitas Spasial Penuh) | 108 |
| `stco:isSpatiallyIncompatibleWith` | SWRL R6a & R6b (Pelanggaran Ruang/Benturan) | 35 |
| `stco:isPhysiologicallyCompatibleWith` | SWRL R7 (Batas RPE & Risiko Hidrasi) | 120 |
| `stco:isPhysiologicallyContraindicatedIn` | SWRL R8 (Kontraindikasi Puasa Kering) | 24 |
| `stco:isSuitableForContext` | SWRL R9 (Kelayakan Konteks Gabungan) | 94 |
| `stco:recommendsAdaptation` | SWRL R10a–R10f (Adaptasi FITT-VP Otomatis) | 12 |
| `stco:hasContextualSubstitute` | SWRL R11 (Substitusi Pola Gerak & Otot) | 17 |
| `stco:isSkillAppropriateFor` | SWRL R12 (Kesesuaian Tingkat Kemahiran) | 94 |
| `stco:isContraindicatedForPractitioner` | Property Chain 2 + SWRL R13 (Kontraindikasi Cedera) | 13 |
| `stco:isCandidateExerciseFor` | SWRL R14 (Kandidat Rekomendasi Tahap 2) | 62 |

---

## 4. Uji Kontradiksi Negatif (*Negative Consistency Unit Tests*)

Pengujian ini menyuntikkan kontradiksi logis secara sengaja pada salinan temporer ontologi untuk membuktikan bahwa aksioma `AllDisjoint`, `FunctionalProperty`, `AllDifferent`, dan *datatype facet* benar-benar menegakkan integritas logis (*non-vacuous consistency*):

| ID Uji | Skenario Pelanggaran | Hasil Diharapkan | Status | Keterangan Reasoner |
| :--- | :--- | :---: | :---: | :--- |
| **NEG-01** | Pelanggaran Aksioma Disjoin Kelas Utama (ExerciseType ⊓ MuscleGroup) | INCONSISTENT / UNSATISFIABLE | **PASS** | HermiT raised OwlReadyInconsistentOntologyError as expected. |
| **NEG-02** | Pelanggaran Disjoin Lingkungan (IndoorEnvironment ⊓ OutdoorEnvironment) | INCONSISTENT / UNSATISFIABLE | **PASS** | HermiT raised OwlReadyInconsistentOntologyError as expected. |
| **NEG-03** | Pelanggaran Batasan Datatype Facet (CompactSpaceExercise dengan Luas 6.5 m2) | INCONSISTENT / UNSATISFIABLE | **PASS** | HermiT raised OwlReadyInconsistentOntologyError as expected. |
| **NEG-04** | Pelanggaran FunctionalProperty + AllDifferent pada MovementPattern | INCONSISTENT / UNSATISFIABLE | **PASS** | HermiT raised OwlReadyInconsistentOntologyError as expected. |
| **NEG-05** | Pelanggaran Aksioma Puasa Kering (DryFastingDaytimeContext dengan allowsFluidIntake = true) | INCONSISTENT / UNSATISFIABLE | **PASS** | HermiT raised OwlReadyInconsistentOntologyError as expected. |

---

## 5. Audit Kualitas Struktural Berbasis Taksonomi *Pitfall* OOPS!

| Kode | Nama *Pitfall* (OOPS!) | Tingkat | Temuan | Status |
| :--- | :--- | :---: | ---: | :---: |
| **P04** | Creating unconnected ontology elements | Minor | 0 | **PASS** |
| **P08** | Missing annotations (rdfs:label, skos:prefLabel, description) | Minor | 0 | **PASS** |
| **P11** | Missing domain or range in properties | Important | 0 | **PASS** |
| **P22** | Using different naming conventions (UpperCamelCase classes / lowerCamelCase properties) | Minor | 0 | **PASS** |
| **P36** | URI contains file extension | Minor | 0 | **PASS** |
