"""compstore.az sitesinden CPU, RAM ve SSD urunlerini ceker ve veritabanina yazar.

Calistirma (proje klasorunden):  python scraper/scraper.py
  --resimsiz   resimleri indirmeden calisir
"""
import os
import re
import sys
import time

import requests
from bs4 import BeautifulSoup

# backend klasorundeki veritabani modulunu kullan
PROJE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJE, "backend"))
import database as db  # noqa: E402

from ayristirici import cpu_ayristir, ram_ayristir, ssd_ayristir, temizle  # noqa: E402

SITE = "https://compstore.az"
RESIM_KLASORU = os.path.join(PROJE, "backend", "images")
BASLIK = {"User-Agent": "Mozilla/5.0 (ogrenci projesi - donanim karsilastirma)"}

# kategori -> sitedeki kategori sayfalari
KAYNAKLAR = {
    "CPU": ["amd-prosessor", "processori-intel"],
    "RAM": ["ddr5-ram-bakida", "ram-dlya-noutbuka"],
    "SSD": ["ssd-zhestkie-diski"],
}

oturum = requests.Session()
oturum.headers.update(BASLIK)


def sayfa_getir(url):
    yanit = oturum.get(url, timeout=40)
    yanit.raise_for_status()
    return BeautifulSoup(yanit.text, "html.parser")


def sayfa_linkleri(soup, slug):
    """Kategorinin tum sayfa numaralarini (s=1,2,...) bulur."""
    taxonomy = None
    sayfalar = {1}
    for a in soup.select("a.page-link[href]"):
        if x := re.search(r"taxonomy_id=(\d+)", a["href"]):
            taxonomy = x.group(1)
        if x := re.search(r"[?&]s=(\d+)", a["href"]):
            sayfalar.add(int(x.group(1)))
    if not taxonomy:
        return [f"{SITE}/kateqoriya/{slug}.html"]
    return [f"{SITE}/kateqoriya/{slug}.html?action=yes&taxonomy_id={taxonomy}&taxonomy_page=kateqoriya&s={n}"
            for n in range(1, max(sayfalar) + 1)]


def resim_adresi(img):
    """Site resimleri gec yukluyor (lazy load): asil adres data-compstore-src icinde olabilir."""
    if img is None:
        return None
    for oznitelik in ("data-compstore-src", "data-src", "src"):
        deger = img.get(oznitelik)
        if deger and not deger.startswith("data:"):
            return deger
    return None


def urunleri_ayikla(soup):
    """Bir liste sayfasindaki urun kartlarini okur."""
    for kart in soup.select("li.product"):
        baslik = kart.select_one("h5 a")
        if not baslik:
            continue
        ozet = kart.select_one(".product-excerpt a")
        fiyat = kart.select_one(".final-price")
        resim = kart.select_one(".product-thumbnail img")
        ozet_metni = ozet.get_text(" ", strip=True) if ozet else ""
        if "Bakıda" in ozet_metni or "modelinin" in ozet_metni:  # sadece reklam metni, ozellik yok
            ozet_metni = ""
        yield {
            "ad": re.sub(r"\s+", " ", baslik.get_text(strip=True).replace("™", "").replace("®", "")),
            "url": baslik["href"],
            "ozet": ozet_metni,
            "fiyat": float(fiyat.get_text(strip=True).replace(" ", "").replace(",", ".")) if fiyat else None,
            "resim": resim_adresi(resim),
        }


def resim_indir(yol):
    if not yol:
        return None
    dosya = os.path.basename(yol.split("?")[0])
    hedef = os.path.join(RESIM_KLASORU, dosya)
    if not os.path.exists(hedef):
        try:
            r = oturum.get(SITE + yol if yol.startswith("/") else yol, timeout=40)
            r.raise_for_status()
            with open(hedef, "wb") as f:
                f.write(r.content)
        except requests.RequestException as e:
            print("   resim indirilemedi:", dosya, e)
            return None
    return dosya


def main():
    resimli = "--resimsiz" not in sys.argv
    os.makedirs(RESIM_KLASORU, exist_ok=True)
    db.kaynaktan_temizle("compstore")  # eski cekilen veriyi sil, manuel eklenenler kalsin
    toplam = 0
    for kategori, sluglar in KAYNAKLAR.items():
        gorulen = set()
        for slug in sluglar:
            ilk = sayfa_getir(f"{SITE}/kateqoriya/{slug}.html")
            for i, url in enumerate(sayfa_linkleri(ilk, slug)):
                soup = ilk if i == 0 else sayfa_getir(url)
                for u in urunleri_ayikla(soup):
                    if u["url"] in gorulen:
                        continue
                    gorulen.add(u["url"])
                    if kategori == "CPU":
                        ozellik = cpu_ayristir(u["ad"], u["ozet"])
                    elif kategori == "RAM":
                        ozellik = ram_ayristir(u["ad"], u["ozet"], laptop=(slug == "ram-dlya-noutbuka"))
                    else:
                        ozellik = ssd_ayristir(u["ad"], u["ozet"])
                    db.urun_ekle(kategori, u["ad"], fiyat=u["fiyat"], url=u["url"],
                                 resim=resim_indir(u["resim"]) if resimli else None,
                                 ozellikler=temizle(ozellik), kaynak="compstore")
                print(f"{kategori:4} {slug} sayfa {i + 1}: toplam {len(gorulen)} ürün")
                time.sleep(0.5)  # siteyi yormamak icin kisa bekleme
        toplam += len(gorulen)
    print(f"Bitti: {toplam} ürün veritabanına yazıldı -> {db.DB_YOLU}")


if __name__ == "__main__":
    main()
