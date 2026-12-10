// Urun silme sayfasi: urun secilir, onay kutusu gosterilir, onaylaninca silinir
let KAT = {}, kategori = seciliKategori(), urunler = [];
const istenenId = Number(new URLSearchParams(location.search).get("id")) || null;

async function basla() {
  try {
    KAT = (await Api.kategoriler()).kategoriler;
  } catch (e) { return baglantiHatasi($("#onay"), e); }
  if (!KAT[kategori]) kategori = "CPU";
  kategoriSecici($("#kategoriler"), KAT, kategori, (k) => { kategori = k; yukle(); });
  $("#urun").onchange = onayGoster;
  yukle(istenenId);
}

async function yukle(seciliId = null) {
  urunler = await Api.urunler(kategori);
  $("#urun").innerHTML = '<option value="">— Ürün seç —</option>' +
    urunler.map((u) => `<option value="${u.id}" ${u.id === seciliId ? "selected" : ""}>${esc(u.ad)}${u.kaynak === "manuel" ? " (elle eklendi)" : ""}</option>`).join("");
  onayGoster();
}

function onayGoster() {
  const u = urunler.find((x) => x.id === Number($("#urun").value));
  if (!u) { $("#onay").innerHTML = ""; return; }
  $("#onay").innerHTML = `<div class="confirm">
      ${resimUrl(u) ? `<img src="${resimUrl(u)}" alt="">` : ""}
      <div style="flex:1;min-width:0"><b>${esc(u.ad)}</b><div class="small muted">${fiyatYaz(u.fiyat)} · ${u.kaynak === "manuel" ? "Elle eklendi" : "compstore.az"}</div></div>
      <button class="btn danger" id="silBtn">Sil</button></div>`;
  $("#silBtn").onclick = async () => {
    try {
      await Api.sil(u.id);
      $("#mesaj").className = "msg ok";
      $("#mesaj").textContent = `“${u.ad}” silindi.`;
      yukle();
    } catch (hata) {
      $("#mesaj").className = "msg err";
      $("#mesaj").textContent = hata.message;
    }
  };
}
basla();
