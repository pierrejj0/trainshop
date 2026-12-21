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

  // ---------- Galería filtrada por color ----------
  // Guardamos todas las fotos una vez y mostramos solo las del color elegido
  // (más las fotos generales, que no tienen color).
  const todasPrincipal = [...document.querySelectorAll(".galeria-principal .swiper-slide")].map((s) => s.outerHTML);
  const todasMini = [...document.querySelectorAll(".galeria-miniaturas .swiper-slide")].map((s) => s.outerHTML);
  const colorDe = (html) => (html.match(/data-color="([^"]*)"/) || [])[1] || "";

  function filtrarGaleria(colorId) {
    const elegir = (lista) => lista.filter((h) => colorDe(h) === colorId);
    let principal = elegir(todasPrincipal);
    let mini = elegir(todasMini);
    const aviso = document.getElementById("aviso-color");
    if (principal.length === 0) {            // no hay foto de ese color: mostramos todas
      principal = todasPrincipal; mini = todasMini;
      if (aviso) aviso.hidden = false;
    } else {
      const generales = (lista) => lista.filter((h) => colorDe(h) === "");
      principal = principal.concat(generales(todasPrincipal));
      mini = mini.concat(generales(todasMini));
      if (aviso) aviso.hidden = true;
    }
    galeria.thumbs.swiper.removeAllSlides();
    galeria.thumbs.swiper.appendSlide(mini);
    galeria.removeAllSlides();
    galeria.appendSlide(principal);
    galeria.slideTo(0, 0);
  }

  // ---------- Selección de color y talla ----------
  let colorElegido = document.querySelector(".color-btn.activo")?.dataset.nombre || "";
  const colorInicial = document.querySelector(".color-btn.activo")?.dataset.colorId;
  if (galeria && colorInicial) filtrarGaleria(colorInicial);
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

      // En la ficha: la galería muestra solo las fotos de ese color
      if (galeria) filtrarGaleria(boton.dataset.colorId);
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
