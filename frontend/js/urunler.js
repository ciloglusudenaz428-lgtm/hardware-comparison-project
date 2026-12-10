// Urun listeleme sayfasi: kategoriye gore kartlar + arama
let KAT = {}, kategori = seciliKategori(), aramaZamani;

async function basla() {
  try {
    KAT = (await Api.kategoriler()).kategoriler;
  } catch (e) { return baglantiHatasi($("#liste"), e); }
  if (!KAT[kategori]) kategori = "CPU";
  kategoriSecici($("#kategoriler"), KAT, kategori, (k) => { kategori = k; listele(); });
  $("#ara").oninput = () => { clearTimeout(aramaZamani); aramaZamani = setTimeout(listele, 250); };
  listele();
}

function ozetOzellik(u) {
  // Kartta ilk birkac ozelligi kisa bir satir olarak goster
  return KAT[kategori].ozellikler
    .filter((o) => o.anahtar !== "fiyat" && o.anahtar !== "marka" && u.ozellikler[o.anahtar] != null)
    .slice(0, 3).map((o) => degerYaz(u.ozellikler[o.anahtar], o.tip, o.birim)).join(" · ");
}

async function listele() {
  const liste = await Api.urunler(kategori, $("#ara").value.trim());
  $("#altbaslik").textContent = `${KAT[kategori].ad}: ${liste.length} ürün`;
  $("#liste").innerHTML = liste.length ? liste.map((u) => `
    <div class="card">
      <div class="img">${resimUrl(u) ? `<img src="${resimUrl(u)}" alt="" loading="lazy">` : '<span class="muted small">Resim yok</span>'}</div>
      <div><span class="tag ${u.kaynak === "manuel" ? "manuel" : ""}">${u.kaynak === "manuel" ? "Elle eklendi" : "compstore.az"}</span></div>
      <div class="nm" title="${esc(u.ad)}">${esc(u.ad)}</div>
      <div class="sp">${ozetOzellik(u) || "&nbsp;"}</div>
      <div class="ft"><span>${u.fiyat == null ? '<span class="muted">—</span>' : fiyatYaz(u.fiyat)}</span>
        <a href="sil.html?kategori=${kategori}&id=${u.id}" class="small" style="color:var(--danger)">Sil</a></div>
    </div>`).join("") : '<p class="muted">Ürün bulunamadı.</p>';
}
basla();
