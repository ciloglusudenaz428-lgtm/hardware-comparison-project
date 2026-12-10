// Backend adresi.
// - GitHub Pages'te (github.io) calisirken backend Render'da.
//   Render servisinin adresi farkliysa sadece RENDER_URL satirini degistirin.
// - Frontend yerelde ayri calisiyorsa (localhost:8000 veya dosyadan) backend localhost:5000'de.
// - Backend frontend'i kendisi yayinliyorsa (localhost:5000, PythonAnywhere) ayni adres kullanilir.
const RENDER_URL = "https://hardware-comparison-project.onrender.com";
const API_URL = location.hostname.endsWith("github.io")
  ? RENDER_URL
  : location.protocol === "file:" || (location.port && location.port !== "5000")
    ? "http://localhost:5000"
    : "";

async function api(yol, secenekler = {}) {
  const yanit = await fetch(API_URL + yol, {
    headers: { "Content-Type": "application/json" },
    ...secenekler,
  });
  const veri = await yanit.json().catch(() => ({}));
  if (!yanit.ok) throw new Error(veri.hata || "Sunucu hatası");
  return veri;
}

const Api = {
  kategoriler: () => api("/api/kategoriler"),
  urunler: (kategori, q = "") => api(`/api/urunler?kategori=${kategori}&q=${encodeURIComponent(q)}`),
  urun: (id) => api(`/api/urunler/${id}`),
  ekle: (urun) => api("/api/urunler", { method: "POST", body: JSON.stringify(urun) }),
  sil: (id) => api(`/api/urunler/${id}`, { method: "DELETE" }),
  karsilastir: (a, b) => api(`/api/karsilastir?a=${a}&b=${b}`),
};

// ---- ortak yardimcilar ----
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const resimUrl = (u) => (u.resim_url ? API_URL + u.resim_url : null);
const fiyatYaz = (f) => (f == null ? "Fiyat mağazadan sorulur" : `${Number(f).toLocaleString("tr-TR")} ₼`);
function degerYaz(v, tip, birim) {
  if (v === null || v === undefined || v === "") return "—";
  if (tip === "sayi") v = Number(v).toLocaleString("tr-TR");
  return birim ? `${esc(v)} ${birim}` : esc(v);
}
// Secili kategori sayfalar arasinda hatirlanir (?kategori=CPU da kullanilabilir)
function seciliKategori() {
  const p = new URLSearchParams(location.search).get("kategori");
  if (p) return p;
  try { return localStorage.getItem("kategori") || "CPU"; } catch { return "CPU"; }
}
function kategoriKaydet(k) { try { localStorage.setItem("kategori", k); } catch {} }
function kategoriSecici(el, kategoriler, secili, degisince) {
  el.innerHTML = Object.keys(kategoriler).map((k) => `<button data-k="${k}" class="${k === secili ? "on" : ""}">${k}</button>`).join("");
  el.onclick = (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    el.querySelectorAll("button").forEach((x) => x.classList.toggle("on", x === b));
    kategoriKaydet(b.dataset.k);
    degisince(b.dataset.k);
  };
}
function baglantiHatasi(el, hata) {
  el.innerHTML = `<div class="summary"><p><b>Backend'e bağlanılamadı.</b><br>Önce <code>python backend/app.py</code> komutuyla sunucuyu başlatın. (${esc(hata.message)})</p></div>`;
}
