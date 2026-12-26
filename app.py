"""EMV Yapı Dekorasyon web sitesi (Flask)."""

import mimetypes
import os
import re
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

import click
from flask import (
    Flask, abort, flash, redirect, render_template, request, send_from_directory, url_for,
)

import guvenlik
import posta
import veritabani
from diller import DIL_KODLARI, DILLER
from veriler import HIZMETLER, KONULAR, SITE
from yonetim import EN_BUYUK_YUKLEME, yonetim

# Bazı Windows kurulumları .js dosyalarını "text/plain" olarak tanıtır.
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("video/mp4", ".mp4")
mimetypes.add_type("video/webm", ".webm")

EPOSTA_DESENI = re.compile(r"[^@\s]+@[^@\s.]+(\.[^@\s.]+)+")
GOOGLE = "*.google.com *.googleapis.com *.gstatic.com"
SINIRLAR = {"ad": 80, "eposta": 120, "telefon": 20, "konu": 40, "mesaj": 2000}

veritabani.hazirla()

app = Flask(__name__)
app.config.update(
    SECRET_KEY=guvenlik.gizli_anahtar(),
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("EMV_HTTPS") == "1",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
    MAX_CONTENT_LENGTH=64 * 1024,  # Yönetim paneli kendi sınırını kullanır.
)
app.register_blueprint(yonetim, url_prefix=f"/{guvenlik.panel_adresi()}")


# --- Form -----------------------------------------------------------------

def formu_dogrula(form: dict) -> dict:
    """Hatalı alanları {alan: mesaj} olarak döndürür. Boş sözlük = form geçerli."""
    hatalar = {}
    if len(form["ad"]) < 3:
        hatalar["ad"] = "Adınızı ve soyadınızı yazın."
    if not form["eposta"]:
        hatalar["eposta"] = "E-posta adresinizi yazın."
    elif not EPOSTA_DESENI.fullmatch(form["eposta"]):
        hatalar["eposta"] = "E-posta adresi ad@ornek.com biçiminde olmalı."
    if form["telefon"]:
        rakamlar = re.sub(r"[\s()+-]", "", form["telefon"])
        if not re.fullmatch(r"[0-9]{10,13}", rakamlar):
            hatalar["telefon"] = "Telefonu 05xx xxx xx xx biçiminde yazın ya da boş bırakın."
    if form["konu"] not in KONULAR:
        hatalar["konu"] = "Bir konu seçin."
    if len(form["mesaj"]) < 10:
        hatalar["mesaj"] = "Mesajınız en az 10 karakter olmalı."
    for alan, sinir in SINIRLAR.items():
        if len(form[alan]) > sinir:
            hatalar[alan] = f"Bu alan en fazla {sinir} karakter olabilir."
    return hatalar


# --- Şablon yardımcıları --------------------------------------------------

def secili_dil() -> str:
    dil = request.cookies.get("dil", "tr")
    return dil if dil in DIL_KODLARI else "tr"


def whatsapp(metin: str = "") -> str:
    adres = f"https://wa.me/{SITE['telefon_uluslararasi']}"
    return f"{adres}?text={quote(metin)}" if metin else adres


@app.url_defaults
def surum_ekle(uc: str, degerler: dict) -> None:
    """Dosya değişince adresi de değişir; tarayıcılar eski tasarımı göstermez."""
    if uc == "static" and "filename" in degerler:
        dosya = Path(app.static_folder) / degerler["filename"]
        if dosya.is_file():
            degerler["v"] = int(dosya.stat().st_mtime)


def gorsel_adresi(kayit) -> str:
    if kayit["yuklenen"]:
        return url_for("yuklenen_gorsel", ad=kayit["gorsel"])
    return url_for("static", filename=f"img/{kayit['gorsel']}")


@app.context_processor
def ortak_degiskenler() -> dict:
    return {
        "site": SITE,
        "yil": datetime.now().year,
        "csrf_anahtari": guvenlik.csrf_anahtari,
        "dil": secili_dil(),
        "diller": DILLER,
    }


# Makrolar da kullandığı için genel tanımlanır.
app.jinja_env.globals.update(whatsapp=whatsapp, gorsel_adresi=gorsel_adresi)


@app.after_request
def guvenlik_basliklari(yanit):
    yanit.headers["X-Content-Type-Options"] = "nosniff"
    yanit.headers["X-Frame-Options"] = "SAMEORIGIN"
    yanit.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    politika = (
        "default-src 'self'; img-src 'self' data:; object-src 'none'; "
        "base-uri 'self'; form-action 'self'; frame-ancestors 'self'"
    )
    if secili_dil() != "tr" and request.blueprint != "yonetim":
        # Google Çeviri'nin çalışması için gereken izinler yalnızca çeviri açıkken verilir.
        politika = (
            f"default-src 'self' {GOOGLE}; img-src 'self' data: {GOOGLE}; "
            f"script-src 'self' 'unsafe-inline' 'unsafe-eval' {GOOGLE}; "
            f"style-src 'self' 'unsafe-inline' {GOOGLE}; object-src 'none'; "
            "base-uri 'self'; form-action 'self'; frame-ancestors 'self'"
        )
    yanit.headers["Content-Security-Policy"] = politika
    return yanit


# --- Sayfalar -------------------------------------------------------------

@app.get("/")
def ana_sayfa():
    return render_template("index.html", hizmetler=HIZMETLER[:5])


@app.get("/hakkimizda")
def hakkimizda():
    return render_template("hakkimizda.html")


@app.get("/hizmetler")
def hizmetler():
    return render_template("hizmetler.html", hizmetler=HIZMETLER)


def kart(tablo: str, kayit, renk=None) -> dict:
    """Listedeki bir kartın bilgisi. Renkli ürünlerde her renk ayrı karttır."""
    uc = "proje_detay" if tablo == "projeler" else "urun_detay"
    return {
        "ad": kayit["ad"],
        "kategori": kayit["kategori"],
        "alt_yazi": renk["ad"] if renk else kayit["konum" if tablo == "projeler" else "olcu"],
        "gorsel": gorsel_adresi(renk or kayit),
        "adres": url_for(uc, slug=kayit["slug"], renk=renk["slug"] if renk else None),
    }


def katalog(tablo: str) -> str:
    kartlar = []
    for kayit in veritabani.kayitlari_getir(tablo):
        renkler = veritabani.renkleri_getir(kayit["id"]) if tablo == "urunler" else []
        kartlar += [kart(tablo, kayit, renk) for renk in renkler] or [kart(tablo, kayit)]
    kategoriler = list(dict.fromkeys(k["kategori"] for k in kartlar))
    return render_template(f"{tablo}.html", tablo=tablo, kartlar=kartlar, kategoriler=kategoriler)


def detay(tablo: str, slug: str) -> str:
    kayit = veritabani.kayit_getir(tablo, slug=slug)
    if kayit is None:
        abort(404)
    fotograflar = veritabani.fotograflari_getir(tablo, kayit)
    renkler = veritabani.renkleri_getir(kayit["id"]) if tablo == "urunler" else []
    secili = next((r for r in renkler if r["slug"] == request.args.get("renk")),
                  renkler[0] if renkler else None)
    if secili:
        # Ürünün kapağı yalnızca listelerde kullanılır; diğerleri her renkte görünür.
        fotograflar = veritabani.fotograflari_getir("renkler", secili) + fotograflar[1:]
    bilgiler = {"tablo": tablo, "kayit": kayit, "fotograflar": fotograflar,
                "renkler": renkler, "secili": secili}
    if "parca" in request.args:  # Açılır pencere sayfanın yalnızca bu bölümünü ister.
        return render_template("_detay.html", **bilgiler)

    digerleri = [k for k in veritabani.kayitlari_getir(tablo) if k["slug"] != slug]
    return render_template("detay.html", **bilgiler,
                           digerleri=[kart(tablo, k) for k in digerleri[:5]])


@app.get("/projeler")
def projeler():
    return katalog("projeler")


@app.get("/projeler/<slug>")
def proje_detay(slug: str):
    return detay("projeler", slug)


@app.get("/urunler")
def urunler():
    return katalog("urunler")


@app.get("/urunler/<slug>")
def urun_detay(slug: str):
    return detay("urunler", slug)


@app.get("/gorsel/<ad>")
def yuklenen_gorsel(ad: str):
    return send_from_directory(veritabani.GORSEL_KLASORU, ad, max_age=60 * 60 * 24 * 30)


@app.route("/iletisim", methods=["GET", "POST"])
def iletisim():
    form = dict.fromkeys(SINIRLAR, "")
    hatalar = {}

    if request.method == "POST":
        form = {alan: request.form.get(alan, "").strip() for alan in SINIRLAR}
        if guvenlik.csrf_gecerli():
            hatalar = formu_dogrula(form)
        else:
            hatalar["genel"] = "Oturumun süresi doldu. Formu yeniden gönderin."

        if not hatalar:
            # "website" alanını ziyaretçi görmez; doluysa gönderen bottur.
            if not request.form.get("website"):
                mesaj_id = veritabani.mesaj_ekle(form)
                veritabani.mesaj_posta_durumu(mesaj_id, posta.formu_ilet(form) or "gitti")
            flash("Mesajınız bize ulaştı. En kısa sürede size döneceğiz.")
            return redirect(url_for("iletisim", _anchor="form"))
    elif request.args.get("konu") in KONULAR:
        form["konu"] = request.args["konu"]

    sayfa = render_template("iletisim.html", form=form, hatalar=hatalar,
                            konular=KONULAR, sinirlar=SINIRLAR)
    return sayfa, 422 if hatalar else 200


# --- Hatalar --------------------------------------------------------------

@app.errorhandler(404)
def bulunamadi(_hata):
    return render_template("404.html"), 404


@app.errorhandler(413)
def cok_buyuk(_hata):
    if request.blueprint == "yonetim":
        sinir = EN_BUYUK_YUKLEME // (1024 * 1024)
        flash(f"Seçilen dosyaların toplamı {sinir} MB'tan büyük olamaz. Videoyu kısaltın ya da dosyaları parça parça ekleyin.", "hata")
        return redirect(url_for("yonetim.panel"))
    return "Gönderilen veri çok büyük.", 413


# --- Komut satırı ---------------------------------------------------------

@app.cli.command("sifre")
def sifre_belirle() -> None:
    """Yönetim panelinin şifresini belirler veya değiştirir."""
    click.echo("Yazdıklarınız ekranda görünmez, bu normaldir.")
    sifre = click.prompt("Yeni şifre (en az 10 karakter)", hide_input=True,
                         confirmation_prompt="Şifreyi tekrar yazın")
    if len(sifre) < 10:
        raise click.ClickException("Şifre en az 10 karakter olmalı.")
    guvenlik.sifre_kaydet(sifre)
    click.echo("Şifre kaydedildi.")
    adresi_yaz(guvenlik.panel_adresi())


def adresi_yaz(adres: str) -> None:
    click.echo(f"Panel adresi: http://127.0.0.1:5000/{adres}")
    click.echo(f"Site yayına girince: https://alanadiniz/{adres}")


@app.cli.command("panel")
@click.option("--yenile", is_flag=True, help="Eski adresi iptal edip yenisini üretir.")
def panel_adresini_goster(yenile: bool) -> None:
    """Yönetim panelinin gizli adresini gösterir."""
    adresi_yaz(guvenlik.panel_adresi(yenile=yenile))
    if yenile:
        click.echo("Yeni adresin çalışması için siteyi yeniden başlatın.")


@app.cli.command("posta")
def posta_ayarla() -> None:
    """Form mesajlarının gideceği adresi ayarlar ve deneme postası gönderir."""
    ayar = {
        "alici": click.prompt("Mesajlar hangi adrese gelsin", default=SITE["eposta"]).strip(),
        "kullanici": click.prompt("Gönderen e-posta adresi").strip(),
        "sunucu": click.prompt("SMTP sunucusu", default="smtp.gmail.com").strip(),
        "port": click.prompt("Port", default=465, type=int),
        "sifre": click.prompt("Gönderen adresin şifresi (ekranda görünmez)", hide_input=True),
    }
    if ayar["sunucu"] == "smtp.gmail.com":
        ayar["sifre"] = "".join(ayar["sifre"].split())
    click.echo("Deneme postası gönderiliyor...")
    try:
        posta.gonder(ayar, "Deneme postası", "Bu postayı görüyorsanız form ayarı tamamdır.")
    except (OSError, ValueError) as hata:
        raise click.ClickException(f"Gönderilemedi, ayar kaydedilmedi: {hata}") from hata
    posta.ayarlari_kaydet(ayar)
    click.echo(f"Tamam. Deneme postası {ayar['alici']} adresine gönderildi, ayar kaydedildi.")


@app.get("/sitemap.xml")
def site_haritasi():
    """Google'a sitedeki bütün sayfaları bildirir. Panel adresi burada yer almaz."""
    yollar = ["/", "/hizmetler", "/projeler", "/urunler", "/hakkimizda", "/iletisim"]
    for tablo in ("urunler", "projeler"):
        yollar += [f"/{tablo}/{kayit['slug']}" for kayit in veritabani.kayitlari_getir(tablo)]
    adresler = "".join(
        f"<url><loc>https://emvyapidekorasyon.com{yol}</loc></url>" for yol in yollar
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{adresler}</urlset>'
    )
    return xml, {"Content-Type": "application/xml; charset=utf-8"}


if __name__ == "__main__":
    app.run(debug=True)
