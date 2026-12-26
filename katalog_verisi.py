"""Veritabanına bir kez aktarılan ürün kataloğu.

Sonraki değişiklikler yönetim panelinden yapılır; bu dosyayı değiştirmek siteyi etkilemez.
"""

# Tasarım aşamasında kullanılan çizim görselli örnekler. Dokunulmadıysa silinir.
ORNEKLER = {
    "akustik-panel": "urun-akustik-panel.jpg",
    "mdf-lambri": "urun-mdf-lambri.jpg",
}

# renkler: (ad, renk kodu, static/img/urunler içindeki fotoğraflar)
KATALOG = [
    {
        "ad": "Akustik Duvar Paneli",
        "kategori": "Akustik Paneller",
        "olcu": "60 x 275 cm",
        "kalinlik": "6 mm MDF + 3 mm keçe",
        "malzeme": "E1 sınıfı MDF, akustik keçe",
        "kullanim": "Duvar ve tavan",
        "aciklama": "Mekânlarınıza doğal bir görünüm ve akustik konfor kazandırır.",
        "maddeler": "Ses yalıtımlı esnek keçe\nLED montajına uygun\n"
                    "Silikonla kolay montaj, delme gerektirmez\nDarbeye karşı dayanıklı\n"
                    "Üç tarafı kaplı yüzey",
        "renkler": [
            ("Anadolu Ceviz", "#9e4c1b", ["koyu/akustik-anadolu-ceviz-1.webp", "koyu/akustik-anadolu-ceviz-2.webp", "koyu/akustik-anadolu-ceviz-3.webp"]),
            ("Koyu Taş Gri", "#575756", ["koyu/akustik-koyu-tas-gri-1.webp", "koyu/akustik-koyu-tas-gri-2.webp", "koyu/akustik-koyu-tas-gri-3.webp", "koyu/akustik-koyu-tas-gri-4.webp"]),
            ("Natural Oak", "#e0ae7f", ["koyu/akustik-natural-oak-1.webp", "koyu/akustik-natural-oak-2.webp", "koyu/akustik-natural-oak-3.webp", "koyu/akustik-natural-oak-4.webp"]),
            ("New Grey", "#d8d7d8", ["koyu/akustik-new-grey-1.webp", "koyu/akustik-new-grey-2.webp", "koyu/akustik-new-grey-3.webp", "koyu/akustik-new-grey-4.webp"]),
            ("Noce Marina", "#725644", ["koyu/akustik-noce-marina-1.webp", "koyu/akustik-noce-marina-2.webp", "koyu/akustik-noce-marina-3.webp", "koyu/akustik-noce-marina-4.webp"]),
            ("Siyah", "#2d2c2c", ["koyu/akustik-siyah-1.webp", "koyu/akustik-siyah-2.webp", "koyu/akustik-siyah-3.webp"]),
            ("Taş Gri", "#979693", ["koyu/akustik-tas-gri-1.webp", "koyu/akustik-tas-gri-2.webp", "koyu/akustik-tas-gri-3.webp", "koyu/akustik-tas-gri-4.webp"]),
            ("Teak", "#d57f2f", ["koyu/akustik-teak-1.webp", "koyu/akustik-teak-2.webp", "koyu/akustik-teak-3.webp"]),
            ("Traverten", "#ebd6bd", ["koyu/akustik-traverten-1.webp", "koyu/akustik-traverten-2.webp", "koyu/akustik-traverten-3.webp", "koyu/akustik-traverten-4.webp"]),
        ],
    },
    {
        "ad": "MDF Lambri Duvar Paneli",
        "kategori": "MDF Lambri Paneller",
        "olcu": "12 x 280 cm",
        "kalinlik": "12 mm",
        "malzeme": "MDF, kaplamalı yüzey",
        "kullanim": "Salon, TV arkası, ofis, tavan",
        "aciklama": "",
        "maddeler": "Doğal ahşap görünümü\nKolay uygulama\nDarbeye dayanıklı\n"
                    "Neme karşı dayanıklı\nUV koruyucu kaplama",
        "renkler": [
            ("Anadolu Ceviz", "#815431", ["koyu/lambri-anadolu-ceviz-1.webp", "koyu/lambri-anadolu-ceviz-2.webp", "koyu/lambri-anadolu-ceviz-3.webp"]),
            ("Antrasit", "#3f3f43", ["koyu/lambri-antrasit-1.webp", "koyu/lambri-antrasit-2.webp", "koyu/lambri-antrasit-3.webp"]),
            ("Asos", "#ce9f66", ["koyu/lambri-asos-1.webp", "koyu/lambri-asos-2.webp", "koyu/lambri-asos-3.webp"]),
            ("Aytaşı", "#f0eae1", ["koyu/lambri-aytasi-1.webp", "koyu/lambri-aytasi-2.webp", "koyu/lambri-aytasi-3.webp"]),
            ("Beyaz", "#eae9ea", ["koyu/lambri-beyaz-1.webp", "koyu/lambri-beyaz-2.webp", "koyu/lambri-beyaz-3.webp"]),
            ("Buz Gri", "#aeafad", ["koyu/lambri-buz-gri-1.webp", "koyu/lambri-buz-gri-2.webp", "koyu/lambri-buz-gri-3.webp"]),
            ("Çam Yeşili", "#5c7b62", ["koyu/lambri-cam-yesili-1.webp", "koyu/lambri-cam-yesili-2.webp", "koyu/lambri-cam-yesili-3.webp"]),
            ("Çöl Kumu", "#ecdbc8", ["koyu/lambri-col-kumu-1.webp", "koyu/lambri-col-kumu-2.webp", "koyu/lambri-col-kumu-3.webp"]),
            ("Fırtına Gri", "#3f3f41", ["koyu/lambri-firtina-gri-1.webp", "koyu/lambri-firtina-gri-2.webp", "koyu/lambri-firtina-gri-3.webp"]),
            ("Kum Beji", "#a7a195", ["koyu/lambri-kum-beji-1.webp", "koyu/lambri-kum-beji-2.webp", "koyu/lambri-kum-beji-3.webp"]),
            ("Sahra Krem", "#e8dad2", ["koyu/lambri-sahra-krem-1.webp", "koyu/lambri-sahra-krem-2.webp", "koyu/lambri-sahra-krem-3.webp"]),
            ("Saten Mocha", "#9b8170", ["koyu/lambri-saten-mocha-1.webp", "koyu/lambri-saten-mocha-2.webp", "koyu/lambri-saten-mocha-3.webp"]),
            ("Seul", "#be8d52", ["koyu/lambri-seul-1.webp", "koyu/lambri-seul-2.webp", "koyu/lambri-seul-3.webp"]),
            ("Su Yeşili", "#acbead", ["koyu/lambri-su-yesili-1.webp", "koyu/lambri-su-yesili-2.webp", "koyu/lambri-su-yesili-3.webp"]),
            ("Teak", "#dcaa66", ["koyu/lambri-teak-1.webp", "koyu/lambri-teak-2.webp", "koyu/lambri-teak-3.webp"]),
        ],
    },
    {
        "ad": "LED'li Ayna",
        "slug": "led-ayna",
        "kategori": "Ayna & Aydınlatma",
        "olcu": "Ø 80 cm",
        "aciklama": "Arkadan aydınlatmalı yuvarlak ayna. Banyo, antre ve makyaj köşesinde "
                    "yumuşak bir çevre ışığı verir.",
        "gorsel": "urun-led-ayna.jpg",
    },
    {
        "ad": "AcryChem Liquid Nail P300",
        "kategori": "Montaj Yapıştırıcıları",
        "olcu": "300 ml",
        "kullanim": "Panel ve lambri montajı",
        "maddeler": "Güçlü yapışma\nHızlı kuruma\nEsnek yapı\nHava koşullarına dayanıklı",
        "gorsel": "urunler/koyu/acrychem-liquid-nail-p300.webp",
    },
    {
        "ad": "Selsil Ultra Tack Montaj Yapıştırıcı",
        "kategori": "Montaj Yapıştırıcıları",
        "kullanim": "Panel ve lambri montajı",
        "maddeler": "Yüksek ilk tutunma\nGüçlü yapışma\nÇok amaçlı kullanım\nBoyanabilir",
        "gorsel": "urunler/koyu/selsil-ultra-tack.webp",
    },
]
