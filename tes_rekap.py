from datetime import datetime, timedelta
from pathlib import Path
import tempfile

import logika_keuangan as lk


def jalankan_tes() -> None:
    """Menguji tanggal transaksi dan rekap bulanan di folder sementara."""
    with tempfile.TemporaryDirectory() as folder_tmp:
        path_tmp = Path(folder_tmp)
        base_dir_asli = lk.BASE_DIR
        lk.BASE_DIR = path_tmp

        try:
            kemarin = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            bulan_ini = datetime.now().strftime("%Y-%m")

            print(lk.tangani_perintah_lokal("masuk gaji 3jt"))
            print(lk.tangani_perintah_lokal("beli kemarin kopi 15rb"))
            print(lk.tangani_perintah_lokal(
                "beli 2026-12-20 nasi goreng 25.000"))

            print("\n--- CEK RINGKASAN ---")
            print(lk.ringkasan_bulanan(bulan_ini))

            print("\n--- CEK REKAP ITEM ---")
            print(lk.rekap_item_pengeluaran(bulan_yyyy_mm=bulan_ini))

            isi_keluar = (
                path_tmp / "pengeluaran.txt").read_text(encoding="utf-8")
            assert (
                f"[{kemarin}] kopi: Rp15.000" in isi_keluar
            ), "Tanggal kemarin gagal tercatat"
            assert (
                "[2026-12-20] nasi goreng: Rp25.000" in isi_keluar
            ), "Tanggal eksplisit gagal tercatat"
            print("\n[OK] Semua assertion lolos tanpa menyentuh file asli.")
        finally:
            lk.BASE_DIR = base_dir_asli


if __name__ == "__main__":
    jalankan_tes()
