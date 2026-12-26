/* Ürün ve proje ayrıntısı: açılır pencere, renk seçimi ve fotoğraf galerisi. */
(function () {
  "use strict";

  // --- Galeri ------------------------------------------------------------

  function galeriyiKur(galeri) {
    const kucukler = [...galeri.querySelectorAll("[data-kucuk]")];
    const ana = galeri.querySelector("[data-ana]");
    const buyut = galeri.querySelector("[data-buyut]");
    const video = galeri.querySelector("[data-video]");
    const buyuk = galeri.querySelector("[data-buyuk]");
    const sayi = galeri.querySelector("[data-sayi]");
    const pencere = galeri.querySelector("[data-pencere]");
    const ad = ana.alt.replace(/, fotoğraf 1$/, "");
    let sira = 0;

    const videoMu = (i) => kucukler[i].dataset.tur === "video";

    function goster(yeni) {
      sira = yeni;
      const videodur = videoMu(sira);
      video.pause();
      video.hidden = !videodur;
      buyut.hidden = videodur;
      if (videodur) {
        video.src = kucukler[sira].href;
      } else {
        [ana, buyuk].forEach((img) => {
          img.src = kucukler[sira].href;
          img.alt = `${ad}, fotoğraf ${sira + 1}`;
        });
      }
      kucukler.forEach((k, i) => {
        if (i === sira) k.setAttribute("aria-current", "true");
        else k.removeAttribute("aria-current");
      });
      const serit = kucukler[sira].closest("ul");
      const kare = kucukler[sira].parentElement;
      serit.scrollLeft = kare.offsetLeft - serit.offsetLeft - (serit.clientWidth - kare.offsetWidth) / 2;
      if (sayi) sayi.textContent = `${sira + 1} / ${kucukler.length}`;
    }

    // Büyütülmüş pencerede yalnızca fotoğraflar gezilir.
    function ilerle(yon) {
      let yeni = sira;
      do {
        yeni = (yeni + yon + kucukler.length) % kucukler.length;
      } while (pencere.open && videoMu(yeni));
      goster(yeni);
    }

    kucukler.forEach((kucuk, i) =>
      kucuk.addEventListener("click", (olay) => {
        olay.preventDefault();
        goster(i);
      })
    );
    galeri.querySelectorAll("[data-yon]").forEach((dugme) =>
      dugme.addEventListener("click", () => ilerle(Number(dugme.dataset.yon)))
    );
    galeri.addEventListener("keydown", (olay) => {
      if (olay.target === video) return; // Oklar videoda ileri geri sarar.
      if (olay.key === "ArrowLeft") ilerle(-1);
      if (olay.key === "ArrowRight") ilerle(1);
    });

    // Telefonda parmakla kaydırma.
    let baslangic = null;
    let kaydirildi = false;
    galeri.addEventListener("touchstart", (olay) => {
      kaydirildi = false;
      const seritte = olay.target.closest(".galeri-kucuk, video");
      baslangic = olay.touches.length === 1 && !seritte ? olay.touches[0] : null;
    }, { passive: true });
    galeri.addEventListener("touchend", (olay) => {
      if (!baslangic) return;
      const x = olay.changedTouches[0].clientX - baslangic.clientX;
      const y = olay.changedTouches[0].clientY - baslangic.clientY;
      baslangic = null;
      if (Math.abs(x) > 45 && Math.abs(x) > Math.abs(y) * 1.5) {
        kaydirildi = true;
        ilerle(x < 0 ? 1 : -1);
      }
    }, { passive: true });

    buyut.addEventListener("click", () => {
      if (!kaydirildi) pencere.showModal();
    });
    galeri.querySelector("[data-kapat]").addEventListener("click", () => pencere.close());
  }

  // --- Ayrıntıyı yükleme -------------------------------------------------

  // Sayfanın yalnızca ayrıntı bölümünü getirir. Olmazsa sayfanın kendisine gider.
  async function yukle(kutu, adres) {
    const istek = new URL(adres, location.href);
    istek.searchParams.set("parca", "1");
    try {
      const yanit = await fetch(istek);
      if (!yanit.ok) throw new Error(yanit.status);
      kutu.innerHTML = await yanit.text();
      galeriyiKur(kutu.querySelector("[data-galeri]"));
      return true;
    } catch {
      location.href = adres;
      return false;
    }
  }

  const yeniSekme = (olay) =>
    olay.ctrlKey || olay.metaKey || olay.shiftKey || olay.altKey || olay.button !== 0;

  document.querySelectorAll("[data-detay]").forEach((kutu) => {
    const galeri = kutu.querySelector("[data-galeri]");
    if (galeri) galeriyiKur(galeri);

    kutu.addEventListener("click", async (olay) => {
      const renk = olay.target.closest("[data-renk]");
      if (!renk || yeniSekme(olay)) return;
      olay.preventDefault();
      const slug = renk.dataset.renk;
      if (await yukle(kutu, renk.href)) {
        history.replaceState(history.state, "", renk.href);
        kutu.querySelector(`[data-renk="${slug}"]`).focus({ preventScroll: true });
      }
    });
  });

  // --- Açılır pencere ----------------------------------------------------

  const pencere = document.querySelector("[data-pencere-detay]");
  if (!pencere) return;
  const ic = pencere.querySelector("[data-detay]");

  // Geri tuşu pencereyi kapatsın diye açılınca adres değişir.
  const kapat = () => history.back();

  document.addEventListener("click", async (olay) => {
    const kart = olay.target.closest("[data-ac]");
    if (!kart || yeniSekme(olay)) return;
    olay.preventDefault();
    if (pencere.open || !(await yukle(ic, kart.href)) || pencere.open) return;
    history.pushState({ pencere: true }, "", kart.href);
    pencere.showModal();
    pencere.scrollTop = 0;
    document.documentElement.classList.add("pencere-acik");
  });

  window.addEventListener("popstate", async () => {
    if (history.state?.pencere) {
      if (await yukle(ic, location.href)) {
        if (!pencere.open) pencere.showModal();
        document.documentElement.classList.add("pencere-acik");
      }
    } else if (pencere.open) {
      pencere.close();
      ic.replaceChildren(); // Oynayan videoyu da durdurur.
      document.documentElement.classList.remove("pencere-acik");
    }
  });

  pencere.querySelector("[data-pencere-kapat]").addEventListener("click", kapat);
  pencere.addEventListener("cancel", (olay) => {
    if (olay.target !== pencere) return; // Büyütülmüş fotoğraf kendi kapanır.
    olay.preventDefault();
    kapat();
  });
  pencere.addEventListener("click", (olay) => {
    if (olay.target === pencere) kapat();
  });
})();
