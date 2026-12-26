"""Oturum anahtarı, form koruması (CSRF) ve yönetici şifresi."""

import hashlib
import re
import secrets

from flask import request, session
from werkzeug.security import check_password_hash, generate_password_hash

from veritabani import VERI_KLASORU

SIFRE_DOSYASI = VERI_KLASORU / "yonetici_sifresi.txt"
ADRES_DOSYASI = VERI_KLASORU / "panel_adresi.txt"


def panel_adresi(*, yenile: bool = False) -> str:
    """Panelin tahmin edilemeyen adresi. İlk çalıştırmada üretilir."""
    adres = ADRES_DOSYASI.read_text(encoding="utf-8").strip() if ADRES_DOSYASI.exists() else ""
    if yenile or not re.fullmatch(r"[a-z0-9-]{12,60}", adres):
        adres = f"emv-{secrets.token_hex(6)}"
        ADRES_DOSYASI.write_text(adres, encoding="utf-8")
    return adres


def gizli_anahtar() -> str:
    """Oturum anahtarını ilk çalıştırmada üretir, sonra dosyadan okur."""
    dosya = VERI_KLASORU / "gizli_anahtar.txt"
    if not dosya.exists():
        dosya.write_text(secrets.token_hex(32), encoding="utf-8")
    return dosya.read_text(encoding="utf-8").strip()


def csrf_anahtari() -> str:
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


def csrf_gecerli() -> bool:
    gelen = request.form.get("csrf", "").encode()
    return "csrf" in session and secrets.compare_digest(gelen, session["csrf"].encode())


def _sifre_ozeti() -> str:
    return SIFRE_DOSYASI.read_text(encoding="utf-8").strip() if SIFRE_DOSYASI.exists() else ""


def _oturum_izi() -> str:
    """Şifre değişince eski oturumların düşmesini sağlar."""
    return hashlib.sha256(_sifre_ozeti().encode()).hexdigest()[:24]


def sifre_var() -> bool:
    return bool(_sifre_ozeti())


def sifre_kaydet(sifre: str) -> None:
    SIFRE_DOSYASI.write_text(generate_password_hash(sifre), encoding="utf-8")


def sifre_dogru(sifre: str) -> bool:
    return sifre_var() and check_password_hash(_sifre_ozeti(), sifre)


def oturum_ac() -> None:
    session.clear()
    session.permanent = True
    session["yonetici"] = _oturum_izi()


def yonetici_mi() -> bool:
    return sifre_var() and session.get("yonetici") == _oturum_izi()
