"""Escena 9: el algoritmo SQP (SLSQP), linea por linea.

Render:  manim -ql escena_09_algoritmo.py Algoritmo

El dibujo de la derecha es un ESQUEMA en una variable: una funcion no convexa
f(x) = -0.6 x^2 - 0.5 x con cotas -1 <= x <= 1. Los pasos se calculan con las
mismas reglas que describe el informe: subproblema cuadratico convexo con
cotas, Armijo con constante 0.1 y BFGS amortiguado de Powell (umbral 0.2).
"""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Arrow, Axes, Create, DashedLine, Dot, FadeIn, FadeOut,
                   MathTex, ReplacementTransform, Scene, SurroundingRectangle, Text, Transform, VGroup, Write)

from comun import AMARILLO, AZUL, BLANCO, GRIS, ROJO, VERDE, titulo_escena


def f(x):
    return -0.6 * x * x - 0.5 * x


def df(x):
    return -1.2 * x - 0.5


class Algoritmo(Scene):
    def construct(self):
        self.play(Write(titulo_escena("Programación cuadrática secuencial (SLSQP)")), run_time=1.2)

        lineas = [
            r"\text{Elegir } z_0 \text{ y tomar } B_0=I",
            r"\text{Subproblema: } \min_p\ \nabla f_k^\top p+\tfrac12\,p^\top B_k\,p,\ \ -1\le z_k+p\le 1",
            r"\text{Si } |\nabla f_k^\top p_k|<\texttt{ftol}\text{: terminar}",
            r"\text{Paso: } \alpha=1;\ \text{reducir hasta } f(z_k+\alpha p_k)\le f(z_k)+0.1\,\alpha\,\nabla f_k^\top p_k",
            r"z_{k+1}=z_k+\alpha\,p_k",
            r"\text{Actualizar } B_k \text{ con BFGS amortiguado (sigue definida positiva)}",
            r"\text{Al final: verificar el residuo KKT}",
        ]
        cod = VGroup(*[MathTex(s, font_size=25, color=BLANCO) for s in lineas])
        cod.arrange(DOWN, aligned_edge=LEFT, buff=0.36)
        for i in (1, 2, 3, 4, 5):
            cod[i].shift(0.35 * RIGHT)
        cod.to_edge(LEFT, buff=0.35).shift(0.3 * DOWN)
        bucle = Text("repetir", font_size=16, color=GRIS).next_to(cod[1], UP, buff=0.06).align_to(cod[0], LEFT)
        cod.set_opacity(0.25)

        ejes = Axes(x_range=[-1.15, 1.15, 1], y_range=[-1.3, 0.35, 0.5], x_length=4.3, y_length=4.0,
                    axis_config={"color": GRIS, "include_ticks": False}, tips=False)
        ejes.to_edge(RIGHT, buff=0.35).shift(0.45 * DOWN)
        curva = ejes.plot(f, x_range=[-1, 1], color=AZUL, stroke_width=4)
        cotas = VGroup(*[DashedLine(ejes.c2p(s, -1.3), ejes.c2p(s, 0.35), color=ROJO, stroke_width=2)
                         for s in (-1, 1)])
        t_f = MathTex("f", font_size=30, color=AZUL).next_to(ejes.c2p(-0.9, f(-0.9)), UP, buff=0.1)
        t_c = Text("cotas", font_size=16, color=ROJO).next_to(cotas[1], UP, buff=0.05)
        esquema = Text("esquema en una variable", font_size=16, color=GRIS).next_to(ejes, DOWN, buff=0.1)

        marco = SurroundingRectangle(cod[0], color=AMARILLO, buff=0.08, stroke_width=2)

        def ir(i, primera=False):
            nuevo = SurroundingRectangle(cod[i], color=AMARILLO, buff=0.08, stroke_width=2)
            anims = [cod[i].animate.set_opacity(1.0)]
            anims.append(Create(marco) if primera else Transform(marco, nuevo))
            return anims

        self.play(FadeIn(cod), FadeIn(bucle), run_time=1.0)
        self.play(Create(ejes), Create(curva), FadeIn(cotas), FadeIn(t_f), FadeIn(t_c), FadeIn(esquema),
                  run_time=1.5)

        # Linea 1: punto inicial
        x, B = 0.0, 1.0
        punto = Dot(ejes.c2p(x, f(x)), color=BLANCO, radius=0.09)
        t_B = MathTex(f"B_k={B:.2f}", font_size=30, color=AMARILLO).next_to(ejes, UP, buff=0.05).shift(1.2 * LEFT)
        self.play(*ir(0, primera=True))
        self.play(FadeIn(punto), FadeIn(t_B))
        self.wait(1.5)

        modelo_ant = None
        for k in range(3):
            g = df(x)
            p = float(np.clip(-g / B, -1 - x, 1 - x))          # solucion del subproblema con cotas
            # Linea 2: subproblema (modelo cuadratico convexo)
            m = lambda t: f(x) + g * (t - x) + 0.5 * B * (t - x) ** 2
            rej = [t for t in np.linspace(-1, 1, 401) if abs(t - x) <= 0.9 and -1.3 <= m(t) <= 0.3]
            a, b = (min(rej), max(rej)) if len(rej) > 1 else (x - 0.01, x + 0.01)
            mod = ejes.plot(lambda t: f(x) + g * (t - x) + 0.5 * B * (t - x) ** 2, x_range=[a, b],
                            color=AMARILLO, stroke_width=3)
            self.play(*ir(1))
            if modelo_ant is None:
                self.play(Create(mod), run_time=1.3)
            else:
                self.play(ReplacementTransform(modelo_ant, mod), run_time=1.3)
            modelo_ant = mod
            self.wait(1.2 if k == 0 else 0.4)

            # Linea 3: prueba de parada
            self.play(*ir(2))
            if abs(g * p) < 1e-12:
                fin = Text("p = 0: es un punto KKT", font_size=20, color=VERDE).next_to(punto, LEFT, buff=0.15)
                self.play(FadeIn(fin))
                self.wait(1.5)
                break
            self.wait(0.5)

            # Linea 4: busqueda lineal (Armijo)
            alfa = 1.0
            while f(x + alfa * p) > f(x) + 0.1 * alfa * g * p:
                alfa *= 0.5
            fl = Arrow(ejes.c2p(x, f(x)), ejes.c2p(x + alfa * p, f(x)), buff=0, color=VERDE, stroke_width=5)
            ok = MathTex(r"\alpha=1\ \checkmark", font_size=28, color=VERDE).next_to(fl, UP, buff=0.08)
            self.play(*ir(3))
            self.play(Create(fl), FadeIn(ok), run_time=1.0)
            self.wait(1.0 if k == 0 else 0.3)

            # Linea 5: nuevo punto
            xn = x + alfa * p
            self.play(*ir(4))
            self.play(punto.animate.move_to(ejes.c2p(xn, f(xn))), FadeOut(fl), FadeOut(ok), run_time=1.0)

            # Linea 6: BFGS amortiguado de Powell
            s, y = xn - x, df(xn) - g
            sBs = s * B * s
            theta = 1.0 if s * y >= 0.2 * sBs else 0.8 * sBs / (sBs - s * y)
            r = theta * y + (1 - theta) * B * s
            B = B - (B * s) ** 2 / sBs + r * r / (s * r)
            nuevo_B = MathTex(f"B_k={B:.2f}", font_size=30, color=AMARILLO).move_to(t_B)
            self.play(*ir(5))
            aviso = Text("curvatura negativa: se amortigua", font_size=17, color=ROJO)
            aviso.next_to(t_B, DOWN, buff=0.08)
            self.play(ReplacementTransform(t_B, nuevo_B), FadeIn(aviso), run_time=1.0)
            t_B = nuevo_B
            self.wait(1.2 if k == 0 else 0.4)
            self.play(FadeOut(aviso), run_time=0.4)
            x = xn

        # Linea 7: verificacion final
        self.play(*ir(6))
        nota = Text("SLSQP es local: se ejecuta desde 29 puntos iniciales",
                    font_size=20, color=AMARILLO).to_edge(DOWN, buff=0.15)
        self.play(FadeOut(esquema), FadeIn(nota))
        self.wait(3)
