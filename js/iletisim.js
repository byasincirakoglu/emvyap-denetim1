/* İletişim formu: sayfa yenilenmeden doğrulama. Aynı kurallar app.py içinde de var. */
(function () {
  "use strict";

  const form = document.getElementById("form");
  const dugme = form.querySelector("[type=submit]");

  const kurallar = {
    ad: (d) => (d.length < 3 ? "Adınızı ve soyadınızı yazın." : ""),
    eposta: (d) => {
      if (!d) return "E-posta adresinizi yazın.";
      return /^[^@\s]+@[^@\s.]+(\.[^@\s.]+)+$/.test(d) ? "" : "E-posta adresi ad@ornek.com biçiminde olmalı.";
    },
    telefon: (d) =>
      !d || /^[0-9]{10,13}$/.test(d.replace(/[\s()+-]/g, ""))
        ? "" : "Telefonu 05xx xxx xx xx biçiminde yazın ya da boş bırakın.",
    konu: (d) => (d ? "" : "Bir konu seçin."),
    mesaj: (d) => (d.length < 10 ? "Mesajınız en az 10 karakter olmalı." : ""),
  };

  function denetle(ad) {
    const alan = form.elements[ad];
    const hata = kurallar[ad](alan.value.trim());
    document.getElementById(`${ad}-hata`).textContent = hata;
    if (hata) alan.setAttribute("aria-invalid", "true");
    else alan.removeAttribute("aria-invalid");
    return !hata;
  }

  Object.keys(kurallar).forEach((ad) => {
    const alan = form.elements[ad];
    alan.addEventListener("input", () => {
      if (alan.hasAttribute("aria-invalid")) denetle(ad);
    });
  });

  form.addEventListener("submit", (olay) => {
    form.querySelector(".onay")?.remove();
    const hatali = Object.keys(kurallar).filter((ad) => !denetle(ad));
    if (hatali.length) {
      olay.preventDefault();
      form.elements[hatali[0]].focus();
      return;
    }
    dugme.disabled = true;
    dugme.firstChild.textContent = "Gönderiliyor... ";
  });

  // Geri tuşuyla dönülürse düğme kilitli kalmasın.
  window.addEventListener("pageshow", () => {
    dugme.disabled = false;
    dugme.firstChild.textContent = "Gönder ";
  });
})();
