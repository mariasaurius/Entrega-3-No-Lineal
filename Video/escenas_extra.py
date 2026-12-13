"""Escenas añadidas: presentacion, cambios y supuestos, por que SLSQP, tabla.

Render:  manim -ql escenas_extra.py Presentacion   (o Supuestos, PorQueSLSQP, TablaResultados)

Los numeros de TablaResultados se calculan con el codigo entregado.
"""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, Line, MathTex, Scene, Text,
                   VGroup, Write)

from comun import AMARILLO, AZUL, BLANCO, GRIS, ROJO, VERDE, enumeracion, sqp_scipy, titulo_escena

import experimentos  # noqa: E402


class Presentacion(Scene):
    def construct(self):
        t1 = Text("Optimización no lineal de la eficiencia hidráulica\nde una turbina Turgo pico-hidro",
                  font_size=38, color=BLANCO, line_spacing=0.9)
        t2 = Text("a partir de un modelo de superficie de respuesta", font_size=26, color=AZUL)
        t3 = Text("Programación No Lineal · Universidad Nacional de Colombia, sede Medellín · 2026-2",
                  font_size=18, color=GRIS)
        cab = VGroup(t1, t2, t3).arrange(DOWN, buff=0.35)
        self.play(Write(t1), run_time=2.0)
        self.play(FadeIn(t2), FadeIn(t3))
        self.wait(3)
        self.play(cab.animate.scale(0.6).to_edge(UP, buff=0.35))
        pasos = ["Contexto y problema", "Formulación", "Análisis teórico: LICQ, KKT y segundo orden",
                 "Algoritmo: programación cuadrática secuencial", "Implementación en Python",
                 "Resultados y verificación", "Análisis complementario y conclusiones"]
        lista = VGroup(*[VGroup(Text(str(i + 1), font_size=26, color=AMARILLO),
                                Text(p, font_size=24, color=BLANCO)).arrange(RIGHT, buff=0.35)
                         for i, p in enumerate(pasos)])
        lista.arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to([0, -0.9, 0])
        for fila in lista:
            self.play(FadeIn(fila, shift=0.2 * RIGHT), run_time=0.6)
            self.wait(0.6)
        self.wait(2)


class Supuestos(Scene):
    def construct(self):
        self.play(Write(titulo_escena("Qué cambió y qué se supone")), run_time=1.0)
        e1 = Text("Entrega 1", font_size=24, color=GRIS)
        m1 = MathTex(r"\max\ \eta_n(\alpha,\ d_j,\ N_{sod})", font_size=34, color=BLANCO)
        u1 = Text("evaluado en grados y milímetros", font_size=18, color=GRIS)
        g1 = VGroup(e1, m1, u1).arrange(DOWN, buff=0.2).move_to([-3.6, 1.2, 0])
        self.play(FadeIn(g1))
        self.wait(1.5)
        tacha = Line(m1.get_left() + 0.1 * LEFT, m1.get_right() + 0.1 * RIGHT, color=ROJO, stroke_width=5)
        self.play(Create(tacha))
        e3 = Text("Entrega 3", font_size=24, color=VERDE)
        m3 = MathTex(r"\min\ f_n(z)=-\eta_n(z),\quad z\in[-1,1]^3", font_size=34, color=BLANCO)
        u3 = Text("evaluado en variables codificadas", font_size=18, color=VERDE)
        g3 = VGroup(e3, m3, u3).arrange(DOWN, buff=0.2).move_to([-3.6, -1.3, 0])
        self.play(FadeIn(g3))
        igual = Text("Mismas variables, misma función, mismas seis cotas", font_size=18,
                     color=AMARILLO).next_to(g3, DOWN, buff=0.35)
        self.play(FadeIn(igual))
        self.wait(2)

        cab = Text("Supuestos", font_size=26, color=AMARILLO).move_to([3.4, 1.9, 0])
        sup = ["Modelo empírico: solo vale dentro\nde los rangos ensayados",
               "Coeficientes fijos",
               "Diámetro continuo\n(se ensayaron 10, 12 y 14 mm)",
               "Cabeza constante de 10 m"]
        filas = VGroup(*[VGroup(Text("•", font_size=24, color=AMARILLO),
                                Text(s, font_size=20, color=BLANCO, line_spacing=0.8)).arrange(RIGHT, buff=0.2, aligned_edge=UP)
                         for s in sup]).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        filas.next_to(cab, DOWN, buff=0.4).align_to(cab, LEFT).shift(0.9 * LEFT)
        self.play(FadeIn(cab))
        for f in filas:
            self.play(FadeIn(f), run_time=0.6)
            self.wait(1.5)
        self.wait(2)


class PorQueSLSQP(Scene):
    def construct(self):
        self.play(Write(titulo_escena("¿Por qué este método?")), run_time=1.0)

        def columna(titulo, color, items, x):
            cab = Text(titulo, font_size=26, color=color)
            filas = VGroup(*[Text(i, font_size=19, color=BLANCO, line_spacing=0.8) for i in items])
            filas.arrange(DOWN, aligned_edge=LEFT, buff=0.32)
            g = VGroup(cab, filas).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
            return g.move_to([x, 0.7, 0])

        ven = columna("Ventajas", VERDE, ["No necesita convexidad:\ntrabaja con una matriz definida positiva",
                                          "Solo usa la función y su gradiente exacto",
                                          "Trata las cotas en el subproblema:\ntodos los iterados son factibles"], -3.4)
        lim = columna("Limitaciones", ROJO, ["Es un método local:\nel resultado depende del punto inicial",
                                             "«Terminación exitosa» no certifica\nun punto KKT",
                                             "No devuelve los multiplicadores\nde las cotas"], 3.4)
        for col in (ven, lim):
            self.play(FadeIn(col[0]))
            for f in col[1]:
                self.play(FadeIn(f), run_time=0.6)
                self.wait(1.6)
        resp = VGroup(Text("29 puntos iniciales por cada número de boquillas", font_size=20, color=AMARILLO),
                      Text("verificación KKT con código propio", font_size=20, color=AMARILLO),
                      Text("comparación con el método de referencia", font_size=20, color=AMARILLO))
        resp.arrange(RIGHT, buff=0.5).scale_to_fit_width(12.6).to_edge(DOWN, buff=0.6)
        for r in resp:
            self.play(FadeIn(r), run_time=0.6)
            self.wait(1.2)
        self.wait(2)


class TablaResultados(Scene):
    def construct(self):
        self.play(Write(titulo_escena("Resultados de las 58 ejecuciones de SLSQP")), run_time=1.0)
        datos = {}
        for n in (1, 2):
            ref = enumeracion.enumerar_puntos_kkt(n)[0]
            rs = [sqp_scipy.resolver(z0, n) for _, z0 in experimentos.puntos_iniciales()]
            nit = [r["iteraciones"] for r in rs]
            destino = []
            for r in rs:
                d = [np.linalg.norm(r["z"] - p["z"]) for p in ref]
                destino.append(int(np.argmin(d)) if min(d) < 1e-6 else -1)
            datos[n] = {
                "Ejecuciones": str(len(rs)),
                "Terminación exitosa (estado 0)": f"{sum(r['codigo_estado'] == 0 for r in rs)} de {len(rs)}",
                "Iteraciones (media / máximo)": f"{np.mean(nit):.1f} / {max(nit)}".replace(".", ","),
                "Evaluaciones de f por iteración": "1" if all(r["eval_f"] == r["iteraciones"] for r in rs) else "más de 1",
                "Residuo KKT máximo": "< 10⁻¹²" if max(r["residuo_kkt"] for r in rs) < 1e-12 else "≥ 10⁻¹²",
                "Violación máxima de cotas": "0" if max(r["violacion_max_iterados"] for r in rs) == 0 else "> 0",
                "Llegan al óptimo global": str(destino.count(0)),
                "Llegan al otro mínimo local": str(destino.count(1)),
                "Fuera de la lista de referencia": str(destino.count(-1)),
            }
        claves = list(datos[1])
        cab = VGroup(Text("", font_size=22), Text("Una boquilla", font_size=22, color=AZUL),
                     Text("Dos boquillas", font_size=22, color=AMARILLO))
        filas = [cab] + [VGroup(Text(k, font_size=21, color=BLANCO), Text(datos[1][k], font_size=22, color=AZUL),
                                Text(datos[2][k], font_size=22, color=AMARILLO)) for k in claves]
        y0, dy = 2.2, 0.55
        for i, f in enumerate(filas):
            f[0].move_to([-5.9, y0 - i * dy, 0], aligned_edge=LEFT)
            f[1].move_to([1.6, y0 - i * dy, 0])
            f[2].move_to([4.4, y0 - i * dy, 0])
        raya = Line([-6, y0 - 0.3, 0], [5.6, y0 - 0.3, 0], color=GRIS, stroke_width=1.5)
        self.play(FadeIn(cab), Create(raya))
        for f in filas[1:]:
            self.play(FadeIn(f), run_time=0.6)
            self.wait(1.3)
        nota = Text("Tiempo por ejecución: menos de 1 ms en promedio (varía con el equipo)",
                    font_size=17, color=GRIS).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(nota))
        self.wait(3)
