# Donanım Karşılaştırma (CPU · RAM · SSD)

compstore.az sitesindeki işlemci, RAM ve SSD ürünlerini **Python ile çeken**, bir **veritabanında saklayan**
ve **ayrı bir web arayüzünde** iki ürünü özellik özellik karşılaştıran küçük bir proje.

## Klasör yapısı

```
donanim-proje/
├── scraper/                 # 1) Veri çekme (Python)
│   ├── scraper.py           #    siteyi gezer, ürünleri ve resimleri indirir, veritabanına yazar
│   └── ayristirici.py       #    ürün açıklamasından özellikleri (çekirdek, hız, kapasite…) ayıklar
├── backend/                 # 2) Sunucu / REST API (Python + Flask + SQLite)
│   ├── app.py               #    API uç noktaları
│   ├── database.py          #    veritabanı işlemleri (listele, ekle, sil)
│   ├── kategoriler.py       #    kategori ve özellik tanımları
│   ├── veritabani.db        #    SQLite veritabanı (hazır dolu gelir)
│   └── images/              #    ürün resimleri
├── frontend/                # 3) Arayüz (HTML + CSS + JavaScript), backend'den ayrı çalışır
│   ├── index.html           #    Karşılaştırma sayfası
│   ├── urunler.html         #    Ürün listeleme sayfası (arama ve kategori filtresi)
│   ├── ekle.html            #    Ürün ekleme sayfası
│   ├── sil.html             #    Ürün silme sayfası
│   ├── css/style.css
│   └── js/                  #    api.js (backend bağlantısı) + her sayfanın kendi dosyası
└── requirements.txt
```

## Kurulum

Python 3.10 veya üstü gerekir.

```bash
pip install -r requirements.txt
```

## Çalıştırma

İki ayrı terminal açın (proje klasöründeyken):

**Terminal 1 – Backend (API):**
```bash
python backend/app.py
```
API `http://localhost:5000` adresinde çalışır.

**Terminal 2 – Frontend (arayüz):**
```bash
cd frontend
python -m http.server 8000
```
Tarayıcıda **http://localhost:8000** adresini açın.

> Frontend, backend'e `frontend/js/api.js` içindeki `API_URL` adresinden bağlanır.
> Backend başka bir adres/portta çalışıyorsa orayı değiştirin.

## Verileri yeniden çekmek

Veritabanı hazır dolu gelir. Siteden güncel veriyi çekmek için:

```bash
python scraper/scraper.py            # ürünler + resimler
python scraper/scraper.py --resimsiz # sadece ürün bilgileri
```

Scraper, daha önce siteden çekilmiş ürünleri silip yeniden yazar; **elle eklenen ürünlere dokunmaz**.

## API uç noktaları

| Yöntem | Adres | Açıklama |
|---|---|---|
| GET | `/api/kategoriler` | Kategoriler ve özellik tanımları |
| GET | `/api/urunler?kategori=CPU&q=ryzen` | Ürün listesi (kategori ve arama filtresi) |
| GET | `/api/urunler/<id>` | Tek ürün |
| POST | `/api/urunler` | Ürün ekle (JSON gövde) |
| DELETE | `/api/urunler/<id>` | Ürün sil |
| GET | `/api/karsilastir?a=<id>&b=<id>` | İki ürünü karşılaştır, her özellikte hangisinin iyi olduğunu döndürür |

Örnek ekleme isteği:
```json
{ "kategori": "RAM", "ad": "Kingston Fury 32GB DDR5 6000", "fiyat": 250,
  "ozellikler": { "tip": "DDR5", "kapasite": 32, "hiz": 6000, "cl": 30 } }
```

## Veritabanı tablosu

`urunler`: `id`, `kategori` (CPU/RAM/SSD), `ad`, `fiyat`, `url`, `resim`, `ozellikler` (JSON), `kaynak` (compstore/manuel), `eklenme`

Özellikler kategoriye göre değiştiği için tek bir JSON sütununda tutulur; hangi kategoride hangi özelliklerin
olduğu `backend/kategoriler.py` dosyasında tanımlıdır. Karşılaştırmada her sayısal özellik için
"büyük olan mı iyi, küçük olan mı" bilgisi de oradadır (örneğin hız ↑ iyi, fiyat ↓ iyi).

## Notlar

- Fiyatlar AZN (₼) cinsindendir. Site birçok üründe fiyat yayımlamıyor ("mağazadan sorun"); bu ürünlerde fiyat boştur.
- Site işlemcilerin çoğunda çekirdek/thread sayısı ve soket bilgisini yazmıyor; bunlar model numarasından
  (üretici verilerine göre) `scraper/ayristirici.py` içindeki tablolarla tamamlanır.
- Ürün bilgileri ve resimleri compstore.az'a aittir; proje eğitim amaçlıdır.

## İnternette yayınlama (GitHub Pages + Render)

- **Frontend → GitHub Pages:** `.github/workflows/pages.yml`, `main` dalına her gönderimde `frontend/` klasörünü yayınlar.
  Bir kereliğine: repo **Settings → Pages → Source: GitHub Actions** seçilmeli.
  Adres: `https://<kullanici>.github.io/hardware-comparison-project/`
- **Backend → Render:** `render.yaml` ile kurulur (Render'da **New → Blueprint**, bu repoyu seç).
  Servis adresi `frontend/js/api.js` içindeki `RENDER_URL` ile aynı olmalı.
- Render ücretsiz planında sunucu boşta kalınca uyur (ilk açılış ~1 dk sürer) ve disk kalıcı değildir:
  sitede eklenen/silinen ürünler sunucu yeniden başlayınca ilk hâline döner.
