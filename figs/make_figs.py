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

# --- Parámetros del ejemplo (diapositivas 16-18 y 26) ---
FS = 1000.0      # frecuencia de muestreo [Hz]
L = 32           # longitud de la señal (ventana rectangular)
F1 = 300.0       # tono 1 [Hz] (lejos de fs/2 para no degenerar)
DELTA_NO = 20.0  # separación Δ = f2 - f1 que NO se resuelve [Hz]  (< fs/L = 31.25 Hz)
DELTA_SI = 50.0  # separación que SÍ se resuelve con rectangular [Hz] (> fs/L)
DELTA_HANN = 80.0  # separación que Hann ya resuelve [Hz] (Hann necesita ≈ 2 fs/L)

# Ventanas de longitud L (Hann simétrica, igual que js/demo.js)
VENTANAS = {"rectangular": np.ones(L), "Hann": np.hanning(L)}

# Tono para la figura de fuga (diap. 17): en un bin (k = 8) y a medio bin (k = 8,5), N = L
F_EN_BIN = 8 * FS / L      # 250 Hz
F_MEDIO_BIN = 8.5 * FS / L  # 265,625 Hz

# Ejemplo 1 (diap. 12): muestrear la DTFT de una secuencia corta, L = 5.
# x = {1,1,1} * {1,1,1}, así que X(f) = e^{-j4πf/fs} [1 + 2cos(2πf/fs)]^2 (ceros dobles en ±fs/3)
X_CORTA = np.array([1.0, 2.0, 3.0, 2.0, 1.0])
N_CORTA = (8, 5, 4, 3)

# Ejemplo 2 (diap. 24): leer la frecuencia de un tono con zero-padding (rectangular, L = 32)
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
    """Imprime si dos tonos separados Δ se distinguen con L = 32 (diap. 18 y 26)."""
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
    """Menor Δ (pasos de 1 Hz) con valle < -3 dB en el punto medio (notas de la diap. 16).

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
    """Pérdida de un tono a medio bin, |W(fs/2N)| / |W(0)|, para N = L y N = 4L (diap. 17 y 23)."""
    n = np.arange(L)
    for nombre, w in VENTANAS.items():
        for mult in (1, 4):
            desfase = FS / (2 * mult * L)  # peor caso: el tono cae a medio bin
            perdida = np.abs(np.sum(w * np.exp(-2j * np.pi * desfase * n / FS))) / np.sum(w)
            print(f"Scalloping {nombre:11s} N = {mult:2d}L: {20 * np.log10(perdida):6.2f} dB")


def comprobar_en_bin():
    """Tono en un bin con N = L: la DFT tiene una sola raya en [0, fs/2] (diap. 17)."""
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
    """Ejemplo 2 (diap. 24): máximo de |X[k]| para un tono de 330 Hz con N = L, 4L, 16L.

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
    """Diap. 22: L fijo, N = L, 2L, 4L, 16L. La DTFT (curva) es la misma."""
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
    """Diap. 17: un tono con N = L. En un bin la DFT ve una raya; a medio bin ve la fuga."""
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
    """Diap. 24: con más N el máximo de |X[k]| se acerca a f0; la curva (y la resolución) no cambia."""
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
    print("Figuras escritas en", HERE)
