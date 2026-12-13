"""Escena 3: rodete Pelton frente a rodete Turgo, y el estudio de Lakdawala et al.

Render:  manim -ql escena_03_rodetes.py Rodetes

Los dibujos son ESQUEMAS de como entra y sale el chorro en cada rodete.
Las fotos son las Figuras 2 y 3 de Lakdawala et al. (2025), ya usadas en el
informe (carpeta ../Imágenes). Las eficiencias maximas son las de la Tabla 6
del articulo, citadas en la Seccion 1 del informe.
"""
import os

import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Arc, DashedLine, FadeIn, FadeOut, ImageMobject, Line,
                   Scene, SurroundingRectangle, Text, VGroup, Write, Create)

from comun import AMARILLO, AQUI, AZUL, BLANCO, GRIS, VERDE, gotas, titulo_escena

IMAGENES = os.path.join(AQUI, "..", "Imágenes")


def P(x, y):
    return np.array([x, y, 0.0])


def arco(c, r, a0, a1, s):
    a = a0 + (a1 - a0) * s
    return c + r * np.array([np.cos(a), np.sin(a), 0.0])


class Rodetes(Scene):
    def construct(self):
        tit = titulo_escena("Dos rodetes de impulso: Pelton y Turgo")
        self.play(Write(tit), run_time=1.2)

        # ---------- Pelton: el chorro entra de frente y se divide en dos ----------
        cp = P(-3.6, -0.6)
        r = 0.75
        c_sup, c_inf = cp + P(0, r), cp + P(0, -r)
        cuchara = VGroup(Arc(radius=r, start_angle=np.pi / 2, angle=-np.pi, arc_center=c_sup, color=BLANCO, stroke_width=6),
                         Arc(radius=r, start_angle=np.pi / 2, angle=-np.pi, arc_center=c_inf, color=BLANCO, stroke_width=6))
        t_p = Text("Pelton", font_size=30, color=AMARILLO).move_to(cp + P(-0.9, 2.3))
        d_p = Text("el chorro golpea de frente\ny se divide en dos", font_size=20, color=BLANCO,
                   line_spacing=0.8).move_to(cp + P(-0.9, -2.5))
        ini = cp + P(-2.6, 0)

        def camino_pelton(lado):
            c = c_sup if lado == 1 else c_inf

            def fn(s):
                if s < 0.5:
                    return ini + (cp - ini) * (s / 0.5)
                u = (s - 0.5) / 0.5
                if u < 0.7:                       # recorre la media cuchara
                    return arco(c, r * 0.82, -lado * np.pi / 2, lado * np.pi / 2, u / 0.7)
                fin = arco(c, r * 0.82, -lado * np.pi / 2, lado * np.pi / 2, 1.0)
                return fin + P(-1.3, 0) * ((u - 0.7) / 0.3)   # sale hacia atras
            return fn

        self.play(FadeIn(t_p), Create(cuchara))
        agua_p = [gotas(camino_pelton(l), 12, AZUL, periodo=2.0) for l in (1, -1)]
        self.add(*agua_p)
        self.play(FadeIn(d_p))
        self.wait(3)

        # ---------- Turgo: el chorro entra por un lado y sale por el otro ----------
        ct = P(3.2, -0.6)
        plano = DashedLine(ct + P(0, 1.7), ct + P(0, -1.7), color=GRIS, stroke_width=2)
        t_plano = Text("plano del rodete", font_size=15, color=GRIS).next_to(plano, UP, buff=0.05)
        ca, ra = ct + P(0.0, -1.05), 1.05
        alabe = Arc(radius=ra, start_angle=np.radians(150), angle=np.radians(-120), arc_center=ca,
                    color=BLANCO, stroke_width=6)
        t_t = Text("Turgo", font_size=30, color=AMARILLO).move_to(ct + P(0, 2.3))
        d_t = Text("el chorro entra por un lado\ny sale por el otro", font_size=20, color=BLANCO,
                   line_spacing=0.8).move_to(ct + P(0, -2.5))
        entrada = arco(ca, ra * 0.86, np.radians(150), np.radians(30), 0.0)
        ini_t = entrada + P(-2.0, 0.75)

        def camino_turgo(s):
            if s < 0.4:
                return ini_t + (entrada - ini_t) * (s / 0.4)
            u = (s - 0.4) / 0.6
            if u < 0.6:
                return arco(ca, ra * 0.86, np.radians(150), np.radians(30), u / 0.6)
            fin = arco(ca, ra * 0.86, np.radians(150), np.radians(30), 1.0)
            return fin + P(1.4, -0.9) * ((u - 0.6) / 0.4)

        self.play(FadeIn(t_t), Create(alabe), FadeIn(plano), FadeIn(t_plano))
        agua_t = gotas(camino_turgo, 14, AZUL, periodo=2.0)
        self.add(agua_t)
        self.play(FadeIn(d_t))
        esq = Text("esquemas, sin escala", font_size=15, color=GRIS).to_edge(DOWN, buff=0.1)
        self.play(FadeIn(esq))
        self.wait(4)

        # ---------- Las fotos del articulo ----------
        self.play(*[FadeOut(m) for m in self.mobjects if m is not tit])
        tit2 = titulo_escena("El estudio de Lakdawala et al. (2025)")
        self.play(FadeOut(tit), FadeIn(tit2))
        f3 = ImageMobject(os.path.join(IMAGENES, "figura3.png")).scale_to_fit_width(8.2).move_to(P(0, 0.2))
        c3 = Text("Rodetes Turgo y Pelton con álabes impresos en 3D. "
                  "Tomado de Lakdawala et al. (2025), Figura 3.", font_size=16, color=GRIS).next_to(f3, DOWN, buff=0.15)
        self.play(FadeIn(f3), FadeIn(c3))
        self.wait(4)
        f2 = ImageMobject(os.path.join(IMAGENES, "figura2.png")).scale_to_fit_height(4.3).move_to(P(0, 0.1))
        c2 = Text("Montaje experimental: 80 ensayos con una cabeza constante de 10 m. "
                  "Tomado de Lakdawala et al. (2025), Figura 2.", font_size=16, color=GRIS).next_to(f2, DOWN, buff=0.15)
        self.play(FadeOut(f3), FadeOut(c3), FadeIn(f2), FadeIn(c2))
        self.wait(4)

        # ---------- Resultado de los ensayos ----------
        self.play(FadeOut(f2), FadeOut(c2))
        cab = Text("Mayor eficiencia medida en los ensayos", font_size=24, color=BLANCO).move_to(P(0, 1.6))
        e_t = VGroup(Text("Turgo", font_size=28, color=VERDE), Text("0,7165", font_size=44, color=VERDE)).arrange(DOWN, buff=0.15)
        e_p = VGroup(Text("Pelton", font_size=28, color=BLANCO), Text("0,6925", font_size=44, color=BLANCO)).arrange(DOWN, buff=0.15)
        VGroup(e_p, e_t).arrange(RIGHT, buff=2.0).move_to(P(0, 0.1))
        fuente = Text("Lakdawala et al. (2025), Tabla 6", font_size=16, color=GRIS).next_to(VGroup(e_p, e_t), DOWN, buff=0.3)
        self.play(FadeIn(cab), FadeIn(e_p), FadeIn(e_t), FadeIn(fuente))
        marco = SurroundingRectangle(e_t, color=VERDE, buff=0.25)
        fin = Text("Los autores concluyen que el Turgo es el más eficiente:\neste trabajo optimiza el rodete Turgo",
                   font_size=22, color=AMARILLO, line_spacing=0.8).to_edge(DOWN, buff=0.6)
        self.play(Create(marco), FadeIn(fin))
        self.wait(4)
