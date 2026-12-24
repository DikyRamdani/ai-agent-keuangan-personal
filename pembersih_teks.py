import re


def _bersihkan_teks_ucapan(teks: str) -> str:
    """Merapikan sapaan awal dan tanda baca ganda tanpa mengubah koma tengah."""
    if not teks:
        return ""

    bersih = teks.strip()
    bersih = re.sub(r"[*_`#~]+", " ", bersih)

    bersih = re.sub(
        r"^(sama-sama|terima kasih|makasih|halo|hai|oke|siap),\s*(mas|bang|kak)\b",
        r"\1 \2",
        bersih,
        flags=re.IGNORECASE,
    )

    bersih = re.sub(r"\s+([,.;:!?])", r"\1", bersih)
    bersih = re.sub(r",+", ",", bersih)
    bersih = re.sub(r"\.+", ".", bersih)

    bersih = re.sub(r"\s+", " ", bersih).strip()
    if bersih and bersih[-1] not in ".!?":
        bersih += "."

    return bersih
