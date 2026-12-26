"""Yönetim paneli: ürünler, projeler ve gelen mesajlar.

Panelin adresi app.py içinde guvenlik.panel_adresi() ile verilir.
"""

import re
import secrets
import time
from urllib.parse import urlsplit

from flask import (
    Blueprint, abort, flash, redirect, render_template, request, session, url_for,
)
from PIL import Image, ImageOps, UnidentifiedImageError

import guvenlik
import posta
import veritabani
import video

yonetim = Blueprint("yonetim", __name__)

BOLUMLER = {
    "projeler": {"baslik": "Projeler", "tekil": "Proje", "ikinci": "konum"},
    "urunler": {"baslik": "Ürünler", "tekil": "Ürün", "ikinci": "olcu"},
}
BOLUM = "<any(projeler, urunler):bolum>"
SINIRLAR = {"ad": 80, "kategori": 40, "konum": 80, "olcu": 60, "kalinlik": 60,
            "malzeme": 80, "kullanim": 120, "trendyol": 500, "aciklama": 1000, "maddeler": 800}
RENK_KODU = re.compile(r"#[0-9a-fA-F]{6}")
EN_BUYUK_YUKLEME = 95 * 1024 * 1024  # Bir seferde seçilen dosyaların toplamı.
EN_COK_DOSYA = 12
EN_COK_PIKSEL = 60_000_000
EN_UZUN_KENAR = 1600

DENEME_HAKKI = 5
BEKLEME = 5 * 60
_hatali_girisler: list[float] = []


@yonetim.before_request
def koru():
    request.max_content_length = EN_BUYUK_YUKLEME
    if request.endpoint != "yonetim.giris" and not guvenlik.yonetici_mi():
        return redirect(url_for("yonetim.giris"))
    if request.method == "POST" and not guvenlik.csrf_gecerli():
        flash("Oturumun süresi doldu. İşlemi yeniden yapın.", "hata")
        return redirect(url_for("yonetim.panel"))
    return None


@yonetim.after_request
def onbellege_alma(yanit):
    yanit.headers["Cache-Control"] = "no-store"
    yanit.headers["X-Robots-Tag"] = "noindex"
    return yanit


# --- Giriş ----------------------------------------------------------------

def cok_deneme_var() -> bool:
    simdi = time.monotonic()
    _hatali_girisler[:] = [t for t in _hatali_girisler if simdi - t < BEKLEME]
    return len(_hatali_girisler) >= DENEME_HAKKI


@yonetim.route("/giris", methods=["GET", "POST"])
def giris():
    if guvenlik.yonetici_mi():
        return redirect(url_for("yonetim.panel"))
    hata = ""
    if request.method == "POST":
        if cok_deneme_var():
            hata = "Çok fazla hatalı deneme yapıldı. 5 dakika sonra yeniden deneyin."
        elif guvenlik.sifre_dogru(request.form.get("sifre", "")):
            _hatali_girisler.clear()
            guvenlik.oturum_ac()
            return redirect(url_for("yonetim.panel"))
        else:
            _hatali_girisler.append(time.monotonic())
            hata = "Şifre yanlış."
    return render_template("yonetim/giris.html", hata=hata, sifre_var=guvenlik.sifre_var())


@yonetim.post("/cikis")
def cikis():
    session.clear()
    return redirect(url_for("yonetim.giris"))


# --- Ürünler ve projeler --------------------------------------------------

def gorseli_kaydet(dosya) -> str:
    """Fotoğrafı doğrular, küçültür ve JPEG olarak kaydeder. Dosya adını döndürür."""
    try:
        with Image.open(dosya.stream, formats=("JPEG", "PNG", "WEBP")) as resim:
            if resim.width * resim.height > EN_COK_PIKSEL:
                raise ValueError("Fotoğraf çok büyük. Daha küçük bir fotoğraf seçin.")
            resim = ImageOps.exif_transpose(resim).convert("RGBA")
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError) as hata:
        raise ValueError(
            "Dosya açılamadı. Fotoğraf için JPG, PNG veya WebP, video için MP4 seçin."
        ) from hata
    resim.thumbnail((EN_UZUN_KENAR, EN_UZUN_KENAR))
    zemin = Image.new("RGB", resim.size, "white")
    zemin.paste(resim, mask=resim.getchannel("A"))
    ad = f"{secrets.token_hex(8)}.jpg"
    zemin.save(veritabani.GORSEL_KLASORU / ad, quality=86, progressive=True)
    return ad


def gorselleri_sil(fotograflar) -> None:
    for foto in fotograflar:
        if foto["yuklenen"]:
            (veritabani.GORSEL_KLASORU / foto["gorsel"]).unlink(missing_ok=True)


def videoyu_kaydet(dosya) -> str:
    uzanti = video.denetle(dosya.stream)
    ad = f"{secrets.token_hex(8)}{uzanti}"
    dosya.save(veritabani.GORSEL_KLASORU / ad)
    return ad


def sirala(dosyalar: list[dict]) -> list[dict]:
    """Formda seçilen sıraya dizer.

    İki dosya aynı sırayı isterse yeri değiştirilen kazanır: öne alınan öne, arkaya
    alınan arkaya geçer.
    """
    def anahtar(ikili):
        eski, dosya = ikili
        yeni = request.form.get(f"sira-{dosya['gorsel']}", type=int) or eski
        return yeni, (yeni > eski) - (yeni < eski)

    return [dosya for _eski, dosya in sorted(enumerate(dosyalar, 1), key=anahtar)]


def yenileri_yerlestir(kalanlar: list[dict], yeniler: list[dict]) -> list[dict]:
    """Yeni dosyaları seçilen sıradan başlayarak araya koyar, seçilmediyse sona ekler."""
    sira = request.form.get("yeni_sira", type=int)
    yer = len(kalanlar) if not sira or sira < 1 else sira - 1
    return kalanlar[:yer] + yeniler + kalanlar[yer:]


def kapagi_basa_al(dosyalar: list[dict]) -> list[dict]:
    """Kapak, sıradaki ilk fotoğraftır. Video kapak olamaz."""
    kapak = next(d for d in dosyalar if not d["video"])
    return [kapak, *(d for d in dosyalar if d is not kapak)]


def trendyol_adresi(yazilan: str) -> str:
    """Trendyol linkini düzeltir, boşsa boş döner. Başka bir siteye gidiyorsa ValueError verir."""
    if not yazilan:
        return ""
    if len(yazilan) > SINIRLAR["trendyol"]:
        raise ValueError(f"Link en fazla {SINIRLAR['trendyol']} karakter olabilir.")
    adres = yazilan if "://" in yazilan else f"https://{yazilan}"
    parca = urlsplit(adres)
    alan = (parca.hostname or "").removeprefix("www.")
    trendyol = alan in ("trendyol.com", "ty.gl") or alan.endswith(".trendyol.com")
    if parca.scheme not in ("http", "https") or not trendyol or re.search(r"\s", adres):
        raise ValueError("Trendyol linki trendyol.com veya ty.gl ile başlamalı.")
    return adres


def yuklenenleri_kaydet(dosyalar) -> list[dict]:
    """Hepsini kaydeder. Biri bozuksa kaydedilenleri geri siler ve ValueError verir."""
    kaydedilen = []
    for dosya in dosyalar:
        try:
            videodur = video.video_mu(dosya.stream)
            ad = videoyu_kaydet(dosya) if videodur else gorseli_kaydet(dosya)
            kaydedilen.append({"gorsel": ad, "yuklenen": 1, "video": videodur})
        except ValueError as hata:
            gorselleri_sil(kaydedilen)
            raise ValueError(f"{dosya.filename}: {hata}") from hata
    return kaydedilen


def dosyalari_isle(eskiler: list[dict], hatalar: dict) -> list[dict]:
    """Formdaki silme, sıra ve yükleme seçimlerini uygular, son listeyi döndürür."""
    silinecek = set(request.form.getlist("foto_sil"))
    kalanlar = [f for f in sirala(eskiler) if f["gorsel"] not in silinecek]
    dosyalar = [d for d in request.files.getlist("foto") if d.filename]
    foto_var = any(not f["video"] for f in kalanlar) or any(
        not video.video_mu(d.stream) for d in dosyalar)
    if not foto_var:
        hatalar["foto"] = "En az bir fotoğraf olmalı, kapakta o görünür."
    elif len(kalanlar) + len(dosyalar) > EN_COK_DOSYA:
        hatalar["foto"] = f"Fotoğraf ve videoların toplamı en fazla {EN_COK_DOSYA} olabilir."
    elif dosyalar and hatalar:
        hatalar["foto"] = "Dosyaları yeniden seçin."
    if hatalar:
        return []
    try:
        yeniler = yuklenenleri_kaydet(dosyalar)
    except ValueError as hata:
        hatalar["foto"] = str(hata)
        return []
    return kapagi_basa_al(yenileri_yerlestir(kalanlar, yeniler))


def kullanilmayanlari_sil(eskiler: list[dict], son_liste: list[dict]) -> None:
    kalan = {f["gorsel"] for f in son_liste}
    gorselleri_sil(f for f in eskiler if f["gorsel"] not in kalan)


@yonetim.get("/")
def panel():
    return redirect(url_for("yonetim.liste", bolum="projeler"))


@yonetim.get(f"/{BOLUM}")
def liste(bolum):
    return render_template("yonetim/liste.html", bolum=bolum, bilgi=BOLUMLER[bolum],
                           kayitlar=veritabani.kayitlari_getir(bolum))


@yonetim.route(f"/{BOLUM}/yeni", methods=["GET", "POST"], defaults={"kayit_id": None})
@yonetim.route(f"/{BOLUM}/<int:kayit_id>", methods=["GET", "POST"])
def form(bolum, kayit_id):
    kayit = veritabani.kayit_getir(bolum, kayit_id=kayit_id) if kayit_id is not None else None
    if kayit_id is not None and kayit is None:
        abort(404)

    alanlar = veritabani.ALANLAR[bolum]
    tekil = BOLUMLER[bolum]["tekil"]
    degerler = {alan: kayit[alan] if kayit else "" for alan in alanlar}
    eskiler = veritabani.fotograflari_getir(bolum, kayit) if kayit else []
    hatalar = {}
    if request.method == "POST":
        degerler = {alan: request.form.get(alan, "").strip() for alan in alanlar}
        if not degerler["ad"]:
            hatalar["ad"] = "Bir ad yazın."
        if not degerler["kategori"]:
            hatalar["kategori"] = "Bir kategori yazın."
        for alan in alanlar:
            if len(degerler[alan]) > SINIRLAR[alan]:
                hatalar[alan] = f"Bu alan en fazla {SINIRLAR[alan]} karakter olabilir."

        if degerler.get("trendyol") and "trendyol" not in hatalar:
            try:
                degerler["trendyol"] = trendyol_adresi(degerler["trendyol"])
            except ValueError as hata:
                hatalar["trendyol"] = str(hata)

        son_liste = dosyalari_isle(eskiler, hatalar)
        if not hatalar:
            yeni_id = veritabani.kayit_kaydet(bolum, degerler, son_liste, kayit_id)
            kullanilmayanlari_sil(eskiler, son_liste)
            if kayit is None and bolum == "urunler":
                flash("Ürün eklendi, sitede görünüyor. Renkleri varsa aşağıdan ekleyin.")
                return redirect(url_for("yonetim.form", bolum=bolum, kayit_id=yeni_id))
            flash(f"{tekil} güncellendi." if kayit else f"{tekil} eklendi, sitede görünüyor.")
            return redirect(url_for("yonetim.liste", bolum=bolum))

    kategoriler = sorted({k["kategori"] for k in veritabani.kayitlari_getir(bolum)})
    sayfa = render_template("yonetim/form.html", bolum=bolum, tekil=tekil, kayit=kayit,
                            degerler=degerler, hatalar=hatalar, kategoriler=kategoriler,
                            sinirlar=SINIRLAR, fotograflar=eskiler, en_cok_dosya=EN_COK_DOSYA,
                            renkler=veritabani.renkleri_getir(kayit_id)
                            if kayit and bolum == "urunler" else [])
    return sayfa, 422 if hatalar else 200


@yonetim.post(f"/{BOLUM}/<int:kayit_id>/sil")
def sil(bolum, kayit_id):
    kayit = veritabani.kayit_getir(bolum, kayit_id=kayit_id)
    if kayit:
        fotograflar = veritabani.fotograflari_getir(bolum, kayit)
        if bolum == "urunler":
            for renk in veritabani.renkleri_getir(kayit_id):
                fotograflar += veritabani.fotograflari_getir("renkler", renk)
        veritabani.kayit_sil(bolum, kayit_id)
        gorselleri_sil(fotograflar)
        flash(f"{BOLUMLER[bolum]['tekil']} silindi.")
    return redirect(url_for("yonetim.liste", bolum=bolum))


# --- Ürün renkleri --------------------------------------------------------

def urun_ve_renk(urun_id: int, renk_id: int | None):
    urun = veritabani.kayit_getir("urunler", kayit_id=urun_id)
    renk = veritabani.kayit_getir("renkler", kayit_id=renk_id) if renk_id is not None else None
    if urun is None or (renk_id is not None and (renk is None or renk["urun_id"] != urun_id)):
        abort(404)
    return urun, renk


@yonetim.route("/urunler/<int:urun_id>/renk/yeni", methods=["GET", "POST"],
               defaults={"renk_id": None})
@yonetim.route("/urunler/<int:urun_id>/renk/<int:renk_id>", methods=["GET", "POST"])
def renk_formu(urun_id, renk_id):
    urun, renk = urun_ve_renk(urun_id, renk_id)
    degerler = {"ad": "", "kod": "#b08d57", "trendyol": ""}
    if renk:
        degerler = {alan: renk[alan] for alan in degerler}
    eskiler = veritabani.fotograflari_getir("renkler", renk) if renk else []
    hatalar = {}
    if request.method == "POST":
        degerler = {alan: request.form.get(alan, "").strip() for alan in degerler}
        if not 1 <= len(degerler["ad"]) <= 40:
            hatalar["ad"] = "Rengin adını yazın, en fazla 40 karakter."
        if not RENK_KODU.fullmatch(degerler["kod"]):
            hatalar["kod"] = "Bir renk seçin."
        try:
            degerler["trendyol"] = trendyol_adresi(degerler["trendyol"])
        except ValueError as hata:
            hatalar["trendyol"] = str(hata)
        son_liste = dosyalari_isle(eskiler, hatalar)
        if not hatalar:
            veritabani.kayit_kaydet("renkler", degerler, son_liste, renk_id, urun_id=urun_id)
            kullanilmayanlari_sil(eskiler, son_liste)
            flash("Renk güncellendi." if renk else "Renk eklendi, sitede görünüyor.")
            return redirect(url_for("yonetim.form", bolum="urunler", kayit_id=urun_id,
                                    _anchor="renkler"))
    sayfa = render_template("yonetim/renk.html", bolum="urunler", urun=urun, kayit=renk,
                            degerler=degerler, hatalar=hatalar, sinirlar=SINIRLAR,
                            fotograflar=eskiler, en_cok_dosya=EN_COK_DOSYA)
    return sayfa, 422 if hatalar else 200


@yonetim.post("/urunler/<int:urun_id>/linkler")
def renk_linkleri(urun_id):
    """Bir ürünün bütün renklerinin Trendyol linklerini birlikte kaydeder."""
    urun_ve_renk(urun_id, None)
    linkler, hatalilar = {}, []
    for renk in veritabani.renkleri_getir(urun_id):
        try:
            linkler[renk["id"]] = trendyol_adresi(request.form.get(f"link-{renk['id']}", "").strip())
        except ValueError:
            hatalilar.append(renk["ad"])
    veritabani.renk_linklerini_kaydet(urun_id, linkler)
    if hatalilar:
        flash(f"Şu renklerin linki Trendyol linki değil, kaydedilmedi: {', '.join(hatalilar)}.",
              "hata")
    else:
        flash("Trendyol linkleri kaydedildi.")
    return redirect(url_for("yonetim.form", bolum="urunler", kayit_id=urun_id))


@yonetim.post("/urunler/<int:urun_id>/renk/<int:renk_id>/sil")
def renk_sil(urun_id, renk_id):
    _urun, renk = urun_ve_renk(urun_id, renk_id)
    fotograflar = veritabani.fotograflari_getir("renkler", renk)
    veritabani.kayit_sil("renkler", renk_id)
    gorselleri_sil(fotograflar)
    flash("Renk silindi.")
    return redirect(url_for("yonetim.form", bolum="urunler", kayit_id=urun_id, _anchor="renkler"))


# --- Mesajlar -------------------------------------------------------------

@yonetim.get("/mesajlar")
def mesajlar():
    return render_template("yonetim/mesajlar.html", mesajlar=veritabani.mesajlari_getir())


@yonetim.post("/mesaj/<int:mesaj_id>/gonder")
def mesaj_gonder(mesaj_id):
    """Postayla gitmemiş bir mesajı yeniden gönderir."""
    mesaj = veritabani.mesaj_getir(mesaj_id) or abort(404)
    sorun = posta.formu_ilet(mesaj)
    veritabani.mesaj_posta_durumu(mesaj_id, sorun or "gitti")
    if sorun:
        flash(f"Postayla gönderilemedi. {sorun}", "hata")
    else:
        flash("Mesaj postayla gönderildi.")
    return redirect(url_for("yonetim.mesajlar"))


@yonetim.post("/mesaj/<int:mesaj_id>/sil")
def mesaj_sil(mesaj_id):
    veritabani.mesaj_sil(mesaj_id)
    flash("Mesaj silindi.")
    return redirect(url_for("yonetim.mesajlar"))
