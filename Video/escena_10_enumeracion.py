"""Escena 10: enumeracion de los 27 conjuntos activos.

Render:  manim -ql escena_10_enumeracion.py Enumeracion

El resultado de cada combinacion sale de enumeracion.py (carpeta Codigo).
"""
from manim import (DOWN, LEFT, RIGHT, UP, FadeIn, LaggedStart, MathTex, Scene, Square, Star,
                   Text, VGroup, Write)

from comun import AMARILLO, AZUL, BLANCO, GRIS, ROJO, VERDE, enumeracion, titulo_escena

N = 2
SIMB = {-1: "inf", 0: "libre", 1: "sup"}
COLOR = {"descartado: no factible": GRIS, "descartado: multiplicador negativo": ROJO,
         "descartado: repetido en otro patron": GRIS, "punto KKT": VERDE}


class Enumeracion(Scene):
    def construct(self):
        self.play(Write(titulo_escena("Método de referencia: los 27 conjuntos activos")), run_time=1.2)
        puntos, registro = enumeracion.enumerar_puntos_kkt(N)
        estado = {tuple(pat): est for pat, _, est in registro}

        regla = Text("Cada variable: en su cota inferior, libre o en su cota superior   (3 × 3 × 3 = 27)",
                     font_size=20, color=BLANCO).next_to(self.mobjects[0], DOWN, buff=0.25)
        self.play(FadeIn(regla))

        # Tres bloques de 3 x 3, uno por estado de la distancia (z3)
        celdas, bloques = {}, VGroup()
        for k3 in (-1, 0, 1):
            bloque = VGroup()
            for k2 in (1, 0, -1):            # fila: diametro (arriba = superior)
                for k1 in (-1, 0, 1):        # columna: angulo
                    c = Square(0.62, color=GRIS, stroke_width=1.5, fill_color=GRIS, fill_opacity=0.08)
                    celdas[(k1, k2, k3)] = c
                    bloque.add(c)
            bloque.arrange_in_grid(3, 3, buff=0.06)
            rot = Text(f"distancia: {SIMB[k3]}", font_size=18, color=BLANCO).next_to(bloque, UP, buff=0.12)
            bloques.add(VGroup(bloque, rot))
        bloques.arrange(RIGHT, buff=0.55).move_to([-2.3, -0.5, 0])
        b0 = bloques[0][0]
        ejx = Text("ángulo: inf, libre, sup  →", font_size=15, color=GRIS).next_to(b0, DOWN, buff=0.1)
        ejy = Text("diámetro  →", font_size=15, color=GRIS).rotate(1.5708).next_to(b0, LEFT, buff=0.1)
        self.play(FadeIn(bloques), FadeIn(ejx), FadeIn(ejy), run_time=1.5)

        # Contadores
        nombres = [("no factible", GRIS, "descartado: no factible"),
                   ("multiplicador negativo", ROJO, "descartado: multiplicador negativo"),
                   ("punto KKT", VERDE, "punto KKT")]
        cuenta = {clave: 0 for _, _, clave in nombres}
        filas = VGroup()
        for nom, col, clave in nombres:
            filas.add(VGroup(Square(0.25, color=col, fill_color=col, fill_opacity=0.8, stroke_width=0),
                             Text(nom, font_size=20, color=BLANCO),
                             Text("0", font_size=24, color=col)).arrange(RIGHT, buff=0.2))
        filas.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([4.5, 0.2, 0])
        paso = Text("En cada una: resolver el sistema lineal KKT\ny aplicar los dos filtros",
                    font_size=17, color=GRIS, line_spacing=0.8).next_to(filas, UP, buff=0.4)
        self.play(FadeIn(filas), FadeIn(paso))

        indice = {clave: i for i, (_, _, clave) in enumerate(nombres)}
        for pat, _, est in registro:
            c = celdas[tuple(pat)]
            col = COLOR[est]
            clave = est if est in cuenta else "descartado: no factible"
            cuenta[clave] += 1
            i = indice[clave]
            nuevo = Text(str(cuenta[clave]), font_size=24, color=nombres[i][1]).move_to(filas[i][2])
            self.play(c.animate.set_fill(col, opacity=0.9 if est == "punto KKT" else 0.45)
                      .set_stroke(col), filas[i][2].animate.become(nuevo), run_time=0.28)
        self.wait(1)

        # Los tres puntos KKT; el mejor es el optimo global
        lista = VGroup()
        for i, pk in enumerate(puntos):
            x = pk["x"]
            txt = (f"({x[0]:.2f}°, {x[1]:.2f} mm, {x[2]:.0f} mm):  {100 * pk['eta']:.2f} %"
                   .replace(".", ","))
            lista.add(Text(txt, font_size=20, color=AMARILLO if i == 0 else BLANCO))
        lista.arrange(DOWN, aligned_edge=LEFT, buff=0.18).to_edge(DOWN, buff=0.45).shift(0.6 * LEFT)
        self.play(LaggedStart(*[FadeIn(l) for l in lista], lag_ratio=0.4), run_time=1.5)
        est = Star(5, outer_radius=0.16, color=AMARILLO, fill_opacity=1).next_to(lista[0], LEFT, buff=0.2)
        fin = Text("óptimo global certificado", font_size=20, color=AMARILLO).next_to(lista[0], RIGHT, buff=0.3)
        mejor = celdas[tuple(puntos[0]["patron"])]
        self.play(FadeIn(est), FadeIn(fin), mejor.animate.set_fill(AMARILLO, opacity=1).set_stroke(AMARILLO))
        self.wait(3)
