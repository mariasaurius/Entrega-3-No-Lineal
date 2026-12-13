"""Escena 7: la funcion objetivo no es convexa.

Render:  manim -ql escena_07_no_convexa.py NoConvexa

Superficie: eficiencia con dos boquillas sobre la cara Nsod = 40 mm (z3 = -1).
La altura esta reescalada para que la forma se vea.
"""
import numpy as np
from manim import (DEGREES, DOWN, LEFT, RIGHT, UP, UL, UR, Dot3D, FadeIn, FadeOut, IN, MathTex, Surface,
                   Text, ThreeDAxes, ThreeDScene, VGroup, Write)

from comun import AMARILLO, AZUL, BLANCO, GRIS, ROJO, VERDE, modelo, puntos_kkt

N = 2
ETA0, ESC = 0.655, 45.0     # altura dibujada = (eta - ETA0) * ESC


def altura(z1, z2):
    return (modelo.eta(np.array([z1, z2, -1.0]), N) - ETA0) * ESC


class NoConvexa(ThreeDScene):
    def construct(self):
        tit = Text("La función objetivo no es convexa", font_size=32, color=BLANCO).to_edge(UP, buff=0.35)
        G = modelo.G
        vals = np.linalg.eigvalsh(G)
        mat = MathTex(r"G=\begin{pmatrix}" + r"\\".join(
            "&".join(f"{v:.6f}" for v in fila) for fila in G) + r"\end{pmatrix}",
            font_size=26, color=BLANCO)
        eig = VGroup(Text("valores propios:", font_size=20, color=GRIS),
                     MathTex(f"{vals[0]:.6f}", font_size=28, color=ROJO),
                     MathTex(f"{vals[1]:.6f}", font_size=28, color=ROJO),
                     MathTex(f"+{vals[2]:.6f}", font_size=28, color=VERDE)).arrange(DOWN, buff=0.12)
        izq = VGroup(mat, eig, Text("signos distintos:\nG es indefinida", font_size=22, color=AMARILLO,
                                    line_spacing=0.8)).arrange(DOWN, buff=0.35)
        izq.move_to([0, -0.4, 0])
        self.add_fixed_in_frame_mobjects(tit, izq)
        self.remove(izq)
        self.play(Write(tit), run_time=1.0)
        self.play(Write(mat), run_time=1.5)
        self.play(FadeIn(eig), run_time=1.0)
        self.play(FadeIn(izq[2]))
        self.wait(2.5)
        resumen = Text("Valores propios de G: dos negativos y uno positivo",
                       font_size=20, color=AMARILLO).next_to(tit, DOWN, buff=0.15)
        self.add_fixed_in_frame_mobjects(resumen)
        self.remove(resumen)
        self.play(FadeOut(izq), FadeIn(resumen))

        ejes = ThreeDAxes(x_range=[-1, 1, 1], y_range=[-1, 1, 1], z_range=[0, 3, 1],
                          x_length=3.6, y_length=3.6, z_length=2.8,
                          axis_config={"color": GRIS, "include_tip": False})
        sup = Surface(lambda u, v: ejes.c2p(u, v, altura(u, v)), u_range=[-1, 1], v_range=[-1, 1],
                      resolution=(22, 22), fill_opacity=0.85, stroke_width=0.4, stroke_color=BLANCO)
        sup.set_fill_by_value(axes=ejes, colorscale=[("#440154", 0.2), ("#31688e", 1.0),
                                                     ("#35b779", 1.9), ("#fde725", 2.9)], axis=2)
        grupo = VGroup(ejes, sup).shift(1.3 * IN)
        self.set_camera_orientation(phi=64 * DEGREES, theta=-50 * DEGREES, zoom=1.15)
        self.play(FadeIn(ejes), run_time=0.8)
        self.play(FadeIn(sup), run_time=2.0)

        puntos = VGroup()
        for i, pk in enumerate(puntos_kkt(N)):
            z = pk["z"]
            puntos.add(Dot3D(ejes.c2p(z[0], z[1], altura(z[0], z[1]) + 0.06), radius=0.09,
                             color=AMARILLO if i == 0 else BLANCO))
        self.begin_ambient_camera_rotation(rate=0.22)
        self.wait(4)
        self.play(FadeIn(puntos))
        nota = Text("Sube hacia los bordes: hay más de un óptimo local (puntos KKT marcados)",
                    font_size=18, color=GRIS).to_edge(DOWN, buff=0.2)
        self.add_fixed_in_frame_mobjects(nota)
        self.play(FadeIn(nota))
        self.wait(6)
        self.stop_ambient_camera_rotation()
