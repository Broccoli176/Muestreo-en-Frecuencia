# AGENTS.md — Presentación "Muestreo en frecuencia y zero-padding"

Presentación en español (≈38 min, 29 diapositivas) para Señales y Sistemas, tema 8.
Híbrido: reveal.js (estructura, fórmulas, demo) + manim (3 animaciones en video).

## Estructura

| Ruta | Contenido |
|---|---|
| `index.html` | Las 29 diapositivas. Contiene las fórmulas (KaTeX), las notas del orador (`<aside class="notes">`) y la inicialización de Reveal. |
| `css/theme.css` | Tema propio. Todos los colores son variables en `:root`. |
| `js/demo.js` | Demo de la diapositiva 27: DTFT de dos tonos sobre canvas, sin dependencias. |
| `figs/make_figs.py` | Genera las figuras SVG de matplotlib y comprueba numéricamente los ejemplos. |
| `figs/*.svg` | Salidas de `make_figs.py`. Usadas: `dtft_vs_dft.svg` (diap. 5), `ejemplo1_senal.svg` (diap. 12), `ejemplo1_N8/N5/N4/N3.svg` (diap. 13, una columna por N, aparecen una a una), `ventana_rect.svg` (diap. 16), `rayleigh.svg` (diap. 17), `fuga_bin.svg` (diap. 18), `dos_tonos_20.svg` y `dos_tonos_50.svg` (diap. 19: cada tono discontinuo, suma continua), `zp_longitudes.svg` (diap. 20: {1,2,3,2,1} con N = 5 y N = 10; k pares = muestras de N = 5, k impares nuevas), `zero_padding.svg` (diap. 23), `estimar_tono.svg` (diap. 25), `resolucion_padding.svg` (diap. 26: 330 + 350 Hz con N = 512, L = 32 frente a L = 128). `aliasing_temporal.svg` se genera pero no se usa. |
| `manim/scenes.py` | Escenas `SamplingGrid` (diap. 6), `TemporalAliasing` (diap. 11), `ZeroPadding` (diap. 22). |
| `media/*.mp4` | Videos copiados desde la salida de manim. Los archivos intermedios de manim (subcarpetas de `media/`) se pueden borrar. |
| `guia/` | Guía en PDF para quien expone (`guia_expositor.tex` → `guia_expositor.pdf`, 27 páginas): teoría desde cero, guion de las 29 diapositivas y ejemplos/ejercicios resueltos. Figuras para papel (fondo blanco) en `guia/figs/*.pdf`, generadas por `guia/figs_guia.py`. Si cambian diapositivas o números, actualizar también la guía. |
| `vendor/` | Copias locales de reveal.js 6.0.2 y KaTeX 0.19.1 (desde `node_modules`). La presentación funciona sin internet. |
| `node_modules/`, `package.json` | Dependencias de npm (reveal.js, katex). `vendor/` ya contiene lo que se usa, así que `node_modules/` solo sirve para actualizar. |

### Mapa de diapositivas

1 título · 2 objetivos · 3 repaso DTFT · 4 preguntas motivadoras · 5 muestreo de la DTFT ·
6 video rejilla · 7 frecuencias negativas (k > N/2) · 8 dualidad · 9 deducción · 10 N ≥ L ·
11 video aliasing temporal · 12 ejemplo 1: la señal {1,2,3,2,1} y su |X(f)| ·
13 ejemplo 1: muestrear con N = 8, 5, 4, 3 · 14 convolución con la DFT (N ≥ L + M − 1) ·
15 espaciado ≠ resolución · 16 ver L muestras = ventana rectangular (Dirichlet, lóbulo 2f_s/L) ·
17 criterio de Rayleigh (Δ ≈ f_s/L) · 18 tono en un bin y scalloping · 19 ejemplo dos tonos ·
20 zero-padding · 21 interpolación · 22 video zero-padding · 23 lo que no hace ·
24 lo que sí hace (scalloping) · 25 ejemplo 2: leer la frecuencia de un tono de 330 Hz (N = L, 4L, 16L) ·
26 ejemplo 2: segundo tono en 350 Hz (N lee, L separa) · 27 demo · 28 resumen · 29 ejercicios.

Las preguntas de la diap. 4 se responden en la 10, 12 y 13 (pregunta 1), 15–26 (pregunta 2) y 18 (pregunta 3).

## Límites con los temas 9 y 10 (no invadir)

Otros grupos exponen el tema 9 (*fuga espectral y ventanas: truncamiento, rectangular, Hann,
Hamming*) y el tema 10 (*FFT: algoritmo, complejidad, DFT frente a FFT, aplicaciones*). Por eso,
desde el 2-dic-2026:

- Se eliminó la antigua diapositiva 26 (rectangular frente a Hann) y se unieron las antiguas
  15 (enventanado, convolución en frecuencia) y 16 (Dirichlet) en una sola diapositiva 15 sin la integral ni
  los lóbulos laterales (−13 dB).
- La fuga espectral solo se **nombra** (diap. 18) remitiendo al tema 9. La demo no tiene selector
  de ventana (queda un `<select id="d-W" hidden>` con solo `rect` para no tocar la lógica de `demo.js`).
- La FFT solo se cita como la herramienta que calcula la DFT. No explicar su algoritmo,
  N log₂ N, overlap-add ni overlap-save.
- Si se añade contenido, comprobar antes que no sea de esos temas.

## Convenciones (no romper)

- **Frecuencia siempre en Hz** con \(f_s\). El eje horizontal es \(f\,[\text{Hz}]\).
  ω = 2πf/f_s aparece solo como equivalencia (diap. 3 y 29).
- **L y N:** \(L\) es la longitud de \(x[n]\) (\(n = 0,\dots,L-1\)); \(N\) es el número de muestras de \(X(f)\)
  y la longitud de la IDFT (\(k = 0,\dots,N-1\)). Las muestras se escriben siempre \(X[k]\) (no \(X_N[k]\)).
  \(x_N[n]\) es la IDFT de N puntos (señal repetida cada N); con \(N \ge L\) un periodo es x[n] seguida de ceros, por eso
  el zero-padding (diap. 20) usa el mismo símbolo. Un subíndice numérico en x (x_4, x_3) indica N, nunca una longitud.
  x[n] son siempre las L muestras observadas (ya no se usa x_L).
- Notación: \(f_k = k f_s/N\), \(\Delta f = f_s/N\), \(N \ge L\), resolución ≈ \(f_s/L\).
  **\(\Delta f\) es siempre el espaciado de la rejilla.** La separación entre dos tonos es
  \(\Delta = f_2 - f_1\) (como en la demo). No usar \(\Delta f\) para la separación.
- **Ejemplo numérico de la diap. 19, la demo y los videos:** \(f_s=1000\) Hz, \(L=32\), \(f_1=300\) Hz.
  Usar **300 Hz, no 500 Hz**: 500 Hz cae en \(f_s/2\) y los dos términos de la exponencial coinciden, lo que duplica el pico.
  Rectangular: Δ = 20 Hz no se resuelve (1,00 en el punto medio); Δ = 50 Hz sí (0,31 = −10 dB en 325 Hz).
  Hann (solo lo imprime `make_figs.py`; no está en la presentación): Δ = 50 Hz no (−0,3 dB); Δ = 80 Hz sí (−6,4 dB).
  Scalloping a medio bin (rect.): −3,9 dB con N = L, −0,22 dB con N = 4L.
  Todos estos valores los imprime `make_figs.py`. Si cambias los números, recalcula con él.
- **Ejemplo 1 (diap. 12 y 13):** \(x = \{1,2,3,2,1\} = \{1,1,1\} * \{1,1,1\}\), así que \(X(f) = e^{-j4\pi f/f_s}[1 + 2\cos(2\pi f/f_s)]^2\)
  (ceros dobles en ±f_s/3). IDFT de N muestras: N = 8 → {1,2,3,2,1,0,0,0}; N = 5 → x; N = 4 → {2,2,3,2} con X[k] = {9,−1,1,−1};
  N = 3 → {3,3,3} con X[k] = {9,0,0}. `make_figs.py` evalúa X(k f_s/N) con la DTFT, no con `np.fft.fft(x, N)`.
- **Ejemplo 2 (diap. 25 y 26):** tono de 330 Hz, L = 32, rectangular. Máximo de |X[k]|: N = 32 → 343,75 Hz (+13,75 Hz, −3,01 dB);
  N = 128 → 328,13 Hz (−1,88 Hz, −0,06 dB); N = 512 → 330,08 Hz (+0,08 Hz, −0,01 dB). Nivel = |X[k]|/(L/2).
  El máximo de la DTFT está en 329,89 Hz (sesgo por la imagen en −330 Hz). Con 330 + 350 Hz y N = 512: L = 32 da un solo máximo (punto medio 0,99); L = 128 da dos (punto medio 0,26).
- **Paleta negro + guinda.** Definida en `css/theme.css` (`:root`), `js/demo.js` (`C_*`), `figs/make_figs.py` (`BG`, `TXT`, `C_*`) y `manim/scenes.py` (`CURVE`, `ACCENT`, `MUTED`, `config.background_color`). Mantenerlas sincronizadas: fondo `#0d0d10`, texto `#f3efee`, acento `#d6455f`, profundo `#7a1830`.

## Trampas conocidas

- **No usar la clase `.controls`** en el HTML ni en el CSS propio. Reveal la usa para sus flechas de navegación, que tapan los sliders. El panel de la demo usa `.demo-controls`.
- **Tamaño de letra y fondo:** el tema `black` de reveal usa 42 px y fondo `#191919`. `theme.css` sobrescribe `--r-main-font-size: 36px` y `--r-background-color: #0d0d10` en `:root`. Con 42 px desbordaban varias diapositivas (5, 9, 10, 13–16, 28).
- **Altura de las diapositivas:** Reveal trabaja a 1280×720. El canvas de la demo tiene altura fija de 260 px (`cssH` en `demo.js`). Si subes ese valor, los sliders quedan fuera de la diapositiva.
- **Pie de figura y columnas:** `.two-col` usa `minmax(0,1fr)` y las figuras tienen `max-width:100%`. Sin esto, los SVG de 8 pulgadas se salen por la izquierda. Las listas largas junto a una figura usan `ul.dense` (diap. 18 y 25).
- **Fórmulas anchas:** una fórmula display no se parte sola; si no cabe, se corta por la derecha. Usar `.formula.small` o `gathered`, o sacar parte al texto.
- **Coma decimal en matplotlib:** en mathtext escribir `{,}` (p. ej. `8{,}5`); con `,` sola añade un espacio.
- **Demo a una columna:** el panel de sliders va en una sola columna, porque en dos columnas los controles de la derecha se cortaban.
- **Estilos de la demo:** el color y el ancho mínimo de los valores van en `.demo-controls span[id^="v-"]`. Una regla genérica `.demo-controls span` también afecta a los `span` internos de KaTeX y desordena las etiquetas \(f_1\) y \(\Delta\).
- **Diap. 13 y 19:** entran justas a 1280×720; si se añade texto, se corta la última línea. La 13 usa `.grid4.big`; la 26, `img.wide` y `.small-cards`. Si un ejemplo no cabe, se puede partir en dos diapositivas (el usuario lo autorizó), renumerando notas, guía y este archivo.
- **Eventos de Reveal:** `demo.js` escucha `ready` y `slidechanged` en el DOM, no con la API interna de Reveal.

## Comandos

Ejecutar desde `C:\Users\fidel\Documents\Señales y Sistemas Practicas\Presentaciones\Muestreo-frecuencia`.

```powershell
# Figuras estáticas y comprobaciones numéricas (diap. 12, 13, 16–20, 24, 25 y 26)
python figs\make_figs.py

# Videos de manim, calidad final 1080p60 (ffmpeg debe estar en PATH)
$env:PATH = "C:\Users\fidel\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin;" + $env:PATH
manim -qh --disable_caching manim\scenes.py SamplingGrid TemporalAliasing ZeroPadding
Copy-Item media\videos\scenes\1080p60\*.mp4 media\ -Force

# Vista previa rápida (480p15) mientras se trabaja en las escenas
manim -ql --disable_caching manim\scenes.py SamplingGrid

# Guía del expositor: figuras y PDF (pdflatex tres pasadas por el índice; sin hyperref ni titlesec)
python guia\figs_guia.py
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

- Diap. 16 dividida (2-dic-2026): ventana rectangular (16) y criterio de Rayleigh (17), cada una con figura. Total 29 diapositivas; guía de 27 páginas sin warnings.
- Ejemplos con figuras (2-dic-2026, numeración de entonces): ejemplo 1 en dos diapositivas (12 y 13), dos tonos con figuras (18), flechas de error y Δf (24) y diapositiva nueva 25. Total 28 diapositivas. Capturas de las 12, 13, 24 y 25 revisadas; guía de 26 páginas sin warnings.
- Tras el recorte del 2-dic-2026 (26 diapositivas): 215 fórmulas sin errores en KaTeX, `node --check js/demo.js`, guía compilada (25 páginas) y capturas de las diap. 2, 15, 16, 21, 24 y 25.
- Ya verificado antes: los números de los ejemplos (`make_figs.py`), las 238 fórmulas con KaTeX (las entidades `&lt;`/`&gt;` de la diap. 7 hay que decodificarlas antes), las referencias locales de `index.html`, la sintaxis de `demo.js`, fotogramas de los videos y capturas de Chrome headless a 1280×720 con `?fragments=false` (nada se corta). Las diap. 12 y 24 (ejemplos añadidos el 25-nov-2026) se capturaron aparte; el resto no cambió de aspecto.
- **No verificado:** la demo interactiva en uso (sliders), la reproducción de los videos dentro de Reveal y el zoom de la ventana del navegador.
