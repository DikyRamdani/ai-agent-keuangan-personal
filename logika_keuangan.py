from collections import defaultdict
from datetime import datetime, timedelta
import os
from pathlib import Path
import re

from google import genai
from google.genai import types

from suara import _atur_sakelar_suara

BASE_DIR = Path(__file__).resolve().parent

KANDIDAT_MODEL = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash",
]


def _path_file(nama_file: str) -> Path:
    """Mengembalikan path absolut file di folder yang sama dengan modul ini."""
    return BASE_DIR / nama_file


def format_rupiah(angka: int) -> str:
    """Mengubah angka menjadi format Rupiah dengan titik, misal: Rp15.000."""
    nilai = abs(int(angka))
    teks_angka = str(nilai)
    bagian = []
    while len(teks_angka) > 3:
        bagian.append(teks_angka[-3:])
        teks_angka = teks_angka[:-3]
    bagian.append(teks_angka)
    bagian.reverse()
    return "Rp" + ".".join(bagian)


def parse_nominal_rupiah(teks_nominal: str) -> int | None:
    # Mengubah teks nominal seperti '15000', '15.000', '15rb', atau '1,5jt'.
    bersih = teks_nominal.strip().lower().replace("rp", "").replace(" ", "")
    if not bersih:
        return None

    pengali = 1
    if bersih.endswith(("rb", "ribu", "k")):
        pengali = 1_000
        bersih = re.sub(r"(ribu|rb|k)$", "", bersih)
    elif bersih.endswith(("jt", "juta", "m")):
        pengali = 1_000_000
        bersih = re.sub(r"(juta|jt|m)$", "", bersih)

    if re.fullmatch(r"\d{1,3}(\.\d{3})+", bersih):
        bersih = bersih.replace(".", "")
    elif re.fullmatch(r"\d+,\d+", bersih):
        bersih = bersih.replace(",", ".")
    else:
        bersih = bersih.replace(",", "").replace(".", "")

    try:
        nilai = float(bersih) * pengali
        if nilai <= 0:
            return None
        return int(round(nilai))
    except ValueError:
        return None


def _normalisasi_tanggal_transaksi(tanggal: str | None = None) -> str:
    """Mengembalikan tanggal YYYY-MM-DD; default ke tanggal hari ini."""
    if not tanggal:
        return datetime.now().strftime("%Y-%m-%d")

    teks = tanggal.strip().lower()
    if teks == "kemarin":
        return (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    if teks == "hari ini":
        return datetime.now().strftime("%Y-%m-%d")

    try:
        return datetime.strptime(teks, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        return datetime.now().strftime("%Y-%m-%d")


def _simpan_transaksi(
    nama_file: str,
    keterangan: str,
    nominal: int,
    tanggal: str | None = None
) -> str:
    # Menyimpan baris transaksi berformat tanggal ke file teks yang dipilih.
    tanggal_pakai = _normalisasi_tanggal_transaksi(tanggal)
    nilai_bersih = abs(int(nominal))
    baris = (
        f"- [{tanggal_pakai}] {keterangan.strip()}: "
        f"{format_rupiah(nilai_bersih)}\n"
    )

    target_path = _path_file(nama_file)
    with open(target_path, "a", encoding="utf-8") as file:
        file.write(baris)

    print(f"\n[TERSIMPAN KE {target_path.name.upper()}]: {baris.strip()}")
    return (
        f"Tercatat {keterangan.strip()} sebesar "
        f"{format_rupiah(nilai_bersih)} ({tanggal_pakai})."
    )


def catat_pemasukan(
    sumber: str, nominal: int, tanggal: str | None = None
) -> str:
    """Mencatat pemasukan ke pemasukan.txt."""
    return _simpan_transaksi("pemasukan.txt", sumber, nominal, tanggal)


def catat_pengeluaran(
    item: str, nominal: int, tanggal: str | None = None
) -> str:
    """Mencatat pengeluaran ke pengeluaran.txt."""
    return _simpan_transaksi("pengeluaran.txt", item, nominal, tanggal)


def _total_per_bulan(nama_file: str, target_bulan: str) -> int:
    """Menjumlahkan nominal pada file untuk bulan berformat YYYY-MM."""
    target_path = _path_file(nama_file)
    if not target_path.exists():
        return 0

    total = 0
    with open(target_path, "r", encoding="utf-8") as file:
        for baris in file:
            baris = baris.strip()
            if not baris:
                continue
            cocok_tgl = re.search(r"\[(\d{4}-\d{2})-\d{2}\]", baris)
            if not cocok_tgl or cocok_tgl.group(1) != target_bulan:
                continue

            cocok_rp = re.search(r"Rp\s*([\d.]+)", baris)
            if cocok_rp:
                angka_str = cocok_rp.group(1).replace(".", "")
                if angka_str.isdigit():
                    total += int(angka_str)
    return total


def ringkasan_bulanan(bulan_yyyy_mm: str | None = None) -> str:
    """Menghitung pemasukan, pengeluaran, dan sisa pemasukan dalam 1 bulan."""
    target_bulan = bulan_yyyy_mm or datetime.now().strftime("%Y-%m")
    total_masuk = _total_per_bulan("pemasukan.txt", target_bulan)
    total_keluar = _total_per_bulan("pengeluaran.txt", target_bulan)
    sisa = total_masuk - total_keluar

    if sisa >= 0:
        label_sisa = "Sisa pemasukan"
    else:
        label_sisa = "Defisit (pengeluaran melebihi pemasukan)"

    return (
        f"Rekap Bulan {target_bulan}: \n"
        f"- Total Pemasukan: {format_rupiah(total_masuk)}\n"
        f"- Total Pengeluaran: {format_rupiah(total_keluar)}\n"
        f"- {label_sisa}: {format_rupiah(abs(sisa))}"
    )


def baca_pengeluaran() -> str:
    """Membaca seluruh isi file pengeluaran.txt."""
    target_path = _path_file("pengeluaran.txt")
    if not target_path.exists():
        return "Belum ada catatan pengeluaran sama sekali."
    with open(target_path, "r", encoding="utf-8") as file:
        isi = file.read().strip()
    return isi if isi else "File pengeluaran.txt masih kosong."


def _normalisasi_item(teks_item: str) -> str:
    """Menyamakan kapitalisasi dan spasi berlebih pada nama item."""
    return " ".join(teks_item.strip().lower().split())


def _parse_baris_pengeluaran(baris: str) -> tuple[str, str, int] | None:
    """Mengambil (tanggal, item, nominal) dari baris catatan pengeluaran."""
    cocok = re.match(
        r"^-\s*\[(\d{4}-\d{2}-\d{2})\]\s*(.+?):\s*Rp\s*([\d.]+)$",
        baris.strip(),
    )
    if not cocok:
        return None
    tanggal_str, item_asli, rp_str = cocok.groups()
    nominal = int(rp_str.replace(".", ""))
    return tanggal_str, item_asli.strip(), nominal


def _kumpulkan_statistik_item(
    baris_list: list[str],
    bulan_yyyy_mm: str | None,
    kata_kunci: str | None,
) -> dict[str, dict[str, int | str]]:
    """Menghitung frekuensi dan total Rupiah per item sesuai filter."""
    stat_item: dict[str, dict[str, int | str]] = defaultdict(
        lambda: {"label": "", "jumlah": 0, "total": 0}
    )
    filter_kunci = kata_kunci.strip().lower() if kata_kunci else None

    for baris in baris_list:
        parsed = _parse_baris_pengeluaran(baris)
        if not parsed:
            continue

        tanggal_str, item_asli, nominal = parsed
        if bulan_yyyy_mm and not tanggal_str.startswith(bulan_yyyy_mm):
            continue

        kunci = _normalisasi_item(item_asli)
        if filter_kunci and filter_kunci not in kunci:
            continue

        data = stat_item[kunci]
        if not data["label"]:
            data["label"] = item_asli
        data["jumlah"] = int(data["jumlah"]) + 1
        data["total"] = int(data["total"]) + nominal

    return stat_item


def _format_rekap_item(
    hasil: list[dict[str, int | str]],
    bulan_yyyy_mm: str | None,
    kata_kunci: str | None,
) -> str:
    """Membentuk teks ringkasan daftar item pengeluaran."""
    judul = "Rekap Item Pengeluaran"
    if bulan_yyyy_mm:
        judul += f" ({bulan_yyyy_mm})"
    if kata_kunci:
        judul += f" [filter: {kata_kunci.strip()}]"

    baris_output = [f"{judul}: "]
    for idx, data in enumerate(hasil, start=1):
        baris_output.append(
            f"{idx}. {data['label']} — {data['jumlah']}x dibeli "
            f"(Total: {format_rupiah(int(data['total']))})"
        )
    return "\n".join(baris_output)


def rekap_item_pengeluaran(
    bulan_yyyy_mm: str | None = None,
    kata_kunci: str | None = None,
    min_frekuensi: int = 1,
    urut_berdasarkan: str = "frekuensi",
) -> str:
    # Merekap frekuensi dan total pengeluaran per item dari pengeluaran.txt.
    target_path = _path_file("pengeluaran.txt")
    if not target_path.exists():
        return "Belum ada catatan pengeluaran untuk direkap."

    with open(target_path, "r", encoding="utf-8") as file:
        baris_list = file.readlines()

    stat_item = _kumpulkan_statistik_item(
        baris_list, bulan_yyyy_mm, kata_kunci
    )
    batas_freq = max(1, min_frekuensi)
    hasil = [d for d in stat_item.values() if int(d["jumlah"]) >= batas_freq]

    if not hasil:
        return "Tidak ada item pengeluaran yang cocok dengan filter tersebut."

    kunci_urut = "total" if urut_berdasarkan == "total" else "jumlah"
    kunci_kedua = "jumlah" if kunci_urut == "total" else "total"
    hasil.sort(
        key=lambda d: (int(d[kunci_urut]), int(d[kunci_kedua])),
        reverse=True,
    )
    return _format_rekap_item(hasil, bulan_yyyy_mm, kata_kunci)


def _parse_keterangan_dan_nominal(
    teks_setelah_awalan: str,
) -> tuple[str, int] | None:
    """Memisahkan keterangan dan nominal di bagian akhir kalimat."""
    bagian = teks_setelah_awalan.strip().rsplit(" ", 1)
    if len(bagian) != 2:
        return None
    keterangan, teks_nominal = bagian[0].strip(), bagian[1].strip()
    nominal = parse_nominal_rupiah(teks_nominal)
    if keterangan and nominal is not None:
        return keterangan, nominal
    return None


def _ekstrak_tanggal_dan_sisa(teks: str) -> tuple[str | None, str]:
    # Mengambil petunjuk tanggal
    # ('kemarin', 'hari ini', atau YYYY-MM-DD) dan sisa teks.
    bersih = teks.strip()

    cocok_awal = re.match(
        r"^(kemarin|hari ini|\d{4}-\d{2}-\d{2})\b[\s,:-]*(.*)$",
        bersih,
        flags=re.IGNORECASE,
    )
    if cocok_awal:
        return cocok_awal.group(1).lower(), cocok_awal.group(2).strip()

    return None, bersih


def _proses_multi_item(
    teks_setelah_awalan: str,
    fungsi_catat,
    tanggal: str | None = None,
) -> str:
    # Memproses satu atau beberapa transaksi yang dipisah koma atau titik koma.
    potongan_item = re.split(r"[,;]", teks_setelah_awalan)
    hasil_sukses = []
    item_gagal = []

    for potongan in potongan_item:
        teks_item = potongan.strip()
        if not teks_item:
            continue
        parsed = _parse_keterangan_dan_nominal(teks_item)
        if parsed:
            hasil_sukses.append(
                fungsi_catat(parsed[0], parsed[1], tanggal=tanggal)
            )
        else:
            item_gagal.append(teks_item)

    if not hasil_sukses:
        return (
            "Format belum sesuai. Contoh: beli kopi 15rb, roti 12.000 "
            "atau masuk gaji 3jt, bonus 500rb"
        )

    ringkasan = "\n".join(f"- {baris}" for baris in hasil_sukses)
    if item_gagal:
        ringkasan += "\n(Bagian tidak terbaca: " + ", ".join(item_gagal) + ")"
    return ringkasan


def _ambil_bulan_dari_teks(teks: str) -> str | None:
    """Mengambil format bulan YYYY-MM jika ada pada perintah rekap/sisa."""
    bagian = teks.strip().split()
    if len(bagian) == 2 and re.match(r"^\d{4}-\d{2}$", bagian[1]):
        return bagian[1]
    return None


def tangani_perintah_lokal(teks_user: str) -> str | None:
    """Menangani perintah pencatatan & rekap cepat dengan format baku."""
    teks_bersih = teks_user.strip()
    teks_lower = teks_bersih.lower()

    respon_suara = _atur_sakelar_suara(teks_lower)
    if respon_suara is not None:
        return respon_suara

    if teks_lower.startswith(("sisa", "rekap")):
        return ringkasan_bulanan(_ambil_bulan_dari_teks(teks_bersih))

    if teks_lower.startswith(("sering", "item")):
        bagian = teks_bersih.split(maxsplit=1)
        parameter = bagian[1].strip() if len(bagian) == 2 else ""
        bulan = None
        kata_kunci = None

        if re.match(r"^\d{4}-\d{2}$", parameter):
            bulan = parameter
        elif parameter:
            kata_kunci = parameter

        return rekap_item_pengeluaran(
            bulan_yyyy_mm=bulan,
            kata_kunci=kata_kunci,
        )

    tanggal_awal, sisa_awal = _ekstrak_tanggal_dan_sisa(teks_bersih)
    sisa_awal_lower = sisa_awal.lower()

    aturan_awalan = (
        (("masuk ", "pemasukan "), catat_pemasukan),
        (("beli ", "catat "), catat_pengeluaran),
    )

    for daftar_awalan, fungsi_catat in aturan_awalan:
        for awalan in daftar_awalan:
            if teks_lower.startswith(awalan):
                sisa_teks = teks_user[len(awalan):]
                tanggal_item, sisa_item = _ekstrak_tanggal_dan_sisa(sisa_teks)
                tanggal_pakai = tanggal_item or tanggal_awal
                return _proses_multi_item(
                    sisa_item, fungsi_catat, tanggal=tanggal_pakai
                )

            if tanggal_awal and sisa_awal_lower.startswith(awalan):
                sisa_item = sisa_awal[len(awalan):]
                return _proses_multi_item(
                    sisa_item, fungsi_catat, tanggal=tanggal_awal
                )

    return None


def buat_klien_dan_config(
) -> tuple[genai.Client, types.GenerateContentConfig]:
    """Menyiapkan klien Gemini dan konfigurasi tool asisten keuangan."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY belum diatur. "
            "Contoh di CMD: set GEMINI_API_KEY=api_key_anda"
        )

    tanggal_hari_ini = datetime.now().strftime("%Y-%m-%d")
    instruksi = (
        "Nama Anda adalah <Monalisa>, asisten keuangan pribadi yang ringkas "
        f"dan akurat. Tanggal hari ini adalah {tanggal_hari_ini}. "
        "Panggil pengguna dengan sebutan '<Mas>'. "
        "Jika mencatat pengeluaran, "
        "panggil catat_pengeluaran(item, nominal, tanggal) "
        "dengan nominal bilangan bulat Rupiah (contoh: 15rb -> 15000). "
        "Jika mencatat pemasukan, "
        "panggil catat_pemasukan(sumber, nominal, tanggal). "
        "Untuk parameter tanggal: gunakan 'kemarin',"
        " jika pengguna menyebut kemarin, "
        "atau format 'YYYY-MM-DD' jika menyebut tanggal spesifik; "
        "jika tidak disebut, kosongkan/None. "
        # ... sisa instruksi tool Anda ...
    )
    client = genai.Client(api_key=api_key)
    config = types.GenerateContentConfig(
        system_instruction=instruksi,
        tools=[
            catat_pemasukan,
            catat_pengeluaran,
            ringkasan_bulanan,
            baca_pengeluaran,
            rekap_item_pengeluaran,
        ],
        temperature=0.1,
    )
    return client, config


def kirim_pesan_dengan_fallback(
    client: genai.Client,
    config: types.GenerateContentConfig,
    chat,
    teks_user: str,
    indeks_model: int,
) -> tuple[str, object, int]:
    """Mengirim pesan ke chat dan beralih model jika mendapat error 404."""
    try:
        respon = chat.send_message(teks_user)
        teks_balasan = respon.text or "(Selesai diproses tanpa balasan teks.)"
        return teks_balasan, chat, indeks_model
    except Exception as exc:
        pesan_error = str(exc)
        if "404" in pesan_error and indeks_model + 1 < len(KANDIDAT_MODEL):
            indeks_baru = indeks_model + 1
            model_baru = KANDIDAT_MODEL[indeks_baru]
            chat_baru = client.chats.create(model=model_baru, config=config)
            return (
                f"Kendala 404 pada model sebelumnya. Beralih ke {model_baru} "
                "silakan ulangi pesan Anda.",
                chat_baru,
                indeks_baru,
            )
        return f"Terjadi kendala: {pesan_error}", chat, indeks_model
