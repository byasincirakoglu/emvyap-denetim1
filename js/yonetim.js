/* Yönetim paneli: silme onayı, çift gönderimi engelleme, fotoğraf sıralama. */
(function () {
  "use strict";

  document.addEventListener("submit", (olay) => {
    const form = olay.target;
    if (form.dataset.onay && !window.confirm(form.dataset.onay)) {
      olay.preventDefault();
      return;
    }
    const dugme = form.querySelector("[type=submit]");
    dugme.disabled = true;
    if (dugme.dataset.bekle) {
      dugme.dataset.yazi = dugme.textContent;
      dugme.textContent = dugme.dataset.bekle;
    }
  });

  // Sıra seçilince fotoğraf yerine geçer, diğerlerinin numarası kendiliğinden düzelir.
  document.querySelector("[data-sirali]")?.addEventListener("change", (olay) => {
    if (!olay.target.matches("select")) return;
    const liste = olay.currentTarget;
    const kare = olay.target.closest("li");
    const digerleri = [...liste.children].filter((li) => li !== kare);
    liste.insertBefore(kare, digerleri[Number(olay.target.value) - 1] || null);
    [...liste.children].forEach((li, i) => { li.querySelector("select").value = String(i + 1); });
    olay.target.focus();
  });

  window.addEventListener("pageshow", () => {
    document.querySelectorAll("[type=submit]").forEach((d) => {
      d.disabled = false;
      if (d.dataset.yazi) d.textContent = d.dataset.yazi;
    });
  });
})();
