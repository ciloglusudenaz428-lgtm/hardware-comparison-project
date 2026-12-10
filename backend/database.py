"""SQLite veritabani islemleri (backend ve scraper ortak kullanir)."""
import json
import os
import sqlite3

DB_YOLU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "veritabani.db")

SEMA = """
CREATE TABLE IF NOT EXISTS urunler (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    kategori   TEXT NOT NULL,          -- CPU / RAM / SSD
    ad         TEXT NOT NULL,
    fiyat      REAL,                   -- AZN, bilinmiyorsa NULL
    url        TEXT,                   -- urunun sitedeki sayfasi
    resim      TEXT,                   -- backend/images altindaki dosya adi
    ozellikler TEXT NOT NULL DEFAULT '{}',  -- kategoriye gore degisen ozellikler (JSON)
    kaynak     TEXT NOT NULL DEFAULT 'manuel',  -- 'compstore' veya 'manuel'
    eklenme    TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
"""


def baglan():
    con = sqlite3.connect(DB_YOLU)
    con.row_factory = sqlite3.Row
    con.execute(SEMA)
    return con


def satir_to_dict(satir):
    d = dict(satir)
    d["ozellikler"] = json.loads(d["ozellikler"] or "{}")
    return d


def urunleri_getir(kategori=None, arama=None):
    sql, params = "SELECT * FROM urunler WHERE 1=1", []
    if kategori:
        sql += " AND kategori = ?"
        params.append(kategori)
    if arama:
        sql += " AND ad LIKE ?"
        params.append(f"%{arama}%")
    sql += " ORDER BY ad COLLATE NOCASE"
    with baglan() as con:
        return [satir_to_dict(s) for s in con.execute(sql, params)]


def urun_getir(urun_id):
    with baglan() as con:
        s = con.execute("SELECT * FROM urunler WHERE id = ?", (urun_id,)).fetchone()
        return satir_to_dict(s) if s else None


def urun_ekle(kategori, ad, fiyat=None, url=None, resim=None, ozellikler=None, kaynak="manuel"):
    with baglan() as con:
        cur = con.execute(
            "INSERT INTO urunler (kategori, ad, fiyat, url, resim, ozellikler, kaynak) VALUES (?,?,?,?,?,?,?)",
            (kategori, ad, fiyat, url, resim, json.dumps(ozellikler or {}, ensure_ascii=False), kaynak),
        )
        return cur.lastrowid


def urun_sil(urun_id):
    with baglan() as con:
        return con.execute("DELETE FROM urunler WHERE id = ?", (urun_id,)).rowcount > 0


def kaynaktan_temizle(kaynak):
    """Scraper yeniden calistiginda eski cekilen verileri siler (manuel eklenenler kalir)."""
    with baglan() as con:
        con.execute("DELETE FROM urunler WHERE kaynak = ?", (kaynak,))


def sayilar():
    with baglan() as con:
        return {s["kategori"]: s["n"] for s in con.execute("SELECT kategori, COUNT(*) n FROM urunler GROUP BY kategori")}
