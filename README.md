# CASTO Tahap 2 — paket ontologi v1.1, verifikasi, dan sistem rekomendasi

| Folder          | Isi                                                                                                                                                      |
| --------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ontology/`     | Repositori Tahap 1 dengan patch v1.1 (lihat `ontology/CHANGELOG.md`). Berkas yang dikumpulkan: `ontology/src/ontology/artifacts/stco.owl`.               |
| `verification/` | Suite verifikasi independen Tugas A (`run_all_checks.sh`), log hasil `results/v1.0` dan `results/v1.1`, berkas uji negatif untuk Protégé (`negatives/`). |
| `recommender/`  | Sistem rekomendasi (FastAPI + rdflib + web). Jalankan `./run.sh` atau `.\run.ps1`.                                                                       |

## Mulai cepat

```bash
cd recommender
./run.sh --test        # buat venv, pasang dependensi, jalankan 106 uji, lalu buka http://127.0.0.1:8000
```

Windows: `cd recommender; .\run.ps1 -Test`.

## Verifikasi ontologi (butuh Java 11–21)

```bash
pip install rdflib "owlready2==0.47" pyshacl
cd verification && ./run_all_checks.sh ../ontology results/v1.1 --v11
```

Pipeline penuh (bangun ulang ontologi, Pellet, verifikasi repo, uji golden Tahap 2):
`bash recommender/scripts/regenerate_and_test.sh` dari folder ini.
