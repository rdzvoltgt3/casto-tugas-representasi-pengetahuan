# Changelog

## 1.1.0 (2026-12-12) — patch minimal hasil verifikasi independen

Semua baris yang berubah ditandai `[PATCH v1.1]` di kode. Hierarki kelas dan ABox tidak berubah kecuali tipe `Equip_PlyometricBox`.

- **Profil OWL 2 DL**: deklarasi 9 properti anotasi eksternal (SKOS, schema.org, Dublin Core); v1.0 punya 941 pelanggaran profil menurut OWL API.
- **RDF/XML valid**: `stco-inferred.owl` v1.0 memakai `rdf:nodeID` numerik (bukan NCName); blank node kini diberi label `b<n>`. `stco-with-rules.owl` kini memuat `owl:versionIRI`.
- **Pemetaan eksternal**: nilai SKOS menjadi IRI; 14 kode NCIt otot dikoreksi (diverifikasi pada mirror NCIt); 8 IRI OPE fiktif diganti IRI yang ada di OPE.owl; 15 IRI LiFT (tanpa namespace resmi) diganti `dcterms:source`; predikat `broadMatch`/`narrowMatch`/`relatedMatch` untuk pemetaan yang tidak setara.
- **Aturan** (23 klausa): R6c (plafon), R6d (kebisingan), R8b (RPE saat puasa kering); ambang R10d > 1,5 jam (sebelumnya > 3 jam; rentang 1,5–3 jam tak tertangani).
- **SHACL**: target `ExerciseType` (bukan kelas terdefinisi), `hasIntendedOutcome` wajib, `prescribedRepsMin <= prescribedRepsMax`.
- **is-a**: `Equip_PlyometricBox` bukan lagi `BarbellSystemEquipment`.
- **CQ**: CQ-06 dan CQ-07 ditandai sebagai CQ celah (12 total); `cq18.rq` membaca semua predikat pemetaan SKOS.
- `owlready2` dipin ke 0.47.
