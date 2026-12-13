"""Escena 14: analisis complementario (tolerancia, diametros, autores).

Render:  manim -ql escena_14_complementario.py Complementario

Todos los valores se calculan con el codigo entregado (carpeta Codigo).
"""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Axes, Create, Dot, FadeIn, FadeOut, GrowFromEdge,
                   LaggedStart, Rectangle, Scene, Square, Star, Text, VGroup, Write)

from comun import (AMARILLO, AZUL, BLANCO, GRIS, ROJO, VERDE, modelo, puntos_kkt, sqp_scipy,
                   titulo_escena)

import experimentos  # noqa: E402  (comun agrega la carpeta Codigo a la ruta)


class Complementario(Scene):
    def construct(self):
        tit = titulo_escena("Análisis complementario")
        self.play(Write(tit), run_time=1.0)

        # ---------- 1. Tolerancia por defecto ----------
        es_kkt = []
        for n in (1, 2):
            for _, z0 in experimentos.puntos_iniciales():
                es_kkt.append(sqp_scipy.resolver(z0, n, {"ftol": 1e-6})["es_kkt"])
        malos = [i for i, ok in enumerate(es_kkt) if not ok]
        sub1 = Text("1. Con la tolerancia por defecto de SciPy (ftol = 10⁻⁶)", font_size=24, color=AMARILLO)
        sub1.next_to(tit, DOWN, buff=0.3)
        cuadros = VGroup(*[Square(0.42, color=VERDE, fill_color=VERDE, fill_opacity=0.7, stroke_width=1)
                           for _ in es_kkt]).arrange_in_grid(4, 15, buff=0.08).move_to([0, 0.2, 0])
        t1 = Text(f"{len(es_kkt)} ejecuciones: todas reportan terminación exitosa", font_size=22, color=BLANCO)
        t1.next_to(cuadros, DOWN, buff=0.35)
        self.play(FadeIn(sub1), LaggedStart(*[FadeIn(c) for c in cuadros], lag_ratio=0.02), run_time=2.0)
        self.play(FadeIn(t1))
        self.wait(1.5)
        t2 = Text(f"pero {len(malos)} puntos finales no cumplen las condiciones KKT",
                  font_size=22, color=ROJO).next_to(t1, DOWN, buff=0.2)
        self.play(*[cuadros[i].animate.set_fill(ROJO, opacity=0.9).set_stroke(ROJO) for i in malos],
                  FadeIn(t2), run_time=1.2)
        t3 = Text("El estado de terminación no reemplaza la verificación",
                  font_size=20, color=GRIS).next_to(t2, DOWN, buff=0.25)
        self.play(FadeIn(t3))
        self.wait(3)
        self.play(*[FadeOut(m) for m in (sub1, cuadros, t1, t2, t3)])

        # ---------- 2. Diametros disponibles ----------
        opt = puntos_kkt(2)[0]

        def eta_dj(dj):
            return 100 * modelo.eta(np.array([-1.0, (dj - 12.0) / 2.0, -1.0]), 2)

        sub2 = Text("2. ¿Importa el diámetro exacto?  (dos boquillas, 90° y 40 mm)",
                    font_size=24, color=AMARILLO).next_to(tit, DOWN, buff=0.3)
        ejes = Axes(x_range=[10, 14, 1], y_range=[70.8, 72.2, 0.4], x_length=7.0, y_length=3.3,
                    axis_config={"color": GRIS, "font_size": 22}, tips=False).move_to([-0.6, -0.7, 0])
        ejes.x_axis.add_numbers(font_size=22)
        ejes.y_axis.add_numbers(font_size=20, num_decimal_places=1)
        ex = Text("diámetro de la boquilla [mm]", font_size=18, color=GRIS).next_to(ejes, DOWN, buff=0.2)
        ey = Text("eficiencia [%]", font_size=18, color=GRIS).rotate(np.pi / 2).next_to(ejes, LEFT, buff=0.2)
        curva = ejes.plot(eta_dj, x_range=[10, 14], color=AZUL, stroke_width=4)
        self.play(FadeIn(sub2), Create(ejes), FadeIn(ex), FadeIn(ey))
        self.play(Create(curva), run_time=1.5)
        dj_opt = opt["x"][1]
        est = Star(5, outer_radius=0.15, color=AMARILLO, fill_opacity=1).move_to(ejes.c2p(dj_opt, eta_dj(dj_opt)))
        t_est = Text(f"óptimo: {dj_opt:.2f} mm".replace(".", ","), font_size=18, color=AMARILLO).next_to(est, UP, buff=0.12)
        self.play(FadeIn(est), FadeIn(t_est))
        for dj in (10.0, 12.0, 14.0):
            d = Dot(ejes.c2p(dj, eta_dj(dj)), color=BLANCO, radius=0.08)
            perd = eta_dj(dj_opt) - eta_dj(dj)
            t = Text(f"{dj:.0f} mm: −{perd:.2f}".replace(".", ","), font_size=18, color=BLANCO)
            t.next_to(d, {10.0: DOWN + RIGHT, 12.0: DOWN, 14.0: LEFT}[dj], buff=0.12)
            self.play(FadeIn(d), FadeIn(t), run_time=0.7)
        t4 = Text("Con la boquilla de 10 mm se pierden solo 0,03 puntos",
                  font_size=20, color=VERDE).to_edge(DOWN, buff=0.15)
        self.play(FadeIn(t4))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects if m is not tit])

        # ---------- 3. Comparacion con los autores ----------
        z_aut = modelo.a_codificadas(np.array([95.0, 14.0, 40.0]))
        e_aut, e_opt = 100 * modelo.eta(z_aut, 2), 100 * opt["eta"]
        sub3 = Text("3. Comparación con la configuración de los autores (dos boquillas)",
                    font_size=24, color=AMARILLO).next_to(tit, DOWN, buff=0.3)
        base, esc, piso = -2.6, 0.25, 60.0
        b1 = Rectangle(width=1.5, height=esc * (e_aut - piso), color=GRIS, fill_color=GRIS, fill_opacity=0.8,
                       stroke_width=0).move_to([-2.2, base, 0], aligned_edge=DOWN)
        b2 = Rectangle(width=1.5, height=esc * (e_opt - piso), color=VERDE, fill_color=VERDE, fill_opacity=0.85,
                       stroke_width=0).move_to([1.4, base, 0], aligned_edge=DOWN)
        v1 = Text(f"{e_aut:.2f} %".replace(".", ","), font_size=28, color=BLANCO).next_to(b1, UP, buff=0.1)
        v2 = Text(f"{e_opt:.2f} %".replace(".", ","), font_size=28, color=VERDE).next_to(b2, UP, buff=0.1)
        n1 = Text("Autores\n95°, 14 mm, 40 mm\nno es punto KKT", font_size=17, color=BLANCO, line_spacing=0.8)
        n2 = Text("Este trabajo\n90°, 10,67 mm, 40 mm\nóptimo global", font_size=17, color=VERDE, line_spacing=0.8)
        n1.next_to(b1, LEFT, buff=0.25)
        n2.next_to(b2, RIGHT, buff=0.25)
        self.play(FadeIn(sub3))
        self.play(GrowFromEdge(b1, DOWN), FadeIn(n1), run_time=1.0)
        self.play(FadeIn(v1))
        self.play(GrowFromEdge(b2, DOWN), FadeIn(n2), run_time=1.0)
        self.play(FadeIn(v2))
        dif = Text(f"+{e_opt - e_aut:.2f} puntos, con el mismo modelo".replace(".", ","),
                   font_size=24, color=AMARILLO).move_to([-0.4, 1.55, 0])
        nota = Text("Las barras empiezan en 60 %. Los autores usaron otro procedimiento "
                    "(función de deseabilidad).", font_size=15, color=GRIS).to_edge(DOWN, buff=0.12)
        self.play(FadeIn(dif), FadeIn(nota))
        self.wait(4)
