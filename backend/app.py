"""Flask REST API (backend).

Calistirma:  python backend/app.py   ->  http://localhost:5000

Uc noktalar:
  GET    /api/kategoriler                 kategori ve ozellik tanimlari
  GET    /api/urunler?kategori=CPU&q=...  urun listesi
  GET    /api/urunler/<id>                tek urun
  POST   /api/urunler                     urun ekle (JSON)
  DELETE /api/urunler/<id>                urun sil
  GET    /api/karsilastir?a=<id>&b=<id>   iki urunu karsilastir
  GET    /images/<dosya>                  urun resimleri
"""
import os

from flask import Flask, jsonify, request, send_from_directory

import database as db
from kategoriler import KATEGORILER, kategoriler_json, ozellik_listesi

app = Flask(__name__)
RESIM_KLASORU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
# Sunucuya (PythonAnywhere vb.) yuklendiginde tek adresten acilabilmesi icin
# frontend klasorunu de yayinliyoruz. Yerelde frontend yine ayri calisabilir.
FRONTEND_KLASORU = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")


# Frontend ayri bir adreste (ornegin localhost:8000) calistigi icin CORS izni veriyoruz
@app.after_request
def cors(yanit):
    yanit.headers["Access-Control-Allow-Origin"] = "*"
    yanit.headers["Access-Control-Allow-Methods"] = "GET, POST, DELETE, OPTIONS"
    yanit.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return yanit


def hata(mesaj, kod=400):
    return jsonify({"hata": mesaj}), kod


def urun_cikti(u):
    """Veritabani satirini frontend'e gonderilecek bicime getirir."""
    u = dict(u)
    u["resim_url"] = f"/images/{u['resim']}" if u.get("resim") else None
    return u


@app.get("/api/kategoriler")
def kategoriler():
    return jsonify({"kategoriler": kategoriler_json(), "sayilar": db.sayilar()})


@app.get("/api/urunler")
def urun_listesi():
    kategori = request.args.get("kategori")
    if kategori and kategori not in KATEGORILER:
        return hata("Geçersiz kategori")
    urunler = db.urunleri_getir(kategori, request.args.get("q"))
    return jsonify([urun_cikti(u) for u in urunler])


@app.get("/api/urunler/<int:urun_id>")
def urun_detay(urun_id):
    u = db.urun_getir(urun_id)
    return jsonify(urun_cikti(u)) if u else hata("Ürün bulunamadı", 404)


@app.post("/api/urunler")
def urun_ekle():
    veri = request.get_json(silent=True) or {}
    kategori = veri.get("kategori")
    ad = (veri.get("ad") or "").strip()
    if kategori not in KATEGORILER:
        return hata("Geçersiz kategori")
    if not ad:
        return hata("Ürün adı zorunlu")

    ozellikler = {}
    for anahtar, etiket, tip, _, _ in KATEGORILER[kategori]["ozellikler"]:
        deger = veri.get("ozellikler", {}).get(anahtar)
        if deger in (None, ""):
            continue
        if tip == "sayi":
            try:
                deger = float(deger)
            except (TypeError, ValueError):
                return hata(f"{etiket} sayı olmalı")
        ozellikler[anahtar] = deger

    fiyat = veri.get("fiyat")
    if fiyat in (None, ""):
        fiyat = None
    else:
        try:
            fiyat = float(fiyat)
        except (TypeError, ValueError):
            return hata("Fiyat sayı olmalı")

    yeni_id = db.urun_ekle(kategori, ad, fiyat=fiyat, url=veri.get("url") or None, ozellikler=ozellikler)
    return jsonify(urun_cikti(db.urun_getir(yeni_id))), 201


@app.route("/api/urunler/<int:urun_id>", methods=["DELETE"])
def urun_sil(urun_id):
    return jsonify({"silindi": urun_id}) if db.urun_sil(urun_id) else hata("Ürün bulunamadı", 404)


@app.get("/api/karsilastir")
def karsilastir():
    a, b = db.urun_getir(request.args.get("a", type=int)), db.urun_getir(request.args.get("b", type=int))
    if not a or not b:
        return hata("İki geçerli ürün seçilmeli")
    if a["kategori"] != b["kategori"]:
        return hata("Farklı kategorideki ürünler karşılaştırılamaz")

    satirlar, puan_a, puan_b = [], 0, 0
    for anahtar, etiket, tip, iyi, birim in ozellik_listesi(a["kategori"]):
        va = a["fiyat"] if anahtar == "fiyat" else a["ozellikler"].get(anahtar)
        vb = b["fiyat"] if anahtar == "fiyat" else b["ozellikler"].get(anahtar)
        kazanan = None
        if tip == "sayi" and iyi and va is not None and vb is not None and va != vb:
            kazanan = "a" if (va > vb) == (iyi > 0) else "b"
            if kazanan == "a":
                puan_a += 1
            else:
                puan_b += 1
        satirlar.append({"etiket": etiket, "birim": birim, "tip": tip, "a": va, "b": vb, "kazanan": kazanan})

    genel = None if puan_a == puan_b else ("a" if puan_a > puan_b else "b")
    return jsonify({"a": urun_cikti(a), "b": urun_cikti(b), "satirlar": satirlar,
                    "puan": {"a": puan_a, "b": puan_b}, "genel_kazanan": genel})


@app.get("/images/<path:dosya>")
def resim(dosya):
    return send_from_directory(RESIM_KLASORU, dosya)


@app.route("/")
def ana_sayfa():
    return send_from_directory(FRONTEND_KLASORU, "index.html")


@app.route("/<path:dosya>")
def frontend_dosyasi(dosya):
    return send_from_directory(FRONTEND_KLASORU, dosya)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
