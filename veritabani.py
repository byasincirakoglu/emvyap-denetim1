"""SQLite işlemleri: ürünler, renkleri, projeler ve formdan gelen mesajlar."""

import re
import secrets
import sqlite3
import unicodedata
from contextlib import closing
from datetime import datetime
from pathlib import Path

from katalog_verisi import KATALOG, ORNEKLER
from veriler import PROJELER

# Kodun dışında kalan her şey (veritabanı, fotoğraflar, şifre) bu klasördedir.
VERI_KLASORU = Path(__file__).resolve().parent / "instance"
GORSEL_KLASORU = VERI_KLASORU / "gorseller"
VERITABANI = VERI_KLASORU / "emv.db"

# Tablo ve sütun adları yalnızca buradan gelir, ziyaretçiden gelen veri kullanılmaz.
ALANLAR = {
    "urunler": ("ad", "kategori", "olcu", "kalinlik", "malzeme", "kullanim", "trendyol",
                "aciklama", "maddeler"),
    "projeler": ("ad", "kategori", "konum", "aciklama"),
    "renkler": ("ad", "kod", "trendyol"),
}


def baglan() -> sqlite3.Connection:
    baglanti = sqlite3.connect(VERITABANI)
    baglanti.row_factory = sqlite3.Row
    return baglanti


def _sorgu(sql: str, degerler=()) -> list[sqlite3.Row]:
    with closing(baglan()) as db:
        return db.execute(sql, degerler).fetchall()


def _calistir(sql: str, degerler=()) -> None:
    with closing(baglan()) as db, db:
        db.execute(sql, degerler)


def hazirla() -> None:
    """Klasörleri ve tabloları oluşturur, ilk kayıtları aktarır."""
    GORSEL_KLASORU.mkdir(parents=True, exist_ok=True)
    _calistir(
        """CREATE TABLE IF NOT EXISTS mesajlar (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               tarih TEXT NOT NULL,
               ad TEXT NOT NULL,
               eposta TEXT NOT NULL,
               telefon TEXT NOT NULL,
               konu TEXT NOT NULL,
               mesaj TEXT NOT NULL
           )"""
    )
    if "posta" not in {satir["name"] for satir in _sorgu("PRAGMA table_info(mesajlar)")}:
        _calistir("ALTER TABLE mesajlar ADD COLUMN posta TEXT NOT NULL DEFAULT ''")
    _tablo_olustur("urunler", [])
    _tablo_olustur("projeler", PROJELER)
    # Kapak fotoğrafı kaydın kendi satırında, diğer fotoğraf ve videolar bu tablodadır.
    _calistir(
        """CREATE TABLE IF NOT EXISTS fotograflar (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               tablo TEXT NOT NULL,
               kayit_id INTEGER NOT NULL,
               gorsel TEXT NOT NULL,
               yuklenen INTEGER NOT NULL
           )"""
    )
    _calistir(
        """CREATE TABLE IF NOT EXISTS renkler (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               urun_id INTEGER NOT NULL,
               slug TEXT NOT NULL,
               ad TEXT NOT NULL,
               kod TEXT NOT NULL,
               gorsel TEXT NOT NULL,
               yuklenen INTEGER NOT NULL,
               UNIQUE (urun_id, slug)
           )"""
    )
    _eksik_sutunlari_ekle("renkler")
    surum = _sorgu("PRAGMA user_version")[0][0]
    if surum < 1:
        _katalogu_aktar()
    elif surum < 2:
        _yedekle("emv-yedek-foto.db")
        _katalog_fotograflarini_yenile()
    if surum < 2:
        _calistir("PRAGMA user_version = 2")


def _yedekle(ad: str) -> None:
    with closing(baglan()) as db, closing(sqlite3.connect(VERI_KLASORU / ad)) as yedek:
        db.backup(yedek)


def _katalog_fotograflarini_yenile() -> None:
    """Hazır ürünlerin fotoğraflarını katalogdaki yenileriyle değiştirir.

    Panelden fotoğraf yüklenmiş kayıtlara dokunmaz. Yazılar ve linkler aynı kalır.
    """
    def yenile(tablo: str, kayit: sqlite3.Row, dosyalar: list[str]) -> None:
        if any(f["yuklenen"] for f in fotograflari_getir(tablo, kayit)):
            return
        kayit_kaydet(tablo, {alan: kayit[alan] for alan in ALANLAR[tablo]},
                     [{"gorsel": d, "yuklenen": 0} for d in dosyalar], kayit["id"])

    for urun in KATALOG:
        kayit = kayit_getir("urunler", slug=urun.get("slug") or slug_uret(urun["ad"]))
        if kayit is None:
            continue
        renkler = {slug_uret(ad): [f"urunler/{f}" for f in fotolar]
                   for ad, _kod, fotolar in urun.get("renkler", [])}
        yenile("urunler", kayit, [next(iter(renkler.values()))[0]] if renkler else [urun["gorsel"]])
        for renk in renkleri_getir(kayit["id"]):
            if renk["slug"] in renkler:
                yenile("renkler", renk, renkler[renk["slug"]])


def _katalogu_aktar() -> None:
    for slug, gorsel in ORNEKLER.items():
        _calistir("DELETE FROM urunler WHERE slug = ? AND gorsel = ? AND yuklenen = 0",
                  (slug, gorsel))

    def hazir(ad: str) -> dict:
        return {"gorsel": ad, "yuklenen": 0}

    for urun in reversed(KATALOG):
        slug = urun.get("slug") or slug_uret(urun["ad"])
        if kayit_getir("urunler", slug=slug):
            continue
        renkler = [(ad, kod, [hazir(f"urunler/{f}") for f in fotolar])
                   for ad, kod, fotolar in urun.get("renkler", [])]
        bilgi = {alan: urun.get(alan, "") for alan in ALANLAR["urunler"]}
        kapak = renkler[0][2][0] if renkler else hazir(urun["gorsel"])
        urun_id = kayit_kaydet("urunler", bilgi, [kapak], slug=slug)
        for ad, kod, fotolar in renkler:
            kayit_kaydet("renkler", {"ad": ad, "kod": kod, "trendyol": ""}, fotolar, urun_id=urun_id)


def _eksik_sutunlari_ekle(tablo: str) -> None:
    """Önceki sürümden kalan tabloya sonradan eklenen sütunları tamamlar."""
    var_olan = {satir["name"] for satir in _sorgu(f"PRAGMA table_info({tablo})")}
    for sutun in ALANLAR[tablo]:
        if sutun not in var_olan:
            _calistir(f"ALTER TABLE {tablo} ADD COLUMN {sutun} TEXT NOT NULL DEFAULT ''")


def _tablo_olustur(tablo: str, ilk_kayitlar: list[dict]) -> None:
    if _sorgu("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (tablo,)):
        _eksik_sutunlari_ekle(tablo)
        return
    sutunlar = ("slug", *ALANLAR[tablo], "gorsel")
    with closing(baglan()) as db, db:
        db.execute(
            f"""CREATE TABLE {tablo} (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   {", ".join(f"{s} TEXT NOT NULL" for s in sutunlar)},
                   yuklenen INTEGER NOT NULL,
                   UNIQUE (slug)
               )"""
        )
        db.executemany(
            f"""INSERT INTO {tablo} ({", ".join(sutunlar)}, yuklenen)
                VALUES ({", ".join(f":{s}" for s in sutunlar)}, 0)""",
            [{"slug": slug_uret(k["ad"]), "aciklama": "", **k} for k in reversed(ilk_kayitlar)],
        )


# --- Ürünler ve projeler --------------------------------------------------

def slug_uret(ad: str) -> str:
    """'LED'li Ayna' -> 'led-li-ayna'"""
    sade = unicodedata.normalize("NFKD", ad.replace("ı", "i").replace("İ", "i"))
    sade = "".join(h for h in sade if not unicodedata.combining(h)).lower()
    return re.sub(r"[^a-z0-9]+", "-", sade).strip("-") or "kayit"


def kayitlari_getir(tablo: str) -> list[sqlite3.Row]:
    """En son eklenen en başta."""
    return _sorgu(f"SELECT * FROM {tablo} ORDER BY id DESC")


def kayit_getir(tablo: str, *, slug: str | None = None,
                kayit_id: int | None = None) -> sqlite3.Row | None:
    sutun, deger = ("slug", slug) if slug is not None else ("id", kayit_id)
    satirlar = _sorgu(f"SELECT * FROM {tablo} WHERE {sutun} = ?", (deger,))
    return satirlar[0] if satirlar else None


def renkleri_getir(urun_id: int) -> list[sqlite3.Row]:
    return _sorgu("SELECT * FROM renkler WHERE urun_id = ? ORDER BY id", (urun_id,))


def renk_linklerini_kaydet(urun_id: int, linkler: dict[int, str]) -> None:
    with closing(baglan()) as db, db:
        db.executemany("UPDATE renkler SET trendyol = ? WHERE id = ? AND urun_id = ?",
                       [(link, renk_id, urun_id) for renk_id, link in linkler.items()])


def fotograflari_getir(tablo: str, kayit: sqlite3.Row) -> list[dict]:
    """Kapak başta olmak üzere kaydın bütün fotoğraf ve videoları."""
    digerleri = _sorgu(
        "SELECT gorsel, yuklenen FROM fotograflar WHERE tablo = ? AND kayit_id = ? ORDER BY id",
        (tablo, kayit["id"]),
    )
    return [
        {"gorsel": f["gorsel"], "yuklenen": f["yuklenen"], "video": video_mu(f["gorsel"])}
        for f in (kayit, *digerleri)
    ]


def video_mu(dosya_adi: str) -> bool:
    return dosya_adi.endswith((".mp4", ".webm"))


def _slug_dolu(tablo: str, slug: str, urun_id: int | None) -> bool:
    if urun_id is None:
        return kayit_getir(tablo, slug=slug) is not None
    return any(renk["slug"] == slug for renk in renkleri_getir(urun_id))


def kayit_kaydet(tablo: str, bilgi: dict, fotograflar: list[dict], kayit_id: int | None = None,
                 *, urun_id: int | None = None, slug: str = "") -> int:
    """Yeni kayıt ekler veya var olanı günceller, kaydın numarasını döndürür.

    İlk fotoğraf kapak olur. urun_id yalnızca renk eklerken verilir.
    """
    kapak, *digerleri = fotograflar
    degerler = {**bilgi, "gorsel": kapak["gorsel"], "yuklenen": kapak["yuklenen"]}
    if kayit_id is None:
        slug = slug or slug_uret(bilgi["ad"])
        if _slug_dolu(tablo, slug, urun_id):
            slug = f"{slug}-{secrets.token_hex(3)}"
        degerler["slug"] = slug
        if urun_id is not None:
            degerler["urun_id"] = urun_id

    with closing(baglan()) as db, db:
        if kayit_id is None:
            sutunlar = tuple(degerler)
            kayit_id = db.execute(
                f"""INSERT INTO {tablo} ({", ".join(sutunlar)})
                    VALUES ({", ".join(f":{s}" for s in sutunlar)})""", degerler
            ).lastrowid
        else:
            sutunlar = (*ALANLAR[tablo], "gorsel", "yuklenen")
            db.execute(
                f"UPDATE {tablo} SET {', '.join(f'{s} = :{s}' for s in sutunlar)} WHERE id = :id",
                {**degerler, "id": kayit_id},
            )
            db.execute("DELETE FROM fotograflar WHERE tablo = ? AND kayit_id = ?",
                       (tablo, kayit_id))
        db.executemany(
            "INSERT INTO fotograflar (tablo, kayit_id, gorsel, yuklenen) VALUES (?, ?, ?, ?)",
            [(tablo, kayit_id, f["gorsel"], f["yuklenen"]) for f in digerleri],
        )
    return kayit_id


def kayit_sil(tablo: str, kayit_id: int) -> None:
    if tablo == "urunler":
        for renk in renkleri_getir(kayit_id):
            kayit_sil("renkler", renk["id"])
    with closing(baglan()) as db, db:
        db.execute("DELETE FROM fotograflar WHERE tablo = ? AND kayit_id = ?", (tablo, kayit_id))
        db.execute(f"DELETE FROM {tablo} WHERE id = ?", (kayit_id,))


# --- Mesajlar -------------------------------------------------------------

def mesaj_ekle(form: dict) -> int:
    with closing(baglan()) as db, db:
        return db.execute(
            """INSERT INTO mesajlar (tarih, ad, eposta, telefon, konu, mesaj)
               VALUES (:tarih, :ad, :eposta, :telefon, :konu, :mesaj)""",
            {**form, "tarih": datetime.now().strftime("%Y-%m-%d %H:%M")},
        ).lastrowid


def mesaj_posta_durumu(mesaj_id: int, durum: str) -> None:
    """durum: "gitti" ya da postanın neden gitmediği. Boşsa hiç denenmemiştir."""
    _calistir("UPDATE mesajlar SET posta = ? WHERE id = ?", (durum, mesaj_id))


def mesajlari_getir() -> list[sqlite3.Row]:
    return _sorgu("SELECT * FROM mesajlar ORDER BY id DESC")


def mesaj_getir(mesaj_id: int) -> sqlite3.Row | None:
    satirlar = _sorgu("SELECT * FROM mesajlar WHERE id = ?", (mesaj_id,))
    return satirlar[0] if satirlar else None


def mesaj_sil(mesaj_id: int) -> None:
    _calistir("DELETE FROM mesajlar WHERE id = ?", (mesaj_id,))
