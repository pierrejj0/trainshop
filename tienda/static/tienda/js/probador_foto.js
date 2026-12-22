// =========================================================
//  PROBADOR CON FOTO (IA en el navegador)
//
//  1. El cliente escribe su estatura y elige una foto de cuerpo entero.
//  2. MediaPipe Pose (Google) detecta 33 puntos del cuerpo: hombros, caderas, tobillos...
//  3. Con la estatura sabemos cuántos centímetros mide cada píxel.
//  4. Con el ancho de hombros y de caderas estimamos el contorno de pecho y de cintura.
//
//  La foto NUNCA sale del celular: todo se calcula aquí, en el navegador.
// =========================================================
const VERSION = "1.5.0";
const WASM = `https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@${VERSION}/wasm`;
const MODELO = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task";

// Números de los puntos de MediaPipe Pose que usamos
const P = { nariz: 0, hombroI: 11, hombroD: 12, caderaI: 23, caderaD: 24, talonI: 29, talonD: 30, pieI: 31, pieD: 32 };

// Rangos válidos (los mismos que acepta el formulario)
const RANGOS = { pecho: [60, 160], cintura: [50, 160] };

/**
 * Estima pecho y cintura (cm) a partir de los puntos detectados.
 * puntos: lista de {x, y, visibility} con x, y entre 0 y 1.
 * Función pura: se puede probar sin cámara.
 */
export function estimarMedidas(puntos, estaturaCm, anchoPx, altoPx, pesoKg) {
  const px = (i) => ({ x: puntos[i].x * anchoPx, y: puntos[i].y * altoPx, v: puntos[i].visibility ?? 1 });
  const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

  const clave = [P.nariz, P.hombroI, P.hombroD, P.caderaI, P.caderaD, P.talonI, P.talonD];
  if (clave.some((i) => (puntos[i]?.visibility ?? 1) < 0.5)) {
    throw new Error("No se ve el cuerpo completo. Usa una foto de frente, de pies a cabeza.");
  }

  const nariz = px(P.nariz);
  const hombroMedioY = (px(P.hombroI).y + px(P.hombroD).y) / 2;
  // La coronilla está aprox. 1.1 veces la distancia nariz-hombros por encima de la nariz
  const coronilla = nariz.y - 1.1 * (hombroMedioY - nariz.y);
  const suelo = Math.max(px(P.talonI).y, px(P.talonD).y, px(P.pieI).y, px(P.pieD).y);
  const alturaPx = suelo - coronilla;
  if (alturaPx < altoPx * 0.4) throw new Error("La persona se ve muy pequeña en la foto. Acércate un poco.");

  const cmPorPx = estaturaCm / alturaPx;
  const hombrosCm = dist(px(P.hombroI), px(P.hombroD)) * cmPorPx;
  const caderasCm = dist(px(P.caderaI), px(P.caderaD)) * cmPorPx;

  // Proporciones corporales promedio (aproximadas)
  let pecho = hombrosCm * 2.6;             // contorno de pecho ≈ 2.6 × distancia entre hombros
  let cintura = caderasCm * 1.35 * 2.85 * 0.85; // ancho real de cadera → contorno de cadera → cintura

  // Si dio su peso, combinamos con una estimación por índice de masa corporal (IMC)
  if (pesoKg) {
    const imc = pesoKg / (estaturaCm / 100) ** 2;
    pecho = (pecho + (1.6 * imc + 59)) / 2;
    cintura = (cintura + (2.1 * imc + 32)) / 2;
  }

  const limitar = (v, [min, max]) => Math.round(Math.min(max, Math.max(min, v)) * 2) / 2;
  return {
    pecho: limitar(pecho, RANGOS.pecho),
    cintura: limitar(cintura, RANGOS.cintura),
    detalle: { hombrosCm: Math.round(hombrosCm), caderasCm: Math.round(caderasCm) },
  };
}

// ---------- Carga del modelo (solo la primera vez) ----------
let detector = null;
async function obtenerDetector() {
  if (detector) return detector;
  const { FilesetResolver, PoseLandmarker } = await import(window.TS_MEDIAPIPE_BUNDLE);
  const archivos = await FilesetResolver.forVisionTasks(WASM);
  detector = await PoseLandmarker.createFromOptions(archivos, {
    baseOptions: { modelAssetPath: MODELO, delegate: "CPU" },
    runningMode: "IMAGE",
    numPoses: 1,
  });
  return detector;
}

// ---------- Interfaz ----------
const raiz = document.getElementById("probador-foto");
if (raiz) {
  const clave = raiz.dataset.clave;                // "pecho" o "cintura"
  const $ = (sel) => raiz.querySelector(sel);
  const estado = $("#pf-estado");
  const lienzo = $("#pf-lienzo");
  const resultado = $("#pf-resultado");

  const mostrar = (texto, tipo = "") => { estado.textContent = texto; estado.className = "pf-estado " + tipo; };

  const leerEstatura = () => {
    const estatura = parseFloat($("#pf-estatura").value);
    if (!(estatura >= 120 && estatura <= 220)) {
      mostrar("Primero escribe tu estatura (entre 120 y 220 cm).", "error");
      return null;
    }
    return estatura;
  };

  // Analiza una imagen (foto subida) o un lienzo (foto de la cámara en vivo)
  async function analizar(fuente, ancho, alto) {
    resultado.hidden = true;
    const estatura = leerEstatura();
    if (!estatura) return;
    const peso = parseFloat($("#pf-peso").value) || null;
    try {
      dibujar(fuente, ancho, alto);
      mostrar("Cargando la inteligencia artificial… (solo la primera vez)");
      const det = await obtenerDetector();
      mostrar("Analizando tu postura…");
      const r = det.detect(fuente);
      if (!r.landmarks?.length) throw new Error("No encontramos a una persona en la foto. Prueba con otra.");
      const puntos = r.landmarks[0];
      dibujarPuntos(puntos);
      const medidas = estimarMedidas(puntos, estatura, ancho, alto, peso);
      const valor = medidas[clave];
      $("#pf-valor").textContent = valor;
      resultado.dataset.valor = valor;
      resultado.hidden = false;
      mostrar("¡Listo! Revisa la medida estimada.", "ok");
    } catch (err) {
      console.error(err);
      mostrar(err.message || "No pudimos analizar la foto. Revisa tu conexión e intenta otra vez.", "error");
    }
  }

  // Foto desde la cámara del celular o desde la galería
  raiz.querySelectorAll(".pf-input").forEach((input) => input.addEventListener("change", async (e) => {
    const archivo = e.target.files[0];
    e.target.value = "";                  // permite elegir la misma foto otra vez
    if (!archivo || !leerEstatura()) return;
    try {
      const img = await cargarImagen(archivo);
      analizar(img, img.naturalWidth, img.naturalHeight);
    } catch (err) {
      mostrar(err.message, "error");
    }
  }));

  // ---------- Cámara en vivo con temporizador ----------
  const caja = $("#pf-video-box");
  const video = $("#pf-video");
  const cuenta = $("#pf-cuenta");
  let stream = null;
  let modoCamara = "user";               // "user" = frontal, "environment" = trasera
  let temporizador = null;

  async function abrirCamara() {
    cerrarCamara();
    if (!navigator.mediaDevices?.getUserMedia) {
      mostrar("Tu navegador no permite usar la cámara aquí. Usa \"Tomar foto\".", "error");
      return;
    }
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: modoCamara, width: { ideal: 1280 }, height: { ideal: 1280 } }, audio: false,
      });
      video.srcObject = stream;
      await video.play();
      caja.hidden = false;
      mostrar("");
    } catch (err) {
      console.error(err);
      mostrar("No pudimos abrir la cámara. Revisa que hayas dado permiso.", "error");
    }
  }

  function cerrarCamara() {
    clearInterval(temporizador);
    cuenta.hidden = true;
    stream?.getTracks().forEach((t) => t.stop());
    stream = null;
    caja.hidden = true;
  }

  $("#pf-vivo").addEventListener("click", () => { if (leerEstatura()) abrirCamara(); });

  // En computadora el navegador ignora "capture" y abre los archivos:
  // ahí "Tomar foto" abre directamente la cámara en vivo de la página.
  const esComputadora = window.matchMedia("(pointer: fine)").matches && !("ontouchstart" in window);
  if (esComputadora) {
    $("#pf-camara").closest("label").addEventListener("click", (e) => {
      e.preventDefault();
      if (leerEstatura()) abrirCamara();
    });
  }
  $("#pf-cerrar").addEventListener("click", cerrarCamara);
  $("#pf-girar").addEventListener("click", () => {
    modoCamara = modoCamara === "user" ? "environment" : "user";
    abrirCamara();
  });
  $("#pf-iniciar").addEventListener("click", () => {
    let n = 10;
    cuenta.textContent = n;
    cuenta.hidden = false;
    clearInterval(temporizador);
    temporizador = setInterval(() => {
      n -= 1;
      cuenta.textContent = n;
      if (n > 0) return;
      clearInterval(temporizador);
      // Captura el cuadro actual del video en un lienzo
      const foto = document.createElement("canvas");
      foto.width = video.videoWidth;
      foto.height = video.videoHeight;
      foto.getContext("2d").drawImage(video, 0, 0);
      cerrarCamara();
      analizar(foto, foto.width, foto.height);
    }, 1000);
  });

  // Pasar la medida estimada al formulario normal
  $("#pf-usar").addEventListener("click", () => {
    document.getElementById("id_medida").value = resultado.dataset.valor;
    const est = document.getElementById("id_estatura");
    const pes = document.getElementById("id_peso");
    if (est) est.value = $("#pf-estatura").value;
    if (pes && $("#pf-peso").value) pes.value = $("#pf-peso").value;
    document.querySelector('[data-modo="manual"]').click();
    document.getElementById("id_medida").focus();
  });

  function cargarImagen(archivo) {
    return new Promise((ok, mal) => {
      const img = new Image();
      img.onload = () => ok(img);
      img.onerror = () => mal(new Error("No se pudo abrir la imagen."));
      img.src = URL.createObjectURL(archivo);
    });
  }

  function dibujar(fuente, anchoOrig, altoOrig) {
    const ancho = Math.min(360, anchoOrig);
    lienzo.width = ancho;
    lienzo.height = Math.round(altoOrig * (ancho / anchoOrig));
    lienzo.getContext("2d").drawImage(fuente, 0, 0, lienzo.width, lienzo.height);
    lienzo.hidden = false;
  }

  function dibujarPuntos(puntos) {
    const ctx = lienzo.getContext("2d");
    const xy = (i) => [puntos[i].x * lienzo.width, puntos[i].y * lienzo.height];
    ctx.lineWidth = 3;
    ctx.strokeStyle = "#c9a27e";
    [[11, 12], [23, 24], [11, 23], [12, 24], [23, 25], [24, 26], [25, 27], [26, 28]].forEach(([a, b]) => {
      ctx.beginPath(); ctx.moveTo(...xy(a)); ctx.lineTo(...xy(b)); ctx.stroke();
    });
    ctx.fillStyle = "#43a047";
    [11, 12, 23, 24].forEach((i) => { ctx.beginPath(); ctx.arc(...xy(i), 5, 0, 2 * Math.PI); ctx.fill(); });
  }
}
