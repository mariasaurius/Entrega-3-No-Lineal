"""Escena 11: el codigo (archivos y llamada a SciPy).

Render:  manim -ql escena_11_codigo.py Codigo

La llamada que se muestra es la de sqp_scipy.py, sin los comentarios.
"""
from manim import (DOWN, LEFT, RIGHT, UP, FadeIn, FadeOut, LaggedStart, Scene, SurroundingRectangle,
                   Text, Transform, VGroup, Write, Create)

from comun import AMARILLO, AZUL, BLANCO, GRIS, VERDE, titulo_escena

MONO = "Consolas"


class Codigo(Scene):
    def construct(self):
        tit = titulo_escena("Implementación en Python")
        self.play(Write(tit), run_time=1.0)

        # ---------- Archivos ----------
        archivos = [("modelo.py", "coeficientes, función, gradiente exacto y verificación KKT"),
                    ("enumeracion.py", "método de referencia: los 27 conjuntos activos"),
                    ("sqp_scipy.py", "algoritmo principal: SLSQP de SciPy"),
                    ("experimentos.py", "ejecuta todo y genera tablas y figuras")]
        filas = VGroup(*[VGroup(Text(a, font=MONO, font_size=24, color=AMARILLO),
                                Text(b, font_size=20, color=BLANCO)).arrange(RIGHT, buff=0.5)
                         for a, b in archivos])
        filas.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([0, 0.2, 0])
        for f in filas:
            f[1].align_to(filas[3][1], LEFT)
        self.play(LaggedStart(*[FadeIn(f) for f in filas], lag_ratio=0.5), run_time=3.5)
        cmd = Text("python experimentos.py", font=MONO, font_size=24, color=VERDE)
        cmd_n = Text("un solo comando reproduce todos los resultados del informe", font_size=18, color=GRIS)
        VGroup(cmd, cmd_n).arrange(DOWN, buff=0.15).next_to(filas, DOWN, buff=0.7)
        self.play(FadeIn(cmd), FadeIn(cmd_n))
        self.wait(3)
        self.play(FadeOut(filas), FadeOut(cmd), FadeOut(cmd_n))

        # ---------- Llamada a SciPy ----------
        lineas = ["res = minimize(",
                  "    fun=modelo.f,",
                  "    x0=z0,",
                  "    args=(n,),",
                  "    jac=modelo.grad_f,",
                  '    method="SLSQP",',
                  "    bounds=list(zip(modelo.COTA_INF, modelo.COTA_SUP)),",
                  '    options={"ftol": 1e-12, "maxiter": 100},',
                  "    callback=lambda zk: trayectoria.append(zk),",
                  ")"]
        cod = VGroup(*[Text(l, font=MONO, font_size=21, color=BLANCO) for l in lineas])
        cod.arrange(DOWN, aligned_edge=LEFT, buff=0.17)
        for l, t in zip(lineas, cod):                      # conservar la sangria
            t.shift(0.5 * RIGHT * (len(l) - len(l.lstrip())) / 4)
        cod.to_edge(LEFT, buff=0.6).shift(0.3 * DOWN)
        origen = Text("sqp_scipy.py", font=MONO, font_size=18, color=GRIS).next_to(cod, UP, buff=0.25).align_to(cod, LEFT)
        self.play(FadeIn(origen), FadeIn(cod), run_time=1.2)
        self.wait(1)

        notas = [(1, "función objetivo: el negativo de la eficiencia"),
                 (4, "gradiente exacto, no diferencias finitas"),
                 (5, "el método: SQP con la implementación SLSQP"),
                 (6, "las seis cotas: cada variable entre −1 y 1"),
                 (7, "tolerancia mucho más estricta que la de defecto (10⁻⁶)"),
                 (8, "guarda cada iterado, para las gráficas")]
        marco, nota = None, None
        for i, texto in notas:
            nuevo = SurroundingRectangle(cod[i], color=AMARILLO, buff=0.07, stroke_width=2)
            n_nueva = Text(texto, font_size=20, color=AMARILLO).to_edge(DOWN, buff=1.0)
            if marco is None:
                marco, nota = nuevo, n_nueva
                self.play(Create(marco), FadeIn(nota))
            else:
                self.play(Transform(marco, nuevo), Transform(nota, n_nueva), run_time=0.7)
            self.wait(2.2)
        propio = Text("SciPy no devuelve los multiplicadores de las cotas:\n"
                      "multiplicadores y residuo KKT se calculan con código propio",
                      font_size=20, color=AZUL, line_spacing=0.8).to_edge(DOWN, buff=0.25)
        self.play(FadeOut(marco), FadeOut(nota), FadeIn(propio))
        self.wait(4)
