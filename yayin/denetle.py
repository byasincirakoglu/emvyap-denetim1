"""Yeni kod yayına girmeden önce sayfaların açıldığını denetler."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import guvenlik  # noqa: E402
from app import app  # noqa: E402

SAYFALAR = ["/", "/hizmetler", "/projeler", "/urunler", "/hakkimizda", "/iletisim",
            f"/{guvenlik.panel_adresi()}/giris"]

istemci = app.test_client()
bozuk = [s for s in SAYFALAR if istemci.get(s).status_code != 200]
if bozuk:
    sys.exit(f"Acilmayan sayfa sayisi: {len(bozuk)}")
