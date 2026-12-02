"""Figuras estáticas para la presentación (eje horizontal siempre en Hz).

Ejecutar:  python figs/make_figs.py
Genera SVG en figs/ y también imprime las comprobaciones numéricas del ejemplo.
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# La consola de Windows (cp1252) no imprime "Δ"; forzar UTF-8 en la salida
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# --- Parámetros del ejemplo (diapositivas 16-19 y demo) ---
FS = 1000.0      # frecuencia de muestreo [Hz]
L = 32           # longitud de la señal (ventana rectangular)
F1 = 300.0       # tono 1 [Hz] (lejos de fs/2 para no degenerar)
DELTA_NO = 20.0  # separación Δ = f2 - f1 que NO se resuelve [Hz]  (< fs/L = 31.25 Hz)
DELTA_SI = 50.0  # separación que SÍ se resuelve con rectangular [Hz] (> fs/L)
DELTA_HANN = 80.0  # separación que Hann ya resuelve [Hz] (Hann necesita ≈ 2 fs/L)

# Ventanas de longitud L (Hann simétrica, igual que js/demo.js)
VENTANAS = {"rectangular": np.ones(L), "Hann": np.hanning(L)}

# Tono para la figura del tono en un bin (diap. 18): en un bin (k = 8) y a medio bin (k = 8,5), N = L
F_EN_BIN = 8 * FS / L      # 250 Hz
F_MEDIO_BIN = 8.5 * FS / L  # 265,625 Hz

# Ejemplo 1 (diap. 12): muestrear la DTFT de una secuencia corta, L = 5.
# x = {1,1,1} * {1,1,1}, así que X(f) = e^{-j4πf/fs} [1 + 2cos(2πf/fs)]^2 (ceros dobles en ±fs/3)
X_CORTA = np.array([1.0, 2.0, 3.0, 2.0, 1.0])
N_CORTA = (8, 5, 4, 3)

# Ejemplo 2 (diap. 25): leer la frecuencia de un tono con zero-padding (rectangular, L = 32)
F_TONO = 330.0
MULTS_TONO = (1, 4, 16)  # N = L, 4L, 16L

# Colores coherentes con theme.css (negro + guinda)
BG = "#0d0d10"
TXT = "#f3efee"
C_MUTED = "#9a9aa6"
C_DTFT = "#f3efee"
C_DFT = "#d6455f"
C_GRID = "#2e2e38"
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "axes.edgecolor": "#9a9aa6", "axes.labelcolor": TXT, "text.color": TXT,
    "xtick.color": TXT, "ytick.color": TXT, "legend.labelcolor": TXT,
})


def senal(f_a, f_b, n_len=L, w=None):
    n = np.arange(n_len)
    x = np.cos(2 * np.pi * f_a * n / FS) + np.cos(2 * np.pi * f_b * n / FS)
    return x if w is None else x * w


def espectro_db(x, n_fft, f_axis_max=FS):
    """|X(f)| en dB sobre la rejilla f_k = k fs / N (DFT con zero-padding)."""
    X = np.fft.fft(x, n_fft)
    f = np.arange(n_fft) * FS / n_fft
    mag = np.abs(X) / np.max(np.abs(X))
    return f, 20 * np.log10(np.maximum(mag, 1e-6))


def dtft_en_f(x, f_eval):
    """X(f) = sum_n x[n] e^{-j 2 pi f n / fs}, evaluada en f_eval (Hz)."""
    n = np.arange(len(x))
    E = np.exp(-2j * np.pi * np.outer(f_eval, n) / FS)
    return E @ x


def comprobar_resolucion():
    """Imprime si dos tonos separados Δ se distinguen con L = 32 (diap. 19; Hann solo como referencia, es del tema 9)."""
    f_res = FS / L
    print(f"fs/L = {f_res:.2f} Hz  (ancho nulo-a-nulo del lóbulo = {2*f_res:.2f} Hz)")
    for nombre, w in VENTANAS.items():
        print(f"Ventana {nombre}:")
        for delta in (DELTA_NO, DELTA_SI, DELTA_HANN):
            x = senal(F1, F1 + delta, w=w)
            f, db = espectro_db(x, 4096)  # zero-padding fino para ver la forma continua
            # Criterio: en el punto medio entre los tonos, ¿hay un valle real (< -3 dB)?
            # |X| normalizado al máximo de |X(f)|.
            medio = F1 + delta / 2
            mid_db = db[np.argmin(np.abs(f - medio))]
            print(f"  Δ = {delta:4.0f} Hz -> |X| en el punto medio = {10 ** (mid_db / 20):.2f}"
                  f" = {mid_db:6.1f} dB  "
                  f"({'resuelto (hay valle)' if mid_db < -3 else 'NO resuelto (se funden)'})")


def comprobar_umbral():
    """Menor Δ (pasos de 1 Hz) con valle < -3 dB en el punto medio (notas de la diap. 17).

    Con dos cosenos en fase el resultado no es monótono en Δ: depende de la fase relativa.
    """
    deltas = np.arange(5.0, 151.0, 1.0)
    for nombre, w in VENTANAS.items():
        resuelto = []
        for delta in deltas:
            f, db = espectro_db(senal(F1, F1 + delta, w=w), 4096)
            resuelto.append(db[np.argmin(np.abs(f - (F1 + delta / 2)))] < -3)
        resuelto = np.array(resuelto)
        primero = deltas[np.argmax(resuelto)]
        estable = deltas[np.max(np.nonzero(~resuelto)[0]) + 1]
        print(f"Umbral {nombre:11s}: primer Δ con valle = {primero:.0f} Hz; "
              f"resueltos todos desde Δ = {estable:.0f} Hz")


def comprobar_scalloping():
    """Pérdida de un tono a medio bin, |W(fs/2N)| / |W(0)|, para N = L y N = 4L (diap. 18 y 24)."""
    n = np.arange(L)
    for nombre, w in VENTANAS.items():
        for mult in (1, 4):
            desfase = FS / (2 * mult * L)  # peor caso: el tono cae a medio bin
            perdida = np.abs(np.sum(w * np.exp(-2j * np.pi * desfase * n / FS))) / np.sum(w)
            print(f"Scalloping {nombre:11s} N = {mult:2d}L: {20 * np.log10(perdida):6.2f} dB")


def comprobar_en_bin():
    """Tono en un bin con N = L: la DFT tiene una sola raya en [0, fs/2] (diap. 18)."""
    n = np.arange(L)
    for f0 in (F_EN_BIN, F_MEDIO_BIN):
        Xk = np.abs(np.fft.fft(np.cos(2 * np.pi * f0 * n / FS))) / (L / 2)
        mitad = Xk[: L // 2 + 1]
        print(f"f0 = {f0:7.3f} Hz: bins distintos de cero en [0, fs/2] = "
              f"{np.sum(mitad > 1e-9):2d}, pico = {mitad.max():.3f} "
              f"({20 * np.log10(mitad.max()):.2f} dB)")


def comprobar_periodizacion():
    """Ejemplo 1 (diap. 12): IDFT de N muestras de X(f) para x = {1,2,3,2,1}.

    Las muestras X(k fs/N) se evalúan directamente con la DTFT (no con la FFT de x),
    para que el caso N < L no dependa de cómo numpy trate una entrada más larga que N.
    """
    n = np.arange(len(X_CORTA))
    for N in N_CORTA:
        Xk = np.exp(-2j * np.pi * np.outer(np.arange(N), n) / N) @ X_CORTA
        xN = np.real(np.fft.ifft(Xk))
        if np.allclose(Xk.imag, 0, atol=1e-12):
            muestras = "{" + ", ".join(f"{v:g}" for v in np.round(Xk.real, 6) + 0.0) + "}"
        else:
            muestras = "(complejas)"
        print(f"x = {{1,2,3,2,1}}, N = {N}: X[k] = {muestras:16s} -> x_N[n] = "
              "{" + ", ".join(f"{v:g}" for v in np.round(xN, 6) + 0.0) + "}")


def comprobar_estimacion_tono():
    """Ejemplo 2 (diap. 25): máximo de |X[k]| para un tono de 330 Hz con N = L, 4L, 16L.

    Nivel: |X[k]| / (L/2) en dB (0 dB = tono que cae en un bin).
    """
    x = np.cos(2 * np.pi * F_TONO * np.arange(L) / FS)
    for mult in MULTS_TONO:
        N = mult * L
        mag = np.abs(np.fft.fft(x, N))[: N // 2 + 1] / (L / 2)
        k = np.argmax(mag)
        print(f"Tono {F_TONO:.0f} Hz, N = {mult:2d}L = {N:3d}: Δf = {FS / N:6.3f} Hz, "
              f"máximo en {k * FS / N:7.3f} Hz, error = {k * FS / N - F_TONO:+7.3f} Hz "
              f"(Δf/2 = {FS / (2 * N):.3f}), nivel = {20 * np.log10(mag[k]):6.2f} dB")
    # El máximo de la DTFT se desplaza un poco por la imagen en -330 Hz (ventana corta)
    f_fino = np.linspace(F_TONO - 5, F_TONO + 5, 10001)
    pico = f_fino[np.argmax(np.abs(dtft_en_f(x, f_fino)))]
    print(f"Máximo de la DTFT continua: {pico:.2f} Hz (sesgo {pico - F_TONO:+.2f} Hz por la imagen)")
    # La resolución no cambia: un segundo tono a 330 + 20 Hz sigue fundido aunque N = 16L
    N = MULTS_TONO[-1] * L
    f, db = espectro_db(senal(F_TONO, F_TONO + DELTA_NO), N)
    banda = (f > F_TONO - 80) & (f < F_TONO + DELTA_NO + 80)
    m = 10 ** (db[banda] / 20)
    picos = np.sum((m[1:-1] > m[:-2]) & (m[1:-1] > m[2:]) & (m[1:-1] > 0.5))
    print(f"Tonos {F_TONO:.0f} y {F_TONO + DELTA_NO:.0f} Hz con N = {N}: "
          f"{picos} máximo(s) por encima de 0,5 -> {'fundidos' if picos == 1 else 'resueltos'}")


def fig_dtft_vs_dft():
    """Diap. 5: la DTFT continua y sus muestras en la rejilla f_k = k fs/N (N=L)."""
    x = senal(F1, F1 + DELTA_SI)
    f_cont = np.linspace(0, FS, 2000, endpoint=False)
    Xc = np.abs(dtft_en_f(x, f_cont))
    Xc /= Xc.max()
    f_k, Xk = espectro_db(x, L)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(f_cont, Xc, color=C_DTFT, lw=1.4, label=r"$|X(f)|$  (DTFT continua)")
    ax.stem(f_k, 10 ** (Xk / 20), linefmt=C_DFT, markerfmt="o", basefmt=" ",
            label=r"$|X[k]| = |X(k\,f_s/N)|$, $N=L$")
    ax.set_xlabel("f [Hz]")
    ax.set_ylabel("|X|  (normalizado)")
    ax.set_xlim(0, FS)
    ax.grid(True, color=C_GRID, lw=0.5, alpha=0.6)
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "dtft_vs_dft.svg"))
    plt.close(fig)


def fig_zero_padding():
    """Diap. 24: L fijo, N = L, 2L, 4L, 16L. La DTFT (curva) es la misma."""
    x = senal(F1, F1 + DELTA_SI)
    f_cont = np.linspace(0, 700, 3000)
    Xc = np.abs(dtft_en_f(x, f_cont))
    Xc /= Xc.max()
    fig, axes = plt.subplots(2, 2, figsize=(9, 5.4), sharex=True, sharey=True)
    for ax, mult in zip(axes.ravel(), (1, 2, 4, 16)):
        N = mult * L
        ax.plot(f_cont, Xc, color=C_DTFT, lw=1.0, alpha=0.7)
        f_k, Xk = espectro_db(x, N)
        mask = f_k <= 700
        ax.plot(f_k[mask], np.abs(np.fft.fft(x, N))[mask] / np.abs(np.fft.fft(x, N)).max(),
                "o", ms=3, color=C_DFT)
        ax.set_title(f"N = {mult}L = {N}", fontsize=10)
        ax.grid(True, color=C_GRID, lw=0.4, alpha=0.5)
    for ax in axes[-1]:
        ax.set_xlabel("f [Hz]")
    for ax in axes[:, 0]:
        ax.set_ylabel("|X|")
    fig.suptitle("Zero-padding: mismo L, más muestras de la misma DTFT", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "zero_padding.svg"))
    plt.close(fig)


def fig_aliasing_temporal():
    """Diap. 10-11 (no se usa en el HTML): muestrear X(f) con N < L replica x[n] y se solapa."""
    x = np.zeros(4 * L)
    x[:L] = np.hanning(L + 2)[1:-1]  # pulso corto de longitud L
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
    n = np.arange(len(x))
    axes[0].stem(n, x, linefmt=C_DTFT, markerfmt="o", basefmt=" ")
    axes[0].set_title(f"$x[n]$, longitud $L={L}$", fontsize=10)
    axes[0].set_xlabel("n")
    N = L // 2  # N < L -> aliasing temporal
    xN = np.zeros(N)
    for r in range(int(np.ceil(L / N))):
        seg = x[r * N : r * N + N]
        xN[: len(seg)] += seg
    xplot = np.tile(xN, len(x) // N + 1)[: len(x)]
    axes[1].stem(n, xplot, linefmt=C_DFT, markerfmt="o", basefmt=" ")
    axes[1].set_title(f"IDFT de $X[k]$ con $N={N}<L$: replicas solapadas", fontsize=10)
    axes[1].set_xlabel("n")
    for ax in axes:
        ax.grid(True, color=C_GRID, lw=0.4, alpha=0.5)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "aliasing_temporal.svg"))
    plt.close(fig)


def fig_fuga_bin():
    """Diap. 18: un tono con N = L. En un bin la DFT ve una raya; a medio bin ve la fuga."""
    n = np.arange(L)
    f_cont = np.linspace(0, FS / 2, 2000)
    f_k = np.arange(L) * FS / L
    mask = f_k <= FS / 2
    fig, axes = plt.subplots(2, 1, figsize=(6.4, 4.8), sharex=True, sharey=True)
    casos = (
        (F_EN_BIN, f"En un bin: $f_0 = 8\\,f_s/N = {F_EN_BIN:.0f}$ Hz"),
        # {,} evita que mathtext añada un espacio tras la coma decimal
        (F_MEDIO_BIN, f"A medio bin: $f_0 = 8{{,}}5\\,f_s/N = {F_MEDIO_BIN:.1f}$ Hz".replace(".", "{,}")),
    )
    for ax, (f0, titulo) in zip(axes, casos):
        x = np.cos(2 * np.pi * f0 * n / FS)
        Xc = np.abs(dtft_en_f(x, f_cont)) / (L / 2)   # 1 = pico de un tono
        Xk = np.abs(np.fft.fft(x, L)) / (L / 2)
        ax.plot(f_cont, Xc, color=C_DTFT, lw=1.2, label=r"$|X(f)|$ (DTFT)")
        ax.stem(f_k[mask], Xk[mask], linefmt=C_DFT, markerfmt="o", basefmt=" ",
                label=r"$|X[k]|$, $N=L=32$")
        ax.set_title(titulo, fontsize=10)
        ax.set_ylabel("|X|  (normalizado)")
        ax.set_ylim(0, 1.15)
        ax.grid(True, color=C_GRID, lw=0.5, alpha=0.6)
    pico = (np.abs(np.fft.fft(np.cos(2 * np.pi * F_MEDIO_BIN * n / FS))) / (L / 2))[: L // 2 + 1].max()
    axes[1].annotate(f"pico de la DFT: {20 * np.log10(pico):.1f} dB".replace(".", ","),
                     xy=(F_MEDIO_BIN, pico), xytext=(340, 0.85), color=TXT, fontsize=9,
                     arrowprops=dict(arrowstyle="->", color=TXT, lw=0.8))
    axes[0].legend(loc="upper right", frameon=False, fontsize=8)
    axes[1].set_xlabel("f [Hz]")
    axes[1].set_xlim(0, FS / 2)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "fuga_bin.svg"))
    plt.close(fig)


def fig_estimar_tono():
    """Diap. 25: con más N el máximo de |X[k]| se acerca a f0; la curva (y la resolución) no cambia."""
    x = np.cos(2 * np.pi * F_TONO * np.arange(L) / FS)
    f_min, f_max = 260.0, 400.0
    f_cont = np.linspace(f_min, f_max, 1500)
    Xc = np.abs(dtft_en_f(x, f_cont)) / (L / 2)   # 0 dB = tono en un bin
    fig, axes = plt.subplots(2, 1, figsize=(6.4, 4.8), sharex=True, sharey=True)
    for ax, mult in zip(axes, (MULTS_TONO[0], MULTS_TONO[-1])):
        N = mult * L
        f_k = np.arange(N) * FS / N
        Xk = np.abs(np.fft.fft(x, N)) / (L / 2)
        k_max = np.argmax(Xk[: N // 2 + 1])
        vis = (f_k >= f_min) & (f_k <= f_max)
        ax.plot(f_cont, Xc, color=C_DTFT, lw=1.2, label=r"$|X(f)|$ (DTFT)")
        if mult == 1:
            ax.stem(f_k[vis], Xk[vis], linefmt=C_DFT, markerfmt="o", basefmt=" ",
                    label=r"$|X[k]|$")
        else:
            ax.plot(f_k[vis], Xk[vis], "o", ms=3, color=C_DFT, label=r"$|X[k]|$")
        ax.axvline(F_TONO, color=C_MUTED, ls="--", lw=0.9, label=r"$f_0 = 330$ Hz")
        ax.plot(f_k[k_max], Xk[k_max], "o", ms=11, mfc="none", mec=TXT, mew=1.4)
        f_est = k_max * FS / N
        if mult == 1:
            # Flechas: error de lectura (f0 -> máximo) y espaciado de la rejilla
            ax.annotate("", xy=(F_TONO, 0.86), xytext=(f_est, 0.86),
                        arrowprops=dict(arrowstyle="<->", color=C_DFT, lw=1.1, shrinkA=0, shrinkB=0))
            ax.text(f_est + 3, 0.84, "error", color=C_DFT, fontsize=9, va="center")
            ax.annotate("", xy=(f_est - FS / N, 0.38), xytext=(f_est, 0.38),
                        arrowprops=dict(arrowstyle="<->", color=C_MUTED, lw=1.0, shrinkA=0, shrinkB=0))
            ax.text(f_est - FS / (2 * N), 0.27, r"$\Delta f$", color=C_MUTED, fontsize=9, ha="center")
        num = lambda v, d=2: f"{v:.{d}f}".replace(".", ",")
        ax.set_title(f"N = {'' if mult == 1 else mult}L = {N}: máximo en {num(f_est)} Hz "
                     f"(error {'+' if f_est >= F_TONO else '−'}{num(abs(f_est - F_TONO))} Hz)",
                     fontsize=10)
        ax.set_ylabel("|X|  (normalizado)")
        ax.set_ylim(0, 1.15)
        ax.grid(True, color=C_GRID, lw=0.5, alpha=0.6)
    axes[0].legend(loc="upper right", frameon=False, fontsize=8)
    axes[1].set_xlabel("f [Hz]")
    axes[1].set_xlim(f_min, f_max)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "estimar_tono.svg"))
    plt.close(fig)


C_DEEP = "#7a1830"


def num(v, d=2):
    """Número con coma decimal."""
    return f"{v:.{d}f}".replace(".", ",")


def fig_ejemplo1():
    """Diap. 12: una figura por N (8, 5, 4, 3), que aparecen una a una.

    Arriba: |X(f)| = [1 + 2cos(2πf/fs)]^2 y sus N muestras. Abajo: x_N[n] en barras apiladas,
    blanco = x[n] y guinda = lo que suman las réplicas x[n + rN] (aliasing temporal).
    """
    x = X_CORTA
    L5 = len(x)
    u = np.linspace(0, 1, 600)                      # f / fs
    mag = (1 + 2 * np.cos(2 * np.pi * u)) ** 2      # |X(f)|
    notas = {8: "x[n] y 3 ceros", 5: "x[n] exacta", 4: "x[0] + x[4]", 3: "una constante"}
    for N in N_CORTA:
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(3.0, 3.7),
                                     gridspec_kw={"height_ratios": [1, 1.15]})
        # Arriba: la curva y la rejilla
        uk = np.arange(N) / N
        mk = (1 + 2 * np.cos(2 * np.pi * uk)) ** 2
        a1.plot(u, mag, color=C_DTFT, lw=1.2)
        a1.vlines(uk, 0, mk, color=C_DFT, lw=1.4)
        ceros = mk < 1e-9
        a1.plot(uk[~ceros], mk[~ceros], "o", ms=5, color=C_DFT)
        a1.plot(uk[ceros], mk[ceros], "o", ms=7, mfc=BG, mec=C_DFT, mew=1.6)
        if N == 3:
            a1.text(0.5, 4.6, "caen en\nlos ceros", ha="center", fontsize=11, color=C_DFT)
        a1.set_xlim(-0.03, 1.03)
        a1.set_ylim(0, 10.5)
        a1.set_xticks([0, 1 / 3, 2 / 3, 1])
        a1.set_xticklabels(["0", r"$f_s/3$", r"$2f_s/3$", r"$f_s$"], fontsize=11)
        a1.set_yticks([0, 9])
        a1.tick_params(labelsize=11)
        a1.set_title(f"N = {N}" + (" = L" if N == L5 else ""), fontsize=15,
                     color=C_DFT if N < L5 else TXT)
        a1.grid(True, color=C_GRID, lw=0.4, alpha=0.5)
        # Abajo: x_N[n] = sum_r x[n + rN], apilado
        n = np.arange(N)
        base = np.array([x[i] if i < L5 else 0.0 for i in n])
        extra = np.array([sum(x[i + r * N] for r in range(1, L5) if i + r * N < L5) for i in n])
        a2.bar(n, base, width=0.62, color=C_DTFT)
        a2.bar(n, extra, width=0.62, bottom=base, color=C_DFT)
        for i in n:
            a2.text(i, base[i] + extra[i] + 0.12, f"{base[i] + extra[i]:g}", ha="center",
                    fontsize=12, color=C_DFT if extra[i] > 0 else TXT)
        a2.set_xlim(-0.7, 7.7)
        a2.set_ylim(0, 4.6)
        a2.set_xticks(range(8))
        a2.set_yticks([])
        a2.tick_params(labelsize=11)
        a2.set_xlabel("n", fontsize=11)
        a2.text(7.6, 4.0, notas[N], ha="right", fontsize=12,
                color=C_DFT if N < L5 else C_MUTED)
        a2.spines[["top", "right", "left"]].set_visible(False)
        a1.spines[["top", "right"]].set_visible(False)
        if N == N_CORTA[0]:
            a1.set_ylabel("|X(f)|", fontsize=11)
            a2.set_ylabel(r"$x_N[n]$", fontsize=11)
        fig.tight_layout(h_pad=0.6, pad=0.3)
        fig.savefig(os.path.join(HERE, f"ejemplo1_N{N}.svg"))
        plt.close(fig)


def fig_ejemplo1_setup():
    """Diap. 12: la señal {1,2,3,2,1} y su |X(f)| antes de muestrear (ceros dobles en fs/3, 2fs/3)."""
    x = X_CORTA
    u = np.linspace(0, 1, 800)
    mag = (1 + 2 * np.cos(2 * np.pi * u)) ** 2
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(5.6, 4.6), gridspec_kw={"height_ratios": [1, 1.25]})
    n = np.arange(-1, 7)
    xv = np.array([x[i] if 0 <= i < len(x) else 0.0 for i in n])
    a1.vlines(n, 0, xv, color=C_DTFT, lw=2)
    a1.plot(n, xv, "o", color=C_DTFT, ms=6)
    for i, v in zip(n, xv):
        if v:
            a1.text(i, v + 0.25, f"{v:g}", ha="center", fontsize=11)
    a1.set_xticks(n)
    a1.set_yticks([])
    a1.set_ylim(0, 3.8)
    a1.set_xlabel("n", fontsize=11)
    a1.set_title(r"$x[n]$, longitud $L = 5$", fontsize=12)
    a1.spines[["top", "right", "left"]].set_visible(False)
    a1.tick_params(labelsize=10)
    a2.plot(u, mag, color=C_DTFT, lw=1.6)
    a2.plot([0], [9], "o", color=C_DFT, ms=7)
    a2.annotate("X(0) = 1+2+3+2+1 = 9", xy=(0, 9), xytext=(0.1, 8.0), color=C_DFT, fontsize=10,
                arrowprops=dict(arrowstyle="->", color=C_DFT, lw=0.8))
    for z in (1 / 3, 2 / 3):
        a2.plot([z], [0], "o", ms=8, mfc=BG, mec=C_DFT, mew=1.8)
    a2.text(0.5, 2.0, "ceros dobles\nen $f_s/3$ y $2f_s/3$", ha="center", fontsize=10, color=C_DFT)
    a2.set_xlim(-0.03, 1.03)
    a2.set_ylim(0, 10)
    a2.set_xticks([0, 1 / 3, 1 / 2, 2 / 3, 1])
    a2.set_xticklabels(["0", r"$f_s/3$", r"$f_s/2$", r"$2f_s/3$", r"$f_s$"], fontsize=10)
    a2.set_yticks([0, 1, 9])
    a2.tick_params(labelsize=10)
    a2.set_xlabel("f", fontsize=11)
    a2.set_title(r"$|X(f)|$: la curva que vamos a muestrear", fontsize=12)
    a2.grid(True, color=C_GRID, lw=0.4, alpha=0.5)
    a2.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(h_pad=1.0)
    fig.savefig(os.path.join(HERE, "ejemplo1_senal.svg"))
    plt.close(fig)


def fig_zp_longitudes():
    """Diap. 20: x = {1,2,3,2,1} con N = 5 y con N = 10 (zero-padding).

    Izquierda: la secuencia (datos en blanco, ceros añadidos en guinda).
    Derecha: |X(f)| y sus N muestras; con N = 10 los k pares coinciden con N = 5
    y los k impares (anillos) son muestras nuevas de la misma curva.
    """
    x = X_CORTA
    L5 = len(x)
    u = np.linspace(0, 1, 600)
    mag = (1 + 2 * np.cos(2 * np.pi * u)) ** 2
    fig, ax = plt.subplots(2, 2, figsize=(6.8, 4.5), gridspec_kw={"width_ratios": [1, 1.25]})
    for fila, N in enumerate((5, 10)):
        a1, a2 = ax[fila]
        n = np.arange(N)
        xv = np.array([x[i] if i < L5 else 0.0 for i in n])
        a1.vlines(n[:L5], 0, xv[:L5], color=C_DTFT, lw=2)
        a1.plot(n[:L5], xv[:L5], "o", color=C_DTFT, ms=5)
        if N > L5:
            a1.plot(n[L5:], xv[L5:], "o", ms=6, mfc=BG, mec=C_DFT, mew=1.6)
            a1.text(7, 1.3, f"{N - L5} ceros", ha="center", fontsize=14, color=C_DFT)
        a1.set_xlim(-0.7, 9.7)
        a1.set_ylim(-0.3, 3.6)
        a1.set_xticks(range(10))
        a1.set_yticks([])
        a1.tick_params(labelsize=12)
        a1.spines[["top", "right", "left"]].set_visible(False)
        titulo = r"$x[n]$: $L = 5$ muestras" if N == L5 else r"$x_N[n]$: $N = 10$ muestras"
        a1.set_title(titulo, fontsize=14)
        # Espectro
        k = np.arange(N)
        mk = (1 + 2 * np.cos(2 * np.pi * k / N)) ** 2
        a2.plot(u, mag, color=C_DTFT, lw=1.2)
        if N == L5:
            a2.plot(k / N, mk, "o", ms=6, color=C_DFT)
        else:
            par = k % 2 == 0
            a2.plot(k[par] / N, mk[par], "o", ms=6, color=C_DFT, label="las de N = 5")
            a2.plot(k[~par] / N, mk[~par], "o", ms=7, mfc=BG, mec=C_DFT, mew=1.6, label="nuevas")
            a2.legend(fontsize=12, frameon=False, loc="upper center")
        a2.set_xlim(-0.03, 1.03)
        a2.set_ylim(0, 10.5)
        a2.set_xticks([0, 0.5, 1])
        a2.set_xticklabels(["0", r"$f_s/2$", r"$f_s$"], fontsize=12)
        a2.set_yticks([0, 9])
        a2.tick_params(labelsize=12)
        a2.grid(True, color=C_GRID, lw=0.4, alpha=0.5)
        a2.spines[["top", "right"]].set_visible(False)
        a2.set_title(rf"$X[k]$: $N = {N}$ valores, $\Delta f = f_s/{N}$", fontsize=14)
        print(f"Zero-padding x = {{1,2,3,2,1}}, N = {N:2d}: |X[k]| = "
              + ", ".join(num(v) for v in mk))
    ax[1][0].set_xlabel("n", fontsize=13)
    ax[1][1].set_xlabel("f", fontsize=13)
    fig.tight_layout(h_pad=1.2, w_pad=1.5)
    fig.savefig(os.path.join(HERE, "zp_longitudes.svg"))
    plt.close(fig)


def fig_ventana_rect():
    """Diap. 16: w[n] (L = 32) y |W(f)| normalizado: nulos en ±fs/L, lóbulo de 2fs/L."""
    fr = FS / L
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(5.6, 4.6), gridspec_kw={"height_ratios": [0.8, 1.4]})
    n = np.arange(-8, L + 8)
    w = ((n >= 0) & (n < L)).astype(float)
    a1.vlines(n, 0, w, color=C_DTFT, lw=1.2)
    a1.plot(n, w, "o", ms=2.6, color=C_DTFT)
    a1.annotate("", xy=(0, 1.25), xytext=(L - 1, 1.25),
                arrowprops=dict(arrowstyle="<->", color=C_DFT, lw=1.0, shrinkA=0, shrinkB=0))
    a1.text((L - 1) / 2, 1.35, "L = 32 muestras", ha="center", color=C_DFT, fontsize=10)
    a1.set_ylim(0, 1.7)
    a1.set_yticks([0, 1])
    a1.set_xlabel("n", fontsize=10)
    a1.set_title(r"$w[n]$: ventana rectangular", fontsize=11)
    a1.spines[["top", "right"]].set_visible(False)
    a1.tick_params(labelsize=9)
    f = np.linspace(-3.2 * fr, 3.2 * fr, 2000)
    W = np.abs(dtft_en_f(np.ones(L), f)) / L
    a2.plot(f, W, color=C_DTFT, lw=1.6)
    a2.fill_between(f, 0, W, where=np.abs(f) <= fr, color=C_DEEP, alpha=0.55)
    for z in (-fr, fr):
        a2.plot([z], [0], "o", ms=7, mfc=BG, mec=C_DFT, mew=1.6)
    a2.annotate("", xy=(-fr, 1.08), xytext=(fr, 1.08),
                arrowprops=dict(arrowstyle="<->", color=C_DFT, lw=1.0, shrinkA=0, shrinkB=0))
    a2.text(0, 1.13, r"lóbulo principal: $2f_s/L$ = 62,5 Hz", ha="center", color=C_DFT, fontsize=10)
    a2.set_xticks([-2 * fr, -fr, 0, fr, 2 * fr])
    a2.set_xticklabels([r"$-2f_s/L$", r"$-f_s/L$", "0", r"$f_s/L$", r"$2f_s/L$"], fontsize=10)
    a2.set_ylim(0, 1.3)
    a2.set_yticks([0, 1])
    a2.set_xlabel("f  (respecto a la frecuencia del tono)", fontsize=10)
    a2.set_title(r"$|W(f)|$: la forma que toma cada tono", fontsize=11)
    a2.grid(True, color=C_GRID, lw=0.4, alpha=0.5)
    a2.spines[["top", "right"]].set_visible(False)
    a2.tick_params(labelsize=9)
    fig.tight_layout(h_pad=1.0)
    fig.savefig(os.path.join(HERE, "ventana_rect.svg"))
    plt.close(fig)


def fig_rayleigh():
    """Diap. 17: dos lóbulos separados fs/L; el pico de uno cae en el primer nulo del otro."""
    fr = FS / L
    f = np.linspace(F1 - 2.6 * fr, F1 + 3.6 * fr, 2000)
    W1 = np.abs(dtft_en_f(np.ones(L), f - F1)) / L
    W2 = np.abs(dtft_en_f(np.ones(L), f - F1 - fr)) / L
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    ax.plot(f, W1, color=C_DTFT, lw=1.6, label=f"tono en {F1:.0f} Hz")
    ax.plot(f, W2, color=C_DFT, lw=1.6, label="tono en 331,25 Hz")
    ax.plot([F1 + fr], [0], "o", ms=7, mfc=BG, mec=C_DTFT, mew=1.6)
    ax.plot([F1 + fr], [1], "o", ms=7, color=C_DFT)
    ax.vlines(F1 + fr, 0, 1, color=C_MUTED, ls=":", lw=1.0)
    ax.annotate("pico de uno =\nprimer nulo del otro", xy=(F1 + fr, 0.02), xytext=(F1 + 1.9 * fr, 0.45),
                color=TXT, fontsize=10, arrowprops=dict(arrowstyle="->", color=TXT, lw=0.8))
    ax.annotate("", xy=(F1, 1.1), xytext=(F1 + fr, 1.1),
                arrowprops=dict(arrowstyle="<->", color=TXT, lw=1.0, shrinkA=0, shrinkB=0))
    ax.text(F1 + fr / 2, 1.15, r"$\Delta = f_s/L$", ha="center", fontsize=11)
    ax.set_ylim(0, 1.3)
    ax.set_yticks([0, 1])
    ax.set_xlabel("f [Hz]")
    ax.set_ylabel("|W|  (normalizado)")
    ax.grid(True, color=C_GRID, lw=0.4, alpha=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "rayleigh.svg"))
    plt.close(fig)


def fig_resolucion_padding():
    """Diap. 26: 330 + 350 Hz con N = 512. Con L = 32 un pico (padding no basta); con L = 128, dos."""
    f = np.linspace(240, 440, 1500)
    N = 512
    f_k = np.arange(N) * FS / N
    vis = (f_k >= 240) & (f_k <= 440)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    for ax, Lx in zip(axes, (L, 4 * L)):
        x = senal(F_TONO, F_TONO + DELTA_NO, n_len=Lx)
        Xc = np.abs(dtft_en_f(x, f))
        esc = Xc.max()
        Xk = np.abs(np.fft.fft(x, N)) / esc
        ax.plot(f, Xc / esc, color=C_DTFT, lw=1.4)
        ax.plot(f_k[vis], Xk[vis], "o", ms=2.6, color=C_DFT)
        for fk in (F_TONO, F_TONO + DELTA_NO):
            ax.axvline(fk, color=C_MUTED, ls="--", lw=0.9)
        medio = F_TONO + DELTA_NO / 2
        v = np.abs(dtft_en_f(x, [medio]))[0] / esc
        ok = v < 0.71
        ax.set_title(f"L = {Lx}, N = {N}:  $f_s/L$ = {num(FS / Lx)} Hz → "
                     + ("dos picos" if ok else "un solo pico"), fontsize=11,
                     color=TXT if ok else C_DFT)
        ax.set_xlabel("f [Hz]")
        ax.set_xlim(240, 440)
        ax.set_ylim(0, 1.12)
        ax.grid(True, color=C_GRID, lw=0.4, alpha=0.5)
        ax.spines[["top", "right"]].set_visible(False)
        print(f"330 + 350 Hz, L = {Lx}, N = {N}: punto medio = {v:.2f} ({'resueltos' if ok else 'fundidos'})")
    axes[0].set_ylabel("|X|  (normalizado)")
    axes[0].text(F_TONO - 3, 1.04, "330", ha="right", fontsize=9, color=C_MUTED)
    axes[0].text(F_TONO + DELTA_NO + 3, 1.04, "350", ha="left", fontsize=9, color=C_MUTED)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "resolucion_padding.svg"))
    plt.close(fig)


def fig_dos_tonos():
    """Diap. 19: cada tono aporta su lóbulo (discontinuo); lo que vemos es la suma (continuo)."""
    f = np.linspace(200, 460, 1500)
    n = np.arange(L)
    for delta in (DELTA_NO, DELTA_SI):
        f2 = F1 + delta
        X1 = dtft_en_f(np.cos(2 * np.pi * F1 * n / FS), f)
        X2 = dtft_en_f(np.cos(2 * np.pi * f2 * n / FS), f)
        tot = np.abs(X1 + X2)
        esc = tot.max()
        fig, ax = plt.subplots(figsize=(5.4, 3.5))
        ax.plot(f, np.abs(X1) / esc, color=C_MUTED, lw=1.0, ls="--", label="cada tono por separado")
        ax.plot(f, np.abs(X2) / esc, color=C_MUTED, lw=1.0, ls="--")
        ax.plot(f, tot / esc, color=C_DTFT, lw=1.8, label="lo que vemos: la suma")
        medio = F1 + delta / 2
        v = np.abs(dtft_en_f(senal(F1, f2), [medio]))[0] / esc
        ax.plot([medio], [v], "o", ms=8, color=C_DFT, zorder=5)
        ax.annotate(f"punto medio: {num(v)}", xy=(medio, v), xytext=(medio + 38, v - 0.12 if v > 0.5 else v + 0.08),
                    color=C_DFT, fontsize=10, arrowprops=dict(arrowstyle="->", color=C_DFT, lw=0.9))
        # Separación Δ entre los tonos
        ax.annotate("", xy=(F1, 1.1), xytext=(f2, 1.1),
                    arrowprops=dict(arrowstyle="<->", color=TXT, lw=1.0, shrinkA=0, shrinkB=0))
        ax.text(medio, 1.14, f"Δ = {delta:.0f} Hz", ha="center", fontsize=10)
        for fk in (F1, f2):
            ax.axvline(fk, color=C_GRID, lw=1.0, zorder=0)
        signo = "<" if delta < FS / L else ">"
        veredicto = "un solo pico: no resueltos" if v > 0.71 else "hay valle: resueltos"
        ax.set_title(f"Δ = {delta:.0f} Hz {signo} $f_s/L$ = 31,25 Hz → {veredicto}", fontsize=10,
                     color=C_DFT if v <= 0.71 else TXT)
        ax.set_xlim(200, 460)
        ax.set_ylim(0, 1.25)
        ax.set_yticks([0, 0.5, 1])
        ax.set_xlabel("f [Hz]")
        ax.set_ylabel("|X|  (normalizado)")
        ax.grid(True, color=C_GRID, lw=0.4, alpha=0.5)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(loc="upper right", frameon=False, fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, f"dos_tonos_{delta:.0f}.svg"))
        plt.close(fig)
        print(f"Figura dos tonos Δ = {delta:.0f} Hz: punto medio = {v:.2f}")


if __name__ == "__main__":
    comprobar_resolucion()
    comprobar_umbral()
    comprobar_scalloping()
    comprobar_en_bin()
    comprobar_periodizacion()
    comprobar_estimacion_tono()
    fig_dtft_vs_dft()
    fig_zero_padding()
    fig_aliasing_temporal()
    fig_fuga_bin()
    fig_estimar_tono()
    fig_ejemplo1_setup()
    fig_ejemplo1()
    fig_resolucion_padding()
    fig_ventana_rect()
    fig_zp_longitudes()
    fig_rayleigh()
    fig_dos_tonos()
    print("Figuras escritas en", HERE)
