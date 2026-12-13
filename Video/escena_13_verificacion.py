"""Escena 13: verificacion de la solucion (dos boquillas).

Render:  manim -ql escena_13_verificacion.py Verificacion

Todos los valores se calculan con modelo.py y enumeracion.py (carpeta Codigo).
"""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, FadeIn, GrowFromEdge, MathTex, Rectangle, Scene, Text,
                   VGroup, Write)

from comun import AMARILLO, AZUL, BLANCO, GRIS, VERDE, modelo, puntos_kkt, titulo_escena

N = 2


class Verificacion(Scene):
    def construct(self):
        self.play(Write(titulo_escena("Verificación de la solución, sin depender de SciPy")), run_time=1.2)
        kkt = puntos_kkt(N)
        opt = kkt[0]
        z, x = opt["z"], opt["x"]
        g = modelo.grad_f(z, N)
        res = modelo.residuo_kkt(z, N)

        sol = Text(f"Dos boquillas:  {x[0]:.0f}°,  {x[1]:.2f} mm,  {x[2]:.0f} mm    →    "
                   f"{100 * opt['eta']:.2f} %".replace(".", ","), font_size=26, color=AMARILLO)
        sol.next_to(self.mobjects[0], DOWN, buff=0.3)
        self.play(FadeIn(sol))

        # Lista de comprobaciones
        items = [
            ("Factibilidad", "las seis cotas se cumplen"),
            ("Estacionariedad", "derivada cero en el diámetro (variable libre)"),
            ("Multiplicadores", f"λ₁ = {g[0]:.4f} > 0  y  λ₅ = {g[2]:.4f} > 0".replace(".", ",")),
            ("Complementariedad", "solo son positivos en las dos cotas activas"),
            ("Residuo KKT", "menor que 10⁻¹²" if res < 1e-12 else f"{res:.1e}"),
            ("Segundo orden", f"G₂₂ = {modelo.G[1, 1]:.6f} > 0: mínimo local estricto".replace(".", ",")),
        ]
        filas = VGroup()
        for nombre, detalle in items:
            marca = Text("✓", font_size=26, color=VERDE)
            n = Text(nombre, font_size=21, color=BLANCO, weight="BOLD")
            d = Text(detalle, font_size=18, color=GRIS)
            filas.add(VGroup(marca, VGroup(n, d).arrange(DOWN, aligned_edge=LEFT, buff=0.05))
                      .arrange(RIGHT, buff=0.25))
        filas.arrange(DOWN, aligned_edge=LEFT, buff=0.22).to_edge(LEFT, buff=0.5).shift(0.65 * DOWN)
        for fila in filas:
            self.play(FadeIn(fila[1]), run_time=0.5)
            self.play(FadeIn(fila[0], scale=1.6), run_time=0.35)
            self.wait(0.6)

        # Multiplicadores como sensibilidad, en unidades fisicas
        s_ang = 100 * g[0] / 2.5       # puntos de eficiencia por grado
        s_dis = 100 * g[2] / 10.0      # puntos de eficiencia por milimetro
        cab = Text("¿Cuánto mejoraría al relajar cada cota?", font_size=21, color=BLANCO)
        base = np.array([3.0, -2.3, 0.0])
        esc = 1.6
        b1 = Rectangle(width=0.9, height=esc * s_ang, color=AMARILLO, fill_opacity=0.85, stroke_width=0)
        b1.move_to(base + [0, 0, 0], aligned_edge=DOWN)
        b2 = Rectangle(width=0.9, height=esc * s_dis, color=AZUL, fill_opacity=0.85, stroke_width=0)
        b2.move_to(base + [2.2, 0, 0], aligned_edge=DOWN)
        v1 = Text(f"{s_ang:.2f}".replace(".", ","), font_size=26, color=AMARILLO).next_to(b1, UP, buff=0.1)
        v2 = Text(f"{s_dis:.2f}".replace(".", ","), font_size=26, color=AZUL).next_to(b2, UP, buff=0.1)
        e1 = Text("puntos por grado\n(ángulo)", font_size=16, color=BLANCO, line_spacing=0.8).next_to(b1, DOWN, buff=0.1)
        e2 = Text("puntos por mm\n(distancia)", font_size=16, color=BLANCO, line_spacing=0.8).next_to(b2, DOWN, buff=0.1)
        cab.move_to([4.1, 0.9, 0])
        self.play(FadeIn(cab))
        self.play(GrowFromEdge(b1, DOWN), GrowFromEdge(b2, DOWN), FadeIn(e1), FadeIn(e2), run_time=1.5)
        self.play(FadeIn(v1), FadeIn(v2))
        aviso = Text("Vale solo dentro del rango ensayado: no es una recomendación de extrapolar",
                     font_size=16, color=GRIS).to_edge(DOWN, buff=0.12)
        self.play(FadeIn(aviso))
        self.wait(2)
        glob = Text(f"Es el mejor de los {len(kkt)} puntos KKT de la enumeración: óptimo global",
                    font_size=21, color=VERDE).next_to(sol, DOWN, buff=0.2)
        self.play(FadeIn(glob))
        self.wait(3)
