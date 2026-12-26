/* Dil menüsü. Google Çeviri yalnızca Türkçe dışında bir dil seçilince yüklenir. */
(function () {
  "use strict";

  const secim = document.getElementById("dil");
  const dil = secim.dataset.dil;
  const BIR_YIL = 60 * 60 * 24 * 365;

  function cerezYaz(ad, deger, sure) {
    document.cookie = `${ad}=${deger}; path=/; max-age=${sure}; SameSite=Lax`;
  }

  // Google bu çerezi alan adının tamamı için de yazabilir; ikisini de sileriz.
  function ceviriCereziniSil() {
    cerezYaz("googtrans", "", 0);
    const parcalar = location.hostname.split(".");
    for (let i = 0; i < parcalar.length - 1; i += 1) {
      const alan = parcalar.slice(i).join(".");
      document.cookie = `googtrans=; path=/; domain=.${alan}; max-age=0`;
    }
  }

  secim.value = dil;
  secim.addEventListener("change", () => {
    cerezYaz("dil", secim.value, BIR_YIL);
    ceviriCereziniSil();
    location.reload();
  });

  if (dil === "tr") return;

  cerezYaz("googtrans", `/tr/${dil}`, BIR_YIL);
  window.ceviriyiBaslat = () => {
    new window.google.translate.TranslateElement(
      { pageLanguage: "tr", autoDisplay: false }, "google-ceviri"
    );
  };

  const betik = document.createElement("script");
  betik.src = "https://translate.google.com/translate_a/element.js?cb=ceviriyiBaslat";
  betik.onerror = () => {
    const kutu = document.querySelector("[data-bildirim]");
    kutu.textContent = "Çeviri yüklenemedi. İnternet bağlantınızı kontrol edin.";
    kutu.classList.add("acik");
  };
  document.head.append(betik);
})();
