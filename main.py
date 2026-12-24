import time

from logika_keuangan import (
    KANDIDAT_MODEL,
    buat_klien_dan_config,
    kirim_pesan_dengan_fallback,
    tangani_perintah_lokal,
)
from suara import dengarkan_perintah_suara, ucapkan_teks

KATA_KUNCI_SUARA = {"dengar", "mic", "bicara"}
KATA_KUNCI_KELUAR = {"keluar", "exit", "quit"}


def _siapkan_sesi_chat():
    """Menyiapkan klien AI, konfigurasi, dan sesi chat awal."""
    client, config = buat_klien_dan_config()
    indeks_model = 0
    chat = client.chats.create(
        model=KANDIDAT_MODEL[indeks_model], config=config
    )
    print(
        f"\n=== AI AGENT ASISTEN KEUANGAN ===\n"
        f"=== ({KANDIDAT_MODEL[indeks_model]}) ==="
    )
    print("=== Ketik 'keluar' untuk berhenti. ===\n")
    return client, config, chat, indeks_model


def _ambil_input_pengguna() -> tuple[str | None, bool]:
    """Mengambil input teks dari terminal atau hasil pengenalan suara."""
    teks_user = input("Kamu: ").strip()
    if not teks_user:
        return "", False

    if teks_user.lower() not in KATA_KUNCI_SUARA:
        return teks_user, False

    hasil_suara = dengarkan_perintah_suara()
    if not hasil_suara:
        print("\nAsisten: Suara tidak tertangkap atau gagal dikenali.\n")
        return "", True

    print(f"Kamu (suara): {hasil_suara}")
    return hasil_suara, True


def _proses_giliran(client, config, chat,
                    indeks_model: int, teks_user: str, dari_suara: bool):
    """Menjalankan perintah lokal atau AI lalu mengembalikan state terbaru."""
    mulai_proses = time.perf_counter()

    hasil_lokal = tangani_perintah_lokal(teks_user)
    if hasil_lokal is not None:
        durasi_proses = time.perf_counter() - mulai_proses
        if dari_suara:
            print(f"[Waktu] proses lokal: {durasi_proses: .2f}s")
        print(f"\nAsisten: {hasil_lokal}\n")
        return chat, indeks_model

    balasan, chat, indeks_model = kirim_pesan_dengan_fallback(
        client, config, chat, teks_user, indeks_model
    )
    durasi_proses = time.perf_counter() - mulai_proses
    if dari_suara:
        print(f"[Waktu] proses AI: {durasi_proses: .2f}s")

    print(f"\nAsisten: {balasan}\n")
    ucapkan_teks(balasan)
    return chat, indeks_model


def jalankan_asisten() -> None:
    """Menjalankan loop utama percakapan asisten keuangan di terminal."""
    try:
        client, config, chat, indeks_model = _siapkan_sesi_chat()
    except RuntimeError as exc:
        print(f"Error: {exc}")
        return

    while True:
        teks_user, dari_suara = _ambil_input_pengguna()
        if not teks_user:
            continue

        if teks_user.lower() in KATA_KUNCI_KELUAR:
            print("\nAsisten: Sampai jumpa!\n")
            break

        chat, indeks_model = _proses_giliran(
            client, config, chat, indeks_model, teks_user, dari_suara
        )


if __name__ == "__main__":
    jalankan_asisten()
