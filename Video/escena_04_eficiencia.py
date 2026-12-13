"""Escena 4: que es la eficiencia hidraulica.

Render:  manim -ql escena_04_eficiencia.py Eficiencia
"""
from manim import (DOWN, LEFT, RIGHT, UP, Brace, FadeIn, GrowFromEdge, MathTex, Rectangle,
                   Scene, Text, TransformFromCopy, VGroup, Write)

from comun import AMARILLO, AZUL, BLANCO, GRIS, ROJO, VERDE, titulo_escena


class Eficiencia(Scene):
    def construct(self):
        self.play(Write(titulo_escena("¿Qué se maximiza? La eficiencia hidráulica")), run_time=1.2)
        alto = 4.2
        agua = Rectangle(width=1.5, height=alto, color=AZUL, fill_opacity=0.75, stroke_width=0)
        agua.move_to([-4.6, -0.6, 0])
        t_agua = Text("Potencia del agua", font_size=22, color=AZUL).next_to(agua, DOWN, buff=0.2)
        f_agua = MathTex(r"P_h=\rho\,g\,Q\,H", font_size=36, color=AZUL).next_to(agua, UP, buff=0.2)
        self.play(GrowFromEdge(agua, DOWN), FadeIn(t_agua), run_time=1.5)
        self.play(Write(f_agua))
        self.wait(1)

        eje = Rectangle(width=1.5, height=0.70 * alto, color=VERDE, fill_opacity=0.85, stroke_width=0)
        eje.move_to([-1.9, -0.6, 0]).align_to(agua, DOWN)
        perd = Rectangle(width=1.5, height=0.30 * alto, color=ROJO, fill_opacity=0.35, stroke_width=0)
        perd.next_to(eje, UP, buff=0)
        t_eje = Text("Potencia en el eje", font_size=22, color=VERDE).next_to(eje, DOWN, buff=0.2)
        f_eje = MathTex(r"P_d=T_d\,\omega", font_size=36, color=VERDE).next_to(perd, UP, buff=0.2)
        t_perd = Text("pérdidas", font_size=18, color=ROJO).move_to(perd)
        self.play(TransformFromCopy(agua, VGroup(eje, perd)), FadeIn(t_eje), run_time=1.8)
        self.play(Write(f_eje), FadeIn(t_perd))
        self.wait(1)

        formula = MathTex(r"\eta_h", "=", r"\frac{P_d}{P_h}", "=",
                          r"\frac{T_d\,\omega}{\rho\,g\,Q\,H}", font_size=52, color=BLANCO)
        formula[0].set_color(AMARILLO)
        formula.move_to([3.4, 1.0, 0])
        self.play(Write(formula), run_time=2.0)
        llave = Brace(eje, RIGHT, color=AMARILLO)
        ej = MathTex(r"\eta_h=0.70", font_size=40, color=AMARILLO).next_to(llave, RIGHT, buff=0.15)
        nota = Text("el 70 % de la potencia del agua\nse convierte en potencia útil",
                    font_size=22, color=BLANCO, line_spacing=0.8).move_to([3.6, -2.2, 0])
        self.play(FadeIn(llave), Write(ej))
        self.play(FadeIn(nota))
        perdidas = Text("El resto se pierde en salpicaduras, dispersión del chorro y fricción",
                        font_size=18, color=GRIS).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(perdidas))
        self.wait(3)
