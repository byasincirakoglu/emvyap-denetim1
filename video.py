"""Yüklenen videoların türünü ve tarayıcıda oynayıp oynamayacağını denetler."""

import struct

FOTOGRAF_MARKALARI = {b"heic", b"heix", b"hevc", b"hevx", b"heim", b"heis", b"mif1", b"msf1",
                      b"avif", b"avis"}
WEBM_IMZASI = b"\x1a\x45\xdf\xa3"
EN_BUYUK_BASLIK = 20 * 1024 * 1024


def _ilk_baytlar(akis) -> bytes:
    akis.seek(0)
    bas = akis.read(12)
    akis.seek(0)
    return bas


def video_mu(akis) -> bool:
    """Dosya adına değil içeriğine bakar."""
    bas = _ilk_baytlar(akis)
    if bas.startswith(WEBM_IMZASI):
        return True
    # iPhone'un HEIC fotoğrafları da "ftyp" ile başlar.
    return bas[4:8] in (b"ftyp", b"moov", b"wide", b"mdat") and bas[8:12] not in FOTOGRAF_MARKALARI


def _moov_kutusu(akis) -> bytes:
    """MP4/MOV dosyasında videonun biçimini anlatan bölümü bulur.

    Bölüm yoksa ya da dosya sonuna kadar inmemişse boş döner.
    """
    toplam = akis.seek(0, 2)
    konum, moov = 0, b""
    while konum + 8 <= toplam:
        akis.seek(konum)
        baslik = akis.read(16)
        boyut, tur = struct.unpack(">I4s", baslik[:8])
        if boyut == 1 and len(baslik) == 16:
            boyut = struct.unpack(">Q", baslik[8:])[0]
        elif boyut == 0:  # Son bölüm dosyanın sonuna kadar sürer.
            boyut = toplam - konum
        if boyut < 8 or konum + boyut > toplam:
            return b""
        if tur == b"moov":
            akis.seek(konum)
            moov = akis.read(min(boyut, EN_BUYUK_BASLIK))
        konum += boyut
    return moov


def denetle(akis) -> str:
    """Kaydedilecek uzantıyı döndürür. Video uygun değilse ValueError verir."""
    if _ilk_baytlar(akis).startswith(WEBM_IMZASI):
        return ".webm"
    try:
        moov = _moov_kutusu(akis)
    finally:
        akis.seek(0)
    if not moov:
        raise ValueError("Video bozuk ya da yarım kalmış. Yeniden seçin.")
    if b"hvc1" in moov or b"hev1" in moov:
        raise ValueError(
            "Bu video HEVC biçiminde, her tarayıcıda oynamaz. iPhone'da Ayarlar > Kamera > "
            "Biçimler > En Uyumlu seçip yeniden çekin ya da videoyu MP4 (H.264) yapın."
        )
    return ".mp4"
