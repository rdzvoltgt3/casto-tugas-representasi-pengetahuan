# Studi Literatur dan Analisis *Gap*

Dokumen ini menyajikan tinjauan pustaka komprehensif yang menjadi landasan teoretis, metodologis, dan keilmuan dalam pengembangan *Context-Aware Strength Training Ontology* (CASTO). Seluruh angka kuantitatif dan struktur formal dari empat ontologi rujukan (LiFT, OPE, PACO, dan EXMO) diperoleh melalui inspeksi langsung terhadap artefak rujukan pada direktori [`docs/04-references/`](../04-references/).

---

## 1. Referensi

### 1.1 Ontologi yang Dirujuk

- *Linked Fitness Training* (LiFT): Coladangelo, L. P. (2022). *Initial Development of a Linked Data Infrastructure for Strength Training Information: Linked Fitness Training (LiFT) Ontology* [Slide presentasi NKOS Workshop @ DCMI 2022, 7 Oktober 2022]. College of Communication and Information, Kent State University / Dublin Core Metadata Initiative. Tersedia pada: https://nkos.dublincore.org/2022NKOSworkshop/Coladangelo-Linked%20Fitness%20Training%20(LiFT)%20Ontology-PPT.pdf (artefak lokal: [LiFT.pdf](../04-references/LiFT.pdf)).
- *Ontology of Physical Exercises* (OPE): Foust, J.-C. (2013). *Ontology of Physical Exercises (OPE)* (Versi 0.0.1). NCBO BioPortal Ontology Repository. Tersedia pada: https://bioportal.bioontology.org/ontologies/OPE (artefak lokal: [OPE.owl](../04-references/OPE.owl)).
- *Physical Activity Ontology* (PACO): Kim, H., Mentzer, J., & Taira, R. (2019). Developing a Physical Activity Ontology to Support the Interoperability of Physical Activity Data. *Journal of Medical Internet Research (JMIR)*, 21(4), e13129. DOI: https://doi.org/10.2196/13129. Repositori BioPortal: https://bioportal.bioontology.org/ontologies/PACO (artefak lokal: [PACO.owl](../04-references/PACO.owl)).
- *Exercise Medicine Ontology* (EXMO): Liu, X., Yang, Y., Zong, H., Zhang, K., Jiang, M., Yu, C., Chen, Y., Bao, T., Li, D., Wang, J., Tang, T., Ren, S., Ruso, J. M., & Shen, B. (2024). Core reference ontology for individualized exercise prescription. *Scientific Data*, 11, 1384. DOI: https://doi.org/10.1038/s41597-024-04217-9. Repositori BioPortal: https://bioportal.bioontology.org/ontologies/EXMO (artefak lokal, versi rilis 5 Juni 2025: [exmo.owl](../04-references/exmo.owl)).

### 1.2 Metodologi Rekayasa Ontologi dan Representasi Pengetahuan

- Noy, N. F., & McGuinness, D. L. (2001). *Ontology Development 101: A Guide to Creating Your First Ontology* (Stanford Knowledge Systems Laboratory Technical Report KSL-01-05 dan Stanford Medical Informatics Technical Report SMI-2001-0880). Stanford University.
- Poveda-Villalón, M., Fernández-Izquierdo, A., Fernández-López, M., & García-Castro, R. (2022). LOT: An industrial oriented ontology engineering framework. *Engineering Applications of Artificial Intelligence*, 111, 104755. DOI: https://doi.org/10.1016/j.engappai.2022.104755.
- Poveda-Villalón, M., Gómez-Pérez, A., & Suárez-Figueroa, M. C. (2014). OOPS! (OntOlogy Pitfall Scanner!): An On-line Tool for Ontology Evaluation. *International Journal on Semantic Web and Information Systems (IJSWIS)*, 10(2), 7–34. DOI: https://doi.org/10.4018/ijswis.2014040102.
- W3C OWL Working Group. (2012). *OWL 2 Web Ontology Language Document Overview (Second Edition)*. W3C Recommendation. Tersedia pada: https://www.w3.org/TR/owl2-overview/.
- Horrocks, I., Patel-Schneider, P. F., Boley, H., Tabet, S., Grosof, B., & Dean, M. (2004). *SWRL: A Semantic Web Rule Language Combining OWL and RuleML*. W3C Member Submission. Tersedia pada: https://www.w3.org/Submission/SWRL/.
- Motik, B., Sattler, U., & Studer, R. (2005). Query Answering for OWL-DL with Rules. *Journal of Web Semantics*, 3(1), 41–60. (Landasan teoretis aturan *DL-safe SWRL*.)
- De Jong, B. *Ontology Engineering for Beginners — Part 1*. Medium. Tersedia pada: https://medium.com/@brucedej/ontology-engineering-for-beginners-part-1-69a01df66caa.
- Wiharja, K. R. S., Wulandari, G. S., & Nugroho, N. E. W. (2026, September). *Representasi Pengetahuan*. Penerbit KBM.

### 1.3 Kebutuhan Dokumentasi dan Standar Interoperabilitas

- Ontology Engineering Group (OEG-UPM). *LOT-resources (Linked Open Terms Guidelines & Resources — Templates for ORSD)*. GitHub Repository. Tersedia pada: https://github.com/oeg-upm/LOT-resources (templat ORSD: `templates for ORSD/orsd-template.tex` dan `orsd-template.docx`, oleh Idafen Santana dan María Poveda).
- Miles, A., & Bechhofer, S. (2009). *SKOS Simple Knowledge Organization System Reference*. W3C Recommendation. Tersedia pada: https://www.w3.org/TR/skos-reference/.
- Knublauch, H., & Kontokostas, D. (2017). *Shapes Constraint Language (SHACL)*. W3C Recommendation. Tersedia pada: https://www.w3.org/TR/shacl/.

### 1.4 Literatur Domain Ilmu Latihan Kekuatan dan Fisiologi Puasa Ramadan

- American College of Sports Medicine (ACSM). (2009). Progression Models in Resistance Training for Healthy Adults. *Medicine & Science in Sports & Exercise*, 41(3), 687–708. DOI: https://doi.org/10.1249/MSS.0b013e3181915670.
- Haff, G. G., & Triplett, N. T. (Eds.). (2016). *Essentials of Strength Training and Conditioning* (4th ed.). National Strength and Conditioning Association (NSCA) / Human Kinetics.
- Schoenfeld, B. J. (2010). The Mechanisms of Muscle Hypertrophy and Their Application to Resistance Training. *Journal of Strength and Conditioning Research*, 24(10), 2857–2872.
- Abaïdia, A. E., Daab, W., & Bouzid, M. A. (2020). Effects of Ramadan Fasting on Physical Performance: A Systematic Review with Meta-analysis. *Sports Medicine*, 50(5), 1009–1026. DOI: https://doi.org/10.1007/s40279-020-01257-0.
- Trabelsi, K., Stannard, S. R., Maughan, R. J., Jammoussi, K., Zeghal, K., & Hakim, A. (2012). Effect of resistance training during Ramadan on body composition and markers of renal function, metabolism, inflammation, and immunity in recreational bodybuilders. *International Journal of Sport Nutrition and Exercise Metabolism*, 22(4), 267–275. DOI: https://doi.org/10.1123/ijsnem.22.4.267.
- Trabelsi, K., Stannard, S. R., Ghlissi, Z., Maughan, R. J., Kallel, C., Jamoussi, K., Zeghal, K. M., & Hakim, A. (2013). Effect of fed- versus fasted state resistance training during Ramadan on body composition and selected metabolic parameters in bodybuilders. *Journal of the International Society of Sports Nutrition*, 10(1), 23. DOI: https://doi.org/10.1186/1550-2783-10-23.
- Trabelsi, K., dkk. (2024). Ramadan intermittent fasting and its association with health-related indices and exercise test performance in athletes and physically active individuals: an overview of systematic reviews. *British Journal of Sports Medicine (BJSM)*. DOI: https://doi.org/10.1136/bjsports-2023-106826.
- Aloui, A., Chtourou, H., Hammouda, O., Souissi, H., Chaouachi, A., Chamari, K., & Souissi, N. (2013). Effects of Ramadan on the diurnal variations of physical performance and perceived exertion in adolescent soccer players. *Biological Rhythm Research*, 44(6), 865–875. DOI: https://doi.org/10.1080/09291016.2013.780697.
- Chtourou, H., Hammouda, O., Aloui, A., Souissi, N., & Chaouachi, A. (2014). The optimal time of day for training during Ramadan: a review study. *Journal of Nutrition and Fasting Health*, 2(1), 46–52.

### 1.5 Bantuan

Studi literatur, sintesis terminologi, dan verifikasi terstruktur terhadap artefak OWL/PDF rujukan dibantu melalui dialog dengan model bahasa besar (*large language model*) serta inspeksi programatik langsung terhadap berkas ontologi pada [`docs/04-references/`](../04-references/).

---

## 2. Rangkuman Ontologi yang Dirujuk

Bagian ini merangkum arsitektur konseptual, metrik struktural, kekuatan pemodelan, dan keterbatasan spesifik dari keempat ontologi rujukan yang dianalisis secara langsung.

### 2.1 *Linked Fitness Training* (LiFT) — Coladangelo (2022)

**Sumber dan status artefak.** LiFT dirujuk dari presentasi NKOS Workshop @ DCMI 2022 ([LiFT.pdf](../04-references/LiFT.pdf)) dengan *namespace* rencana `https://purl.archive.org/domain/lift/`. Ontologi ini belum dipublikasikan sebagai berkas `.owl` terbuka dalam repositori proyek, sehingga rujukan dilakukan secara konseptual (sebagai inspirasi pola pengetahuan, atau *knowledge-pattern inspiration*).

**Metodologi dan metrik struktural.** LiFT dikembangkan menggunakan *Instrumental Domain Analysis*, *Facet Analysis*, *Literary Warrant*, dan *Ontology Development 101* (OD101) pada perangkat lunak Protégé. Ontologi ini terdiri atas 40 kelas utama (*main classes*), 356 subkelas (total 396 kelas), dan 52 *object property*. LiFT menggunakan anotasi `skos:prefLabel`, `skos:altLabel`, `schema:description`, dan `skos:exactMatch` (ke kosakata eksternal seperti NCIt dan GALEN).

**Arsitektur konseptual inti:**

1. `ExerciseType` dan `Exercise`. LiFT membedakan secara tegas tipe gerakan generik (`ExerciseType`, misalnya `DumbbellHammerCurl`) dari kemunculan latihan yang diresepkan dalam program (`Exercise`, dengan `hasExerciseType`, `hasSet`, `hasNumber`, dan `hasOutput`).
2. Biomekanika dan anatomi granular (`MuscleOrMuscleGroup`). Peran otot dimodelkan secara eksplisit melalui subproperti `muscleWorked`, yaitu `agonist`, `synergist`, dan `antagonist`. Selain itu terdapat relasi ke `Tendon` (`tendonWorked`), `BodyPart` (`isPartOfBodyPart`), `MovementPattern` (`isPartOfMovementPattern`), `ExerciseMovement` (`Isolation` dan `Compound`), `MuscleAction` (`Isotonic`, dll.), `JointAction` (`FlexionAction`, dll.), `Modality`, `Difficulty`, `Equipment` (`equipmentNeeded`), `Position`, `Stance`, dan `Grip`.
3. Hierarki periodisasi program (`Program`). Struktur berjenjang dimodelkan melalui relasi mereologis `hasPart`: `Program → Block → Week → (Split) → Day → Session → Routine → Exercise → Set → Repetition`, lengkap dengan atribut `SetType`, `Intensity`, `Weight`, `NumberOfReps`, `ActionInterval`, dan `RestInterval`.
4. Reifikasi latihan alternatif (`alternativeFor`). Relasi `alternativeFor` menghubungkan dua `ExerciseType` dan disertai metadata kontekstual (siap direifikasi, atau *reification-ready*): `alternativeAssertedBy` (`Agent`), `alternativeAssertedAt` (`Place`), `alternativeAssertedFor` (`Reason`), dan `alternativeAssertedIn` (`Program` atau `Set`).
5. Agregasi sumber daya web (`Resource`). Sumber daya eksternal (DCMI, Schema.org) dihubungkan melalui `describes`, `demonstrates`, dan `resourceAbout`.

**Kekuatan untuk CASTO.** LiFT merupakan rujukan yang paling kaya dan paling sesuai dengan domain latihan kekuatan. Pola yang paling relevan adalah pemisahan `ExerciseType` dari `ExercisePrescription`, pemodelan peran otot (`agonist`, `synergist`, `antagonist`), hierarki program, sesi, dan set, serta mekanisme `alternativeFor`.

**Keterbatasan terhadap tantangan proyek:**

- Kelas `Place` bersifat simbolis dan tidak memiliki atribut geometris kuantitatif, misalnya luas lantai (m²), tinggi langit-langit (m), batas kebisingan, atau batas benturan lantai untuk kamar kos.
- LiFT tidak memodelkan kondisi fisiologis-temporal praktisi, seperti status puasa, larangan asupan cairan (*dry fasting*), risiko dehidrasi, atau aturan adaptasi volume, RPE, dan istirahat.
- Mekanisme `alternativeFor` masih berupa asersi manual (*user-generated assertion*), bukan inferensi otomatis berbasis aturan (*rule-based contextual substitution*) yang mempertimbangkan kompatibilitas ruang dan fisiologi.

### 2.2 *Ontology of Physical Exercises* (OPE) — Foust (2013)

**Sumber dan format.** OPE tersedia di BioPortal ([OPE.owl](../04-references/OPE.owl)) dalam serialisasi OWL/XML, dengan IRI `http://www.semanticweb.org/ontologies/2013/2/OPE.owl` dan versi `0.0.1`.

**Metrik struktural (hasil inspeksi langsung).** OPE memiliki 633 kelas (banyak yang mengimpor atau menggunakan IRI dari *NCI Thesaurus*/NCIt), 18 *object property*, 9 *datatype property*, dan 0 *named individual*. Dengan demikian, OPE murni berupa TBox tanpa ABox.

**Arsitektur konseptual inti:**

1. Taksonomi latihan (`Exercise`). Latihan dikelompokkan berdasarkan tipe kontraksi (`Isotonic_Exercise`, `Isometric_Exercise`, `Isokinetic_Exercise`), metabolisme (`Aerobic_Exercise`), dan tingkat beban kasar (`Very_Light_Exercise`, `Light_Exercise`, `Moderate_Exercise`, `Strenuous_Exercise`).
2. Anatomi muskuloskeletal yang luas (`Musculoskeletal_System_Part`). Cakupannya meliputi `Muscle` (lebih dari 100 otot dari NCIt), `Ligament`, dan `Skeletal_System_Part` (`Bone`, `Cartilage`, dll.), dengan relasi biomekanis `contracts`, `engages`, `extends`, `flexes`, `rotates`, dan `stretches`.
3. Peralatan dan perangkat pemantauan (`Equipment`). OPE memisahkan `ConsumerEquipment`, `PersonalGearEquipment` (`WearablePersonalGearEquipment`, `WieldedPersonalGearEquipment`), `StationaryMachineEquipment`, `RegulatedEquipment`, dan `MonitorEquipment` (`canMonitor`, `isMonitoredWith`, `utilizesEquipment`).
4. Aspek klinis dan keselamatan (`HealthOutcome`, `Ailment`, `ClinicalMeasurement`). OPE memodelkan `FitnessHealthOutcome` (termasuk `StrengthFitnessHealthOutcome`, `BalanceFitnessHealthOutcome`, `FlexibilityFitnessHealthOutcome`, `StaminaFitnessHealthOutcome`, dan `SpeedFitnessHealthOutcome`), `Ailment` (`Diseases_and_Disorders`, `Injury`), relasi `isPreventativeFor` dan `isTreatmentFor`, serta *data property* boolean atau kualitatif seperti `hasRisk`, `hasLearningDifficulty`, `requiresEquipment`, `requiresAssistance`, dan `isStationary`.

**Kekuatan untuk CASTO.** OPE sangat kuat dalam memodelkan tipe kontraksi otot (`Isotonic`, `Isometric`, `Isokinetic`) dan taksonomi peralatan berbasis portabilitas atau stasioneritas (`StationaryMachineEquipment` dan `PersonalGearEquipment`). OPE juga berorientasi klinis terhadap cedera dan risiko (`Injury`, `StrengthFitnessHealthOutcome`, `hasRisk`).

**Keterbatasan terhadap tantangan proyek:**

- OPE tidak memiliki instansiasi (ABox = 0) dan tidak memiliki katalog gerakan latihan kekuatan yang spesifik (*push-up*, *squat*, *row*, *plank*, dsb.).
- OPE tidak memodelkan variabel peresepan latihan kekuatan, seperti set, repetisi, RPE, RIR, %1RM, interval istirahat, dan periodisasi.
- OPE tidak memiliki konsep lingkungan spasial (dimensi ruangan, batas kebisingan atau benturan) maupun konteks fisiologis puasa dan hidrasi.
- OPE tidak memiliki aturan inferensi (*SWRL rule*) maupun kelas terdefinisi (*defined class*) yang kontekstual.

### 2.3 *Physical Activity Ontology* (PACO) — Kim, Mentzer, dan Taira (2019)

**Sumber dan format.** PACO tersedia di BioPortal ([PACO.owl](../04-references/PACO.owl)) dalam serialisasi RDF/XML, dengan IRI `http://www.semanticweb.org/hyk038/ontologies/2018/7/untitled-ontology-17`.

**Metrik struktural (hasil inspeksi langsung).** PACO memiliki 224 kelas (termasuk 9 kelas terdefinisi berbasis `owl:equivalentClass`), 20 *object property* (10 pasang relasi *inverse*, seperti `hasIntensity`/`isIntensityOf` dan `hasActivityLocation`/`isLocationOf`), 1 *datatype property* (`hasTotalAmountMin`), 4 *annotation property*, dan 59 *named individual*.

**Arsitektur konseptual inti:**

1. Pola kelas terdefinisi OWL 2 DL. PACO mendefinisikan `Strength_exercise` secara formal sebagai kelas terdefinisi (dengan syarat perlu dan cukup, atau *necessary and sufficient conditions*):

   $$\text{Strength\_exercise} \equiv \text{Activity} \sqcap (\exists\text{hasActivityEffect}.\text{Increased\_muscle\_strength} \sqcup \exists\text{hasActivityEffect}.\text{Increased\_bone\_strength})$$

   Selain itu, `Sufficient_activity` dan `Insufficient_activity` menggunakan pembatasan *datatype facet* XSD (`xsd:float[>= 150.0]` untuk intensitas `Moderate` atau `xsd:float[>= 75.0]` untuk intensitas `Vigorous`). Hal ini mendemonstrasikan klasifikasi otomatis berbasis *DL reasoner*.
2. Pola pengubah (*modifier*). PACO menyediakan kelas `Modifier` yang berisi `Intensity` (`Low`, `Moderate`, `Vigorous`), `Amount` (`By_distance`, `By_duration`, `By_repetition`), `Frequency` (`Per_week`, `Per_month`), `Regularity`, `Speed`, `Location` (`Indoor`, `Outdoor`), `Required_condition` (`Ground`, `Ice`, `Snow`, `Water`), dan `Unit_of_measure`.
3. Aktivitas dan peralatan umum. `Exercise_leisure_activity` mencakup berbagai olahraga umum, tetapi gerakan latihan kekuatannya sangat dangkal: hanya `Weightlifting` dan `Calisthenic` (`Crunch`, `Pull_up`, `Push_up`, `Sit_up`). Peralatannya hanya 7 kelas (`Elastic_band`, `Free_weights`, `Weight_machine`, `Treadmill`, `Stationary_cycle`, `Stair_climber`, `Nordic_track`).

**Kekuatan untuk CASTO.** PACO menjadi inspirasi langsung bagi pola pemodelan kelas terdefinisi OWL 2 DL dengan *datatype facet* XSD, sehingga `StrengthExercise`, `CompactSpaceExercise`, dan `FastingFriendlyExercise` dapat diklasifikasikan secara otomatis melalui HermiT atau Pellet. PACO juga menjadi contoh penggunaan pasangan *inverse object property*.

**Keterbatasan terhadap tantangan proyek:**

- PACO dirancang untuk interoperabilitas data kuesioner aktivitas fisik klinis secara umum, bukan untuk rekayasa program latihan kekuatan. PACO tidak memodelkan anatomi otot, pola gerak (*push*, *pull*, *hinge*, *squat*), sendi, RPE atau RIR, maupun struktur set dan repetisi.
- Konsep lokasi (`Location`) hanya biner (`Indoor` dan `Outdoor`), tanpa dimensi spasial, tinggi plafon, atau batasan akustik dan benturan.
- PACO tidak memodelkan puasa, status hidrasi, kontraindikasi cedera, maupun substitusi latihan kontekstual.

### 2.4 *Exercise Medicine Ontology* (EXMO) — Liu, Shen, dkk. (2024; rilis 5 Juni 2025)

**Sumber dan format.** EXMO tersedia di BioPortal dan mengikuti gaya OBO Foundry ([exmo.owl](../04-references/exmo.owl)), dalam serialisasi RDF/XML, dengan IRI `http://purl.obolibrary.org/obo/exmo.owl` dan versi `2025-06-05`.

**Metrik struktural (hasil inspeksi langsung).** EXMO memiliki 449 kelas (220 kelas asli `EXMO_*` dan 229 kelas impor dari ontologi OBO/biomedis seperti BFO, NCIt, UBERON, GO, dan OCCO), 657 *object property* (sebagian besar diimpor dari *Relation Ontology*/RO dan BFO), 1 *datatype property*, 199 *annotation property*, 35 *named individual*, dan 6 *equivalent class*.

**Arsitektur konseptual inti:**

1. Berbasis *upper ontology* BFO (*Basic Formal Ontology*). Entitas dipisahkan secara ketat menjadi *continuant* (objek fisik, kualitas, peran, disposisi) dan *occurrent* (proses, regio temporal).
2. Paradigma resep latihan klinis FITT-VP (`EXMO_0000015: exercise prescription`). EXMO memodelkan dimensi peresepan latihan klinis: `type of exercise`, `exercise frequence`, `exercise time`, `Exercise Intensity` (`NCIT_C172473`), `exercise volume` (`EXMO_0000094`), dan `exercise progression` (`EXMO_0000095`), serta `risk stratification` (`EXMO_0000099`) dan `safety and risk management` (`EXMO_0000382`).
3. Cakupan latihan kekuatan dan peralatan. EXMO mencakup konsep seperti `Resistance Training` (`NCIT_C154219`), `muscle-strengthening activity` (`EXMO_0000396`), `bodyweight exercise` (`EXMO_0000207`), `home exercise` (`EXMO_0000091`), `lower limb strength training` (`EXMO_0000123`), `core training` (`EXMO_0000124`), `isometric strength` (`EXMO_0000153`), dan `muscle hypertrophy` (`GO_0014896`), serta 15 peralatan latihan kekuatan spesifik (`barbell`, `bench`, `dumbbell`, `kettlebell`, `pull-up bar`, `resistance band`, `TRX suspension trainer`, `weight machine`, dsb.).

**Kekuatan untuk CASTO.** EXMO menyediakan kerangka yang kuat untuk peresepan latihan FITT-VP, manajemen risiko klinis (*risk stratification*), katalog alat latihan kekuatan yang relevan (`resistance band`, `dumbbell`, `bodyweight exercise`, `home exercise`), serta standar interoperabilitas IRI biomedis (`EXMO_*`, `NCIT_*`, `UBERON_*`, `GO_*`).

**Keterbatasan terhadap tantangan proyek:**

- Meskipun memiliki `EXMO_0000091` (`home exercise`), konsep tersebut hanya berupa label kelas tanpa spesifikasi parameter spasial (luas lantai efektif, tinggi langit-langit, tingkat kebisingan, toleransi benturan lantai). Akibatnya, EXMO tidak mampu membedakan *home gym* yang luas dari kamar kos sempit seluas 2,5 m².
- Meskipun memiliki `EXMO_0000303` (`fasting plasma glucose`) sebagai pengukuran laboratorium klinis, EXMO sama sekali tidak memodelkan konteks puasa intermiten atau puasa kering (*dry fasting*) sebagai batasan operasional latihan. Tidak ada status akses cairan, risiko dehidrasi akibat keringat, pembatasan RPE, maupun adaptasi volume dan istirahat saat berpuasa.
- EXMO tidak memiliki aturan inferensi (SWRL) untuk mencocokkan atribut kuantitatif gerakan dengan kendala lingkungan atau profil praktisi, dan tidak memodelkan pemetaan rinci otot *agonist*, *synergist*, dan *antagonist* per gerakan latihan kekuatan.

---

## 3. Analisis Komparatif dan Kesenjangan Pengetahuan (*Gap Analysis*)

Tabel berikut menyintesis kapabilitas keempat ontologi rujukan dibandingkan dengan target kapabilitas CASTO. Tabel ini membuktikan secara objektif kesenjangan yang melatarbelakangi perumusan *Gap Competency Questions* (CQ8–CQ17).

| Dimensi / Kapabilitas Ontologi | LiFT (2022) | OPE (2013) | PACO (2019) | EXMO (2024/2025) | CASTO (dikembangkan) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Fokus spesifik latihan kekuatan | Tinggi (inti) | Sedang (umum) | Rendah (umum) | Sedang (klinis) | Tinggi (inti dan kontekstual) |
| Granularitas otot (*agonist*, *synergist*, *antagonist*) | Ya | Parsial (relasi aksi) | Tidak | Tidak | Ya (lengkap, dengan *property chain* regio) |
| Pola gerak dan kontraksi biomekanis | Ya | Ya (kontraksi) | Tidak | Parsial | Ya (pola gerak, kontraksi, dan kompleksitas) |
| Struktur program dan peresepan FITT-VP | Ya (hierarki set) | Tidak | Parsial (durasi/frekuensi) | Ya (FITT-VP klinis) | Ya (terpadu dan siap untuk sistem rekomendasi) |
| Taksonomi peralatan dan portabilitas | Ya (daftar alat) | Ya (stasioner/*gear*) | Minimal (7 alat) | Ya (15 alat) | Ya (kategori, portabilitas, dan kebutuhan ruang) |
| Kontraindikasi cedera berbasis beban sendi | Tidak | Parsial (*Ailment*) | Tidak | Parsial (risiko) | Ya (inferensi otomatis melalui SWRL dan *property chain*) |
| Atribut dimensi spasial kuantitatif (m², tinggi plafon dalam m) | Tidak | Tidak | Tidak | Tidak | Ya (umum untuk semua ruang, termasuk kamar kos) |
| Kendala akustik dan benturan lantai (*noise*/*impact*) | Tidak | Tidak | Tidak | Tidak | Ya (peringkat batas kebisingan dan benturan) |
| Konteks fisiologis puasa kering/hidrasi (*dry fasting*) | Tidak | Tidak | Tidak | Tidak | Ya (status cairan, RPE maksimum, risiko dehidrasi, jendela waktu) |
| Adaptasi FITT-VP otomatis berbasis konteks | Tidak | Tidak | Tidak | Tidak | Ya (inferensi strategi adaptasi melalui SWRL) |
| Substitusi latihan otomatis berbasis konteks | Manual (`alternativeFor`) | Tidak | Tidak | Tidak | Ya (inferensi substitusi berdasarkan pola gerak dan otot yang sama) |
| Ketersediaan ABox dan penalaran OWL 2 DL + SWRL | Prototipe (slide) | TBox saja (0 individu) | OWL DL (tanpa SWRL) | TBox/OBO (tanpa SWRL) | Ya (OWL 2 DL, 14 aturan SWRL, HermiT/Pellet, dan SHACL) |

**Kesimpulan.** Keempat ontologi rujukan saling melengkapi pada domain latihan fisik dan biomedis. Namun, tidak satu pun yang memodelkan secara deduktif interaksi antara biomekanika latihan kekuatan dan dua jenis kendala berikut:

- kendala geometris-akustik ruang sempit (*ConstrainedIndoorEnvironment*, termasuk kamar kos);
- kendala fisiologis-temporal puasa kering (*DryFastingDaytimeContext*, termasuk siang hari pada bulan Ramadan).

Kesenjangan inilah yang dijawab oleh CASTO tanpa mengorbankan generalitas domain latihan kekuatan.

---

## 4. Landasan Keilmuan Domain Latihan Kekuatan dan Konteks Khusus

### 4.1 Prinsip Inti Latihan Kekuatan (*Strength Training*)

Berdasarkan standar NSCA (Haff & Triplett, 2016) dan ACSM (2009), latihan kekuatan adalah bentuk latihan resistensi terstruktur yang dirancang untuk meningkatkan kapasitas neuromuskular dan struktural sistem muskuloskeletal melalui prinsip *progressive overload* dan *specificity*. Dimensi ontologis utamanya meliputi:

1. Pola gerak fundamental (*movement patterns*): *horizontal push*, *vertical push*, *horizontal pull*, *vertical pull*, *squat* (dominan lutut), *hip hinge*, *lunge* (unilateral tubuh bagian bawah), *core anti-extension* (stabilitas inti), dan isolasi sendi tunggal (*single-joint isolation*).
2. Mekanika kontraksi (*muscle actions*): isotonik (konsentrik dan eksentrik dengan pergerakan sendi), isometrik (ketegangan otot tanpa perubahan panjang otot, sehingga sangat hemat ruang, hening, dan rendah benturan), serta isokinetik.
3. Peran fungsional otot: *agonist* (penggerak utama), *synergist* (pembantu gerak), *antagonist* (penyeimbang berlawanan), dan *stabilizer* (penjaga postur dan sendi).
4. Variabel peresepan FITT-VP dan autoregulasi:
   - frekuensi (sesi per minggu);
   - intensitas (%1RM atau skala autoregulasi RPE 1–10 atau RIR, yaitu *repetitions in reserve*);
   - waktu (tempo dan interval istirahat);
   - tipe (modalitas dan gerakan);
   - volume (set × repetisi);
   - progresi.

   Seluruh variabel ini disesuaikan dengan tujuan adaptasi, yaitu kekuatan maksimal (*maximal strength*), hipertrofi, daya tahan otot (*muscular endurance*), daya ledak (*power*), atau pemeliharaan kekuatan (*strength maintenance*).

### 4.2 Kendala Spasial, Akustik, dan Peralatan pada Ruang Terbatas (*Constrained Indoor Space*)

Pada ruang domestik yang terbatas, seperti kamar kos mahasiswa, ukuran ruangan umumnya 2,5 × 3 m hingga 3 × 4 m dengan furnitur tetap. Luas lantai bebas efektifnya hanya sekitar 1,8–3,0 m², dengan tinggi langit-langit 2,4–2,8 m. Pada kondisi ini, kelayakan biomekanis sebuah gerakan ditentukan oleh empat parameter objektif yang berlaku umum untuk semua lingkungan latihan:

1. Kebutuhan luas lantai efektif (`requiredFloorAreaSqm`). Parameter ini mencakup jejak tubuh (*footprint*) serta proyeksi lintasan gerak ekstremitas dan alat. Sebagai contoh, *barbell back squat* membutuhkan luas lantai ≥ 6,0 m², termasuk ruang untuk *rack* dan batang sepanjang 2,2 m. Sebaliknya, *push-up*, *Bulgarian split squat*, atau *plank* hanya memerlukan 1,5–2,0 m².
2. Kebutuhan ruang vertikal (`requiredCeilingClearanceM`). Gerakan *overhead* dalam posisi berdiri (*standing barbell overhead press*, *pull-up* berayun, *jump squat*) membutuhkan ruang vertikal lebih dari 2,3–2,6 m. Adapun variasi duduk atau berlutut (*half-kneeling band overhead press*, *pike push-up*) membutuhkan ruang ≤ 2,0 m.
3. Tingkat benturan lantai dan kebisingan (`ImpactLevel`, `NoiseLevel`). Hunian bertingkat atau berdempetan membatasi gerakan pliometrik (*box jump*, *burpee*, *jump squat*) dan pelepasan beban berat (misalnya *deadlift* konvensional), demi keamanan struktur lantai dan kenyamanan penghuni sekitar.
4. Ketersediaan dan portabilitas alat. Kamar kos umumnya hanya dapat menampung latihan berat badan (tanpa alat), peralatan portabel berjejak kecil (*resistance band*, *adjustable dumbbell*, matras yoga/latihan, *pull-up bar* kusen pintu), atau pemanfaatan furnitur kokoh seperti tepi kasur atau kursi untuk *elevated push-up* dan *split squat*.

### 4.3 Fisiologi Latihan Kekuatan pada Puasa Kering Siang Hari Ramadan

Sintesis meta-analisis dan studi eksperimental tentang latihan resistensi selama puasa intermiten Ramadan (*Ramadan Intermittent Fasting*, RIF) (Trabelsi dkk., 2012, 2013, 2024; Abaïdia dkk., 2020; Aloui dkk., 2013; Chtourou dkk., 2014) menetapkan prinsip fisiologis berikut:

1. Abstinensi cairan total (*dry fasting*) dan risiko hipohidrasi. Tidak adanya asupan air sejak fajar hingga terbenam matahari menyebabkan defisit cairan progresif. Latihan dengan tuntutan metabolik glikolitik tinggi, kepadatan (*density*) tinggi, dan laju keringat tinggi mempercepat dehidrasi (lebih dari 1–2% massa tubuh). Contohnya adalah HIIT atau sirkuit berintensitas tinggi dan gerakan majemuk *barbell* berat dengan repetisi tinggi. Dehidrasi tersebut menurunkan volume plasma, kapasitas termoregulasi, dan koordinasi neuromuskular, serta meningkatkan *Rating of Perceived Exertion* (RPE).
2. Ketersediaan glikogen dan pemulihan anabolik. Selama siang hari puasa, resintesis glikogen dan sintesis protein otot (*Muscle Protein Synthesis*, MPS) tertahan hingga waktu berbuka (*Iftar*). Oleh karena itu, latihan di siang hari harus menargetkan pemeliharaan kekuatan dan massa otot (*strength and muscle maintenance*) dengan kerusakan otot (*muscle damage*) yang terkendali.
3. Modulasi parameter FITT-VP berbasis bukti:
   - Pembatasan intensitas subjektif (RPE). Disarankan menjaga RPE pada kisaran ≤ 6,5–7,0 (menyisakan 3–4 RIR dan menghindari kegagalan otot, atau *muscular failure*) untuk meminimalkan kelelahan sistem saraf pusat (*central nervous system fatigue*, CNS *fatigue*) dan beban kardiotermal.
   - Pengurangan volume total. Mengurangi total set per sesi sebesar 25–35% dibandingkan dengan fase normal (*fed state*) terbukti cukup untuk mempertahankan kekuatan (1RM) dan massa otot tanpa memicu katabolisme berlebih.
   - Perpanjangan interval istirahat. Jeda antarset diperpanjang menjadi 120–180 detik untuk menjaga denyut jantung, laju keringat, dan pemulihan fosfokreatin (ATP-PCr) tanpa menimbun panas tubuh.
   - Sensitivitas jendela temporal (*hours until rehydration*):
     - Siang atau tengah hari (`hoursUntilRehydration > 3,0 jam`). Risiko dehidrasi kumulatif paling tinggi karena jeda menuju berbuka masih panjang. Pada jendela ini wajib dipilih gerakan dengan beban termal dan metabolik rendah hingga sedang (isometrik, tempo terkendali, gerakan isolasi atau majemuk ringan), dengan batas RPE ketat (≤ 6,5).
     - Sore menjelang berbuka (*pre-Iftar*; `hoursUntilRehydration ≤ 1,5 jam`). Meskipun kelelahan harian meningkat, rehidrasi dan asupan nutrisi segera tersedia saat berbuka. Latihan berintensitas sedang (RPE ≤ 7,0) lebih dapat ditoleransi.
     - Setelah berbuka (*post-Iftar*; `allowsFluidIntake = true`, *fed state*). Jendela ini optimal untuk latihan kekuatan berintensitas penuh (RPE 7,5–9,0).

---

## 5. Landasan Rekayasa Ontologi (*Ontology Engineering*)

Pengembangan CASTO menerapkan standar rekayasa ontologi dalam ilmu komputer berikut:

1. Metodologi *Ontology Development 101* (OD101; Noy & McGuinness, 2001). Metodologi ini merupakan proses iteratif tujuh tahap: penetapan domain, ruang lingkup, dan *Competency Questions* (CQ); pertimbangan penggunaan ulang ontologi (*ontology reuse*); enumerasi istilah; perancangan taksonomi kelas (TBox); pendefinisian properti (RBox); pembatasan faset dan aksioma (*facets and axioms*); serta instansiasi (ABox).
2. Spesifikasi kebutuhan LOT ORSD (Poveda-Villalón dkk., 2022). Kebutuhan fungsional dan nonfungsional didokumentasikan secara formal dengan mengikuti templat resmi OEG-UPM (`LOT-resources`).
3. Formalisme OWL 2 DL ($\mathcal{SROIQ}^{(D)}$) dan *Open-World Assumption* (OWA). Seluruh skema dikodekan dalam profil OWL 2 DL yang *decidable*, dengan pemisahan tegas antara kelas primitif (`rdfs:subClassOf`) dan kelas terdefinisi (`owl:equivalentClass`), deklarasi *disjoint* eksplisit (`owl:AllDisjointClasses`), serta `owl:AllDifferent` untuk mengatasi ketiadaan *Unique Name Assumption* (UNA) pada web semantik.
4. Aturan inferensi *DL-safe SWRL*. Perbandingan numerik antara dua variabel individu (misalnya `requiredFloorAreaSqm(?e, ?a) <= usableFloorAreaSqm(?env, ?b)`) tidak dapat diekspresikan dalam OWL 2 DL murni tanpa melanggar *decidability*. Oleh karena itu, CASTO memformulasikan aturan *DL-safe SWRL* dengan atom *built-in* (`swrlb:*`) yang dievaluasi oleh *reasoner* Pellet, sambil tetap mempertahankan kompatibilitas penuh ontologi inti dengan *reasoner* HermiT.
5. Strategi *soft reuse* dan interoperabilitas semantik. CASTO tidak mengimpor seluruh berkas OWL rujukan secara monolitik. Pengimporan semacam itu berisiko memicu konflik antar *upper ontology* (BFO pada EXMO berhadapan dengan non-BFO pada PACO, OPE, dan LiFT) serta membengkakkan TBox dengan ratusan konsep irisan yang tidak relevan, seperti olahraga air dan salju. Sebagai gantinya, CASTO menerapkan *soft reuse*, yaitu mengambil inspirasi pola konseptual dan menyelaraskan semantik melalui `skos:exactMatch`, `skos:closeMatch`, `skos:broadMatch`, dan `rdfs:seeAlso`.
6. Evaluasi dua pilar: verifikasi dan validasi.
   - Verifikasi (*building the ontology right*) mencakup uji konsistensi logis global (*global consistency*), satisfiabilitas kelas (*TBox satisfiability*), klasifikasi dan realisasi otomatis dengan HermiT dan Pellet, pengujian kontradiksi negatif (*negative contradiction tests*), serta audit kualitas struktural berbasis taksonomi *pitfall* OOPS! (Poveda-Villalón dkk., 2014).
   - Validasi (*building the right ontology*) mencakup eksekusi kueri SPARQL 1.1 otomatis untuk memvalidasi pemenuhan seluruh *Competency Questions* (CQ) pada graf hasil inferensi, serta validasi integritas data tertutup (*Closed-World Assumption*) menggunakan SHACL untuk menjamin keterpakaian (*consumability*) pada sistem rekomendasi Tahap 2.