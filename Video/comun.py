"""Elementos comunes de las escenas del video (estilo, datos del modelo).

Los datos salen del codigo entregado (carpeta ../Codigo), para que el video
sea consistente con el informe.
"""
import os
import sys

import numpy as np
from manim import TexTemplate, config

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "Codigo"))
os.environ["PATH"] = (os.path.join(os.environ.get("APPDATA", ""), "TinyTeX", "bin", "windows")
                      + os.pathsep + os.environ["PATH"])

import modelo  # noqa: E402
import enumeracion  # noqa: E402
import sqp_scipy  # noqa: E402

# Estilo: fondo oscuro y paleta corta
FONDO = "#0e1117"
AZUL = "#58c4dd"
AMARILLO = "#ffd866"
VERDE = "#83c167"
ROJO = "#fc6255"
GRIS = "#8b949e"
BLANCO = "#f0f6fc"
config.background_color = FONDO

PLANTILLA = TexTemplate()
PLANTILLA.preamble = r"""\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{amsmath}
\usepackage{amssymb}
"""
config.tex_template = PLANTILLA


def trayectoria(z0, n):
    """Iterados de SLSQP desde z0: arreglo (k, 3), valores de f y residuos KKT."""
    r = sqp_scipy.resolver(np.array(z0, dtype=float), n)
    h = r["historial"]
    return np.array(h["z"]), np.array(h["f"]), np.array(h["residuo_kkt"]), r


def puntos_kkt(n):
    return enumeracion.enumerar_puntos_kkt(n)[0]


def titulo_escena(texto, tam=32):
    """Titulo estandar, arriba de la pantalla."""
    from manim import UP, Text
    return Text(texto, font_size=tam, color=BLANCO).to_edge(UP, buff=0.4)


def gotas(camino_fn, n, color, periodo=1.6, radio=0.045):
    """Grupo de puntos que recorren en bucle camino_fn(s), s en [0, 1) (agua en movimiento)."""
    from manim import Dot, VGroup
    grupo = VGroup(*[Dot(radius=radio, color=color) for _ in range(n)])
    grupo.t = 0.0

    def mover(m, dt):
        m.t += dt
        for i, d in enumerate(m):
            d.move_to(camino_fn(((m.t / periodo) + i / n) % 1.0))
    grupo.add_updater(mover)
    mover(grupo, 0.0)
    return grupo


def rodete(centro, radio, n_alabes=12, color=None):
    """Rodete esquematico: aro, cubo y alabes curvos. Se gira con un updater."""
    import numpy as _np
    from manim import Arc, Circle, VGroup
    color = color or BLANCO
    g = VGroup(Circle(radius=radio * 0.78, color=GRIS, stroke_width=3),
               Circle(radius=radio * 0.22, color=GRIS, stroke_width=3, fill_color=GRIS, fill_opacity=0.5))
    for k in range(n_alabes):
        a = 2 * _np.pi * k / n_alabes
        p = radio * 0.9 * _np.array([_np.cos(a), _np.sin(a), 0.0])
        g.add(Arc(radius=radio * 0.17, start_angle=a + _np.pi / 2, angle=-_np.pi, arc_center=p,
                  color=color, stroke_width=4))
    return g.move_to(centro)


# ---------------------------------------------------------------------------
# Ajuste de tiempos a la narracion.
# Las variables de entorno VIDEO_FP y VIDEO_FW multiplican la duracion de las
# animaciones (play) y de las pausas (wait). Con el valor 1 no cambian nada.
# En cada render se guarda cuanto duran en total las animaciones y las pausas
# en media/tiempos/<Escena>.json; montar.py usa esos datos para calcular los
# factores que hacen coincidir cada escena con su audio.
# ---------------------------------------------------------------------------
def _instalar_ajuste_de_tiempos():
    import json
    from manim import Scene
    from manim.animation.animation import Animation

    fp = float(os.environ.get("VIDEO_FP", "1"))
    fw = float(os.environ.get("VIDEO_FW", "1"))
    play_original, wait_original = Scene.play, Scene.wait

    def anotar(escena, clave, dt):
        t = escena.__dict__.setdefault("_tiempos", {"play": 0.0, "wait": 0.0})
        t[clave] += dt / (fp if clave == "play" else fw)      # en tiempos sin escalar
        carpeta = os.path.join(AQUI, "media", "tiempos")
        os.makedirs(carpeta, exist_ok=True)
        with open(os.path.join(carpeta, type(escena).__name__ + ".json"), "w") as fh:
            json.dump(t, fh)

    def play(self, *args, **kwargs):
        if getattr(self, "_en_espera", False):                 # llamada interna de wait
            return play_original(self, *args, **kwargs)
        if kwargs.get("run_time") is not None:
            kwargs["run_time"] *= fp
        else:
            nuevos = []
            for a in args:
                if not isinstance(a, Animation) and hasattr(a, "build"):
                    a = a.build()                              # mobject.animate...
                if isinstance(a, Animation):
                    a.run_time *= fp
                nuevos.append(a)
            args = nuevos
        t0 = self.renderer.time
        play_original(self, *args, **kwargs)
        anotar(self, "play", self.renderer.time - t0)

    def wait(self, duration=1.0, **kwargs):
        t0 = self.renderer.time
        self._en_espera = True
        try:
            wait_original(self, duration * fw, **kwargs)
        finally:
            self._en_espera = False
        anotar(self, "wait", self.renderer.time - t0)

    Scene.play, Scene.wait = play, wait


_instalar_ajuste_de_tiempos()
