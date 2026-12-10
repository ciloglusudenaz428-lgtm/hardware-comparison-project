"""Kategori ve ozellik tanimlari.

Her ozellik: (anahtar, etiket, tip, hangisi_iyi, birim)
  tip        : "sayi" veya "metin"
  hangisi_iyi:  1 -> buyuk olan iyi, -1 -> kucuk olan iyi, 0 -> karsilastirilmaz
"""

KATEGORILER = {
    "CPU": {
        "ad": "İşlemciler",
        "ozellikler": [
            ("marka", "Marka", "metin", 0, ""),
            ("soket", "Soket", "metin", 0, ""),
            ("cekirdek", "Çekirdek sayısı", "sayi", 1, ""),
            ("thread", "Thread sayısı", "sayi", 1, ""),
            ("frekans", "Maks. frekans", "sayi", 1, "GHz"),
            ("onbellek", "Önbellek", "sayi", 1, "MB"),
            ("bellek", "Bellek desteği", "metin", 0, ""),
        ],
    },
    "RAM": {
        "ad": "Bellekler (RAM)",
        "ozellikler": [
            ("marka", "Marka", "metin", 0, ""),
            ("tip", "Tip", "metin", 0, ""),
            ("kapasite", "Kapasite", "sayi", 1, "GB"),
            ("hiz", "Hız", "sayi", 1, "MHz"),
            ("cl", "CL gecikme", "sayi", -1, ""),
            ("voltaj", "Voltaj", "sayi", -1, "V"),
            ("form", "Form", "metin", 0, ""),
            ("rgb", "RGB aydınlatma", "metin", 0, ""),
        ],
    },
    "SSD": {
        "ad": "SSD Diskler",
        "ozellikler": [
            ("marka", "Marka", "metin", 0, ""),
            ("arayuz", "Soket / arayüz", "metin", 0, ""),
            ("form", "Form", "metin", 0, ""),
            ("kapasite", "Kapasite", "sayi", 1, "GB"),
            ("okuma", "Okuma hızı", "sayi", 1, "MB/s"),
            ("yazma", "Yazma hızı", "sayi", 1, "MB/s"),
            ("nand", "NAND tipi", "metin", 0, ""),
        ],
    },
}

# Fiyat her kategoride ortak, en sona eklenir (dusuk olan iyi)
FIYAT = ("fiyat", "Fiyat", "sayi", -1, "₼")


def ozellik_listesi(kategori):
    return KATEGORILER[kategori]["ozellikler"] + [FIYAT]


def kategoriler_json():
    """Frontend'in formlari ve tablolari kurabilmesi icin kategori bilgisi."""
    sonuc = {}
    for kod, k in KATEGORILER.items():
        sonuc[kod] = {
            "ad": k["ad"],
            "ozellikler": [
                {"anahtar": a, "etiket": e, "tip": t, "iyi": i, "birim": b}
                for (a, e, t, i, b) in ozellik_listesi(kod)
            ],
        }
    return sonuc
