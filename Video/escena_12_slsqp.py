"""Escena: SLSQP en accion sobre el mapa de eficiencia (dos boquillas).

Render de prueba:   manim -ql escena_12_slsqp.py SLSQPEnAccion
Render final:       manim -qh escena_12_slsqp.py SLSQPEnAccion
"""
import numpy as np
from matplotlib import colormaps
from manim import (DOWN, LEFT, RIGHT, UP, Axes, Create, Dot, FadeIn, ImageMobject,
                   FadeOut, MathTex, Scene, Star, Text, VGroup, VMobject, Write, linear)

from comun import (AMARILLO, AZUL, BLANCO, GRIS, ROJO, VERDE, modelo, puntos_kkt,
                   trayectoria)

N = 2
INICIOS = {"centro": (0, 0, 0), "vertice (95, 14, 60)": (1, 1, 1),
           "vertice (95, 10, 60)": (1, -1, 1), "vertice (90, 14, 60)": (-1, 1, 1)}


class SLSQPEnAccion(Scene):
    def construct(self):
        titulo = Text("SLSQP sobre el modelo de eficiencia (dos boquillas)",
                      font_size=30, color=BLANCO).to_edge(UP, buff=0.35)
        self.play(Write(titulo), run_time=1.2)

        # Mapa de eficiencia en la cara Nsod = 40 mm (z3 = -1)
        ejes = Axes(x_range=[90, 95, 1], y_range=[10, 14, 1], x_length=6.0, y_length=4.4,
                    axis_config={"color": GRIS, "include_numbers": True, "font_size": 22},
                    tips=False).to_edge(LEFT, buff=0.9).shift(0.1 * UP)
        g = np.linspace(-1, 1, 240)
        Z1, Z2 = np.meshgrid(g, g[::-1])
        eta = np.array([[modelo.eta(np.array([a, b, -1.0]), N) for a, b in zip(fa, fb)]
                        for fa, fb in zip(Z1, Z2)])
        norm = (eta - eta.min()) / (eta.max() - eta.min())
        img = ImageMobject((colormaps["viridis"](norm)[:, :, :3] * 255).astype(np.uint8))
        img.stretch_to_fit_width(6.0).stretch_to_fit_height(4.4)
        img.move_to(ejes.c2p(92.5, 12)).set_opacity(0.85)
        etx = MathTex(r"\alpha\ [^\circ]", font_size=28, color=BLANCO).next_to(ejes, DOWN, buff=0.25)
        ety = MathTex(r"d_j\ [\mathrm{mm}]", font_size=28, color=BLANCO).rotate(np.pi / 2)
        ety.next_to(ejes, LEFT, buff=0.3)
        nota = Text("Proyección sobre el plano ángulo-diámetro. Color: eficiencia con distancia de 40 mm",
                    font_size=15, color=GRIS).next_to(etx, DOWN, buff=0.15)
        self.play(FadeIn(img), Create(ejes), FadeIn(etx), FadeIn(ety), FadeIn(nota), run_time=1.5)

        def p(z):
            x = modelo.a_fisicas(np.array(z, dtype=float))
            return ejes.c2p(x[0], x[1])

        # Puntos KKT de la enumeracion
        marcas = VGroup()
        for i, pk in enumerate(puntos_kkt(N)):
            if i == 0:
                m = Star(5, outer_radius=0.17, color=AMARILLO, fill_opacity=1).move_to(p(pk["z"]))
            else:
                m = Dot(p(pk["z"]), radius=0.08, color=BLANCO)
            marcas.add(m)
        self.play(FadeIn(marcas), run_time=0.8)

        # Panel del residuo KKT (escala logaritmica)
        res = Axes(x_range=[0, 13, 2], y_range=[0, 19, 3], x_length=4.6, y_length=3.6,
                   axis_config={"color": GRIS, "font_size": 20}, tips=False)
        res.to_edge(RIGHT, buff=0.7).shift(0.1 * UP)
        res.x_axis.add_numbers(font_size=20)
        marcas_y = VGroup(*[MathTex(rf"10^{{{e}}}", font_size=20, color=GRIS)
                            .next_to(res.c2p(0, e + 19), LEFT, buff=0.12) for e in (-18, -12, -6, 0)])
        tres = Text("Residuo KKT", font_size=24, color=BLANCO).next_to(res, UP, buff=0.2)
        tk = MathTex("k", font_size=26, color=BLANCO).next_to(res, DOWN, buff=0.2)
        self.play(Create(res), FadeIn(marcas_y), FadeIn(tres), FadeIn(tk), run_time=1.0)

        for nombre, z0 in INICIOS.items():
            zs, fs, rs, r = trayectoria(z0, N)
            llega_a_optimo = np.allclose(r["z"], puntos_kkt(N)[0]["z"], atol=1e-6)
            color = AZUL if llega_a_optimo else ROJO
            inicio = Dot(p(zs[0]), radius=0.07, color=color)
            cam = VMobject(color=color, stroke_width=4).set_points_as_corners([p(z) for z in zs])
            logr = np.log10(np.maximum(rs, 1e-18))
            curva = VMobject(color=color, stroke_width=3).set_points_as_corners(
                [res.c2p(k, v + 19) for k, v in enumerate(logr)])
            self.play(FadeIn(inicio), run_time=0.3)
            self.play(Create(cam), Create(curva), run_time=3.0, rate_func=linear)
            self.wait(0.3)

        final = Text("Todas terminan en un punto KKT; la mejor es el óptimo global",
                     font_size=22, color=VERDE).to_edge(DOWN, buff=0.12)
        self.play(FadeOut(nota))
        self.play(FadeIn(final))
        self.wait(2)
