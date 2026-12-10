// Urun ekleme sayfasi: form alanlari kategorinin ozelliklerine gore olusturulur
let KAT = {}, kategori = seciliKategori();

async function basla() {
  try {
    KAT = (await Api.kategoriler()).kategoriler;
  } catch (e) { return baglantiHatasi($("#alanlar"), e); }
  if (!KAT[kategori]) kategori = "CPU";
  kategoriSecici($("#kategoriler"), KAT, kategori, (k) => { kategori = k; formOlustur(); });
  formOlustur();
}

function formOlustur() {
  const alan = (id, etiket, tip = "text", zorunlu = false) =>
    `<div class="field"><label for="${id}">${etiket}${zorunlu ? " *" : ""}</label><input id="${id}" name="${id}" ${tip === "sayi" ? 'type="number" step="any"' : 'type="text"'} ${zorunlu ? "required" : ""}></div>`;
  $("#alanlar").innerHTML =
    alan("ad", "Ürün adı", "text", true) +
    KAT[kategori].ozellikler.map((o) => alan(o.anahtar, o.etiket + (o.birim ? ` (${o.birim})` : ""), o.tip)).join("") +
    alan("url", "Ürün linki (isteğe bağlı)");
  $("#mesaj").textContent = "";
}

$("#urunFormu").onsubmit = async (e) => {
  e.preventDefault();
  const deger = (id) => $("#" + id).value.trim();
  const urun = { kategori, ad: deger("ad"), fiyat: deger("fiyat"), url: deger("url"), ozellikler: {} };
  KAT[kategori].ozellikler.forEach((o) => { if (o.anahtar !== "fiyat") urun.ozellikler[o.anahtar] = deger(o.anahtar); });
  try {
    const yeni = await Api.ekle(urun);
    $("#mesaj").className = "msg ok";
    $("#mesaj").innerHTML = `“${esc(yeni.ad)}” eklendi. <a href="urunler.html?kategori=${kategori}">Listede gör</a>`;
    $("#urunFormu").reset();
  } catch (hata) {
    $("#mesaj").className = "msg err";
    $("#mesaj").textContent = hata.message;
  }
};
basla();
