# AI Agent Keuangan Personal

Asisten pencatat keuangan personal berbasis Python yang memanfaatkan AI untuk mencatat dan membaca data pemasukan serta pengeluaran secara interaktif melalui terminal, lengkap dengan dukungan fitur suara.

## Fitur Utama
* **Pencatatan Otomatis:** Mencatat transaksi pemasukan dan pengeluaran ke dalam file teks (`pemasukan.txt` dan `pengeluaran.txt`).
* **Pemrosesan Teks & AI:** Membersihkan dan memahami input bahasa alami pengguna untuk dikategorikan ke dalam catatan keuangan.
* **Dukungan Suara:** Dilengkapi modul audio (`suara.py`) untuk interaksi berbasis suara.

## Struktur Proyek
```text
ai-agent-keuangan-personal/
├── main.py              # Program utama untuk menjalankan AI Agent
├── pembersih_teks.py    # Modul pemrosesan dan pembersihan teks input
├── suara.py             # Modul fitur input/output suara
├── pemasukan.txt        # Penyimpanan data transaksi pemasukan
├── pengeluaran.txt      # Penyimpanan data transaksi pengeluaran
└── .gitignore           # Daftar file/folder yang diabaikan Git
```

## Persiapan & Instalasi

### 1. Clone Repository
Unduh proyek ini ke komputer lokalmu:
```bash
git clone https://github.com
cd ai-agent-keuangan-personal
```

### 2. Buat & Aktifkan Virtual Environment
**Di Windows (CMD / Git Bash):**
```bash
python -m venv venv
source venv/Scripts/activate
```

**Di Linux / macOS / Termux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instal Library yang Dibutuhkan
Instal library yang digunakan pada proyek ini (misalnya `google-genai` serta library audio yang dipakai di `suara.py`):
```bash
pip install google-genai
```
*(Catatan: Jika sudah membuat file `requirements.txt`, cukup jalankan `pip install -r requirements.txt`).*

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
```bash
python main.py
```
