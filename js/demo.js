/* Demo interactiva: DTFT de dos tonos, muestreada en f_k = k fs / N.
 * Sin dependencias. fs fija en 1000 Hz, eje horizontal siempre en Hz.
 */
(function () {
  "use strict";

  var FS = 1000;
  var F_MAX = FS / 2;           // se muestra 0..fs/2 (simetría para x real)
  var MULTS = [1, 2, 4, 8, 16]; // N = L * m  (zero-padding)

  var canvas = document.getElementById("demo-canvas");
  if (!canvas) return;
  var ctx = canvas.getContext("2d");

  var el = function (id) { return document.getElementById(id); };
  var inL = el("d-L"), inN = el("d-N"), inF1 = el("d-F1"), inD = el("d-D"), inW = el("d-W");
  var vL = el("v-L"), vN = el("v-N"), vF1 = el("v-F1"), vD = el("v-D");
  var readout = el("readout");

  // Colores (coherentes con css/theme.css)
  var C_BG = "#0d0d10", C_GRID = "#2e2e38", C_AXIS = "#9a9aa6", C_TXT = "#f3efee";
  var C_DTFT = "#f3efee", C_DFT = "#d6455f";

  function ventana(L, tipo) {
    var w = new Array(L);
    for (var n = 0; n < L; n++) {
      w[n] = tipo === "hann" && L > 1 ? 0.5 - 0.5 * Math.cos(2 * Math.PI * n / (L - 1)) : 1;
    }
    return w;
  }

  // x[n] = w[n] * (cos(2π f1 n/fs) + cos(2π f2 n/fs)),  n = 0..L-1
  function senal(L, f1, f2, w) {
    var x = new Array(L);
    for (var n = 0; n < L; n++) {
      x[n] = w[n] * (Math.cos(2 * Math.PI * f1 * n / FS) + Math.cos(2 * Math.PI * f2 * n / FS));
    }
    return x;
  }

  // X(f) = sum_n x[n] e^{-j2π f n/fs}, devuelve |X(f)| normalizado (pico de un tono ≈ 1)
  function magDTFT(x, w, f) {
    var re = 0, im = 0;
    for (var n = 0; n < x.length; n++) {
      var ang = -2 * Math.PI * f * n / FS;
      re += x[n] * Math.cos(ang);
      im += x[n] * Math.sin(ang);
    }
    var Z = 0;
    for (var i = 0; i < w.length; i++) Z += w[i];
    return 2 * Math.sqrt(re * re + im * im) / Z;
  }

  function dibujar() {
    var L = parseInt(inL.value, 10);
    var m = MULTS[parseInt(inN.value, 10)];
    var N = L * m;
    var f1 = parseFloat(inF1.value);
    var D = parseFloat(inD.value);
    var f2 = Math.min(f1 + D, F_MAX - 10);     // mantener f2 dentro de la vista
    var tipo = inW.value;
    var w = ventana(L, tipo);
    var x = senal(L, f1, f2, w);

    vL.textContent = L + " muestras";
    vN.textContent = "N = " + N + " (×" + m + ")";
    vF1.textContent = f1 + " Hz";
    vD.textContent = (f2 - f1).toFixed(0) + " Hz";

    // Tamaño del canvas con devicePixelRatio
    var dpr = window.devicePixelRatio || 1;
    var cssW = canvas.clientWidth || (canvas.parentNode && canvas.parentNode.clientWidth) || 720;
    var cssH = 260; // altura fija: la diapositiva mide 720 px y debe caber también el panel
    canvas.style.height = cssH + "px";
    canvas.width = Math.round(cssW * dpr);
    canvas.height = Math.round(cssH * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    var padL = 52, padR = 16, padT = 14, padB = 40;
    var pw = cssW - padL - padR, ph = cssH - padT - padB;
    var X = function (f) { return padL + pw * f / F_MAX; };
    var Y = function (mag) { return padT + ph * (1 - mag / 1.3); };

    ctx.fillStyle = C_BG;
    ctx.fillRect(0, 0, cssW, cssH);

    // Rejilla y ejes
    ctx.strokeStyle = C_GRID; ctx.lineWidth = 1;
    ctx.fillStyle = C_AXIS; ctx.font = "12px sans-serif"; ctx.textAlign = "center";
    for (var f = 0; f <= F_MAX; f += 100) {
      ctx.beginPath(); ctx.moveTo(X(f), padT); ctx.lineTo(X(f), padT + ph); ctx.stroke();
      ctx.fillText(f, X(f), padT + ph + 16);
    }
    ctx.fillText("f [Hz]", padL + pw / 2, cssH - 6);
    ctx.textAlign = "right";
    [0, 0.5, 1].forEach(function (v) {
      ctx.fillText(v.toFixed(1), padL - 8, Y(v) + 4);
      ctx.beginPath(); ctx.moveTo(padL, Y(v)); ctx.lineTo(padL + pw, Y(v)); ctx.stroke();
    });
    ctx.strokeStyle = C_AXIS;
    ctx.beginPath(); ctx.moveTo(padL, padT + ph); ctx.lineTo(padL + pw, padT + ph); ctx.stroke();

    // DTFT continua (curva densa)
    var pasos = 800;
    ctx.strokeStyle = C_DTFT; ctx.lineWidth = 2; ctx.beginPath();
    for (var i = 0; i <= pasos; i++) {
      var fi = F_MAX * i / pasos;
      var yi = Y(magDTFT(x, w, fi));
      if (i === 0) ctx.moveTo(X(fi), yi); else ctx.lineTo(X(fi), yi);
    }
    ctx.stroke();

    // Muestras X[k] = X(k fs / N), k = 0..N/2 (hasta fs/2)
    ctx.fillStyle = C_DFT;
    for (var k = 0; k * FS / N <= F_MAX; k++) {
      var fk = k * FS / N;
      ctx.beginPath();
      ctx.arc(X(fk), Y(magDTFT(x, w, fk)), 3.2, 0, 2 * Math.PI);
      ctx.fill();
    }

    // Lectura: ¿se resuelven los dos tonos?  Umbral aprox.: fs/L (rect) o 2fs/L (Hann)
    var umbral = (tipo === "hann" ? 2 : 1) * FS / L;
    var medio = (f1 + f2) / 2;
    var valle = magDTFT(x, w, medio);
    var resuelto = valle < 0.71;   // hay valle a más de -3 dB en el punto medio
    readout.innerHTML =
      "Δf de rejilla = f<sub>s</sub>/N = " + (FS / N).toFixed(2) + " Hz" +
      " &nbsp;·&nbsp; resolución ≈ " + (tipo === "hann" ? "2" : "1") + "·f<sub>s</sub>/L = " + umbral.toFixed(1) + " Hz" +
      " &nbsp;·&nbsp; Δ = " + (f2 - f1).toFixed(0) + " Hz: <strong>" +
      (resuelto ? "resueltos (hay valle)" : "no resueltos (se funden)") + "</strong>";
  }

  // Un error dentro de dibujar() se muestra en la diapositiva en vez de fallar en silencio
  function dibujarSeguro() {
    try {
      dibujar();
    } catch (err) {
      readout.textContent = "Error en la demo: " + err.message;
      console.error("[demo]", err);
    }
  }

  // Los sliders no deben enviar las flechas a Reveal (que cambia de diapositiva)
  [inL, inN, inF1, inD, inW].forEach(function (inp) {
    inp.addEventListener("input", dibujarSeguro);
    inp.addEventListener("change", dibujarSeguro);
    inp.addEventListener("keydown", function (e) { e.stopPropagation(); });
  });
  window.addEventListener("resize", dibujarSeguro);

  // Reveal emite eventos DOM ("ready", "slidechanged") en su contenedor.
  // Redibujar al llegar a la diapositiva, cuando el canvas ya tiene tamaño real.
  document.addEventListener("slidechanged", dibujarSeguro);
  document.addEventListener("ready", dibujarSeguro);
  window.addEventListener("load", dibujarSeguro);
  dibujarSeguro();
})();
