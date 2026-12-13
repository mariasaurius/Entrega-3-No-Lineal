"""Escena 8: por que LICQ, KKT y condiciones de segundo orden.

Render:  manim -ql escena_08_kkt.py CadenaKKT

Se dibuja la cara Nsod = 40 mm (z3 = -1) del cubo, con dos boquillas. Los
puntos, gradientes y multiplicadores se calculan con el codigo entregado.
Las flechas no estan a escala.
"""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Arrow, Axes, Create, Dot, FadeIn, FadeOut, MathTex,
                   RoundedRectangle, Scene, Square, Star, Text, VGroup, Write)

from comun import AMARILLO, AZUL, BLANCO, GRIS, ROJO, VERDE, modelo, puntos_kkt, titulo_escena

N = 2
C = np.array([-3.6, -1.0, 0.0])   # centro del cuadrado
R = 1.9                            # media longitud del lado


def p(z1, z2):
    return C + np.array([R * z1, R * z2, 0.0])


class CadenaKKT(Scene):
    def construct(self):
        self.play(Write(titulo_escena("Análisis teórico: tres pasos, tres preguntas")), run_time=1.2)

        # Cadena de tres eslabones
        datos = [("LICQ", "¿El óptimo está entre\nlos candidatos?", AZUL),
                 ("KKT", "¿Cuáles son\nlos candidatos?", AMARILLO),
                 ("Segundo orden", "¿Cuáles candidatos\nson mínimos?", VERDE)]
        cajas = VGroup()
        for nombre, pregunta, color in datos:
            caja = RoundedRectangle(width=3.2, height=0.75, corner_radius=0.15, color=color)
            t = Text(nombre, font_size=26, color=color).move_to(caja)
            q = Text(pregunta, font_size=17, color=BLANCO, line_spacing=0.8)
            cajas.add(VGroup(caja, t, q))
        cajas.arrange(RIGHT, buff=0.9).next_to(self.mobjects[0], DOWN, buff=0.35)
        for g in cajas:
            g[2].next_to(g[0], DOWN, buff=0.12)
        flechas = VGroup(*[Arrow(cajas[i][0].get_right(), cajas[i + 1][0].get_left(), buff=0.08,
                                 color=GRIS, stroke_width=3) for i in range(2)])

        # Cuadrado: cara z3 = -1
        cuad = Square(2 * R, color=GRIS).move_to(C)
        ex = MathTex(r"z_1\ (\text{\'angulo})", font_size=24, color=GRIS).next_to(cuad, DOWN, buff=0.12)
        ey = MathTex(r"z_2\ (\text{di\'ametro})", font_size=24, color=GRIS).rotate(np.pi / 2)
        ey.next_to(cuad, LEFT, buff=0.12)
        self.play(Create(cuad), FadeIn(ex), FadeIn(ey), run_time=1.2)

        def panel(*lineas):
            g = VGroup(*lineas).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
            return g.move_to([2.9, -1.0, 0])

        def opacar(j, o):
            return [cajas[j][0].animate.set_stroke(opacity=o), cajas[j][1].animate.set_opacity(o),
                    cajas[j][2].animate.set_opacity(o)]

        def apagar(i):
            return [a for j in range(3) for a in opacar(j, 1.0 if j == i else 0.3)]

        # ---------- 1. LICQ ----------
        self.play(FadeIn(cajas[0]))
        esq = p(-1, -1)
        n1 = Arrow(esq, esq + [0.9, 0, 0], buff=0, color=AZUL, stroke_width=5)
        n2 = Arrow(esq, esq + [0, 0.9, 0], buff=0, color=AZUL, stroke_width=5)
        pl = panel(
            Text("Los gradientes de las cotas activas", font_size=21, color=BLANCO),
            Text("son las normales a las caras del cubo:", font_size=21, color=BLANCO),
            Text("siempre perpendiculares.", font_size=21, color=AZUL),
            Text("La LICQ se cumple en todo punto,", font_size=21, color=BLANCO),
            Text("y todo mínimo local es un punto KKT.", font_size=21, color=AZUL))
        d_esq = Dot(esq, color=AZUL)
        self.play(Create(n1), Create(n2), FadeIn(d_esq), run_time=1.2)
        self.play(FadeIn(pl), run_time=1.0)
        self.wait(5)

        # ---------- 2. KKT ----------
        kkt = puntos_kkt(N)
        z = kkt[0]["z"]
        g = modelo.grad_f(z, N)
        opt = p(z[0], z[1])
        self.play(FadeOut(pl), FadeOut(n1), FadeOut(n2), FadeOut(d_esq), FadeIn(flechas[0]), FadeIn(cajas[1]), *apagar(1))
        estrella = Star(5, outer_radius=0.17, color=AMARILLO, fill_opacity=1).move_to(opt)
        empuje = Arrow(opt + [1.5, 0, 0], opt + [0.15, 0, 0], buff=0, color=ROJO, stroke_width=6)
        t_emp = MathTex(r"-\nabla f", font_size=28, color=ROJO).next_to(empuje, UP, buff=0.08)
        pared = Arrow(opt + [-1.3, 0, 0], opt + [-0.15, 0, 0], buff=0, color=AMARILLO, stroke_width=6)
        t_par = MathTex(r"\lambda_1", font_size=30, color=AMARILLO).next_to(pared, UP, buff=0.08)
        pk = panel(
            MathTex(rf"\nabla f(z^*)=({g[0]:.4f},\ {abs(g[1]):.0f},\ {g[2]:.4f})", font_size=30, color=BLANCO),
            Text("Variable libre (diámetro): derivada cero", font_size=20, color=BLANCO),
            Text("Variable en una cota: la función empuja", font_size=20, color=BLANCO),
            Text("contra la pared, y el multiplicador mide", font_size=20, color=BLANCO),
            Text("con qué fuerza.", font_size=20, color=BLANCO),
            MathTex(rf"\lambda_1={g[0]:.4f}>0,\qquad \lambda_5={g[2]:.4f}>0", font_size=30, color=AMARILLO))
        self.play(FadeIn(estrella))
        self.play(Create(empuje), FadeIn(t_emp), run_time=1.0)
        self.play(Create(pared), FadeIn(t_par), run_time=1.0)
        self.play(FadeIn(pk), run_time=1.0)
        self.wait(7)

        # ---------- 3. Segundo orden ----------
        z3 = kkt[2]["z"]
        silla = p(z3[0], z3[1])
        self.play(FadeOut(pk), FadeOut(empuje), FadeOut(t_emp), FadeOut(pared), FadeOut(t_par),
                  FadeIn(flechas[1]), FadeIn(cajas[2]), *apagar(2))
        punto3 = Dot(silla, color=ROJO, radius=0.09)
        self.play(FadeIn(punto3))

        def mini(curv, color, texto, formula):
            ej = Axes(x_range=[-1, 1, 1], y_range=[-1.2, 1.2, 1], x_length=2.0, y_length=1.3,
                      axis_config={"color": GRIS, "include_ticks": False}, tips=False)
            c = ej.plot(lambda t: curv * t * t, color=color, stroke_width=4)
            d = Dot(ej.c2p(0, 0), color=color, radius=0.07)
            f = MathTex(formula, font_size=26, color=color)
            tt = Text(texto, font_size=19, color=color)
            derecha = VGroup(f, tt).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            return VGroup(VGroup(ej, c, d), derecha).arrange(RIGHT, buff=0.35)

        m1 = mini(1.0, VERDE, "curvatura positiva:\nmínimo local estricto", rf"G_{{22}}={modelo.G[1, 1]:.6f}>0")
        m2 = mini(-1.0, ROJO, "curvatura negativa:\nno es un mínimo", rf"G_{{11}}={modelo.G[0, 0]:.6f}<0")
        cab = Text("Se mira la curvatura solo en la variable libre", font_size=21, color=BLANCO)
        ps = VGroup(cab, m1, m2).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([2.9, -1.1, 0])
        self.play(FadeIn(cab))
        self.play(FadeIn(m1), run_time=1.2)
        self.wait(2)
        self.play(FadeIn(m2), run_time=1.2)
        self.wait(5)
        self.play(*[a for j in range(3) for a in opacar(j, 1.0)])
        self.wait(2)
