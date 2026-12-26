"""Sitenin içeriği.

Hizmet veya iletişim bilgisi değişince bu dosya düzenlenir.
Ürünler ve projeler yönetim panelinden eklenir.
Boş bırakılan iletişim bilgileri (e-posta, adres, Trendyol) sitede gösterilmez.
"""

SITE = {
    "ad": "EMV Yapı Dekorasyon",
    "aciklama": (
        "Konut, ticari ve yapı projelerinde tasarım, planlama ve uygulamayı "
        "bir araya getiren iç mimarlık ve dekorasyon stüdyosu."
    ),
    "telefon": "0533 168 9077",
    "telefon_uluslararasi": "905331689077",
    "instagram": "emvyapidekorasyon",
    "eposta": "satis@emvdesinlab.info",
    "adres": "Kayışdağı Mahallesi, Akyazı Caddesi No: 94A, Ataşehir/İstanbul",
    "trendyol_url": "https://ty.gl/stcgpnt0i90ww",
}

HIZMETLER = [
    {
        "slug": "ic-mimari-tasarim",
        "ad": "İç Mimari Tasarım",
        "ozet": "Konut ve ticari mekân tasarımı",
        "aciklama": "Mekânın ölçüsünü, ışığını ve kullanım alışkanlığını birlikte ele alır; "
                    "yerleşim planından malzeme seçimine kadar tüm kararları tek projede toplarız.",
        "ikon": "plan",
    },
    {
        "slug": "uygulama-yapim",
        "ad": "Uygulama & Yapım",
        "ozet": "Projeden uygulamaya anahtar teslim",
        "aciklama": "Onaylanan projeyi sahada uygularız. Ustaların, malzemenin ve iş sırasının "
                    "takibi bizde olur; siz tek bir ekiple konuşursunuz.",
        "ikon": "katman",
    },
    {
        "slug": "3d-gorsellestirme",
        "ad": "3D Görselleştirme",
        "ozet": "Gerçekçi modelleme ve sunum",
        "aciklama": "Mekânınızı uygulamaya başlamadan önce üç boyutlu görürsünüz. "
                    "Renk, doku ve mobilya kararları sahada değil, ekranda netleşir.",
        "ikon": "kup",
    },
    {
        "slug": "mobilya-tasarimi",
        "ad": "Mobilya Tasarımı",
        "ozet": "Özgün, mekâna özel çözümler",
        "aciklama": "Standart ölçülerin uymadığı yerler için ölçüye özel dolap, ünite ve "
                    "oturma çözümleri tasarlarız.",
        "ikon": "koltuk",
    },
    {
        "slug": "yapi-projeleri",
        "ad": "Yapı Projeleri",
        "ozet": "Mimari proje, ruhsat ve tüm yapım süreçleri",
        "aciklama": "Mimari projenin hazırlanmasından ruhsat sürecine ve yapım aşamalarına kadar "
                    "yapının bütününü planlarız.",
        "ikon": "baret",
    },
    {
        "slug": "danismanlik",
        "ad": "Danışmanlık",
        "ozet": "Malzeme, bütçe ve planlama desteği",
        "aciklama": "Kendi ekibinizle ilerliyorsanız malzeme seçimi, bütçe ve iş planı "
                    "konularında yol gösteririz.",
        "ikon": "pusula",
    },
    {
        "slug": "ucretsiz-kesif",
        "ad": "Ücretsiz Keşif",
        "ozet": "Yerinde inceleme ve size özel teklif",
        "aciklama": "Projenizi yerinde inceliyor, ihtiyaçlarınızı değerlendirerek "
                    "size özel çözüm ve teklif hazırlıyoruz.",
        "ikon": "pano",
        "etiket": "Ücretsiz",
    },
    {
        "slug": "tadilat-renovasyon",
        "ad": "Tadilat & Renovasyon",
        "ozet": "Mevcut mekânlar için yenileme",
        "aciklama": "Mevcut mekânlarınızı modern, işlevsel ve estetik çözümlerle yeniliyor, "
                    "yaşam alanlarınıza değer katıyoruz.",
        "ikon": "alet",
    },
]

# Yalnızca ilk çalıştırmada veritabanına aktarılır; sonrası yönetim panelinden düzenlenir.
PROJELER = [
    {
        "ad": "Konut Projesi",
        "konum": "Ataşehir",
        "kategori": "Konut",
        "gorsel": "proje-konut.jpg",
    },
    {
        "ad": "Ticari Mekân",
        "konum": "Kadıköy",
        "kategori": "Ticari",
        "gorsel": "proje-ticari.jpg",
    },
    {
        "ad": "Yapı Projesi",
        "konum": "Çekmeköy",
        "kategori": "Yapı",
        "gorsel": "proje-yapi.jpg",
    },
]

KONULAR = ["Ücretsiz keşif", "Proje teklifi", "Ürün talebi", "İş birliği", "Diğer"]
