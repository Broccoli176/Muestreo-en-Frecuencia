# AGENTS.md — Presentación "Muestreo en frecuencia y zero-padding"

Presentación en español (≈35–40 min, 28 diapositivas) para Señales y Sistemas, tema 8.
Híbrido: reveal.js (estructura, fórmulas, demo) + manim (3 animaciones en video).

## Estructura

| Ruta | Contenido |
|---|---|
| `index.html` | Las 28 diapositivas. Contiene las fórmulas (KaTeX), las notas del orador (`<aside class="notes">`) y la inicialización de Reveal. |
| `css/theme.css` | Tema propio. Todos los colores son variables en `:root`. |
| `js/demo.js` | Demo de la diapositiva 25: DTFT de dos tonos sobre canvas, sin dependencias. |
| `figs/make_figs.py` | Genera las figuras SVG de matplotlib y comprueba numéricamente los ejemplos. |
| `figs/*.svg` | Salidas de `make_figs.py`. Usadas: `dtft_vs_dft.svg` (diap. 5), `fuga_bin.svg` (diap. 17), `zero_padding.svg` (diap. 22), `estimar_tono.svg` (diap. 24). `aliasing_temporal.svg` se genera pero no se usa. |
| `manim/scenes.py` | Escenas `SamplingGrid` (diap. 6), `TemporalAliasing` (diap. 11), `ZeroPadding` (diap. 21). |
| `media/*.mp4` | Videos copiados desde la salida de manim. Los archivos intermedios de manim (subcarpetas de `media/`) se pueden borrar. |
| `guia/` | Guía en PDF para quien expone (`guia_expositor.tex` → `guia_expositor.pdf`, 26 páginas): teoría desde cero, guion de las 28 diapositivas y ejemplos/ejercicios resueltos. Figuras para papel (fondo blanco) en `guia/figs/*.pdf`, generadas por `guia/figs_guia.py`. Si cambian diapositivas o números, actualizar también la guía. |
| `vendor/` | Copias locales de reveal.js 6.0.2 y KaTeX 0.19.1 (desde `node_modules`). La presentación funciona sin internet. |
| `node_modules/`, `package.json` | Dependencias de npm (reveal.js, katex). `vendor/` ya contiene lo que se usa, así que `node_modules/` solo sirve para actualizar. |

### Mapa de diapositivas

1 título · 2 objetivos · 3 repaso DTFT · 4 preguntas motivadoras · 5 muestreo de la DTFT ·
6 video rejilla · 7 frecuencias negativas (k > N/2) · 8 dualidad · 9 deducción · 10 N ≥ L ·
11 video aliasing temporal · 12 ejemplo 1: muestrear la DTFT de {1,2,3,2,1} (N = 8, 5, 4, 3) ·
13 convolución con la DFT (N ≥ L + M − 1) · 14 espaciado ≠ resolución ·
15 enventanado (X_L = X ⊛ W) · 16 lóbulo de la rectangular y criterio de Rayleigh ·
17 fuga espectral y tono en un bin · 18 ejemplo dos tonos · 19 zero-padding · 20 interpolación ·
21 video zero-padding · 22 lo que no hace · 23 lo que sí hace (scalloping) ·
24 ejemplo 2: leer la frecuencia de un tono de 330 Hz (N = L, 4L, 16L) · 25 demo ·
26 ventanas · 27 resumen · 28 ejercicios.

Las preguntas de la diap. 4 se responden en la 10 y la 12 (pregunta 1), 14–24 (pregunta 2) y 17 (pregunta 3).

## Convenciones (no romper)

- **Frecuencia siempre en Hz** con \(f_s\). El eje horizontal es \(f\,[\text{Hz}]\).
  ω = 2πf/f_s aparece solo como equivalencia (diap. 3 y 28).
- **L y N:** \(L\) es la longitud de \(x[n]\) (\(n = 0,\dots,L-1\)); \(N\) es el número de muestras de \(X(f)\)
  y la longitud de la IDFT (\(k = 0,\dots,N-1\)). Las muestras se escriben siempre \(X[k]\) (no \(X_N[k]\)).
  \(x_N[n]\) es la IDFT de N puntos (señal repetida cada N); con \(N \ge L\) un periodo es x[n] seguida de ceros, por eso
  el zero-padding (diap. 19) usa el mismo símbolo. Un subíndice numérico en x (x_4, x_3) indica N, nunca una longitud.
  Solo en la diap. 15 (y en la sección 5.2 de la guía) x[n] es la señal completa y \(x_L\), \(X_L\) lo observado; en el resto x[n] ya son las L muestras.
- Notación: \(f_k = k f_s/N\), \(\Delta f = f_s/N\), \(N \ge L\), resolución ≈ \(f_s/L\).
  **\(\Delta f\) es siempre el espaciado de la rejilla.** La separación entre dos tonos es
  \(\Delta = f_2 - f_1\) (como en la demo). No usar \(\Delta f\) para la separación.
- **Ejemplo numérico de las diap. 18 y 26 y de los videos:** \(f_s=1000\) Hz, \(L=32\), \(f_1=300\) Hz.
  Usar **300 Hz, no 500 Hz**: 500 Hz cae en \(f_s/2\) y los dos términos de la exponencial coinciden, lo que duplica el pico.
  Rectangular: Δ = 20 Hz no se resuelve (1,00 en el punto medio); Δ = 50 Hz sí (0,31 = −10 dB en 325 Hz).
  Hann: Δ = 50 Hz no (−0,3 dB); Δ = 80 Hz sí (−6,4 dB). Scalloping a medio bin (rect.): −3,9 dB con N = L, −0,22 dB con N = 4L.
  Todos estos valores los imprime `make_figs.py`. Si cambias los números, recalcula con él.
- **Ejemplo 1 (diap. 12):** \(x = \{1,2,3,2,1\} = \{1,1,1\} * \{1,1,1\}\), así que \(X(f) = e^{-j4\pi f/f_s}[1 + 2\cos(2\pi f/f_s)]^2\)
  (ceros dobles en ±f_s/3). IDFT de N muestras: N = 8 → {1,2,3,2,1,0,0,0}; N = 5 → x; N = 4 → {2,2,3,2} con X[k] = {9,−1,1,−1};
  N = 3 → {3,3,3} con X[k] = {9,0,0}. `make_figs.py` evalúa X(k f_s/N) con la DTFT, no con `np.fft.fft(x, N)`.
- **Ejemplo 2 (diap. 24):** tono de 330 Hz, L = 32, rectangular. Máximo de |X[k]|: N = 32 → 343,75 Hz (+13,75 Hz, −3,01 dB);
  N = 128 → 328,13 Hz (−1,88 Hz, −0,06 dB); N = 512 → 330,08 Hz (+0,08 Hz, −0,01 dB). Nivel = |X[k]|/(L/2).
  El máximo de la DTFT está en 329,89 Hz (sesgo por la imagen en −330 Hz). Con 330 + 350 Hz y N = 512 hay un solo máximo.
- **Paleta negro + guinda.** Definida en `css/theme.css` (`:root`), `js/demo.js` (`C_*`), `figs/make_figs.py` (`BG`, `TXT`, `C_*`) y `manim/scenes.py` (`CURVE`, `ACCENT`, `MUTED`, `config.background_color`). Mantenerlas sincronizadas: fondo `#0d0d10`, texto `#f3efee`, acento `#d6455f`, profundo `#7a1830`.

## Trampas conocidas

- **No usar la clase `.controls`** en el HTML ni en el CSS propio. Reveal la usa para sus flechas de navegación, que tapan los sliders. El panel de la demo usa `.demo-controls`.
- **Tamaño de letra y fondo:** el tema `black` de reveal usa 42 px y fondo `#191919`. `theme.css` sobrescribe `--r-main-font-size: 36px` y `--r-background-color: #0d0d10` en `:root`. Con 42 px desbordaban varias diapositivas (5, 9, 10, 13–16, 28).
- **Altura de las diapositivas:** Reveal trabaja a 1280×720. El canvas de la demo tiene altura fija de 260 px (`cssH` en `demo.js`). Si subes ese valor, los sliders quedan fuera de la diapositiva.
- **Pie de figura y columnas:** `.two-col` usa `minmax(0,1fr)` y las figuras tienen `max-width:100%`. Sin esto, los SVG de 8 pulgadas se salen por la izquierda. Las listas largas junto a una figura usan `ul.dense` (diap. 17 y 24).
- **Fórmulas anchas:** una fórmula display no se parte sola; si no cabe, se corta por la derecha. Usar `.formula.small` o `gathered`, o sacar parte al texto.
- **Coma decimal en matplotlib:** en mathtext escribir `{,}` (p. ej. `8{,}5`); con `,` sola añade un espacio.
- **Demo a una columna:** el panel de sliders va en una sola columna, porque en dos columnas los controles de la derecha se cortaban.
- **Eventos de Reveal:** `demo.js` escucha `ready` y `slidechanged` en el DOM, no con la API interna de Reveal.

## Comandos

Ejecutar desde `C:\Users\fidel\Documents\Señales y Sistemas Practicas\Presentaciones\Muestreo-frecuencia`.

```powershell
# Figuras estáticas y comprobaciones numéricas (diap. 12, 17, 18, 23, 24 y 26)
python figs\make_figs.py

# Videos de manim, calidad final 1080p60 (ffmpeg debe estar en PATH)
$env:PATH = "C:\Users\fidel\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin;" + $env:PATH
manim -qh --disable_caching manim\scenes.py SamplingGrid TemporalAliasing ZeroPadding
Copy-Item media\videos\scenes\1080p60\*.mp4 media\ -Force

# Vista previa rápida (480p15) mientras se trabaja en las escenas
manim -ql --disable_caching manim\scenes.py SamplingGrid

# Guía del expositor: figuras y PDF (pdflatex tres pasadas por el índice; sin hyperref ni titlesec)
python guiaigs_guia.py
cd guia; 1..3 | ForEach-Object { pdflatex --disable-installer -interaction=nonstopmode guia_expositor.tex | Out-Null }; cd ..

# Sintaxis de la demo
node --check js\demo.js

# Captura de una diapositiva con todos los fragmentos visibles (aquí la 17 -> índice 16)
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --headless=new --hide-scrollbars `
  --window-size=1280,720 --virtual-time-budget=4000 --screenshot=diap17.png `
  "file:///C:/Users/fidel/Documents/Se%C3%B1ales%20y%20Sistemas%20Practicas/Presentaciones/Muestreo-frecuencia/index.html?fragments=false#/16"

# Servir la presentación (opcional; también abre bien con doble clic en index.html)
python -m http.server 8000
```

El `python` del PATH (3.14) tiene numpy y matplotlib, y basta para `make_figs.py`.

Verificar fórmulas LaTeX sin navegador: extraer los bloques `\[...\]` y `\(...\)` de `index.html` y pasarlos a `katex.renderToString(..., {throwOnError: true})` con `node_modules/katex`. Los delimitadores de `renderMathInElement` en el `<script>` final no son fórmulas: ignorar esas dos coincidencias.

## Uso de la presentación

- `index.html` se abre con doble clic. Tecla **S** muestra las notas del orador. Para PDF, añadir `?print-pdf` a la URL.
- Los videos se reproducen automáticamente al entrar en su diapositiva (`data-autoplay`).

## Estado de verificación

- Ya verificado: los números de los ejemplos (`make_figs.py`), las 238 fórmulas con KaTeX (las entidades `&lt;`/`&gt;` de la diap. 7 hay que decodificarlas antes), las referencias locales de `index.html`, la sintaxis de `demo.js`, fotogramas de los videos y capturas de Chrome headless a 1280×720 con `?fragments=false` (nada se corta). Las diap. 12 y 24 (ejemplos añadidos el 25-nov-2026) se capturaron aparte; el resto no cambió de aspecto.
- **No verificado:** la demo interactiva en uso (sliders), la reproducción de los videos dentro de Reveal y el zoom de la ventana del navegador.
