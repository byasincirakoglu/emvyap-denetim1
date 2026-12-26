"""İletişim formundan gelen mesajı e-posta ile iletir."""

import json
import logging
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr

from veritabani import VERI_KLASORU

AYAR_DOSYASI = VERI_KLASORU / "posta.json"
ZAMAN_ASIMI = 12
kayit = logging.getLogger(__name__)


def ayarlari_oku() -> dict | None:
    if not AYAR_DOSYASI.exists():
        return None
    return json.loads(AYAR_DOSYASI.read_text(encoding="utf-8"))


def ayarlari_kaydet(ayar: dict) -> None:
    AYAR_DOSYASI.write_text(json.dumps(ayar, ensure_ascii=False, indent=2), encoding="utf-8")


def gonder(ayar: dict, konu: str, metin: str, yanit_adresi: str = "") -> None:
    """Postayı gönderir. Sorun olursa smtplib veya OSError hatası verir."""
    posta = EmailMessage()
    posta["Subject"] = konu
    posta["From"] = formataddr(("EMV web sitesi", ayar["kullanici"]))
    posta["To"] = ayar["alici"]
    if yanit_adresi.isascii() and yanit_adresi:
        posta["Reply-To"] = yanit_adresi
    posta.set_content(metin)

    guvenli = ssl.create_default_context()
    if ayar["port"] == 465:
        sunucu = smtplib.SMTP_SSL(ayar["sunucu"], 465, timeout=ZAMAN_ASIMI, context=guvenli)
    else:
        sunucu = smtplib.SMTP(ayar["sunucu"], ayar["port"], timeout=ZAMAN_ASIMI)
    with sunucu:
        if ayar["port"] != 465:
            sunucu.starttls(context=guvenli)
        sunucu.login(ayar["kullanici"], ayar["sifre"])
        sunucu.send_message(posta)


def formu_ilet(form) -> str:
    """Formu postayla gönderir. Sorunsuzsa boş, değilse panelde gösterilecek açıklamayı döndürür.

    Hosting, sayfa tamamlanınca arka plan işlerini durdurabildiği için posta
    cevaptan önce gönderilir. Mesaj bu sırada panelde zaten kayıtlıdır.
    """
    ayar = ayarlari_oku()
    if ayar is None:
        return "Posta ayarı yapılmamış."

    ad = " ".join(form["ad"].split())
    metin = (
        f"Ad soyad: {ad}\n"
        f"E-posta: {form['eposta']}\n"
        f"Telefon: {form['telefon'] or 'Yazılmamış'}\n"
        f"Konu: {form['konu']}\n\n"
        f"{form['mesaj']}\n"
    )
    try:
        gonder(ayar, f"{form['konu']}: {ad}", metin, form["eposta"])
    except smtplib.SMTPAuthenticationError:
        kayit.exception("Posta gönderilemedi.")
        return "Posta hesabı girişi reddetti. Uygulama şifresini yenileyin."
    except smtplib.SMTPException:
        kayit.exception("Posta gönderilemedi.")
        return "Posta sunucusu mesajı kabul etmedi."
    except OSError:
        kayit.exception("Posta gönderilemedi.")
        return "Posta sunucusuna bağlanılamadı."
    except Exception:
        kayit.exception("Posta gönderilemedi.")
        return "Beklenmeyen bir sorun oluştu."
    return ""
