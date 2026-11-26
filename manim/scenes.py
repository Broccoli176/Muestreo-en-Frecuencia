"""Animaciones manim para la presentación "Muestreo en frecuencia y zero-padding".

Render (calidad alta, 1080p60):
    manim -qh manim/scenes.py SamplingGrid TemporalAliasing ZeroPadding
Luego copiar los .mp4 de media/videos/scenes/1080p60/ a media/.

Notación: el eje horizontal es siempre f [Hz]; fs = 1000 Hz; L = 32.
"""
import numpy as np
from manim import (
    Scene, Axes, MathTex, Text, Dot, Line, VGroup, FadeIn, FadeOut, Create,
    Transform, ReplacementTransform, Write, BLUE, RED, GREEN, GREY_B, ORANGE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, config, WHITE,
)

config.background_color = "#0d0d10"  # negro, coherente con theme.css
TXT = "#f3efee"
CURVE = "#f3efee"   # curva DTFT continua
ACCENT = "#d6455f"  # guinda vivo: muestras y resaltados
MUTED = "#9a9aa6"   # réplicas y elementos secundarios

FS = 1000.0       # frecuencia de muestreo [Hz]
L = 32            # longitud de la señal
F1, F2 = 300.0, 350.0  # dos tonos [Hz] (separación 50 Hz > fs/L = 31.25 Hz; F1 lejos de fs/2)


def espectro(f):
    """|X(f)| normalizado de x[n] = cos(2π F1 n/fs) + cos(2π F2 n/fs), n=0..L-1."""
    n = np.arange(L)
    x = np.cos(2 * np.pi * F1 * n / FS) + np.cos(2 * np.pi * F2 * n / FS)
    return np.abs(np.sum(x * np.exp(-2j * np.pi * f * n / FS))) * 2.0 / L


def _ejes(ax_len_x=11.0, ax_len_y=3.6, x_max=FS, x_ticks=(0, 250, 500, 750, 1000)):
    ax = Axes(
        x_range=[0, x_max, x_max / 4],
        y_range=[0, 1.3, 0.5],
        x_length=ax_len_x,
        y_length=ax_len_y,
        tips=False,
        axis_config={"color": GREY_B, "font_size": 22},
        x_axis_config={"numbers_to_include": list(x_ticks)},
        y_axis_config={"numbers_to_include": [0.5, 1.0]},
    )
    xl = MathTex("f\\ [\\text{Hz}]", font_size=30, color=TXT).next_to(ax.x_axis, DOWN, buff=0.3)
    yl = MathTex("|X(f)|", font_size=30, color=TXT).next_to(ax.y_axis, UP, buff=0.1).shift(RIGHT * 0.2)
    return ax, VGroup(xl, yl)


def _rejilla(ax, N, color):
    """Puntos X[k] = X(k fs / N) para k = 0..N-1 sobre el eje de frecuencia."""
    grp = VGroup()
    for k in range(N):
        fk = k * FS / N
        grp.add(Dot(ax.c2p(fk, espectro(fk)), radius=0.05, color=color))
    return grp


class SamplingGrid(Scene):
    """Diap. 5-6: muestrear la DTFT en f_k = k fs / N; Δf = fs/N."""

    def construct(self):
        ax, labels = _ejes()
        curva = ax.plot(lambda f: espectro(f), x_range=[0, FS, 1],
                        color=CURVE, stroke_width=3, use_smoothing=False)
        titulo = MathTex("X(f)\\ \\text{(DTFT continua)}", font_size=34, color=TXT)
        titulo.to_edge(UP, buff=0.4)
        self.play(Create(ax), FadeIn(labels))
        self.play(Create(curva), Write(titulo))
        self.wait(0.5)

        rejilla = None
        for N in (8, 16, 32):
            nuevos = _rejilla(ax, N, ACCENT)
            dF = MathTex(f"N={N},\\quad \\Delta f=\\dfrac{{f_s}}{{N}}={FS / N:.1f}\\ \\text{{Hz}}",
                         font_size=32, color=TXT).to_edge(DOWN, buff=0.5)
            if rejilla is None:
                self.play(FadeIn(nuevos), FadeIn(dF))
            else:
                self.play(ReplacementTransform(rejilla, nuevos), Transform(etiqueta, dF))
            rejilla = nuevos
            etiqueta = dF
            self.wait(1.0)
        self.wait(1.0)


class TemporalAliasing(Scene):
    """Diap. 10-11: muestrear X(f) con N < L replica x[n] y las réplicas se solapan."""

    def construct(self):
        n = np.arange(L)
        x = np.hanning(L + 2)[1:-1]  # pulso de longitud L

        ax = Axes(x_range=[0, 3 * L, L // 2], y_range=[0, 1.2, 0.5],
                  x_length=11, y_length=3.4, tips=False,
                  axis_config={"color": GREY_B, "font_size": 22})
        xl = MathTex("n", font_size=30, color=TXT).next_to(ax.x_axis, DOWN, buff=0.3)
        self.play(Create(ax), FadeIn(xl))

        def stems(vals, offset, color, scale=1.0):
            g = VGroup()
            for i, v in enumerate(vals):
                if abs(v) < 1e-9:
                    continue
                p = ax.c2p(i + offset, v * scale)
                g.add(Line(ax.c2p(i + offset, 0), p, color=color, stroke_width=3))
                g.add(Dot(p, radius=0.05, color=color))
            return g

        titulo = MathTex("x[n],\\ \\text{longitud } L=32", font_size=34, color=TXT).to_edge(UP, buff=0.4)
        base = stems(x, 0, CURVE)
        self.play(Write(titulo), FadeIn(base))
        self.wait(0.8)

        # Caso N < L: x_N[n] = sum_r x[n - rN] (réplicas desplazadas N)
        N = 16
        copia1 = stems(x, N, MUTED)
        copia2 = stems(x, 2 * N, MUTED)
        for c in (copia1, copia2):
            c.set_opacity(0.45)
        sub = MathTex(f"N={N}<L:\\quad \\text{{réplicas cada }} N", font_size=32, color=TXT).to_edge(DOWN, buff=0.5)
        self.play(FadeIn(copia1), FadeIn(copia2), FadeIn(sub))
        self.wait(1.0)

        xN = np.zeros(N)
        for r in range(int(np.ceil(L / N))):
            seg = x[r * N: r * N + N]
            xN[: len(seg)] += seg
        suma = stems(np.concatenate([xN, xN, xN])[: 3 * L], 0, ACCENT)
        sumlab = MathTex("x_N[n]=\\sum_r x[n-rN]\\ \\neq\\ x[n]", font_size=32, color=ACCENT).to_edge(DOWN, buff=0.5)
        self.play(FadeOut(base), FadeOut(copia1), FadeOut(copia2), FadeIn(suma), Transform(sub, sumlab))
        self.wait(1.5)


class ZeroPadding(Scene):
    """Diap. 21: L fijo; N = L, 2L, 4L, 16L. La curva DTFT no cambia."""

    def construct(self):
        ax, labels = _ejes(x_max=700, x_ticks=(0, 250, 500, 700))
        curva = ax.plot(lambda f: espectro(f), x_range=[0, 700, 0.5],
                        color=CURVE, stroke_width=3, use_smoothing=False)
        titulo = MathTex("\\text{Zero-padding: mismo }L,\\ \\text{más muestras de } X(f)",
                         font_size=34, color=TXT).to_edge(UP, buff=0.4)
        self.play(Create(ax), FadeIn(labels), Create(curva), Write(titulo))
        self.wait(0.5)

        rejilla = None
        for mult in (1, 2, 4, 16):
            N = mult * L
            nuevos = VGroup(*[d for d in _rejilla(ax, N, ACCENT) if d.get_center()[0] <= ax.c2p(700, 0)[0]])
            etiq = MathTex(f"N={mult}L={N}\\quad\\Delta f=\\dfrac{{f_s}}{{N}}={FS / N:.2f}\\ \\text{{Hz}}",
                           font_size=32, color=TXT).to_edge(DOWN, buff=0.5)
            if rejilla is None:
                self.play(FadeIn(nuevos), FadeIn(etiq))
                etiqueta = etiq
            else:
                self.play(ReplacementTransform(rejilla, nuevos), Transform(etiqueta, etiq))
            rejilla = nuevos
            self.wait(1.0)
        self.wait(1.0)
