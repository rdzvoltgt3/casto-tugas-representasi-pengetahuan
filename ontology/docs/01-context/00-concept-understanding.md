# Representasi Pengetahuan dan Penalaran: Ontologi

Dokumen ini menjelaskan konsep dasar ontologi dalam ilmu komputer: definisi, landasan formal, komponen, teknologi pendukung, sampai metodologi pengembangan dan evaluasinya. Urutannya berjalan dari yang paling mendasar (apa itu ontologi) ke yang paling praktis (bagaimana membangun dan mengevaluasinya).

## Daftar Isi

0. Konvensi Dokumen
1. Hakikat dan Definisi Ontologi
2. Representasi Matematis
3. Komponen Ontologi
4. Pengelompokan Isi: TBox, RBox, ABox
5. Tujuan Ontologi
6. Perbedaan Ontologi dengan Basis Data
7. Tumpukan Teknologi *Semantic Web* dan Profil OWL
8. Landasan Matematis: *Description Logic*
9. Asumsi Fundamental Penalaran: OWA, CWA, dan No-UNA
10. Ekosistem Teknologi Terkait
11. Metodologi Pengembangan dan Evaluasi Ontologi
12. Ontologis (*Ontologist*)
13. Peta Keterkaitan Utuh

---

## 0. Konvensi Dokumen

### 0.1 Istilah

| Istilah | Dalam dokumen ini berarti |
|---|---|
| Ontologi (arti sempit) | TBox + RBox: skema, yaitu aturan umum sebuah domain |
| ABox | Data: fakta konkret tentang individu, yaitu data yang memakai ontologi |
| Basis pengetahuan (*knowledge base*, KB) | TBox + RBox + ABox |

Catatan: dalam praktik OWL, satu berkas ontologi sering memuat individu juga, sehingga kata "ontologi" kerap dipakai dalam arti longgar (sama dengan KB). Spesifikasi OWL 2 sendiri memandang ontologi sebagai kumpulan aksioma yang boleh mencakup asersi. Kedua pemakaian tidak salah, hanya berbeda cakupan, jadi periksa definisi yang dipakai setiap kali membaca literatur.

### 0.2 Contoh berjalan

Contoh umum memakai domain kampus dan dipakai di seluruh dokumen:

| Kelompok | Isi |
|---|---|
| TBox | $Student \sqsubseteq Person$; $Student \sqsubseteq \exists enrolledIn.Course$; $Student \sqcap Course \sqsubseteq \bot$ |
| RBox | $enrolledIn \sqsubseteq participatesIn$; $enrolledIn^{-} \equiv hasStudent$ |
| ABox | $Student(Budi)$; $enrolledIn(Budi, CS101)$ |

Contoh bertema latihan fisik (berprefiks `stco:` dan `paco:`) berasal dari proyek ontologi yang sedang dikerjakan. Contoh ini muncul di bagian yang lebih teknis (properti, aturan SWRL, SHACL).

### 0.3 Notasi

| Simbol | Arti |
|---|---|
| $\mathcal{O}$ | ontologi dalam arti sempit |
| $\mathcal{K}$ | basis pengetahuan |
| $N_C,\ N_R,\ N_D,\ N_I$ | himpunan nama kelas, properti objek, properti data, dan individu |
| $\mathcal{T},\ \mathcal{R},\ \mathcal{A}$ | TBox, RBox, ABox |
| $C,\ D$ | ekspresi kelas |
| $r,\ s$ | properti objek (*role*) |
| $u$ | properti data |
| $a,\ b$ | individu |
| $v$ | nilai literal |
| $\Gamma$ | konseptualisasi |
| $\mathcal{J} = (\Delta^{\mathcal{J}}, \cdot^{\mathcal{J}})$ | interpretasi |
| $\Delta_D$ | domain nilai data (*datatype*) |

Simbol sengaja dibedakan supaya tidak bentrok. Misalnya, interpretasi memakai $\mathcal{J}$ karena $\mathcal{I}$ mudah tertukar dengan himpunan individu. Huruf `S`, `R`, `O`, `I`, `Q` pada nama logika $\mathcal{SROIQ}^{(D)}$ (bagian 8) adalah singkatan fitur, bukan simbol notasi di atas.

---

## 1. Hakikat dan Definisi Ontologi

### 1.1 Definisi menurut para ahli

| Sumber | Definisi |
|---|---|
| Gruber (1993) | Ontologi adalah spesifikasi eksplisit atas sebuah konseptualisasi. |
| Borst (1997) | Menambahkan unsur formal dan bersama (*shared*): spesifikasi formal atas konseptualisasi bersama. |
| Studer dkk. (1998) | Gabungan keduanya: spesifikasi formal dan eksplisit atas sebuah konseptualisasi bersama (*an explicit, formal specification of a shared conceptualization*). |
| Guarino (1998) | Teori logis yang memberi penjelasan parsial (bukan sempurna) tentang sebuah konseptualisasi. |

Catatan atribusi: kalimat lengkap "formal, eksplisit, dan bersama" sering dikutip sebagai definisi Gruber, padahal aslinya adalah gabungan Gruber, Borst, dan Studer dkk.

### 1.2 Memahami definisi Studer dkk. kata per kata

| Kata | Arti |
|---|---|
| Konseptualisasi | Pandangan abstrak dan disederhanakan tentang sebagian dunia, yaitu konsep, objek, dan relasi yang dianggap relevan beserta hubungan di antaranya. Ini "isi pikiran" tentang domain, belum berupa tulisan. |
| Spesifikasi | Konseptualisasi itu dituliskan secara konkret (misalnya dalam OWL), tidak hanya ada di kepala. |
| Eksplisit | Jenis konsep, properti, dan batasan penggunaannya dinyatakan terang-terangan. Tidak ada asumsi yang tersirat di kepala pengembang atau tersembunyi di kode aplikasi. |
| Formal | Ditulis dalam bahasa berbasis logika dengan semantik tepat (misalnya *description logic*), sehingga dapat dibaca dan ditafsirkan mesin (*machine-readable* dan *machine-interpretable*) dan mesin dapat bernalar deduktif secara otomatis tanpa ambiguitas. |
| Bersama (*shared*) | Kosakata dan maknanya disepakati oleh suatu komunitas atau sistem, bukan pandangan pribadi satu orang. Inilah dasar interoperabilitas dan pemakaian ulang lintas aplikasi. |

### 1.3 Catatan Guarino

Konseptualisasi bersifat intensional: ia berlaku pada berbagai kemungkinan keadaan dunia, bukan hanya kondisi saat ini. Ontologi tidak pernah menangkapnya secara sempurna. Ontologi hanya berusaha menyingkirkan sebanyak mungkin model yang tidak dimaksudkan (formalisasinya ada di bagian 2.4).

### 1.4 Definisi natural

Ontologi adalah deskripsi terstruktur dan tegas tentang "apa saja yang ada" di sebuah domain, bagaimana hal-hal itu dikelompokkan, serta bagaimana hubungan dan aturan di antaranya, ditulis sedemikian rupa sehingga komputer dapat memahami dan menalar maknanya.

### 1.5 Definisi yang mudah dipahami

Ontologi adalah "model aturan main sebuah domain" yang ditulis eksplisit dan disepakati bersama, supaya manusia dan mesin memakai arti yang sama untuk istilah yang sama, dan mesin dapat menyimpulkan hal baru dari apa yang sudah tertulis.

Analogi: data adalah isi tabel, skema basis data adalah kerangka tabel, dan ontologi adalah kerangka tabel ditambah makna dan aturan logis di baliknya, yang dapat dinalar.

Ontologi bukan sekadar kamus:

| Kamus | Ontologi |
|---|---|
| Definisi berupa teks bebas | Definisi berupa aksioma logis |
| Untuk dibaca manusia | Dibaca dan dinalar mesin |
| Tidak ada inferensi | Ada inferensi |
| Tidak dapat diuji konsistensinya | Dapat diuji konsisten atau tidaknya |

Tesaurus dan taksonomi adalah versi yang lebih lemah. Ontologi adalah yang paling ekspresif di antara ketiganya.

---

## 2. Representasi Matematis

Ontologi dapat dipandang pada empat tingkat, dari gambaran kasar sampai landasan filosofis.

### 2.1 Tingkat 1: intuitif

$$\mathcal{O} = (C, R, I, A)$$

- $C$: himpunan kelas.
- $R$: himpunan properti (relasi antarindividu dan ke nilai data).
- $I$: himpunan individu.
- $A$: himpunan aksioma.

Kegunaan: memberi gambaran cepat tentang apa saja isi sebuah ontologi. Kelemahannya: $A$ mencampur tiga jenis pernyataan yang berbeda, nilai literal tidak eksplisit, dan simbol $I$ mudah bentrok dengan interpretasi.

Pemetaan ke tingkat 2: $C = N_C$; $R = N_R \cup N_D$; $I = N_I$; $A = \mathcal{T} \cup \mathcal{R} \cup \mathcal{A}$.

### 2.2 Tingkat 2: formal (*description logic*, praktis untuk OWL)

Basis pengetahuan (ontologi dalam arti luas) adalah tupel:

$$\mathcal{K} = (N_C,\ N_R,\ N_D,\ N_I,\ \mathcal{T},\ \mathcal{R},\ \mathcal{A})$$

| Unsur | Arti | Contoh |
|---|---|---|
| $N_C$ | nama kelas | Person, Student, Course |
| $N_R$ | nama properti objek (relasi antarindividu) | enrolledIn |
| $N_D$ | nama properti data (relasi individu ke nilai literal) | hasAge |
| $N_I$ | nama individu | Budi, CS101 |
| $\mathcal{T}$ (TBox) | aksioma tentang kelas | $C \sqsubseteq D$, $C \equiv D$, $C \sqcap D \sqsubseteq \bot$ |
| $\mathcal{R}$ (RBox) | aksioma tentang properti | $r \sqsubseteq s$, transitif, inverse, domain/range |
| $\mathcal{A}$ (ABox) | pernyataan tentang individu | $C(a)$, $r(a,b)$ |

Syarat *well-formed*: setiap aksioma hanya boleh memuat nama yang ada di $N_C$, $N_R$, $N_D$, $N_I$ (dan tipe data yang dikenal).

Ontologi dalam arti sempit (skema saja):

$$\mathcal{O} = (N_C,\ N_R,\ N_D,\ \mathcal{T},\ \mathcal{R}), \qquad \mathcal{K} = (\mathcal{O},\ \mathcal{A})$$

### 2.3 Tingkat 3: semantik (makna dari tupel di atas)

Tupel pada tingkat 2 hanya menyatakan sintaks. Maknanya diberikan oleh interpretasi $\mathcal{J} = (\Delta^{\mathcal{J}}, \cdot^{\mathcal{J}})$, yaitu domain tak kosong $\Delta^{\mathcal{J}}$ beserta fungsi pemetaan $\cdot^{\mathcal{J}}$ yang memetakan:

- setiap individu $a$ ke elemen domain: $a^{\mathcal{J}} \in \Delta^{\mathcal{J}}$;
- setiap kelas $C$ ke himpunan bagian domain: $C^{\mathcal{J}} \subseteq \Delta^{\mathcal{J}}$;
- setiap properti objek $r$ ke relasi biner: $r^{\mathcal{J}} \subseteq \Delta^{\mathcal{J}} \times \Delta^{\mathcal{J}}$;
- setiap properti data $u$ ke relasi ke nilai data: $u^{\mathcal{J}} \subseteq \Delta^{\mathcal{J}} \times \Delta_D$.

Sebuah interpretasi memenuhi aksioma bila:

| Aksioma | Dipenuhi jika |
|---|---|
| $C \sqsubseteq D$ | $C^{\mathcal{J}} \subseteq D^{\mathcal{J}}$ |
| $C(a)$ | $a^{\mathcal{J}} \in C^{\mathcal{J}}$ |
| $r(a,b)$ | $(a^{\mathcal{J}}, b^{\mathcal{J}}) \in r^{\mathcal{J}}$ |

Dari sini diturunkan konsep-konsep kunci:

| Konsep | Definisi |
|---|---|
| Model | Interpretasi $\mathcal{J}$ yang membuat semua aksioma dalam $\mathcal{K}$ benar. |
| Konsisten | $\mathcal{K}$ punya minimal satu model. |
| *Satisfiable* | Kelas $C$ *satisfiable* jika ada model dengan $C^{\mathcal{J}} \neq \emptyset$. |
| *Entailment* | $\mathcal{K} \models \alpha$ jika $\alpha$ benar di setiap model $\mathcal{K}$. |

Contoh: $\{Student \sqsubseteq Person,\ Student(Budi)\} \models Person(Budi)$. Pernyataan terakhir tidak pernah ditulis eksplisit, tetapi pasti benar di setiap model.

### 2.4 Tingkat 4: filosofis (hubungan ontologi dengan konseptualisasi, Guarino)

- Konseptualisasi: $\Gamma = \langle D, W, \mathit{Rel} \rangle$, dengan $D$ domain (himpunan hal yang dibicarakan), $W$ himpunan keadaan dunia yang mungkin (*possible worlds*), dan $\mathit{Rel}$ himpunan relasi konseptual (intensional) pada $\langle D, W \rangle$.
- Komitmen ontologis: $\mathcal{K}_o = \langle \Gamma, \iota \rangle$, dengan $\iota$ memetakan kosakata bahasa $L$ ke elemen $D$ dan $\mathit{Rel}$.
- Model yang dimaksud (*intended models*): $\mathcal{I}_{\mathcal{K}_o}(L)$.
- Ontologi $\mathcal{O}$ yang baik memenuhi $\mathcal{I}_{\mathcal{K}_o}(L) \subseteq \mathrm{Mod}(\mathcal{O})$, dan sebisa mungkin $\mathrm{Mod}(\mathcal{O})$ tidak jauh lebih luas daripada model yang dimaksud.

Arti praktis: ontologi tidak boleh membuang kemungkinan yang memang dimaksud (terlalu ketat), dan tidak boleh membiarkan terlalu banyak kemungkinan yang tidak dimaksud (terlalu longgar). Ini dasar intuisi evaluasi ontologi.

---

## 3. Komponen Ontologi

### 3.1 Komponen inti

| Komponen | Penjelasan | Contoh |
|---|---|---|
| Kelas (konsep) | Kategori atau himpunan hal di domain | Person, Student |
| Individu (instans) | Anggota nyata sebuah kelas | Budi |
| Properti objek (relasi) | Hubungan antarindividu | enrolledIn |
| Properti data (atribut) | Hubungan individu ke nilai literal bertipe (misalnya `xsd:float`, `xsd:integer`, `xsd:boolean`) | hasAge |
| Hierarki (taksonomi) | *Subclass-of* antarkelas dan *subproperty-of* antarproperti | $Student \sqsubseteq Person$ |
| Aksioma | Pernyataan logis yang dianggap benar dan menjadi dasar inferensi | $Student \sqsubseteq \exists enrolledIn.Course$ |

### 3.2 Karakteristik dan batasan (bagian dari aksioma)

- Domain dan range.
- Disjointness (kelas saling lepas).
- Karakteristik properti: inverse, simetris, transitif, fungsional, dan sebagainya (rinciannya di bagian 4.2).
- Restriksi: *some*, *only*, kardinalitas.
- Kelas ekuivalen (kondisi perlu dan cukup).
- Aturan (opsional), misalnya SWRL.

### 3.3 Komponen pendukung (tidak memengaruhi inferensi)

- Properti anotasi: menyimpan metadata dokumentasi untuk manusia atau interoperabilitas, misalnya `rdfs:label`, `rdfs:comment`, `skos:prefLabel`, `skos:exactMatch`. Properti anotasi bersifat non-logis dan diabaikan dalam inferensi, sehingga ia bukan bagian dari aksioma RBox.
- Metadata ontologi: IRI, versi, lisensi, pembuat, impor.
- *Namespace* atau prefiks.

### 3.4 Padanan klasik

Dalam literatur klasik (Gruber; Gómez-Pérez dkk.), komponen ontologi diringkas menjadi *concepts*, *relations*, *functions*, *axioms*, dan *instances*. Di OWL, *functions* dinyatakan sebagai properti fungsional.

---

## 4. Pengelompokan Isi: TBox, RBox, ABox

TBox, RBox, dan ABox bukan komponen, dan bukan lapisan yang bertumpuk seperti model OSI. Ketiganya adalah tiga kelompok pernyataan logis dengan peran berbeda. Komponen pada bagian 3 adalah "bahan", sedangkan ketiga kotak ini adalah "laci" tempat pernyataan dari bahan tersebut dikelompokkan.

| Kelompok | Isi | Tingkat | Contoh |
|---|---|---|---|
| TBox (*terminological*) | Aksioma tentang kelas | Skema/konseptual | $Student \sqsubseteq Person$ |
| RBox (*role/relational*) | Aksioma tentang properti | Skema relasi | $enrolledIn \sqsubseteq participatesIn$ |
| ABox (*assertional*) | Pernyataan tentang individu | Data/fakta | $Student(Budi)$ |

Cara mengingat: T dan R adalah aturan umum, A adalah kasus konkret. Analogi basis data: TBox mirip skema tabel, RBox mirip aturan tentang hubungan antartabel, dan ABox mirip isi baris data.

### 4.1 TBox (*Terminological Box*)

TBox mendefinisikan kosakata tingkat kelas dan hubungan taksonomis maupun logis antarkelas.

- Kelas primitif ($C \sqsubseteq D$): hanya menyatakan syarat perlu (*necessary condition*). Jika $x \in C$, maka $x \in D$. Namun mengetahui $x \in D$ saja belum cukup bagi *reasoner* untuk menyimpulkan $x \in C$.
- Kelas terdefinisi (*defined class*, $C \equiv D$): menyatakan syarat perlu dan cukup (*necessary and sufficient condition*, lewat `owl:equivalentClass`). Jika sebuah individu memenuhi seluruh syarat $D$, *reasoner* otomatis mengklasifikasikannya sebagai anggota $C$ (klasifikasi otomatis atau *realization*).
- Kelas khusus: $\top$ (`owl:Thing`) adalah superkelas universal seluruh individu, dan $\bot$ (`owl:Nothing`) adalah kelas kosong. Kelas yang tereduksi menjadi $\bot$ disebut *unsatisfiable*.
- Aksioma disjoin (`owl:disjointWith` atau `owl:AllDisjointClasses`): menyatakan kelas saling lepas ($C_1 \sqcap C_2 \sqsubseteq \bot$), sehingga satu individu tidak boleh berada di kedua kelas itu sekaligus.

### 4.2 RBox (*Relational Box*)

RBox mendefinisikan relasi antarentitas beserta hukum aljabarnya. Dua jenis properti yang berperan di sini:

- Properti objek: menghubungkan individu dengan individu lain, $r^{\mathcal{J}} \subseteq \Delta^{\mathcal{J}} \times \Delta^{\mathcal{J}}$.
- Properti data: menghubungkan individu dengan nilai literal bertipe, $u^{\mathcal{J}} \subseteq \Delta^{\mathcal{J}} \times \Delta_D$.

Domain dan range menentukan tipe asal (subjek) dan tujuan (objek) suatu properti: $\exists r.\top \sqsubseteq \mathit{Domain}$ dan $\top \sqsubseteq \forall r.\mathit{Range}$.

Karakteristik matematis properti objek:

| Karakteristik | Notasi | Arti |
|---|---|---|
| Fungsional (*functional*) | $\top \sqsubseteq\ \le 1\,r$ | Setiap individu maksimal punya satu nilai untuk $r$. Contoh: satu latihan hanya punya satu pola gerak utama. |
| Inversi (*inverse*) | $r^{-} \equiv s$ | Jika $r(a,b)$ maka otomatis $s(b,a)$. |
| Transitif (*transitive*) | $r \circ r \sqsubseteq r$ | Jika $r(a,b)$ dan $r(b,c)$ maka $r(a,c)$. |
| Simetris (*symmetric*) | $r(a,b) \Rightarrow r(b,a)$ | Hubungan berlaku dua arah. |
| Asimetris (*asymmetric*) | $r(a,b) \Rightarrow \neg r(b,a)$ | Hubungan tidak pernah berlaku dua arah. |
| Refleksif (*reflexive*) | $\forall x,\ r(x,x)$ | Setiap individu berelasi dengan dirinya sendiri. |
| Irefleksif (*irreflexive*) | $\forall x,\ \neg r(x,x)$ | Tidak ada individu yang berelasi dengan dirinya sendiri. |

Rantai properti (*property chain*, $r_1 \circ r_2 \sqsubseteq r$ atau `owl:propertyChainAxiom`) adalah fitur kunci OWL 2 untuk menurunkan relasi baru dari komposisi dua properti atau lebih secara berurutan. Contoh: `targetsPrimaryMuscle` $\circ$ `isPartOfBodyRegion` $\sqsubseteq$ `targetsBodyRegion`.

### 4.3 ABox (*Assertional Box*)

ABox berisi asersi fakta konkret tentang individu bernama (*named individuals*):

- Asersi kelas: $C(a)$, individu $a$ bertipe kelas $C$.
- Asersi properti: $r(a, b)$ atau $u(a, v)$, individu $a$ berelasi dengan $b$ atau bernilai literal $v$.
- Identitas individu: `owl:sameAs` ($a = b$), atau `owl:differentFrom` dan `owl:AllDifferent` ($a \neq b$).

### 4.4 Keterkaitan ketiganya

- TBox dan RBox membentuk aturan konseptual umum yang bebas data (pengetahuan intensional).
- ABox menyediakan fakta kasus nyata (pengetahuan ekstensional).
- Saat digabungkan dalam *reasoner*, aksioma TBox dan RBox bekerja di atas ABox untuk menghasilkan fakta baru yang sebelumnya implisit, sekaligus mendeteksi jika ada fakta ABox yang melanggar konsistensi logis. Contoh: dari ABox $Student(Budi)$ dan TBox $Student \sqsubseteq Person$, *reasoner* menyimpulkan $Person(Budi)$.

Dua catatan penting:

- OWL 2 tidak punya konstruk eksplisit TBox, RBox, atau ABox. Pembagian ini bersifat konseptual, dan Protégé hanya menampilkan "Classes", "Properties", dan "Individuals". Sebagian literatur DL juga melebur RBox ke TBox sehingga hanya ada dua kelompok.
- Posisi ABox terhadap istilah "ontologi" dibahas di bagian 0.1.

### 4.5 Hubungan dengan evaluasi

| Aspek evaluasi | Kelompok yang terutama diuji |
|---|---|
| *Pitfall*, OntoClean, kelengkapan logis | TBox dan RBox |
| Konsistensi dan *satisfiability* | TBox dan RBox (konsistensi KB juga melibatkan ABox) |
| Pemenuhan CQ dan SHACL | ABox (butuh data contoh) |

---

## 5. Tujuan Ontologi

Bagi komputer:

- Memudahkan komputer memahami dan memproses pengetahuan.
- Memungkinkan penalaran logis.
- Memungkinkan penurunan fakta baru yang belum dieksplisitkan.
- Memungkinkan pembagian pengetahuan antaraplikasi.

Bagi manusia dan sistem:

- Membangun pemahaman bersama (*shared understanding*) antarmanusia, antarsistem, dan antara manusia dengan sistem.
- Interoperabilitas dan integrasi data dari sumber heterogen lewat kosakata dan makna yang disepakati.
- Pemakaian ulang (*reuse*) pengetahuan domain di banyak aplikasi.
- Memisahkan pengetahuan domain dari kode aplikasi, sehingga pengetahuan dapat diubah tanpa mengubah program.

Bagi kualitas pengetahuan:

- Menganalisis dan memvalidasi pengetahuan domain (memeriksa konsistensi, menemukan kontradiksi).

Aplikasi yang didukung: pencarian semantik, *question answering*, *knowledge graph*, dan sistem pendukung keputusan.

---

## 6. Perbedaan Ontologi dengan Basis Data

Keduanya berbeda tujuan dan tidak saling menggantikan. Keduanya sering dipakai bersama, misalnya pada *Ontology-Based Data Access* seperti Ontop.

Basis data tradisional (relasional) maupun JSON berfokus pada penyimpanan struktur data (skema statis), sementara makna dan aturan bisnis berada di kode aplikasi (logika imperatif). Ontologi berfokus pada makna semantik: skema dan data hidup dalam graf pengetahuan yang sama, relasi menjadi warga kelas satu (*first-class citizen*), dan fakta baru dapat diturunkan otomatis oleh *reasoner* tanpa menulis ulang kueri atau kode kondisional.

| Aspek | Basis data | Ontologi (OWL) |
|---|---|---|
| Tujuan utama | Menyimpan, mengelola, dan mengambil data secara efisien dan andal | Merepresentasikan makna domain agar dapat dinalar dan dibagi |
| Asumsi dunia | *Closed-world assumption* (CWA): yang tidak tercatat dianggap tidak ada atau salah | *Open-world assumption* (OWA): yang tidak tercatat berarti belum diketahui |
| *Unique name assumption* | Berlaku: nama berbeda dianggap entitas berbeda | Tidak berlaku: dua nama dapat merujuk entitas yang sama kecuali dinyatakan berbeda (`owl:differentFrom`) |
| Peran skema | Preskriptif: data yang melanggar ditolak | Deskriptif dan inferensial: pelanggaran memicu kesimpulan baru atau inkonsistensi, bukan penolakan. Validasi bentuk data memakai SHACL |
| Inferensi | Tidak ada inferensi logis bawaan (hanya kueri, *view*, *trigger*) | Ada, lewat *reasoner* (klasifikasi, *instance checking*, *entailment*) |
| Kekayaan semantik | Relasi dan tipe terbatas; makna ada di dokumentasi dan kode aplikasi | Relasi kaya (transitif, inverse, kardinalitas, ekuivalensi) dengan makna formal |
| Skema dan data | Terpisah; skema relatif kaku | Satu model graf; skema dapat dikueri dan diperluas secara fleksibel |
| Identitas dan integrasi | Pengenal lokal dalam satu sistem | IRI global yang dapat ditautkan antarsumber (*Linked Data*) |
| Performa dan skala | Unggul untuk transaksi dan data sangat besar | *Reasoning* lebih mahal tergantung ekspresivitas; kompromi lewat profil OWL (EL, QL, RL) |
| Bahasa | SQL (relasional), model lain untuk NoSQL | OWL/RDFS (model), SPARQL (kueri), SHACL (validasi) |

Contoh peran skema: aturan "setiap Student punya minimal satu enrolledIn" ($Student \sqsubseteq \exists enrolledIn.Course$). Di basis data, baris Student tanpa nilai itu menghasilkan galat. Di OWL, itu bukan galat: *reasoner* menyimpulkan bahwa ada suatu course yang belum disebutkan.

Rincian OWA, CWA, dan No-UNA ada di bagian 9.

---

## 7. Tumpukan Teknologi *Semantic Web* dan Profil OWL

Ontologi modern berdiri di atas tumpukan standar W3C (*Semantic Web Stack*) yang berlapis.

### 7.1 IRI dan *namespace*

IRI adalah pengidentifikasi unik global agar setiap konsep tidak ambigu meskipun namanya sama di domain berbeda (misalnya `stco:StrengthExercise` versus `paco:StrengthExercise`).

### 7.2 RDF (*Resource Description Framework*)

RDF adalah model data graf paling dasar berupa kumpulan tripel $(s, p, o)$ (*subject*, *predicate*, *object*):

$$(s, p, o) \in (\mathbf{I} \cup \mathbf{B}) \times \mathbf{I} \times (\mathbf{I} \cup \mathbf{B} \cup \mathbf{L})$$

dengan $\mathbf{I}$ himpunan IRI, $\mathbf{B}$ himpunan *blank node*, dan $\mathbf{L}$ himpunan literal.

RDF dapat diserialisasikan ke berbagai sintaks yang ekuivalen secara semantik, terutama RDF/XML (`.owl`) untuk kompatibilitas kakas seperti Protégé dan HermiT, serta Turtle (`.ttl`) yang ringkas dan mudah dibaca manusia.

### 7.3 RDFS (*RDF Schema*)

RDFS menambahkan kosakata taksonomi dasar di atas RDF: `rdfs:Class`, `rdfs:subClassOf`, `rdfs:subPropertyOf`, `rdfs:domain`, dan `rdfs:range`.

Kekurangannya: RDFS belum dapat mengekspresikan disjoin, negasi, kardinalitas, syarat cukup (`owl:equivalentClass`), maupun batasan tipe data numerik.

### 7.4 OWL (*Web Ontology Language*)

OWL 1 (2004) membagi bahasa menjadi tiga sub-bahasa berdasarkan kompromi antara ekspresivitas dan keputusan komputasi (*decidability*):

| Sub-bahasa | Karakter |
|---|---|
| OWL Lite | Paling terbatas: hanya hierarki sederhana dan kardinalitas 0 atau 1; tidak mendukung negasi, *union*, atau `hasValue` |
| OWL DL | Ekspresivitas tinggi dengan tetap menjamin *decidability* (penalaran pasti berhenti dan lengkap), tetapi mensyaratkan pemisahan ketat antara kelas, properti, dan individu |
| OWL Full | Ekspresivitas maksimal tanpa pemisahan kelas dan individu (metakelas bebas), tetapi *undecidable*: tidak ada *reasoner* yang dijamin mampu menuntaskan semua inferensi secara lengkap |

OWL 2 (standar W3C terkini) memiliki dua varian utama, OWL 2 DL dan OWL 2 Full, ditambah tiga profil ringan untuk kebutuhan spesifik:

| Varian/profil | Karakter |
|---|---|
| OWL 2 DL | Standar utama rekayasa ontologi ekspresif, berbasis logika $\mathcal{SROIQ}^{(D)}$. Menambahkan rantai properti, kardinalitas terkualifikasi, properti asimetris/irefleksif, dan *facet* tipe data XSD dengan tetap menjaga sifat *decidable*. Pemisahan kelas–properti–individu tetap dibatasi, meski OWL 2 mengizinkan *punning* terbatas |
| OWL 2 EL | Dioptimalkan untuk taksonomi sangat besar (ratusan ribu kelas, misalnya SNOMED CT) dengan waktu polinomial |
| OWL 2 QL | Dioptimalkan untuk menjawab kueri di atas basis data relasional besar (*Ontology-Based Data Access*) |
| OWL 2 RL | Dioptimalkan untuk mesin aturan berbasis tripel RDF (*rule-based reasoning*) |

---

## 8. Landasan Matematis: *Description Logic*

Mengapa OWL 2 DL dapat dinalar otomatis dan terjamin berhenti? Jawabannya ada pada fondasi *description logic* (DL), yaitu keluarga logika yang dapat diterjemahkan ke *first-order logic* (FOL) dengan sifat komputasi yang terkendali.

### 8.1 Semantik model-teoretis

Interpretasi $\mathcal{J}$, model, konsistensi, *satisfiability*, dan *entailment* sudah didefinisikan di bagian 2.3. Bagian ini memperluasnya ke konstruktor kelas yang dipakai OWL 2 DL.

### 8.2 Konstruktor utama pada $\mathcal{SROIQ}^{(D)}$

| Konstruktor | Notasi | Semantik |
|---|---|---|
| Irisan (*conjunction*) | $C \sqcap D$ | $C^{\mathcal{J}} \cap D^{\mathcal{J}}$ |
| Gabungan (*disjunction*) | $C \sqcup D$ | $C^{\mathcal{J}} \cup D^{\mathcal{J}}$ |
| Komplemen (*negation*) | $\neg C$ | $\Delta^{\mathcal{J}} \setminus C^{\mathcal{J}}$ |
| Eksistensial (`someValuesFrom`) | $\exists r.C$ | $\{x \mid \exists y : (x,y) \in r^{\mathcal{J}} \land y \in C^{\mathcal{J}}\}$ |
| Universal (`allValuesFrom`) | $\forall r.C$ | $\{x \mid \forall y : (x,y) \in r^{\mathcal{J}} \Rightarrow y \in C^{\mathcal{J}}\}$ |
| Nominal (`hasValue`) | $\exists r.\{a\}$ | $\{x \mid (x, a^{\mathcal{J}}) \in r^{\mathcal{J}}\}$ |
| Kardinalitas terkualifikasi | $\ge n\,r.C$ dan $\le n\,r.C$ | $\{x \mid \#\{y \mid (x,y) \in r^{\mathcal{J}} \land y \in C^{\mathcal{J}}\} \ge n\}$ (dan $\le n$ untuk yang kedua) |
| Pembatasan tipe data | misalnya $\exists\,\text{defaultRPE}.\text{xsd:float}[\le 7.0]$ | Pembatasan nilai numerik atau rentang literal |

### 8.3 Arti nama $\mathcal{SROIQ}^{(D)}$

| Huruf | Fitur |
|---|---|
| `S` | Logika dasar $\mathcal{ALC}$ ditambah peran transitif (*transitive roles*) |
| `R` | Inklusi peran kompleks (rantai properti, irefleksivitas, asimetri, peran disjoin) |
| `O` | Nominal (`owl:oneOf`, `owl:hasValue`) |
| `I` | Peran invers (`owl:inverseOf`) |
| `Q` | Restriksi kardinalitas terkualifikasi |
| `(D)` | Domain konkret atau tipe data beserta *facet*-nya |

### 8.4 Tugas penalaran standar (*standard reasoning services*)

| Tugas | Pertanyaan yang dijawab | Notasi |
|---|---|---|
| *Consistency checking* | Apakah $\mathcal{K}$ punya minimal satu model (tidak mengandung kontradiksi)? | ada $\mathcal{J}$ dengan $\mathcal{J} \models \mathcal{K}$ |
| *Concept satisfiability* | Apakah kelas $C$ mungkin punya anggota? Kelas *unsatisfiable* menandakan kesalahan definisi TBox | $\mathcal{K} \not\models C \equiv \bot$ |
| *Subsumption* | Apakah $C$ subkelas dari $D$? Dilakukan untuk semua pasangan kelas, hasilnya hierarki kelas terinferensi (klasifikasi) | $\mathcal{K} \models C \sqsubseteq D$ |
| *Instance checking* dan *realization* | Apakah individu $a$ anggota $C$ (*instance checking*)? Kelas paling spesifik apa saja yang dimiliki $a$ (*realization*)? | $\mathcal{K} \models C(a)$ |

---

## 9. Asumsi Fundamental Penalaran: OWA, CWA, dan No-UNA

Kesalahan paling umum saat membangun ontologi adalah menyamakan cara berpikir OWL dengan SQL atau pemrograman konvensional. Ada tiga prinsip krusial yang saling berkaitan.

### 9.1 *Open World Assumption* (OWA): prinsip bawaan OWL/DL

Ketiadaan pernyataan tidak berarti salah, melainkan belum diketahui (*unknown*).

- Dampak praktis: jika individu $x$ tidak tercatat punya relasi `hasInjury`, OWL tidak otomatis menganggap $x$ bebas cedera, karena bisa saja datanya belum dicatat.
- Kuantifikasi universal ($\forall r.C$) tidak mudah terpicu hanya karena individu punya satu nilai $r$ bertipe $C$, sebab mungkin masih ada nilai lain yang belum tercatat. Agar terpicu, harus ditutup secara eksplisit (*closure axiom*).
- Karena itu, kelas terdefinisi di OWL DL umumnya mengandalkan kuantifikasi eksistensial ($\exists r.C$ atau `some`), nilai spesifik (`hasValue`), dan batasan disjoin.

### 9.2 *Closed World Assumption* (CWA): prinsip basis data dan validasi kontrak

Ketiadaan pernyataan dianggap salah. Jika sebuah baris atau tripel tidak ada di graf, hal itu dianggap tidak terjadi atau melanggar syarat kelengkapan.

- Dipakai pada bahasa validasi SHACL, serta pada logika penyaringan aplikasi dan kueri SPARQL (misalnya `FILTER NOT EXISTS`).

### 9.3 *No Unique Name Assumption* (No-UNA): prinsip identitas OWL

Dua IRI berbeda (misalnya `stco:Level_Low` dan `stco:Level_High`) tidak otomatis dianggap sebagai individu berbeda ($a^{\mathcal{J}} \neq b^{\mathcal{J}}$).

- Dampak krusial: jika sebuah properti bersifat fungsional (maksimal satu nilai) dan suatu individu diberi dua nilai berbeda, *reasoner* tidak memicu kontradiksi. Ia justru menyimpulkan bahwa kedua nilai itu merujuk ke entitas yang sama (`owl:sameAs`).
- Pengecualian: jika keduanya sudah dideklarasikan berbeda dengan `owl:AllDifferent` atau `owl:differentFrom`.

### 9.4 Sinergi OWA dan CWA dalam sistem nyata

| Tahap | Teknologi | Asumsi | Peran |
|---|---|---|---|
| Penalaran pengetahuan | OWL 2 DL + SWRL | OWA | Menalar deduksi baru secara fleksibel dan menjaga konsistensi logika domain |
| Kontrak data dan konsumsi aplikasi | SHACL + SPARQL | CWA | Memastikan setiap individu ABox memiliki atribut lengkap yang dibutuhkan sistem hilir (misalnya setiap latihan wajib punya `defaultRPE` dan `requiredFloorAreaSqm`) |

---

## 10. Ekosistem Teknologi Terkait

Sebuah proyek ontologi yang siap dikonsumsi sistem nyata (*consumable*) memadukan beberapa komponen standar berikut.

### 10.1 *DL reasoner*

Mesin inferensi yang membaca TBox, RBox, dan ABox, lalu menjalankan pengecekan konsistensi, klasifikasi kelas terdefinisi, penalaran invers, dan rantai properti. Contoh dan basis algoritmanya:

| *Reasoner* | Basis algoritma |
|---|---|
| HermiT | *Hypertableau* |
| Pellet, FaCT++ | *Tableau* |
| ELK | Berbasis konsekuensi (*consequence-based*), untuk profil OWL 2 EL |

### 10.2 Aturan deduktif: SWRL dan *DL-safe rules*

SWRL (*Semantic Web Rule Language*) melengkapi OWL 2 DL pada kasus yang tidak terjangkau OWL saja. OWL DL terikat pada *tree-model property* agar tetap *decidable*, sehingga tidak dapat mengekspresikan perbandingan nilai antara dua properti berbeda. Contoh anteseden aturan yang tidak terjangkau OWL DL:

```
requiredFloorAreaSqm(?ex, ?req) ^ usableFloorAreaSqm(?env, ?avail) ^ swrlb:lessThanOrEqual(?req, ?avail)
```

OWL DL juga tidak dapat mengekspresikan aturan pola segitiga antartiga kelas berbeda.

Solusinya adalah *DL-safe SWRL*: aturan berbentuk implikasi mirip klausa Horn ($\text{Anteseden} \rightarrow \text{Konsekuen}$) dengan syarat bahwa setiap variabel pada aturan hanya terikat pada individu yang secara eksplisit sudah ada di ABox. Dengan batasan ini sistem tetap *decidable* dan dapat dieksekusi oleh *reasoner* seperti Pellet.

### 10.3 Materialisasi graf (*ontology materialization*)

Proses menyimpan seluruh tripel hasil penurunan *reasoner* dan SWRL ke dalam artefak RDF statis (misalnya `stco-inferred.ttl`).

Keterkaitan ke arsitektur aplikasi: sistem rekomendasi atau aplikasi web tidak perlu menunggu *reasoner* berulang kali saat *runtime*. Aplikasi cukup mengueri graf hasil materialisasi.

### 10.4 SPARQL 1.1 (*SPARQL Protocol and RDF Query Language*)

Bahasa kueri standar untuk mengekstrak data dari graf RDF lewat pencocokan pola graf (*graph pattern matching*: `SELECT`, `CONSTRUCT`, `ASK`, `FILTER`).

Dua peran penting: menguji apakah ontologi mampu menjawab *Competency Questions* (verifikasi terhadap spesifikasi, lihat bagian 11.3), dan menjadi antarmuka baca bagi sistem rekomendasi.

### 10.5 SHACL (*Shapes Constraint Language*)

Standar W3C untuk mendefinisikan *shapes* (aturan validasi tertutup atau CWA) atas graf RDF, seperti wajib ada (`sh:minCount 1`), tipe data (`sh:datatype`), dan rentang nilai (`sh:minInclusive`, `sh:maxInclusive`).

Perbedaan peran dengan OWL: aksioma OWL bertugas menalar fakta baru (inferensi, OWA), sedangkan SHACL bertugas memeriksa kelengkapan dan keabsahan data (validasi bentuk, CWA).

### 10.6 SKOS dan strategi *ontology reuse*

SKOS (*Simple Knowledge Organization System*) dipakai untuk menautkan entitas antarsumber. Saat merujuk ontologi eksternal yang sudah ada, terdapat dua strategi:

| Strategi | Cara kerja | Kelebihan dan risiko |
|---|---|---|
| *Hard reuse* (`owl:imports`) | Mengimpor seluruh ontologi eksternal beserta TBox atau *upper ontology*-nya | Berisiko menimbulkan *ontology bloat*, konflik *upper ontology*, dan *reasoner* lambat |
| *Soft reuse* (adopsi pola + pemetaan SKOS) | Mengadopsi pola konseptual terbaik, lalu menautkan entitas secara semantik dengan `skos:exactMatch`, `skos:closeMatch`, dan `skos:broadMatch` | Tetap interoperabel namun ringan dan fokus |

---

## 11. Metodologi Pengembangan dan Evaluasi Ontologi

Membangun ontologi bukan sekadar membuat diagram kelas. Ia adalah proses rekayasa sistematis yang mencakup pengembangan serta verifikasi dan validasi.

### 11.1 *Ontology Development 101* (OD101, Noy dan McGuinness, 2001)

| Langkah | Kegiatan |
|---|---|
| 1 | Menentukan domain, ruang lingkup (*scope*), pengguna, dan daftar *Competency Questions* (CQ), yaitu pertanyaan yang wajib dapat dijawab ontologi |
| 2 | Mempertimbangkan penggunaan kembali (*reuse*) ontologi yang sudah ada |
| 3 | Mengenumerasi istilah penting (*pre-glossary*, kamus konsep) |
| 4 | Mendefinisikan kelas dan hierarki kelas (*top-down*, *bottom-up*, atau *hybrid*) |
| 5 | Mendefinisikan properti (objek, tipe data, anotasi) dan mengaitkannya ke kelas |
| 6 | Mendefinisikan faset (*facets*): kardinalitas, tipe nilai, domain, range, karakteristik properti, serta kelas terdefinisi |
| 7 | Membuat individu (instans ABox) dan mengisi asersi properti |

### 11.2 Spesifikasi kebutuhan: ORSD

ORSD (*Ontology Requirements Specification Document*) adalah dokumen kontrak awal (misalnya mengacu pada templat LOT, *Linked Open Terms*). Isinya: tujuan, cakupan, pengguna akhir, kebutuhan fungsional dan non-fungsional, serta CQ, semuanya sebelum pengodean ontologi dilakukan.

ORSD dan CQ menjadi acuan evaluasi. CQ sebaiknya *testable*: tiap CQ punya bentuk kueri SPARQL dan jawaban yang diharapkan (*expected answer*).

### 11.3 Dua pilar evaluasi

Verifikasi (*building the ontology right*) menjawab apakah ontologi dibangun dengan benar terhadap spesifikasinya, yaitu kebenaran struktural, logis, dan pemenuhan kebutuhan:

- Uji konsistensi global dan nol kelas *unsatisfiable* menggunakan *reasoner* (HermiT atau Pellet).
- *Negative consistency tests*: menyuntikkan pelanggaran disjoin, fungsionalitas, atau faset secara sengaja untuk membuktikan aksioma benar-benar bekerja (*non-vacuous consistency*).
- Audit kualitas struktural berbasis taksonomi *pitfall* OOPS! (*OntOlogy Pitfall Scanner!*), misalnya elemen tak terhubung (`P04`), anotasi hilang (`P08`), domain/range kosong (`P11`), ketidakkonsistenan penamaan (`P22`), dan ekstensi berkas pada URI (`P36`).
- Menjalankan seluruh CQ sebagai kueri SPARQL 1.1 terhadap graf terinferensi, lalu membandingkan hasilnya dengan jawaban yang diharapkan (yang bersumber dari kebenaran domain).
- Menjalankan validasi SHACL untuk memastikan graf memenuhi kontrak integritas data sistem hilir.

Validasi (*building the right ontology*) menjawab apakah ini ontologi yang tepat untuk kebutuhan dan domain nyata. Ia melibatkan pihak atau data di luar tim pembangun:

- Tinjauan pakar domain.
- Perbandingan dengan korpus atau *gold standard*.
- Evaluasi berbasis tugas atau aplikasi.
- Evaluasi pengguna.
- Evaluasi non-fungsional di lingkungan nyata.

Catatan klasifikasi: dokumen ini menempatkan pengujian CQ dan SHACL pada verifikasi, karena CQ adalah bagian dari spesifikasi, mengikuti outline evaluasi ontologi yang disusun terpisah. Sebagian literatur menempatkan pengujian CQ pada validasi karena ia menguji kesesuaian dengan kebutuhan. Yang terpenting, pilih satu pengelompokan dan pakai secara konsisten.

---

## 12. Ontologis (*Ontologist*)

Ontologis adalah orang yang merancang, membangun, mengevaluasi, dan memelihara ontologi. Sinonimnya: *ontology engineer* dan *knowledge engineer*.

Catatan istilah: dalam bahasa Indonesia, "ontologis" juga berarti kata sifat ("bersifat ontologi" atau "bersifat filosofis"). Untuk menghindari ambiguitas, tulis "ontologis (*ontologist*)" pada kemunculan pertama.

| Aspek | Rincian |
|---|---|
| Peran dan tugas | Menggali kebutuhan dan menyusun ORSD serta CQ bersama pakar domain; memodelkan konsep, relasi, dan aksioma; memilih bahasa, *upper ontology*, dan ontologi yang dapat dipakai ulang; mengevaluasi (verifikasi dan validasi) serta memelihara ontologi |
| Keahlian | Logika (*description logic*) dan bahasa OWL, RDF, SPARQL, SHACL; pemodelan konseptual dan dasar filosofis (OntoClean, *upper ontology*); pemahaman domain dan komunikasi dengan pakar domain |
| Kakas | Protégé, ROBOT, *reasoner* |

---

## 13. Peta Keterkaitan Utuh (*End-to-End Conceptual Map*)

Seluruh konsep di atas terhubung dalam satu alur rekayasa pengetahuan yang saling menopang.

1. Kebutuhan menjadi kosakata (ORSD dan OD101). Kebutuhan domain dan CQ diterjemahkan lewat OD101 dan *soft reuse* (SKOS) menjadi skema formal TBox + RBox serta fakta ABox.
2. Skema menjadi logika formal (RDF/RDFS, OWL 2 DL, lalu $\mathcal{SROIQ}^{(D)}$). Seluruh entitas direpresentasikan sebagai graf tripel RDF dan diformalkan dalam OWL 2 DL dengan pemisahan kelas–properti–individu, dilengkapi kelas terdefinisi, rantai properti, *facet* tipe data, `AllDisjoint`, serta `AllDifferent` (mengatasi No-UNA).
3. Keterbatasan ekspresi diatasi dengan aturan (OWL 2 DL + DL-safe SWRL). Relasi yang memerlukan perbandingan antarproperti numerik atau pola segitiga multientitas ditangani aturan *DL-safe* SWRL agar penalaran tetap *decidable*.
4. Penalaran terbuka menjadi materialisasi (OWA + *reasoner*). *Reasoner* (HermiT untuk inti OWL 2 DL, Pellet untuk OWL 2 DL + SWRL) memeriksa konsistensi dan mematerialisasikan seluruh fakta deduktif ke dalam graf akhir.
5. Jaminan kualitas dan konsumsi (CWA + SHACL + SPARQL). Graf hasil materialisasi divalidasi kelengkapan datanya dengan SHACL (CWA) dan pemenuhan CQ-nya dengan SPARQL 1.1, lalu siap dikonsumsi aplikasi atau sistem rekomendasi pada tahap berikutnya.