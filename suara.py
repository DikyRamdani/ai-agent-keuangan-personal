import os
import tempfile
import time

from gtts import gTTS
import pygame
import speech_recognition as sr

from pembersih_teks import _bersihkan_teks_ucapan

suara_aktif = True


def _putar_audio_sementara(path_mp3: str) -> None:
    """Memutar file MP3 sementara lalu melepas kunci file."""
    if not pygame.mixer.get_init():
        pygame.mixer.init(
            frequency=44100, size=-16, channels=2, buffer=4096
        )

    pygame.mixer.music.load(path_mp3)
    try:
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.05)
    finally:
        if hasattr(pygame.mixer.music, "unload"):
            pygame.mixer.music.unload()
        else:
            pygame.mixer.music.stop()


def ucapkan_teks(teks: str) -> None:
    # Mengucapkan teks lewat gTTS (bahasa Indonesia) dengan cadangan pyttsx3.
    if not suara_aktif:
        return

    teks_ucap = _bersihkan_teks_ucapan(teks)
    if not teks_ucap or len(teks_ucap) > 150:
        return

    path_temp = ""
    try:
        with tempfile.NamedTemporaryFile(
            suffix=".mp3", delete=False
        ) as file_temp:
            path_temp = file_temp.name

        mulai_gtts = time.perf_counter()
        gTTS(text=teks_ucap, lang="id").save(path_temp)
        durasi_gtts = time.perf_counter() - mulai_gtts
        print(f"[Waktu] gTTS save: {durasi_gtts: .2f}s")

        _putar_audio_sementara(path_temp)
        return
    except Exception:
        pass
    finally:
        if path_temp and os.path.exists(path_temp):
            try:
                os.remove(path_temp)
            except OSError:
                pass

    try:
        import pyttsx3

        mesin = pyttsx3.init()
        mesin.setProperty("rate", 150)
        mesin.say(teks_ucap)
        mesin.runAndWait()
    except Exception:
        pass


def _atur_sakelar_suara(teks_lower: str) -> str | None:
    """Mengatur status suara_aktif berdasarkan perintah bisu atau suara."""
    global suara_aktif

    if teks_lower in {"bisu", "mute", "diam", "suara mati", "suara off"}:
        suara_aktif = False
        return "Mode bisu aktif. Suara asisten dimatikan."

    if teks_lower in {"suara", "bunyi", "unmute", "suara nyala", "suara on"}:
        suara_aktif = True
        return "Mode suara aktif. Asisten siap berbicara."

    return None


def _cetak_info_gagal_suara(error: Exception) -> None:
    """Menampilkan alasan singkat saat pengenalan suara gagal."""
    if isinstance(error, sr.WaitTimeoutError):
        print("Info: Tidak ada suara terdeteksi sampai batas waktu habis.")
    elif isinstance(error, sr.UnknownValueError):
        print("Info: Suara terdengar, tetapi kata-katanya belum jelas.")
    elif isinstance(error, sr.RequestError):
        print("Info: Layanan pengenalan suara gagal dihubungi (cek koneksi).")
    elif isinstance(error, OSError):
        print("Info: Mikrofon atau perangkat audio tidak tersedia.")
    else:
        print(f"Info: Gagal memproses suara ({type(error).__name__}).")


def dengarkan_perintah_suara(bahasa: str = "id-ID") -> str | None:
    """Merekam suara dari mikrofon dan mengukur durasi recognize_google."""
    try:
        recognizer = sr.Recognizer()
        recognizer.pause_threshold = 1.0
        recognizer.non_speaking_duration = 0.25
        recognizer.energy_threshold = 100
        recognizer.dynamic_energy_threshold = False

        with sr.Microphone() as sumber:
            print("Mendengarkan... silakan bicara.")
            audio = recognizer.listen(
                sumber, timeout=6, phrase_time_limit=7
            )

        mulai_stt = time.perf_counter()
        recognize_google = getattr(recognizer, "recognize_google")
        hasil = recognize_google(audio, language=bahasa)
        teks = hasil.strip() if isinstance(hasil, str) else ""
        '''teks = recognizer.recognize_google(
            audio,
            language=bahasa
        ).strip()'''

        durasi_stt = time.perf_counter() - mulai_stt
        print(f"[Waktu] recognize_google: {durasi_stt: .2f}s")
        return teks
    except Exception as error:
        _cetak_info_gagal_suara(error)
        return None
