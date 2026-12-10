// =========================================================
//  Train Shop - interacciones del navegador
// =========================================================
document.addEventListener("DOMContentLoaded", () => {
  const haySwiper = typeof Swiper !== "undefined";

  // ---------- Carrusel de la portada (fotos que se desvanecen) ----------
  if (haySwiper && document.querySelector(".hero-carrusel")) {
    new Swiper(".hero-carrusel", {
      effect: "fade",
      fadeEffect: { crossFade: true },
      loop: true,
      speed: 900,
      autoplay: { delay: 3000, disableOnInteraction: false },
      allowTouchMove: false,
    });
  }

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
      ponerTexto("color-elegido", colorElegido);
      ponerValor("input-color", colorElegido);

      // En el probador: cambia la foto del producto al color elegido
      const foto = document.getElementById("foto-producto");
      if (foto && boton.dataset.foto) foto.src = boton.dataset.foto;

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
      ponerTexto("talla-elegida", tallaElegida);
      ponerValor("input-talla", tallaElegida);

      // En la ficha: stock de la talla elegida
      const stock = document.getElementById("stock-texto");
      if (stock && boton.dataset.stock !== undefined) {
        const n = parseInt(boton.dataset.stock, 10);
        stock.className = "stock" + (n === 0 ? " stock--agotado" : n <= 5 ? " stock--bajo" : "");
        stock.textContent = n === 0 ? `Talla ${tallaElegida} agotada`
          : n <= 5 ? `¡Solo quedan ${n} en talla ${tallaElegida}!`
          : `Disponible en talla ${tallaElegida}`;
      }

      // En el probador: muestra cómo le queda ESTA talla y pinta la silueta
      if (boton.dataset.estado) {
        const estado = document.getElementById("estado-texto");
        estado.textContent = boton.dataset.texto + (boton.dataset.agotada ? " (agotada)" : "");
        estado.className = "estado estado--" + boton.dataset.estado;
        document.querySelector(".panel--resultado").dataset.ajuste = boton.dataset.estado;
        ponerTexto("talla-boton", tallaElegida);
      }
      actualizarWhatsapp();
    });
  });

  // ---------- Barra de categorías con flechas ----------
  const barra = document.getElementById("barra-categorias");
  if (barra) {
    const marco = barra.parentElement;
    const actualizar = () => {
      marco.classList.toggle("hay-izq", barra.scrollLeft > 5);
      marco.classList.toggle("hay-der", barra.scrollLeft + barra.clientWidth < barra.scrollWidth - 5);
    };
    marco.querySelector(".categorias-barra__flecha--izq").addEventListener("click", () => barra.scrollBy({ left: -300, behavior: "smooth" }));
    marco.querySelector(".categorias-barra__flecha--der").addEventListener("click", () => barra.scrollBy({ left: 300, behavior: "smooth" }));
    barra.addEventListener("scroll", actualizar);
    window.addEventListener("resize", actualizar);
    // si hay una categoría activa, que quede visible
    barra.querySelector(".activa")?.scrollIntoView({ inline: "center", block: "nearest" });
    actualizar();
  }

  function ponerValor(id, valor) {
    const el = document.getElementById(id);
    if (el) el.value = valor;
  }

  function ponerTexto(id, texto) {
    const el = document.getElementById(id);
    if (el) el.textContent = texto;
  }

  // ---------- Botón "Pedir por WhatsApp" con mensaje armado ----------
  function actualizarWhatsapp() {
    const enlace = document.getElementById("pedir-whatsapp");
    if (!enlace) return;
    const d = enlace.dataset;
    let mensaje = `Hola Train Shop! Tengo una consulta sobre:\n• ${d.producto} - $${d.precio}`;
    if (colorElegido) mensaje += `\n• Color: ${colorElegido}`;
    if (tallaElegida) mensaje += `\n• Talla: ${tallaElegida}`;
    enlace.href = `https://wa.me/${d.numero}?text=${encodeURIComponent(mensaje)}`;
  }
  actualizarWhatsapp();
});
