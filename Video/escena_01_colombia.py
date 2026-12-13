"""Escena 1: cobertura de energia electrica en Colombia.

Render de prueba:   manim -ql escena_01_colombia.py ColombiaSinRed
Render final:       manim -qh escena_01_colombia.py ColombiaSinRed

Contorno: Natural Earth 1:50m (dominio publico), en datos/colombia.json.
Cifra: UPME, Indice de Cobertura de Energia Electrica (ICEE) 2024: 93,12 %.
Las 100 casillas representan viviendas; NO indican ubicacion geografica.
"""
import json
import os

import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Create, FadeIn, LaggedStart,
                   Polygon, Scene, Square, Text, ValueTracker, VGroup, Write, always_redraw)

from comun import AMARILLO, AQUI, AZUL, BLANCO, GRIS, ROJO

COBERTURA = 93.12


class ColombiaSinRed(Scene):
    def construct(self):
        datos = json.load(open(os.path.join(AQUI, "datos", "colombia.json"), encoding="utf-8"))
        lat0 = np.radians(4.0)
        partes = VGroup()
        for pol in datos["poligonos"][:1]:   # solo el territorio continental
            pts = [np.array([x * np.cos(lat0), y, 0.0]) for x, y in pol]
            partes.add(Polygon(*pts, color=AZUL, stroke_width=2.5, fill_color=AZUL,
                               fill_opacity=0.0))
        partes.scale_to_fit_height(5.4)
        partes.move_to(np.array([-3.4, -0.35, 0.0]))

        titulo = Text("Acceso a la electricidad en Colombia", font_size=34, color=BLANCO)
        titulo.to_edge(UP, buff=0.4)
        self.play(Write(titulo), run_time=1.2)
        self.play(Create(partes), run_time=3.0)
        self.play(partes.animate.set_fill(AZUL, opacity=0.18), run_time=0.8)

        # 100 viviendas: 93 con servicio, 7 sin servicio (redondeo de 93,12 %)
        casillas = VGroup(*[Square(0.27, stroke_width=1, color=GRIS, fill_color=GRIS,
                                   fill_opacity=0.25) for _ in range(100)])
        casillas.arrange_in_grid(10, 10, buff=0.07).to_edge(RIGHT, buff=1.3).shift(0.55 * UP)
        rot = Text("De cada 100 viviendas", font_size=24, color=BLANCO).next_to(casillas, UP, buff=0.25)
        self.play(FadeIn(rot), LaggedStart(*[FadeIn(c) for c in casillas], lag_ratio=0.01),
                  run_time=1.5)

        sin = [99, 98, 97, 96, 95, 94, 93]          # ultima fila, a la derecha
        con = [c for i, c in enumerate(casillas) if i not in sin]
        self.play(LaggedStart(*[c.animate.set_fill(AMARILLO, opacity=0.95).set_stroke(AMARILLO)
                                for c in con], lag_ratio=0.02), run_time=3.0)
        self.play(*[casillas[i].animate.set_fill(ROJO, opacity=0.55).set_stroke(ROJO)
                    for i in sin], run_time=0.8)

        v = ValueTracker(0.0)
        num = always_redraw(lambda: Text(f"{v.get_value():.2f}".replace(".", ",") + " %",
                                         font_size=56, color=AMARILLO)
                            .next_to(casillas, DOWN, buff=0.35))
        self.add(num)
        self.play(v.animate.set_value(COBERTURA), run_time=2.0)
        leyenda = Text("tienen energía eléctrica; cerca de 7 no", font_size=22, color=BLANCO)
        leyenda.next_to(num, DOWN, buff=0.15)
        self.play(FadeIn(leyenda))

        fuente = Text("Fuente: UPME, Índice de Cobertura de Energía Eléctrica (ICEE) 2024. "
                      "Mapa: Natural Earth.", font_size=15, color=GRIS).to_edge(DOWN, buff=0.2)
        self.play(FadeIn(fuente))
        self.wait(3)
