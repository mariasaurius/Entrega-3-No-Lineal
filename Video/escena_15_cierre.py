"""Escena 15: la configuracion optima en movimiento y las conclusiones.

Render:  manim -ql escena_15_cierre.py Cierre

El dibujo es un ESQUEMA (no una simulacion): rodete Turgo con dos boquillas.
Los valores salen de enumeracion.py y modelo.py (carpeta Codigo).
"""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, FadeIn, FadeOut, LaggedStart, Polygon, Scene, Text,
                   VGroup, Write)

from comun import (AMARILLO, AZUL, BLANCO, GRIS, VERDE, enumeracion, gotas, modelo, puntos_kkt,
                   rodete, titulo_escena)

N = 2


def P(x, y):
    return np.array([x, y, 0.0])


class Cierre(Scene):
    def construct(self):
        tit = titulo_escena("La configuración óptima del modelo")
        self.play(Write(tit), run_time=1.2)
        opt = puntos_kkt(N)[0]
        x = opt["x"]
        eta_10 = 100 * modelo.eta(np.array([-1.0, -1.0, -1.0]), N)   # boquilla de 10 mm

        centro, R = P(-3.3, -0.7), 1.55
        rod = rodete(centro, R, n_alabes=14)
        rod.add_updater(lambda m, dt: m.rotate(-3.0 * dt, about_point=centro))

        def boquilla(punta, direccion):
            d = direccion / np.linalg.norm(direccion)
            n = np.array([-d[1], d[0], 0.0])
            base = punta - 1.0 * d
            return Polygon(base + 0.3 * n, punta + 0.09 * n, punta - 0.09 * n, base - 0.3 * n,
                           color=BLANCO, fill_color=GRIS, fill_opacity=1, stroke_width=2)

        # Dos chorros, en lados opuestos, tangentes al circulo de los alabes
        elementos, chorros, salpicaduras = VGroup(), [], []
        for signo in (1, -1):
            impacto = centro + signo * P(0, R * 0.9)
            d = signo * P(1, 0)
            punta = impacto - 1.25 * d
            elementos.add(boquilla(punta, d))
            chorros.append(gotas(lambda s, a=punta, b=impacto: a + (b - a) * s, 7, AZUL, periodo=0.45))

            def caida(s, o=impacto, sg=signo, d=d):
                t = 1.1 * s
                return o + 1.9 * d * t + P(0, 0.9 if sg == 1 else 0.0) * t + P(0, -1.8) * t * t
            salpicaduras.append(gotas(caida, 9, AZUL, periodo=1.1, radio=0.035))

        self.play(FadeIn(rod), FadeIn(elementos), run_time=1.2)
        self.add(*chorros, *salpicaduras)
        self.wait(2)

        datos = [("Boquillas", "2"), ("Ángulo de la boquilla", f"{x[0]:.0f}°"),
                 ("Distancia boquilla-álabe", f"{x[2]:.0f} mm"),
                 ("Diámetro de la boquilla", f"{x[1]:.2f} mm".replace(".", ","))]
        filas = VGroup(*[VGroup(Text(a, font_size=24, color=BLANCO), Text(b, font_size=28, color=AMARILLO))
                         .arrange(RIGHT, buff=0.35) for a, b in datos])
        filas.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(P(3.2, 0.9))
        self.play(LaggedStart(*[FadeIn(f) for f in filas], lag_ratio=0.5), run_time=3.0)
        ef = Text(f"{100 * opt['eta']:.1f} %".replace(".", ","), font_size=64, color=VERDE)
        ef.next_to(filas, DOWN, buff=0.45)
        t_ef = Text("eficiencia predicha por el modelo", font_size=20, color=VERDE).next_to(ef, DOWN, buff=0.1)
        self.play(FadeIn(ef, scale=1.3), FadeIn(t_ef))
        practica = Text(f"Con la boquilla de 10 mm: {eta_10:.2f} %".replace(".", ","),
                        font_size=20, color=GRIS).next_to(t_ef, DOWN, buff=0.25)
        esq = Text("esquema, sin escala", font_size=15, color=GRIS).to_edge(DOWN, buff=0.1)
        self.play(FadeIn(practica), FadeIn(esq))
        self.wait(4)

        # Conclusiones
        derecha = VGroup(filas, ef, t_ef, practica)
        tit2 = titulo_escena("Conclusiones")
        concl = [
            "1. Trabajar en variables codificadas hizo correcta la formulación.",
            "2. El problema no es convexo: un método local no basta.\n    Varios puntos iniciales y la enumeración\n    certifican el óptimo global.",
            "3. Es el óptimo de un modelo empírico, no una medición:\n    el siguiente paso es ensayar esa configuración.",
        ]
        textos = VGroup(*[Text(c, font_size=20, color=BLANCO, line_spacing=0.8) for c in concl])
        textos.arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(P(2.6, 0.0))
        self.play(FadeOut(derecha), FadeOut(tit), FadeIn(tit2))
        for t in textos:
            self.play(FadeIn(t), run_time=0.8)
            self.wait(2.5)
        self.wait(2)
