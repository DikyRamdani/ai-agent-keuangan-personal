# AI Agent Keuangan Personal

Asisten pencatat keuangan personal berbasis Python yang memanfaatkan AI untuk mencatat dan membaca data pemasukan serta pengeluaran secara interaktif melalui terminal, lengkap dengan dukungan fitur suara.

## Fitur Utama
- **Pencatatan Otomatis & Sadar Tanggal:** Mencatat transaksi pemasukan dan pengeluaran (termasuk *multi-item* dan tanggal mundur seperti `kemarin` atau `YYYY-MM-DD`) ke dalam file teks (`pemasukan.txt` dan `pengeluaran.txt`).
- **Pemrosesan Teks & AI:** Membersihkan dan memahami input bahasa alami pengguna untuk dikategorikan ke dalam catatan keuangan melalui modul `pembersih_teks.py` dan `logika_keuangan.py`.
- **Dukungan Suara Multi-Provider:** Modul audio (`suara.py`) menggunakan prioritas **ElevenLabs → gTTS → pyttsx3** (*fallback* offline/lokal).
- **Pengujian Terisolasi:** Dilengkapi `tes_rekap.py` yang menguji logika pencatatan dan rekap menggunakan direktori sementara agar tidak menyentuh data keuangan asli.

## Struktur Proyek
```text
ai-agent-keuangan-personal/
├── main.py              # Program utama untuk menjalankan AI Agent
├── logika_keuangan.py   # Parsing transaksi, normalisasi tanggal, pencatatan, dan rekap
├── pembersih_teks.py    # Modul pemrosesan dan pembersihan teks input
├── suara.py             # Modul input/output suara (ElevenLabs → gTTS → pyttsx3)
├── tes_rekap.py         # Pengujian terisolasi logika keuangan & tanggal
├── note.txt             # Catatan tambahan proyek
├── requirement.txt      # Daftar library Python yang dibutuhkan
└── .gitignore           # Daftar file/folder yang diabaikan Git


## Persiapan & Instalasi

### 1. Clone Repository
Unduh proyek ini ke komputer lokalmu:
```bash
git clone [https://github.com/DikyRamdani/ai-agent-keuangan-personal.git](https://github.com/DikyRamdani/ai-agent-keuangan-personal.git)
cd ai-agent-keuangan-personal
```

### 2. Buat & Aktifkan Virtual Environment
**Di Windows (CMD / Git Bash):**
```bash
python -m venv .venv
source .venv/Scripts/activate
```

**Di Linux / macOS / Termux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instal Library yang Dibutuhkan
Instal seluruh library yang diperlukan secara otomatis dari file `requirements.txt`:
```bash
pip install -r requirements.txt
```


### 4. Konfigurasi API Key
Pastikan API Key sudah diatur sebagai *environment variable* sebelum menjalankan program agar tetap aman:

**Di Windows (CMD):**
```cmd
set GEMINI_API_KEY=masukkan_api_key_kamu_disini
```

**Di Git Bash / Linux / Termux:**
```bash
export GEMINI_API_KEY="masukkan_api_key_kamu_disini"
```

## Cara Menjalankan Program
Setelah virtual environment aktif dan API Key terpasang, jalankan program utama:

Uji Logika Terlebih Dahulu (Opsional)
```bash
python tes_rekap.py
```
jalankan program utama
```bash
python main.py
```
