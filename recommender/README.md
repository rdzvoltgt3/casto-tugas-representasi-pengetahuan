# CASTO Recommender (Tahap 2)

Sistem rekomendasi latihan kekuatan berbasis ontologi CASTO/STCO v1.1. Engine dan chatbot sepenuhnya berbasis aturan:
mesin aturan ontologi (R1–R14 + kebijakan P1–P7) dan parser bahasa Indonesia berbasis pola. Tidak memakai LLM.

## Menjalankan

- Jika tidak bisa run, mulai dengan ini 'Set-ExecutionPolicy -Scope Process Bypass'
- Linux/macOS: `./run.sh` (tambah `--test` untuk menjalankan uji dulu)
- Windows PowerShell: `.\run.ps1` (tambah `-Test`)
- Docker (opsional, dari folder induk): `docker build -f recommender/Dockerfile -t casto . && docker run -p 8000:8000 casto`

Buka `http://127.0.0.1:8000`.

## Konfigurasi (`.env`, lihat `.env.example`)

| Variabel             | Bawaan                              | Arti                                             |
| -------------------- | ----------------------------------- | ------------------------------------------------ |
| `MAGRIB_TIME`        | `18:00`                             | Waktu Magrib bawaan (pengguna dapat mengubahnya) |
| `RATE_LIMIT_PER_MIN` | `60`                                | Batas permintaan per IP per menit                |
| `STCO_KB_PATH`       | `../ontology/.../stco-inferred.ttl` | Graf termaterialisasi Pellet                     |

## API

- `POST /api/recommend` — profil terstruktur (lihat `UserInput` di `app/service.py`) → rekomendasi lengkap.
- `POST /api/chat` — `{session_id?, message}` → balasan, balasan cepat, slot, hasil.
- `GET /api/meta` — kosakata ontologi untuk formulir. `GET /api/health` — status.

## Uji

`python -m pytest -q tests` — 106 uji: golden terhadap keluaran Pellet, korpus 76 ucapan Indonesia, alur percakapan, dan API.

## Batasan

Angka resep dan ambang puasa adalah parameter yang perlu divalidasi instruktur kebugaran; bukan nasihat medis.
Sesi dan pembatas laju disimpan di memori satu proses.
