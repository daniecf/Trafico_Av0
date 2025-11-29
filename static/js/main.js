// main.js - imagen + canvas + MF charts (Chart.js)

// -----------------------------
// Configuración de la polilínea en PIXELES (edítala si deseas)
// Las coordenadas están en el sistema de referencia de la imagen original (1184x581).
// El script escala automáticamente si la imagen se muestra a otro tamaño.
const avenida_px = [
  { x: 0,    y: 404 },   // izquierdo
  { x: 1184, y: 208 }    // derecho
];

// -----------------------------
// DOM
// -----------------------------
const payload = typeof SERVER_PAYLOAD !== "undefined" ? SERVER_PAYLOAD : {};
const mapImg = document.getElementById("map-image");
const canvas = document.getElementById("map-canvas");

const hora = document.getElementById("hora");
const horaVal = document.getElementById("hora-val");
const clima = document.getElementById("clima");
const dia = document.getElementById("dia");
const btnPredict = document.getElementById("btn-predict");

const resVal = document.getElementById("resultado-valor");
const resEtq = document.getElementById("resultado-etiqueta");
const resultCard = document.getElementById("result-card");

let ctx = null;

// Chart instances container
const MFCharts = {
  hora: null,
  clima: null,
  dia: null,
  trafico: null
};

// -----------------------------
// Utilidades
// -----------------------------
function safeLog(...args) { try { console.log(...args); } catch(e){} }

hora && hora.addEventListener("input", () => { horaVal.innerText = hora.value; });

// -----------------------------
// Canvas sync (ajusta tamaño al DOM)
function syncCanvasToImage() {
  if (!mapImg || !canvas) return;
  const w = mapImg.clientWidth;
  const h = mapImg.clientHeight;

  // Ajusta tamaño lógico del canvas (CSS pixels)
  canvas.style.width = w + "px";
  canvas.style.height = h + "px";

  // Buffer de dibujo: mejorar nitidez con devicePixelRatio
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.round(w * dpr);
  canvas.height = Math.round(h * dpr);

  // Establecer transform para dibujar en CSS pixels
  if (!ctx) ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}

// -----------------------------
// Dibujo de la polilínea en PIXELES
function drawLineOnCanvas(color = "#2ECC71") {
  if (!ctx || !mapImg) return;

  // Limpiar
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // Escalas de la imagen actual respecto al tamaño base 1184x581
  const displayW = mapImg.clientWidth;
  const displayH = mapImg.clientHeight;
  const scaleX = displayW / 1184;
  const scaleY = displayH / 581;

  ctx.strokeStyle = color;
  ctx.lineWidth = 6;
  ctx.lineJoin = "round";
  ctx.lineCap = "round";

  ctx.beginPath();
  for (let i = 0; i < avenida_px.length; i++) {
    const px = {
      x: avenida_px[i].x * scaleX,
      y: avenida_px[i].y * scaleY
    };
    if (i === 0) ctx.moveTo(px.x, px.y);
    else ctx.lineTo(px.x, px.y);
  }
  ctx.stroke();
}

// -----------------------------
// MF Charts (Chart.js)
// buildMFChart: crea un gráfico lineal para la variable
function buildMFChart(canvasId, universo, mfsObj, options = {}) {
  const ctxEl = document.getElementById(canvasId);
  if (!ctxEl) return null;

  const labels = (universo || []).map(x => (typeof x === "number" ? x.toFixed(2) : x));

  const datasets = [];
  for (const [name, arr] of Object.entries(mfsObj || {})) {
    datasets.push({
      label: name,
      data: arr || [],
      fill: false,
      tension: 0.2,
      pointRadius: 0,
      borderWidth: 2
    });
  }

  const cfg = {
    type: "line",
    data: { labels, datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: "bottom" }
      },
      scales: {
        x: { display: true },
        y: { min: 0, max: 1 }
      }
    }
  };

  const chart = new Chart(ctxEl, cfg);
  return chart;
}

// Construir todas las MF charts desde payload
function initMFCharts() {
  if (!payload || !payload.universos || !payload.mfs) {
    safeLog("No payload.mfs/universos disponible para graficar.");
    return;
  }

  // destruir anteriores si existen (evita duplicados)
  if (MFCharts.hora) MFCharts.hora.destroy();
  if (MFCharts.clima) MFCharts.clima.destroy();
  if (MFCharts.dia) MFCharts.dia.destroy();
  if (MFCharts.trafico) MFCharts.trafico.destroy();

  MFCharts.hora = buildMFChart("mf-hora", payload.universos.hora, payload.mfs.hora);
  MFCharts.clima = buildMFChart("mf-clima", payload.universos.clima, payload.mfs.clima);
  MFCharts.dia = buildMFChart("mf-dia", payload.universos.dia, payload.mfs.dia);
  MFCharts.trafico = buildMFChart("mf-trafico", payload.universos.trafico, payload.mfs.trafico);
}

// -----------------------------
// Predict -> llama al backend y actualiza UI + color de línea
async function predictAjax() {
  try {
    const body = {
      hora: Number(hora.value),
      clima: Number(clima.value),
      dia: Number(dia.value)
    };

    const res = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });

    const data = await res.json();

    if (!res.ok) {
      alert("Error: " + (data.error || "Respuesta inválida"));
      safeLog("Predict error:", data);
      return;
    }

    // Mostrar resultado
    resVal.innerText = typeof data.valor === "number" ? data.valor.toFixed(2) : data.valor;
    resEtq.innerText = data.etiqueta || "-";

    // Pintar borde de la tarjeta
    resultCard.style.borderLeft = `6px solid ${data.color || "#3498db"}`;

    // Actualizar color de la línea
    drawLineOnCanvas(data.color || "#2ECC71");

  } catch (e) {
    safeLog("predictAjax exception:", e);
    alert("Error local: " + (e && e.message ? e.message : e));
  }
}

// -----------------------------
// Inicialización y eventos
function initAll() {
  // sync canvas
  syncCanvasToImage();

  // si hay payload de MFs, crear gráficas
  initMFCharts();

  // dibujar línea inicial
  drawLineOnCanvas("#2ECC71");

  // bind predict
  if (btnPredict) btnPredict.addEventListener("click", predictAjax);

  // llamada inicial opcional
  predictAjax();
}

// Redimensionar y redibujar
window.addEventListener("resize", () => {
  syncCanvasToImage();
  // redibuja con color actual de tarjeta
  const currentColor = resultCard ? resultCard.style.borderLeft.replace("6px solid ", "") : "#2ECC71";
  drawLineOnCanvas(currentColor || "#2ECC71");
});

// Esperar carga de imagen
if (mapImg) {
  if (mapImg.complete) {
    syncCanvasToImage();
    initAll();
  } else {
    mapImg.addEventListener("load", () => { syncCanvasToImage(); initAll(); });
  }
} else {
  // Si no hay imagen, solo inicializar gráficas
  initMFCharts();
  if (btnPredict) btnPredict.addEventListener("click", predictAjax);
}
