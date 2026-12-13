"""Escena 6: variables codificadas y modelo definitivo.

Render:  manim -ql escena_06_codificadas.py Codificadas

Los valores numericos se calculan con modelo.py (carpeta Codigo).
"""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, MathTex,
                   ReplacementTransform, Scene, Square, SurroundingRectangle, Text, VGroup, Write)

from comun import AMARILLO, AZUL, BLANCO, GRIS, ROJO, VERDE, modelo, titulo_escena


class Codificadas(Scene):
    def construct(self):
        tit = titulo_escena("El modelo: un polinomio en variables codificadas")
        self.play(Write(tit), run_time=1.2)

        pol = MathTex(
            r"\eta_2 = 0.668212 - 0.022850\,z_1 - 0.009425\,z_2 - 0.012910\,z_3",
            r"- 0.003719\,z_1z_2 - 0.001906\,z_1z_3 - 0.001969\,z_2z_3",
            r"+ 0.011317\,z_1^2 - 0.002808\,z_2^2 + 0.004367\,z_3^2",
            font_size=30, color=BLANCO).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        pol.next_to(tit, DOWN, buff=0.45)
        fuente = Text("Lakdawala et al. (2025), ecuación 9: rodete Turgo, dos boquillas",
                      font_size=16, color=GRIS).next_to(pol, DOWN, buff=0.15)
        self.play(Write(pol), run_time=3.0)
        self.play(FadeIn(fuente))
        self.wait(1)

        # Caja fisica -> caja codificada (se dibujan dos de las tres variables)
        caja_f = Square(2.2, color=GRIS).move_to([-4.3, -1.7, 0])
        et_f = VGroup(
            Text("90°", font_size=18).next_to(caja_f, DOWN, buff=0.1).align_to(caja_f, LEFT),
            Text("95°", font_size=18).next_to(caja_f, DOWN, buff=0.1).align_to(caja_f, RIGHT),
            Text("10 mm", font_size=18).next_to(caja_f, LEFT, buff=0.1).align_to(caja_f, DOWN),
            Text("14 mm", font_size=18).next_to(caja_f, LEFT, buff=0.1).align_to(caja_f, UP)).set_color(GRIS)
        nom_f = Text("unidades físicas", font_size=20, color=GRIS).next_to(caja_f, UP, buff=0.15)
        caja_c = Square(2.2, color=AMARILLO).move_to([0.4, -1.7, 0])
        et_c = VGroup(
            MathTex("-1", font_size=24).next_to(caja_c, DOWN, buff=0.1).align_to(caja_c, LEFT),
            MathTex("1", font_size=24).next_to(caja_c, DOWN, buff=0.1).align_to(caja_c, RIGHT),
            MathTex("-1", font_size=24).next_to(caja_c, LEFT, buff=0.1).align_to(caja_c, DOWN),
            MathTex("1", font_size=24).next_to(caja_c, LEFT, buff=0.1).align_to(caja_c, UP)).set_color(AMARILLO)
        nom_c = Text("variables codificadas", font_size=20, color=AMARILLO).next_to(caja_c, UP, buff=0.15)
        flecha = Arrow(caja_f.get_right(), caja_c.get_left() + 0.55 * LEFT, color=BLANCO, buff=0.15)
        cod = MathTex(r"z_1=\frac{\alpha-92.5}{2.5}", r"z_2=\frac{d_j-12}{2}",
                      r"z_3=\frac{N_{sod}-50}{10}", font_size=30, color=BLANCO)
        cod.arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to([4.6, -1.7, 0])
        self.play(Create(caja_f), FadeIn(et_f), FadeIn(nom_f))
        self.play(Create(flecha), Create(caja_c), FadeIn(et_c), FadeIn(nom_c), run_time=1.5)
        self.play(Write(cod), run_time=2.0)
        self.wait(1.5)

        # Comprobacion con el punto de los autores
        x_aut = np.array([95.0, 14.0, 40.0])
        mal = 100 * modelo.eta(x_aut, 2)                       # evaluado (mal) en unidades fisicas
        bien = 100 * modelo.eta(modelo.a_codificadas(x_aut), 2)
        self.play(*[FadeOut(m) for m in (caja_f, et_f, nom_f, caja_c, et_c, nom_c, flecha, cod)])
        punto = Text("Punto de los autores: 95°, 14 mm, 40 mm", font_size=24, color=BLANCO)
        punto.move_to([0, -0.9, 0])
        l1 = Text(f"En grados y milímetros:  {mal:,.0f} %".replace(",", " "), font_size=26, color=ROJO)
        l2 = Text(f"En variables codificadas, z = (1, 1, −1):  {bien:.2f} %".replace(".", ","),
                  font_size=26, color=VERDE)
        l1.next_to(punto, DOWN, buff=0.35)
        l2.next_to(l1, DOWN, buff=0.3)
        l3 = Text("coincide con el 66,19 % del artículo", font_size=18, color=GRIS).next_to(l2, DOWN, buff=0.15)
        self.play(FadeIn(punto))
        self.play(FadeIn(l1))
        self.wait(1)
        self.play(FadeIn(l2), FadeIn(l3))
        self.wait(2)

        # Modelo definitivo
        self.play(*[FadeOut(m) for m in (pol, fuente, punto, l1, l2, l3)])
        tit2 = titulo_escena("Modelo definitivo, para cada número de boquillas n")
        self.play(ReplacementTransform(tit, tit2))
        prob = MathTex(r"\min_{z\in\mathbb{R}^3}\quad f_n(z)=-\eta_n(z)="
                       r"\tfrac12\,z^\top G\,z+c_n^\top z-\beta_{0,n}", font_size=40, color=BLANCO)
        rest = MathTex(r"\text{sujeto a}\quad -1\le z_j\le 1,\qquad j=1,2,3", font_size=40, color=BLANCO)
        VGroup(prob, rest).arrange(DOWN, buff=0.5).move_to([0, 0.3, 0])
        self.play(Write(prob), run_time=2.5)
        self.play(Write(rest), run_time=1.5)
        marco = SurroundingRectangle(VGroup(prob, rest), color=AMARILLO, buff=0.3)
        res = Text("Función cuadrática, seis cotas, tres variables. Se resuelve para n = 1 y n = 2.",
                   font_size=22, color=AMARILLO).next_to(marco, DOWN, buff=0.4)
        self.play(Create(marco), FadeIn(res))
        self.wait(3)
