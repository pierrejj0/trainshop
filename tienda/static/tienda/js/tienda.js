// =========================================================
//  Train Shop - interacciones del navegador
// =========================================================
document.addEventListener("DOMContentLoaded", () => {
  const haySwiper = typeof Swiper !== "undefined";

  // ---------- Carrusel de destacados (página de inicio) ----------
  if (haySwiper && document.querySelector(".carrusel-destacados")) {
    new Swiper(".carrusel-destacados", {
      slidesPerView: 1.3,          // en celular se ve 1 tarjeta y un pedacito de la siguiente
      spaceBetween: 16,
      loop: true,
      autoplay: { delay: 3500, disableOnInteraction: false },
      pagination: { el: ".swiper-pagination", clickable: true },
      navigation: { nextEl: ".swiper-button-next", prevEl: ".swiper-button-prev" },
      breakpoints: {
        640: { slidesPerView: 2.3 },
        960: { slidesPerView: 4 },
      },
    });
  }

  // ---------- Galería de fotos (detalle de producto) ----------
  let galeria = null;
  if (haySwiper && document.querySelector(".galeria-principal")) {
    const miniaturas = new Swiper(".galeria-miniaturas", {
      slidesPerView: 4.5,
      spaceBetween: 8,
      watchSlidesProgress: true,
    });
    galeria = new Swiper(".galeria-principal", {
      spaceBetween: 10,
      navigation: { nextEl: ".swiper-button-next", prevEl: ".swiper-button-prev" },
      thumbs: { swiper: miniaturas },
    });
  }

  // ---------- Selección de color y talla ----------
  let colorElegido = document.querySelector(".color-btn.activo")?.dataset.nombre || "";
  let tallaElegida = document.querySelector(".talla-btn.activo")?.dataset.nombre || "";

  document.querySelectorAll(".color-btn").forEach((boton) => {
    boton.addEventListener("click", () => {
      document.querySelectorAll(".color-btn").forEach((b) => b.classList.remove("activo"));
      boton.classList.add("activo");
      colorElegido = boton.dataset.nombre;
      document.getElementById("color-elegido").textContent = colorElegido;

      // Si hay una foto de ese color, el carrusel salta a ella
      if (galeria) {
        const slides = [...document.querySelectorAll(".galeria-principal .swiper-slide")];
        const indice = slides.findIndex((s) => s.dataset.color === boton.dataset.colorId);
        if (indice >= 0) galeria.slideTo(indice);
      }
      actualizarWhatsapp();
    });
  });

  document.querySelectorAll(".talla-btn").forEach((boton) => {
    boton.addEventListener("click", () => {
      document.querySelectorAll(".talla-btn").forEach((b) => b.classList.remove("activo"));
      boton.classList.add("activo");
      tallaElegida = boton.dataset.nombre;
      document.getElementById("talla-elegida").textContent = tallaElegida;
      actualizarWhatsapp();
    });
  });

  // ---------- Botón "Pedir por WhatsApp" con mensaje armado ----------
  function actualizarWhatsapp() {
    const enlace = document.getElementById("pedir-whatsapp");
    if (!enlace) return;
    const d = enlace.dataset;
    let mensaje = `Hola Train Shop! Quiero pedir:\n• ${d.producto} - $${d.precio}`;
    if (colorElegido) mensaje += `\n• Color: ${colorElegido}`;
    if (tallaElegida) mensaje += `\n• Talla: ${tallaElegida}`;
    enlace.href = `https://wa.me/${d.numero}?text=${encodeURIComponent(mensaje)}`;
  }
  actualizarWhatsapp();
});
