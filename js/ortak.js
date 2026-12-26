/* Her sayfada çalışır: mobil menü. */
(function () {
  "use strict";

  const menu = document.getElementById("menu");
  const menuDugme = document.querySelector(".menu-dugme");
  function menuyuAyarla(acik) {
    menu.classList.toggle("acik", acik);
    menuDugme.setAttribute("aria-expanded", String(acik));
  }
  menuDugme.addEventListener("click", () => menuyuAyarla(!menu.classList.contains("acik")));
  document.addEventListener("keydown", (olay) => {
    if (olay.key === "Escape" && menu.classList.contains("acik")) {
      menuyuAyarla(false);
      menuDugme.focus();
    }
  });
})();
