// Karsilastirma sayfasi: iki urun secilir, backend /api/karsilastir sonucunu gosterir
let KAT = {}, kategori = seciliKategori(), urunler = [], secim = { a: null, b: null };
const VARSAYILAN = { CPU: ["9800X3D", "14700K"], RAM: ["Kingston Fury", "Corsair Vengeance"], SSD: ["990 PRO 1", "NV3"] };

async function basla() {
  try {
    KAT = (await Api.kategoriler()).kategoriler;
  } catch (e) { return baglantiHatasi($("#icerik"), e); }
  if (!KAT[kategori]) kategori = "CPU";
  kategoriSecici($("#kategoriler"), KAT, kategori, (k) => { kategori = k; kategoriYukle(); });
  kategoriYukle();
}

async function kategoriYukle() {
  urunler = await Api.urunler(kategori);
  const bul = (q) => (urunler.find((u) => u.ad.includes(q)) || urunler[0] || {}).id;
  const [qa, qb] = VARSAYILAN[kategori] || [];
  secim = { a: bul(qa), b: bul(qb) };
  if (secim.a === secim.b && urunler[1]) secim.b = urunler[1].id;
  $("#icerik").innerHTML = `<section class="cols"><div class="prod" id="pa"></div><div class="prod" id="pb"></div></section>
    <section class="summary" id="ozet"></section><h2>Özellikler</h2><div id="satirlar"></div>`;
  goster();
}

function secimKutusu(taraf) {
  const opts = urunler.map((u) => `<option value="${u.id}" ${u.id === secim[taraf] ? "selected" : ""}>${esc(u.ad)}</option>`).join("");
  return `<div class="field" style="width:100%;max-width:360px"><select data-taraf="${taraf}">${opts}</select></div>`;
}

function urunKarti(taraf, u) {
  const img = resimUrl(u) ? `<img src="${resimUrl(u)}" alt="${esc(u.ad)}">` : `<span class="ph">Resim yok</span>`;
  return `${secimKutusu(taraf)}<div class="stage">${img}</div><div class="pname">${esc(u.ad)}</div>
    <div class="price ${u.fiyat == null ? "na" : ""}">${fiyatYaz(u.fiyat)}</div>
    ${u.url ? `<a class="small" href="${esc(u.url)}" target="_blank" rel="noopener">Sitede gör ›</a>` : `<span class="small muted">Elle eklenen ürün</span>`}`;
}

async function goster() {
  if (!secim.a || !secim.b) { $("#ozet").innerHTML = "<p>Bu kategoride ürün yok.</p>"; return; }
  const s = await Api.karsilastir(secim.a, secim.b);
  $("#pa").innerHTML = urunKarti("a", s.a);
  $("#pb").innerHTML = urunKarti("b", s.b);
  const kazanan = s.genel_kazanan ? s[s.genel_kazanan] : null;
  $("#ozet").innerHTML = `<div class="score">${s.puan.a}<i>–</i>${s.puan.b}</div><p>${
    secim.a === secim.b ? "Aynı ürünü seçtin." : kazanan ? `<b>${esc(kazanan.ad)}</b> karşılaştırılabilir özelliklerin çoğunda önde.` : "Karşılaştırılabilir özelliklerde berabere."}</p>`;
  $("#satirlar").innerHTML = s.satirlar.map((r) => {
    const hucre = (v, taraf) => `<div class="v ${v == null ? "dim" : ""}">${degerYaz(v, r.tip, r.birim)}${r.kazanan === taraf ? '<span class="bt">Daha iyi</span>' : ""}</div>`;
    return `<div class="row"><div class="lbl">${esc(r.etiket)}</div><div class="vals">${hucre(r.a, "a")}${hucre(r.b, "b")}</div></div>`;
  }).join("");
}

document.addEventListener("change", (e) => {
  const t = e.target.dataset.taraf;
  if (t) { secim[t] = Number(e.target.value); goster(); }
});
basla();
