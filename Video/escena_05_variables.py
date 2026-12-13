"""Escena 5: las tres variables de decision y sus rangos.

Render:  manim -ql escena_05_variables.py Variables

Vista superior esquematica. La desviacion del angulo se dibuja exagerada
(5 veces) para que se vea; en los ensayos varia entre 90 y 95 grados.
"""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Arc, DashedLine, FadeIn, FadeOut, Line, Polygon,
                   Scene, Text, ValueTracker, VGroup, Write, always_redraw)

from comun import AMARILLO, AZUL, BLANCO, GRIS, VERDE, titulo_escena

ORIGEN = np.array([-4.3, -0.3, 0.0])
EXAG = 5.0


def u(ang):
    return np.array([np.cos(ang), np.sin(ang), 0.0])


class Variables(Scene):
    def construct(self):
        self.play(Write(titulo_escena("Tres decisiones, dentro de los rangos ensayados")), run_time=1.2)
        a, d, L = ValueTracker(90.0), ValueTracker(12.0), ValueTracker(50.0)

        def ang():
            return np.radians((a.get_value() - 90.0) * EXAG)

        def largo():
            return L.get_value() * 0.085

        def ancho():
            return d.get_value() * 0.045

        boquilla = Polygon(ORIGEN + [-2.0, -0.75, 0], ORIGEN + [0, -0.3, 0], ORIGEN + [0, 0.3, 0],
                           ORIGEN + [-2.0, 0.75, 0], color=GRIS, fill_opacity=0.5)
        t_boq = Text("boquilla", font_size=20, color=BLANCO).move_to(ORIGEN + [-1.1, 0, 0])
        normal = DashedLine(ORIGEN, ORIGEN + [7.2, 0, 0], color=GRIS, stroke_width=2)

        def chorro():
            t, n = u(ang()), u(ang() + np.pi / 2)
            w, l = ancho() / 2, largo()
            return Polygon(ORIGEN - w * n, ORIGEN + l * t - w * n, ORIGEN + l * t + w * n,
                           ORIGEN + w * n, color=AZUL, fill_opacity=0.6, stroke_width=1)

        def alabes():
            fin = ORIGEN + largo() * u(ang())
            c = fin + np.array([2.6, 0, 0])
            g = VGroup(Arc(radius=2.6, start_angle=np.radians(150), angle=np.radians(60),
                           arc_center=c, color=GRIS, stroke_width=3))
            for t in (162, 180, 198):
                p = c + 2.45 * u(np.radians(t))
                g.add(Arc(radius=0.36, start_angle=np.radians(t - 180 + 90), angle=-np.pi,
                          arc_center=p, color=BLANCO, stroke_width=5))
            return g

        ch, al = always_redraw(chorro), always_redraw(alabes)
        self.play(FadeIn(boquilla), FadeIn(t_boq), FadeIn(normal), FadeIn(ch), FadeIn(al), run_time=1.5)

        def rotulo(nombre, tracker, unidad, color, y, dec=0):
            return always_redraw(lambda: Text(
                f"{nombre} = {tracker.get_value():.{dec}f} {unidad}".replace(".", ","), font_size=28, color=color)
                .move_to([3.9, y, 0]))

        filas = [("Ángulo de la boquilla", a, "°", AMARILLO, 2.0, 90, 95, "entre 90° y 95°", 1),
                 ("Diámetro", d, "mm", AZUL, -1.75, 10, 14, "entre 10 y 14 mm", 1),
                 ("Distancia", L, "mm", VERDE, -2.75, 40, 60, "entre 40 y 60 mm", 0)]
        centro = {id(a): 90.0, id(d): 12.0, id(L): 50.0}
        for nombre, tr, un, col, y, lo, hi, rango, dec in filas:
            r = rotulo(nombre, tr, un, col, y, dec)
            rg = Text(rango, font_size=20, color=GRIS).move_to([3.9, y - 0.4, 0])
            self.play(FadeIn(r), FadeIn(rg), run_time=0.6)
            self.play(tr.animate.set_value(hi), run_time=1.6)
            self.play(tr.animate.set_value(lo), run_time=1.6)
            self.play(tr.animate.set_value(centro[id(tr)]), run_time=0.8)
        nota = Text("Vista superior, sin escala. La desviación del ángulo está exagerada.",
                    font_size=16, color=GRIS).to_edge(DOWN, buff=0.12)
        self.play(FadeIn(nota))
        self.wait(2)
