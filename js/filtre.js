/* Projeler ve Ürünlerimiz: kategori filtresi, varsa arama kutusuyla birlikte çalışır. */
(function () {
  "use strict";

  const alan = document.querySelector("[data-filtre]");
  if (!alan || !alan.querySelector("[data-secim]")) return;
  const kartlar = [...alan.querySelectorAll("article[data-kategori]")];
  const secimler = [...alan.querySelectorAll("[data-secim]")];
  const ara = alan.querySelector("[data-ara]");
  const bos = alan.querySelector("[data-bos]");
  const liste = alan.querySelector("[data-liste]");
  let kategori = "";

  // "LAMBRI", "lambri" ve "Lambrİ" aynı sonucu versin.
  const sade = (metin) =>
    metin.toLocaleLowerCase("tr").replace(/ı/g, "i").normalize("NFD").replace(/[\u0300-\u036f]/g, "").trim();

  function uygula() {
    const aranan = ara ? sade(ara.value) : "";
    let gorunen = 0;
    kartlar.forEach((kart) => {
      const uygun =
        (!kategori || kart.dataset.kategori === kategori) &&
        (!aranan || sade(`${kart.dataset.ad} ${kart.dataset.kategori}`).includes(aranan));
      kart.hidden = !uygun;
      if (uygun) gorunen += 1;
    });
    secimler.forEach((d) => d.setAttribute("aria-pressed", String(d.dataset.secim === kategori)));
    if (bos) bos.hidden = gorunen > 0;
    if (liste) liste.scrollTop = 0;
  }

  secimler.forEach((dugme) =>
    dugme.addEventListener("click", () => {
      kategori = dugme.dataset.secim;
      uygula();
    })
  );

  if (ara) {
    ara.addEventListener("input", uygula);
    alan.querySelector("[data-temizle]").addEventListener("click", () => {
      kategori = "";
      ara.value = "";
      uygula();
      ara.focus();
    });
  }

  uygula();
})();
