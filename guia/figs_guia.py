"""Figuras de la guía para el expositor (fondo blanco, pensadas para imprimir).

Ejecutar desde la carpeta de la presentación:
    python guia/figs_guia.py
Escribe PDF en guia/figs/. Usa los mismos números que figs/make_figs.py
(fs = 1000 Hz, L = 32, tonos de 300 Hz, ejemplos de las diapositivas 12, 19 y 25).
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

FS = 1000.0
L = 32

# Paleta para papel: curva negra, muestras en guinda, elementos secundarios en gris
C_CURVA = "#1a1a1a"
C_MUESTRA = "#b8304b"
C_GRIS = "#8a8a94"
C_AZUL = "#1f5a99"
plt.rcParams.update({
    "font.size": 10, "axes.grid": True, "grid.color": "#dddddd", "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.bbox": "tight",
    "legend.frameon": False, "axes.formatter.use_locale": False,
})


def coma(v, d=2):
    """Número con coma decimal para textos normales (no mathtext)."""
    return f"{v:.{d}f}".replace(".", ",")


def dtft(x, f):
    n = np.arange(len(x))
    return np.exp(-2j * np.pi * np.outer(f, n) / FS) @ x


def guardar(fig, nombre):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, nombre))
    plt.close(fig)


def fig_muestreo_tiempo():
    """Sección 1.2: muestrear un coseno de 300 Hz a fs = 1000 Hz; 1300 Hz da las mismas muestras."""
    t = np.linspace(0, 0.010, 2000)
    n = np.arange(11)
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    ax.plot(t * 1e3, np.cos(2 * np.pi * 1300 * t), color=C_GRIS, lw=0.8, label="coseno de 1300 Hz")
    ax.plot(t * 1e3, np.cos(2 * np.pi * 300 * t), color=C_CURVA, lw=1.4, label="coseno de 300 Hz")
    ax.stem(n, np.cos(2 * np.pi * 300 * n / FS), linefmt=C_MUESTRA, markerfmt="o", basefmt=" ",
            label=r"muestras $x[n]$, $f_s = 1000$ Hz")
    ax.set_xlabel("t [ms]   (una muestra cada 1 ms: $t = n/f_s$)")
    ax.set_ylim(-1.25, 1.6)
    ax.legend(loc="upper center", ncol=3, fontsize=8)
    guardar(fig, "muestreo_tiempo.pdf")


def fig_flechas():
    """Sección 1.4: suma de N exponenciales e^{j2πkm/N}: se cancelan salvo si m es múltiplo de N."""
    N = 8
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.0))
    for ax, m, titulo in ((axes[0], 0, r"$m = 0$: las 8 flechas coinciden, suma $= N = 8$"),
                          (axes[1], 1, r"$m = 1$: repartidas, suma $= 0$")):
        ang = 2 * np.pi * np.arange(N) * m / N
        ax.add_patch(plt.Circle((0, 0), 1, fill=False, color=C_GRIS, lw=0.8))
        for a in ang:
            ax.annotate("", xy=(np.cos(a), np.sin(a)), xytext=(0, 0),
                        arrowprops=dict(arrowstyle="->", color=C_MUESTRA, lw=1.4))
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-1.3, 1.3)
        ax.set_aspect("equal")
        ax.set_title(titulo, fontsize=9)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
    guardar(fig, "flechas.pdf")


def fig_dtft_vs_dft():
    """Sección 3 (diap. 5): DTFT continua y sus N = L = 32 muestras."""
    n = np.arange(L)
    x = np.cos(2 * np.pi * 300 * n / FS) + np.cos(2 * np.pi * 350 * n / FS)
    f = np.linspace(0, FS, 2000, endpoint=False)
    Xc = np.abs(dtft(x, f))
    escala = Xc.max()
    fk = np.arange(L) * FS / L
    Xk = np.abs(np.fft.fft(x)) / escala
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    ax.plot(f, Xc / escala, color=C_CURVA, lw=1.2, label=r"$|X(f)|$: DTFT (continua)")
    ax.stem(fk, Xk, linefmt=C_MUESTRA, markerfmt="o", basefmt=" ",
            label=r"$|X[k]| = |X(k f_s/N)|$, $N = 32$")
    ax.axvline(FS / 2, color=C_GRIS, ls="--", lw=0.8)
    ax.text(FS / 2 + 8, 0.9, r"$f_s/2$", color=C_GRIS)
    ax.set_xlim(0, FS)
    ax.set_xlabel("f [Hz]")
    ax.set_ylabel("|X| (normalizado)")
    ax.set_ylim(0, 1.3)
    ax.legend(loc="upper center", ncol=2, fontsize=8)
    guardar(fig, "dtft_vs_dft.pdf")


def fig_periodizacion():
    """Sección 4 (diap. 8-12): x = {1,2,3,2,1} repetida cada N = 4 y su suma x_4[n]."""
    x = np.array([1, 2, 3, 2, 1.0])
    N = 4
    fig, axes = plt.subplots(2, 1, figsize=(6.4, 3.8), sharex=True)
    ax = axes[0]
    for r, col, lab in ((-1, C_GRIS, r"réplicas desplazadas $\pm N$"), (1, C_GRIS, None),
                        (0, C_CURVA, r"$x[n]$")):
        nn = np.arange(5) + r * N
        ax.stem(nn + (0.12 * r), x, linefmt=col, markerfmt="o", basefmt=" ",
                label=lab)
    ax.axvspan(-0.5, N - 0.5, color=C_MUESTRA, alpha=0.08)
    ax.set_title(r"$x[n]$ y sus réplicas cada $N = 4$ (la franja es un periodo, $0 \leq n \leq 3$)", fontsize=9)
    ax.legend(loc="upper center", ncol=3, fontsize=8)
    ax.set_ylim(0, 4.6)
    ax = axes[1]
    xN = np.array([2, 2, 3, 2.0])
    nn = np.arange(-4, 9)
    ax.stem(nn, xN[nn % N], linefmt=C_MUESTRA, markerfmt="o", basefmt=" ")
    for k, v in zip(range(N), xN):
        ax.text(k, v + 0.2, f"{v:g}", ha="center", fontsize=9, color=C_MUESTRA)
    ax.axvspan(-0.5, N - 0.5, color=C_MUESTRA, alpha=0.08)
    ax.set_title(r"suma de las réplicas: $x_4[n]$, que repite el periodo $\{2, 2, 3, 2\}$", fontsize=9)
    ax.set_ylim(0, 3.6)
    ax.set_xlabel("n")
    ax.set_xticks(range(-4, 9))
    guardar(fig, "periodizacion.pdf")


def fig_dirichlet():
    """Sección 5 (diap. 16): |W(f)| de la rectangular, L = 32, en dB."""
    n = np.arange(L)
    f = np.linspace(-250, 250, 5001)
    W = np.abs(dtft(np.ones(L), f)) / L
    db = 20 * np.log10(np.maximum(W, 1e-5))
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    ax.plot(f, db, color=C_CURVA, lw=1.2)
    for s in (-1, 1):
        ax.axvline(s * FS / L, color=C_MUESTRA, ls="--", lw=0.9)
    ax.annotate(r"primeros nulos en $\pm f_s/L = \pm 31{,}25$ Hz", xy=(FS / L, -38), xytext=(75, -40),
                fontsize=8, color=C_MUESTRA, arrowprops=dict(arrowstyle="->", color=C_MUESTRA, lw=0.8),
                bbox=dict(fc="white", ec="none", alpha=0.9))
    ax.axhline(-13.2, color=C_GRIS, ls=":", lw=0.9)
    ax.annotate(r"primer lóbulo lateral: $-13$ dB", xy=(44.7, -13.2), xytext=(95, -8),
                fontsize=8, color=C_GRIS, arrowprops=dict(arrowstyle="->", color=C_GRIS, lw=0.8),
                bbox=dict(fc="white", ec="none", alpha=0.9))
    ax.set_ylim(-50, 3)
    ax.set_xlim(-250, 250)
    ax.set_xlabel("f [Hz]")
    ax.set_ylabel(r"$|W(f)|/L$ [dB]")
    guardar(fig, "dirichlet.pdf")


def fig_dos_tonos():
    """Sección 5 (diap. 19): 300 Hz + 320 Hz (fundidos) y 300 Hz + 350 Hz (resueltos)."""
    n = np.arange(L)
    f = np.linspace(150, 500, 3000)
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.6), sharey=True)
    for ax, f2 in zip(axes, (320.0, 350.0)):
        x = np.cos(2 * np.pi * 300 * n / FS) + np.cos(2 * np.pi * f2 * n / FS)
        X = np.abs(dtft(x, f))
        esc = X.max()
        X /= esc
        # Cada tono por separado (discontinuo) y su suma (continuo), como en la diapositiva
        for fi in (300.0, f2):
            Xi = np.abs(dtft(np.cos(2 * np.pi * fi * n / FS), f)) / esc
            ax.plot(f, Xi, color=C_GRIS, lw=0.8, ls="--")
        ax.plot(f, X, color=C_CURVA, lw=1.2)
        for fi in (300.0, f2):
            ax.axvline(fi, color=C_MUESTRA, ls="--", lw=0.8)
        medio = (300 + f2) / 2
        vm = np.abs(dtft(x, [medio]))[0] / np.abs(dtft(x, f)).max()
        ax.plot(medio, vm, "o", color=C_AZUL, ms=5)
        delta = f2 - 300
        estado = "un solo pico" if delta < FS / L else "dos picos"
        ax.set_title(f"Δ = {delta:.0f} Hz: {estado}", fontsize=9)
        ax.set_xlabel("f [Hz]")
    axes[0].set_ylabel("|X| (normalizado)")
    guardar(fig, "dos_tonos.pdf")


def fig_fuga_bin():
    """Sección 6 (diap. 18): tono en un bin (250 Hz) y a medio bin (265,625 Hz), N = L."""
    n = np.arange(L)
    f = np.linspace(0, FS / 2, 2000)
    fk = np.arange(L // 2 + 1) * FS / L
    fig, axes = plt.subplots(2, 1, figsize=(6.4, 3.8), sharex=True, sharey=True)
    for ax, f0, tit in ((axes[0], 250.0, "en un bin: $f_0 = 8\\,f_s/N = 250$ Hz"),
                        (axes[1], 265.625, "a medio bin: $f_0 = 8{,}5\\,f_s/N = 265{,}6$ Hz")):
        x = np.cos(2 * np.pi * f0 * n / FS)
        ax.plot(f, np.abs(dtft(x, f)) / (L / 2), color=C_CURVA, lw=1.1)
        ax.stem(fk, np.abs(np.fft.fft(x))[: L // 2 + 1] / (L / 2), linefmt=C_MUESTRA,
                markerfmt="o", basefmt=" ")
        ax.set_title(tit, fontsize=9)
        ax.set_ylabel("|X| (norm.)")
        ax.set_ylim(0, 1.15)
    axes[1].annotate("pico de la DFT: −3,9 dB", xy=(281.25, 0.635), xytext=(340, 0.85), fontsize=8,
                     arrowprops=dict(arrowstyle="->", lw=0.8))
    axes[1].set_xlabel("f [Hz]")
    axes[1].set_xlim(0, FS / 2)
    guardar(fig, "fuga_bin.pdf")


def fig_zero_padding():
    """Sección 7 (diap. 22-23): N = L, 2L, 4L, 16L sobre la misma DTFT (300 + 350 Hz)."""
    n = np.arange(L)
    x = np.cos(2 * np.pi * 300 * n / FS) + np.cos(2 * np.pi * 350 * n / FS)
    f = np.linspace(0, 500, 3000)
    Xc = np.abs(dtft(x, f))
    escala = Xc.max()
    fig, axes = plt.subplots(2, 2, figsize=(6.4, 4.4), sharex=True, sharey=True)
    for ax, mult in zip(axes.ravel(), (1, 2, 4, 16)):
        N = mult * L
        fk = np.arange(N // 2 + 1) * FS / N
        Xk = np.abs(np.fft.fft(x, N))[: N // 2 + 1] / escala
        ax.plot(fk, Xk, "o", color=C_MUESTRA, ms={1: 4, 2: 3, 4: 2.5, 16: 1.6}[mult], zorder=2)
        ax.plot(f, Xc / escala, color=C_CURVA, lw=0.9, zorder=3)
        nombre = "L" if mult == 1 else f"{mult}L"
        ax.set_title(rf"N = {nombre} = {N}:  $\Delta f$ = {coma(FS / N)} Hz", fontsize=9)
    for ax in axes[:, 0]:
        ax.set_ylabel("|X|")
    for ax in axes[-1]:
        ax.set_xlabel("f [Hz]")
    axes[-1, -1].set_xlim(0, 500)
    guardar(fig, "zero_padding.pdf")


def fig_ventanas():
    """Ya no se usa en la guía (ventanas = tema 9): rectangular frente a Hann, L = 32, en dB."""
    f = np.linspace(-250, 250, 5001)
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    for w, col, lab in ((np.ones(L), C_CURVA, "rectangular"), (np.hanning(L), C_MUESTRA, "Hann")):
        W = np.abs(dtft(w, f)) / np.sum(w)
        ax.plot(f, 20 * np.log10(np.maximum(W, 1e-5)), color=col, lw=1.2, label=lab)
    ax.set_ylim(-80, 3)
    ax.set_xlim(-250, 250)
    ax.set_xlabel("f [Hz]")
    ax.set_ylabel("|W(f)| [dB]")
    ax.legend(loc="upper right", fontsize=8)
    guardar(fig, "ventanas.pdf")


def fig_estimar_tono():
    """Parte III (diap. 25): tono de 330 Hz con N = L y N = 16L."""
    n = np.arange(L)
    x = np.cos(2 * np.pi * 330 * n / FS)
    f = np.linspace(260, 400, 1500)
    fig, axes = plt.subplots(2, 1, figsize=(6.4, 3.8), sharex=True, sharey=True)
    for ax, mult in zip(axes, (1, 16)):
        N = mult * L
        fk = np.arange(N) * FS / N
        Xk = np.abs(np.fft.fft(x, N)) / (L / 2)
        k = np.argmax(Xk[: N // 2 + 1])
        vis = (fk >= 260) & (fk <= 400)
        ax.plot(f, np.abs(dtft(x, f)) / (L / 2), color=C_CURVA, lw=1.1)
        ax.plot(fk[vis], Xk[vis], "o", color=C_MUESTRA, ms=5 if mult == 1 else 3)
        ax.plot(fk[k], Xk[k], "o", ms=11, mfc="none", mec=C_AZUL, mew=1.4)
        ax.axvline(330, color=C_GRIS, ls="--", lw=0.8)
        nombre = "L" if mult == 1 else f"{mult}L"
        ax.set_title(f"N = {nombre} = {N}: máximo en {coma(fk[k])} Hz", fontsize=9)
        ax.set_ylabel("|X| (norm.)")
        ax.set_ylim(0, 1.15)
    axes[1].set_xlabel("f [Hz]")
    axes[1].set_xlim(260, 400)
    guardar(fig, "estimar_tono.pdf")


if __name__ == "__main__":
    for fn in (fig_muestreo_tiempo, fig_flechas, fig_dtft_vs_dft, fig_periodizacion, fig_dirichlet,
               fig_dos_tonos, fig_fuga_bin, fig_zero_padding, fig_ventanas, fig_estimar_tono):
        fn()
        print("ok", fn.__name__)
    print("Figuras en", OUT)
