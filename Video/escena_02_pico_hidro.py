"""Escena 2: como funciona una central pico-hidroelectrica (esquema).

Render:  manim -ql escena_02_pico_hidro.py PicoHidro
"""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Create, FadeIn, Line, Polygon, Rectangle, Scene, Text,
                   VGroup, VMobject, Write)

from comun import AMARILLO, AZUL, BLANCO, GRIS, VERDE, gotas, rodete, titulo_escena


def P(x, y):
    return np.array([x, y, 0.0])


class PicoHidro(Scene):
    def construct(self):
        self.play(Write(titulo_escena("Una central pico-hidroeléctrica")), run_time=1.2)

        suelo = Line(P(-7, -2.9), P(7, -2.9), color=GRIS, stroke_width=2)
        monte = Polygon(P(-7, -2.9), P(-7, 1.6), P(-5.2, 2.1), P(-3.6, 1.5), P(-0.6, -2.9),
                        color=GRIS, fill_color="#1f2a24", fill_opacity=1, stroke_width=2)
        self.play(FadeIn(monte), Create(suelo), run_time=1.2)

        # Quebrada y bocatoma
        rio = VMobject(color=AZUL, stroke_width=6).set_points_smoothly(
            [P(-7, 1.85), P(-6.2, 2.0), P(-5.3, 2.25), P(-4.6, 2.05)])
        t_rio = Text("quebrada", font_size=18, color=AZUL).next_to(rio, UP, buff=0.1)
        self.play(Create(rio), FadeIn(t_rio), run_time=1.2)

        # Tuberia de presion por la ladera
        a, b, c = P(-4.6, 2.0), P(-1.4, -2.3), P(0.2, -2.3)
        tubo = VMobject(color=BLANCO, stroke_width=9).set_points_as_corners([a, b, c])
        t_tubo = Text("tubería", font_size=18, color=BLANCO).move_to(P(-2.2, 0.3))
        self.play(Create(tubo), FadeIn(t_tubo), run_time=1.5)

        largo1, largo2 = np.linalg.norm(b - a), np.linalg.norm(c - b)

        def camino_tubo(s):
            d = s * (largo1 + largo2)
            return a + (b - a) * d / largo1 if d < largo1 else b + (c - b) * (d - largo1) / largo2

        agua_tubo = gotas(camino_tubo, 14, AZUL, periodo=2.2)
        self.add(agua_tubo)
        self.wait(1.5)

        # Altura de caida
        cota = VGroup(Line(P(-6.6, 2.0), P(-6.6, -2.3), color=AMARILLO, stroke_width=2),
                      Line(P(-6.75, 2.0), P(-6.45, 2.0), color=AMARILLO, stroke_width=2),
                      Line(P(-6.75, -2.3), P(-6.45, -2.3), color=AMARILLO, stroke_width=2))
        t_h = Text("caída\n(cabeza)", font_size=17, color=AMARILLO, line_spacing=0.8).next_to(cota, RIGHT, buff=0.1)
        self.play(FadeIn(cota), FadeIn(t_h))

        # Boquilla, chorro y rodete
        boq = Polygon(c + P(0, 0.16), c + P(0.5, 0.06), c + P(0.5, -0.06), c + P(0, -0.16),
                      color=BLANCO, fill_color=GRIS, fill_opacity=1, stroke_width=2)
        centro = P(2.25, -1.55)
        rod = rodete(centro, 0.95)
        rod.add_updater(lambda m, dt: m.rotate(-2.6 * dt, about_point=centro))
        ini, fin = c + P(0.5, 0), P(1.75, -2.3)
        chorro = gotas(lambda s: ini + (fin - ini) * s, 7, AZUL, periodo=0.5)
        caja = Rectangle(width=2.9, height=2.6, color=GRIS, stroke_width=2).move_to(P(2.1, -1.6))
        t_boq = Text("boquilla y chorro", font_size=17, color=AZUL).next_to(caja, DOWN, buff=0.08).shift(0.9 * LEFT)
        t_rod = Text("rodete", font_size=18, color=BLANCO).next_to(caja, DOWN, buff=0.08).shift(0.9 * RIGHT)
        self.play(FadeIn(boq), FadeIn(caja), FadeIn(rod), FadeIn(t_rod))
        self.add(chorro)
        self.play(FadeIn(t_boq))
        self.wait(2.5)

        # Generador, linea y casa
        gen = Rectangle(width=0.7, height=0.5, color=VERDE, fill_color=VERDE, fill_opacity=0.6).move_to(P(3.2, -0.6))
        t_gen = Text("generador", font_size=17, color=VERDE).next_to(gen, UP, buff=0.08)
        cable = VMobject(color=AMARILLO, stroke_width=3).set_points_smoothly(
            [P(3.55, -0.6), P(4.3, -0.2), P(5.1, -0.9), P(5.4, -1.6)])
        casa = VGroup(Rectangle(width=1.4, height=1.0, color=BLANCO, stroke_width=2).move_to(P(5.6, -2.4)),
                      Polygon(P(4.8, -1.9), P(5.6, -1.25), P(6.4, -1.9), color=BLANCO, stroke_width=2))
        ventana = Rectangle(width=0.4, height=0.4, color=GRIS, fill_color=GRIS, fill_opacity=0.3,
                            stroke_width=1).move_to(P(5.6, -2.35))
        self.play(FadeIn(gen), FadeIn(t_gen), FadeIn(casa), FadeIn(ventana))
        self.play(Create(cable), run_time=1.2)
        self.play(ventana.animate.set_fill(AMARILLO, opacity=1).set_stroke(AMARILLO), run_time=0.8)

        pot = Text("menos de 5 kW", font_size=34, color=AMARILLO).move_to(P(3.6, 1.6))
        idea = Text("El caudal y la caída los pone el sitio:\nsolo queda aprovecharlos mejor",
                    font_size=22, color=BLANCO, line_spacing=0.8).next_to(pot, DOWN, buff=0.25)
        esq = Text("esquema, sin escala", font_size=15, color=GRIS).to_edge(DOWN, buff=0.1)
        self.play(FadeIn(pot), FadeIn(esq))
        self.wait(1.5)
        self.play(FadeIn(idea))
        self.wait(4)
