# EMV Yapı Dekorasyon web sitesi

Python (Flask), HTML, CSS ve JavaScript ile yazılmış çok sayfalı site. Python 3.10 veya üstü gerekir.

## Çalıştırma

Windows (VS Code terminali):

    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python app.py

macOS / Linux:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python app.py

Tarayıcıda http://127.0.0.1:5000 adresini açın. Durdurmak için terminalde Ctrl+C.

## Yönetim paneli

Şifreyi bir kez belirleyin (aynı komut şifreyi değiştirir):

    .venv\Scripts\python -m flask sifre

Panel tahmin edilemeyen bir adrestedir, sitede linki yoktur. Adresi görmek için:

    .venv\Scripts\python -m flask panel

Adres başkasının eline geçerse sonuna `--yenile` ekleyip çalıştırın, sonra siteyi yeniden başlatın.
Projeler, ürünler ve formdan gelen mesajlar panelden yönetilir.

## Form mesajlarını postayla alma

    .venv\Scripts\python -m flask posta

Komut alıcıyı, gönderen hesabı ve şifresini sorar, deneme postası gönderir. Ayar `instance/posta.json` içinde durur.

## Dosyalar

| Dosya | Görevi |
|---|---|
| `app.py` | Sayfa adresleri ve iletişim formu |
| `yonetim.py` | Yönetim paneli |
| `video.py` | Yüklenen videoların denetimi |
| `veritabani.py` | Ürün, proje ve mesaj kayıtları |
| `posta.py` | Form mesajlarını e-posta ile iletme |
| `guvenlik.py` | Şifre, oturum ve form koruması |
| `veriler.py` | Hizmetler, iletişim bilgileri |
| `katalog_verisi.py` | Veritabanına bir kez aktarılan ilk ürünler |
| `diller.py` | Dil menüsündeki seçenekler |
| `templates/base.html` | Bütün sayfalarda ortak menü ve alt bilgi |
| `templates/_parcalar.html` | Ortak ikonlar, logo, ürün ve proje kartları |
| `templates/*.html` | Sayfaların kendisi |
| `templates/yonetim/` | Panelin sayfaları |
| `static/css/` | Tasarım ve ekran uyumu |
| `static/js/detay.js` | Açılır pencere, renk seçimi ve fotoğraf galerisi |
| `static/js/filtre.js` | Kategori filtresi ve arama |
| `static/js/iletisim.js` | Form doğrulama |
| `static/js/dil.js` | Dil menüsü (çeviriyi Google Çeviri yapar, internet gerekir) |

## Yedekleme

`instance` klasöründe ürünler, projeler, yüklenen fotoğraflar, müşteri mesajları, şifreler ve panelin adresi bulunur. Düzenli yedekleyin, kimseyle paylaşmayın. Sitenin kodunu güncellerken bu klasörü silmeyin.

## Yayına alma (Namecheap, cPanel)

1. cPanel > **Manage Shell**: SSH'ı açın.
2. cPanel > **Setup Python App**: Python 3.13, Application root `emvyapi`, Application URL alan adınız.
3. `yayin\ilk-kurulum.bat` dosyasını bir kez çalıştırın.

Sonrasında:

| Dosya | Görevi |
|---|---|
| `yayinla.bat` | Kod değişikliklerini yayına alır. Yeni kod açılmazsa site eski hâliyle kalır |
| `geri-al.bat` | Son yayınlanan değişikliği geri alır |
| `yedek-al.bat` | Canlı sitedeki ürünleri, fotoğrafları ve mesajları bilgisayara indirir |

Ürünler, fotoğraflar ve şifreler (`instance`) kodla birlikte gönderilmez, sunucudaki kayıtlar değişmez.
