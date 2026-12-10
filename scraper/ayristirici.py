"""Sitedeki kisa ozellik metninden (ornegin "LGA1700 | 3.4 GHz | 33 MB Cache")
ozellikleri ayiklayan fonksiyonlar."""
import re

# Site cogu islemcide cekirdek/thread ve soketi yazmiyor. Bu bilgiler model
# numarasindan (uretici verilerine gore) tamamlanir.
INTEL = {  # model no -> (cekirdek, thread, soket)
    "245": (14, 14, "LGA1851"), "265": (20, 20, "LGA1851"), "285": (24, 24, "LGA1851"),
    "14900": (24, 32, "LGA1700"), "14700": (20, 28, "LGA1700"), "14600": (14, 20, "LGA1700"), "14400": (10, 16, "LGA1700"),
    "13900": (24, 32, "LGA1700"), "13700": (16, 24, "LGA1700"), "13400": (10, 16, "LGA1700"), "13100": (4, 8, "LGA1700"),
    "12900": (16, 24, "LGA1700"), "12700": (12, 20, "LGA1700"), "12600": (10, 16, "LGA1700"), "12400": (6, 12, "LGA1700"), "12100": (4, 8, "LGA1700"),
    "11900": (8, 16, "LGA1200"), "11700": (8, 16, "LGA1200"), "11600": (6, 12, "LGA1200"), "11400": (6, 12, "LGA1200"),
    "10900": (10, 20, "LGA1200"), "10850": (10, 20, "LGA1200"), "10700": (8, 16, "LGA1200"), "10600": (6, 12, "LGA1200"),
    "10400": (6, 12, "LGA1200"), "10100": (4, 8, "LGA1200"),
    "9900": (8, 16, "LGA1151"), "9700": (8, 8, "LGA1151"), "9600": (6, 6, "LGA1151"), "9400": (6, 6, "LGA1151"), "9100": (4, 4, "LGA1151"),
    "9820X": (10, 20, "LGA2066"), "10900X": (10, 20, "LGA2066"), "7900X": (10, 20, "LGA2066"), "7800X": (6, 12, "LGA2066"), "7740X": (4, 8, "LGA2066"),
    "8700": (6, 12, "LGA1151"), "8086": (6, 12, "LGA1151"), "8600": (6, 6, "LGA1151"), "8400": (6, 6, "LGA1151"), "8100": (4, 4, "LGA1151"),
    "7700": (4, 8, "LGA1151"), "7600": (4, 4, "LGA1151"), "7500": (4, 4, "LGA1151"), "7100": (2, 4, "LGA1151"),
    "6800": (6, 12, "LGA2011-3"), "6700": (4, 8, "LGA1151"), "6500": (4, 4, "LGA1151"), "6100": (2, 4, "LGA1151"),
    "4790": (4, 8, "LGA1150"), "4690": (4, 4, "LGA1150"), "4670": (4, 4, "LGA1150"), "4770": (4, 8, "LGA1150"),
    "4460": (4, 4, "LGA1150"), "4440": (4, 4, "LGA1150"), "4130": (2, 4, "LGA1150"), "3250": (2, 2, "LGA1150"),
    "3570": (4, 4, "LGA1155"), "3240": (2, 4, "LGA1155"), "2600": (4, 8, "LGA1155"), "2400": (4, 4, "LGA1155"), "2100": (2, 4, "LGA1155"),
    "3820": (4, 8, "LGA2011"), "2620": (6, 12, "LGA2011"),
}
AMD = {  # model no -> (cekirdek, thread, maks. frekans GHz)
    "9600": (6, 12, 5.2), "9950": (16, 32, 5.7), "9900": (12, 24, 5.6), "9850": (8, 16, 5.6), "9800": (8, 16, 5.2), "9700": (8, 16, 5.5),
    "8400": (6, 12, 4.7), "7950": (16, 32, 5.7), "7800": (8, 16, 5.0), "7700": (8, 16, 5.4), "7600": (6, 12, 5.1), "7500": (6, 12, 5.0),
    "5950": (16, 32, 4.9), "5900": (12, 24, 4.8), "5800": (8, 16, 4.7), "5700": (8, 16, 4.6), "5600": (6, 12, 4.6), "5500": (6, 12, 4.2),
    "3970": (32, 64, 4.5), "3950": (16, 32, 4.7), "3900": (12, 24, 4.6), "3800": (8, 16, 4.5), "3700": (8, 16, 4.4), "3600": (6, 12, 4.2),
    "3400": (4, 8, 4.2), "3200": (4, 4, 4.0), "2700": (8, 16, 4.1), "2600": (6, 12, 3.9), "1800": (8, 16, 4.0), "1700": (8, 16, 3.8), "1600": (6, 12, 3.6),
}
AMD_OZEL_FREKANS = {"9600X": 5.4, "7600X": 5.3, "7700X": 5.4, "5600G": 4.4, "3600X": 4.4, "2700X": 4.3,
                    "9950X3D2": 5.6, "9900X3D": 5.5, "9700X": 5.5, "3900XT": 4.7}
BELLEK = {"AM5": "DDR5", "LGA1851": "DDR5", "LGA1700": "DDR4/DDR5", "AM4": "DDR4", "LGA1200": "DDR4", "LGA1151": "DDR4",
          "LGA2066": "DDR4", "LGA2011-3": "DDR4", "sTRX4": "DDR4", "LGA1150": "DDR3", "LGA1155": "DDR3", "LGA2011": "DDR3"}
MARKALAR = ["Kingston", "Corsair", "G.Skill", "Team Group", "TeamGroup", "Crucial", "Samsung", "Lexar", "MSI", "Patriot", "ADATA",
            "XPG", "Western Digital", "WD", "Seagate", "Gigabyte", "Apacer", "Transcend", "Hikvision", "Netac", "Silicon Power",
            "Micron", "Sandisk", "Toshiba", "HP", "Asus", "PNY", "Goodram", "Verbatim", "Twinmos", "KingSpec", "Intel", "Hynix",
            "Kioxia", "Lenovo", "Dell", "Acer"]


def sayi(metin):
    return float(metin.replace(",", ".").replace(" ", ""))


def marka_bul(ad):
    for m in MARKALAR:
        if m.lower() in ad.lower():
            return {"Team Group": "TeamGroup", "WD": "Western Digital"}.get(m, m)
    return None


def cpu_ayristir(ad, ozet):
    m = {"marka": "AMD" if re.search(r"AMD|Ryzen", ad) else "Intel"}
    metin = f"{ad} | {ozet}"
    if (x := re.search(r"(\d+(?:\.\d+)?)\s*(?:MB|M)\s*(?:Intel Smart )?Cache", metin)) or (x := re.search(r"(\d+(?:\.\d+)?)\s*MB\s*L3", metin)):
        m["onbellek"] = sayi(x.group(1))
    if m["marka"] == "Intel":
        if x := re.search(r"(?:Max Turbo Frequency|up to)\s*([\d.]+)\s*GHz", metin):
            m["frekans"] = sayi(x.group(1))
        no = None
        if x := re.search(r"(\d{4,5}X)\b", ad):
            no = x.group(1) if x.group(1) in INTEL else None
        if not no and (x := re.search(r"(?:i[3579][- ]|Ultra [579] Processor |Pentium Processor G|Xeon E5-)(\d{3,5})", ad)):
            no = x.group(1)
        if no in INTEL:
            m["cekirdek"], m["thread"], m["soket"] = INTEL[no]
    else:
        if x := re.search(r"\b(AM[45]|sTRX4)\b", metin):
            m["soket"] = x.group(1)
        elif "ThreadRipper" in ad or "Threadripper" in ad:
            m["soket"] = "sTRX4"
        if (x := re.search(r"(?:Ryzen \d |Ryzen |ThreadRipper )(\d{4})", ad, re.I)) and x.group(1) in AMD:
            m["cekirdek"], m["thread"], m["frekans"] = AMD[x.group(1)]
        if (x := re.search(r"(\d{4}(?:X3D2|X3D|XT|X|G))\b", ad.upper())) and x.group(1) in AMD_OZEL_FREKANS:
            m["frekans"] = AMD_OZEL_FREKANS[x.group(1)]
    if m.get("soket"):
        m["bellek"] = BELLEK.get(m["soket"])
    return m


def ram_ayristir(ad, ozet, laptop=False):
    metin = f"{ad} | {ozet}"
    m = {"marka": marka_bul(ad)}
    if x := re.search(r"DDR[345]L?", metin):
        m["tip"] = x.group(0)
    if x := re.search(r"(\d+)\s*GB", metin):
        m["kapasite"] = int(x.group(1))
    if x := re.search(r"(\d{3,5})\s*MHz", metin):
        m["hiz"] = int(x.group(1))
    if (x := re.search(r"\bCL\s?(\d{2})\b", metin)) or (x := re.search(r"\b(\d{2})-\d{2}-\d{2}", metin)):
        m["cl"] = int(x.group(1))
    if x := re.search(r"(\d\.\d+)\s*V\b", metin):
        m["voltaj"] = sayi(x.group(1))
    m["form"] = "SO-DIMM" if laptop or re.search(r"SO-?DIMM", metin, re.I) else "DIMM"
    m["rgb"] = "Var" if "RGB" in metin else "Yok"
    return m


def ssd_ayristir(ad, ozet):
    metin = f"{ad} | {ozet}"
    m = {"marka": marka_bul(ad)}
    if (x := re.search(r"(\d+(?:\.\d+)?)\s*(TB|GB)", ad, re.I)) or (x := re.search(r"(\d+(?:\.\d+)?)\s*(TB|GB)", ozet, re.I)):
        v = float(x.group(1))
        m["kapasite"] = int(round(v * 1000)) if x.group(2).upper() == "TB" else int(v)
    if x := re.search(r"(\d{3,5})\s*/\s*(\d{3,5})\s*M", metin):
        m["okuma"], m["yazma"] = int(x.group(1)), int(x.group(2))
    if "okuma" not in m and ((x := re.search(r"(\d[\d ]{2,6})\s*M[Bb](?:ps|/s|s)?\s*(?:Reads?|oxuma)", metin, re.I))
                             or (x := re.search(r"Read[^\d]{0,25}(\d{3,5})\s*M", metin, re.I))
                             or (x := re.search(r"up to\s*(\d{3,5})\s*M", metin, re.I))):
        m["okuma"] = int(x.group(1).replace(" ", ""))
    if "yazma" not in m and ((x := re.search(r"(\d{3,5})\s*M[Bb](?:ps|/s|s)?\s*Writes?", metin, re.I))
                             or (x := re.search(r"Write[^\d]{0,30}(\d{3,5})\s*M", metin, re.I))):
        m["yazma"] = int(x.group(1))
    for k in ("okuma", "yazma"):  # anlamsiz degerleri at
        if k in m and not 100 <= m[k] <= 16000:
            del m[k]
    if "SATA" in metin:
        m["arayuz"] = "SATA III"
    elif x := (re.search(r"(?:PCIe|PCI-E)[^\d]{0,12}(?:Gen\s?)?(\d(?:\.\d)?)", metin) or re.search(r"Gen\s?(\d)", metin)):
        v = x.group(1)
        m["arayuz"] = f"PCIe {v if '.' in v else v + '.0'} NVMe"
    elif "NVMe" in metin:
        m["arayuz"] = "NVMe"
    m["form"] = "M.2 2280" if "2280" in metin else "M.2" if re.search(r"M\.?2", metin) else '2.5"' if "2.5" in metin else None
    for n in ("QLC", "TLC", "MLC"):
        if n in metin:
            m["nand"] = n
            break
    else:
        if re.search(r"3D\s?NAND", metin, re.I):
            m["nand"] = "3D NAND"
    return m


def temizle(ozellikler):
    """Bos (None) alanlari cikarir."""
    return {k: v for k, v in ozellikler.items() if v not in (None, "")}
