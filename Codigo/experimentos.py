"""
experimentos.py
===============
Genera TODOS los resultados del informe: tablas (CSV), figuras (PNG y PDF) y
un resumen en texto. Uso:

    python experimentos.py

Los archivos quedan en la carpeta `resultados/`. No usa datos externos: los
unicos datos de entrada son los coeficientes del articulo, en modelo.py.

Contenido
---------
  1. Verificacion del modelo (forma matricial, gradiente, punto de los autores).
  2. Metodo de referencia: enumeracion de los 27 conjuntos activos.
  3. Algoritmo principal: SLSQP de SciPy desde 29 puntos iniciales (centro,
     8 vertices y 20 aleatorios), para n = 1 y n = 2.
  4. Criterio de exito: cada ejecucion termina en un punto de la lista de
     referencia y la mejor coincide con el optimo global.
  5. Figuras de la evolucion del algoritmo.
  6. Analisis complementario: decisiones de configuracion, comparacion con
     los autores, diametros disponibles (10, 12 y 14 mm) y sensibilidad.
"""
import csv
import itertools
import os
import sys

import matplotlib
matplotlib.use("Agg")  # figuras a archivo, sin abrir ventanas
import matplotlib.pyplot as plt
import numpy as np
import scipy

import modelo
from enumeracion import determinantes_GFF, enumerar_puntos_kkt
from sqp_scipy import OPCIONES_SLSQP, TOL_KKT, resolver

SEMILLA = 2026          # semilla de los puntos iniciales aleatorios
N_ALEATORIOS = 20
TOL_COINCIDE = 1e-6     # distancia para decir que dos puntos son el mismo
DIR_SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")


# ---------------------------------------------------------------------------
# Utilidades de salida
# ---------------------------------------------------------------------------
class Informe:
    """Imprime en pantalla y guarda lo mismo en resultados/resumen.txt."""

    def __init__(self, ruta):
        self.archivo = open(ruta, "w", encoding="utf-8")

    def __call__(self, texto=""):
        print(texto)
        self.archivo.write(texto + "\n")

    def titulo(self, texto):
        self("")
        self("=" * 78)
        self(texto)
        self("=" * 78)

    def cerrar(self):
        self.archivo.close()


def guardar_csv(nombre, encabezado, filas):
    """Escribe una tabla en resultados/ en formato CSV."""
    ruta = os.path.join(DIR_SALIDA, nombre)
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(encabezado)
        w.writerows(filas)


def fmt(v, dec=4):
    """Vector -> texto corto."""
    return "(" + ", ".join(f"{x:.{dec}f}" for x in v) + ")"


def puntos_iniciales():
    """Centro, 8 vertices y 20 puntos uniformes en el cubo (semilla fija).

    El metodo es local y el problema no es convexo, asi que el punto final
    depende del inicial. El centro es el punto neutro del diseno; los vertices
    son las configuraciones extremas y cubren las ocho esquinas de la region;
    los aleatorios exploran el interior sin sesgo.
    """
    rng = np.random.default_rng(SEMILLA)
    puntos = [("centro", np.zeros(3))]
    for i, v in enumerate(itertools.product((-1.0, 1.0), repeat=3), start=1):
        puntos.append((f"vertice {i}", np.array(v)))
    for i in range(1, N_ALEATORIOS + 1):
        puntos.append((f"aleatorio {i}", rng.uniform(-1.0, 1.0, size=3)))
    return puntos


def indice_referencia(z, referencia):
    """Indice del punto KKT de referencia que coincide con z (o -1)."""
    for i, p in enumerate(referencia):
        if np.max(np.abs(z - p["z"])) <= TOL_COINCIDE:
            return i
    return -1


# ---------------------------------------------------------------------------
# 1. Verificacion del modelo
# ---------------------------------------------------------------------------
def verificar_modelo(out):
    """Comprueba el modelo: Hessiana, forma matricial, gradiente y punto de los autores."""
    out.titulo("1. VERIFICACION DEL MODELO")
    out("Hessiana G de f (constante, igual para n = 1 y n = 2):")
    for fila in modelo.G:
        out("   " + "  ".join(f"{v: .6f}" for v in fila))
    vp = np.linalg.eigvalsh(modelo.G)
    out(f"Valores propios de G: {fmt(vp, 6)}  -> indefinida (signos mixtos)")

    rng = np.random.default_rng(0)
    err_eta = max(abs(modelo.eta(z, n) - modelo.eta_termino_a_termino(z, n))
                  for n in (1, 2) for z in rng.uniform(-1, 1, (50, 3)))
    out(f"Forma matricial vs polinomio termino a termino (100 puntos): "
        f"error maximo = {err_eta:.2e}")
    err = max(modelo.verificar_gradiente(rng.uniform(-1, 1, 3), n)
              for n in (1, 2) for _ in range(50))
    out(f"Gradiente exacto vs diferencias finitas (100 puntos): error maximo = {err:.2e}")

    z_aut = modelo.a_codificadas([95.0, 14.0, 40.0])
    out(f"Punto de los autores (95, 14, 40) -> z = {fmt(z_aut, 1)}; "
        f"eta_2 = {100 * modelo.eta(z_aut, 2):.2f} %  (articulo: 66.19 %)")

    out("Determinantes de las submatrices G_FF (todos distintos de cero):")
    for F, d in determinantes_GFF().items():
        out(f"   F = {tuple(j + 1 for j in F)}: {d: .4e}")


# ---------------------------------------------------------------------------
# 2. Enumeracion de referencia
# ---------------------------------------------------------------------------
def ejecutar_enumeracion(out):
    """Enumera los puntos KKT para n = 1 y n = 2 y guarda las tablas de referencia."""
    out.titulo("2. METODO DE REFERENCIA: ENUMERACION DE 27 CONJUNTOS ACTIVOS")
    referencia, filas_kkt, filas_27 = {}, [], []
    for n in (1, 2):
        puntos, registro = enumerar_puntos_kkt(n)
        referencia[n] = puntos
        conteo = {}
        for patron, z, motivo in registro:
            conteo[motivo] = conteo.get(motivo, 0) + 1
            filas_27.append([n, *patron, *np.round(z, 6), motivo])
        out(f"\nn = {n}: {len(puntos)} puntos KKT entre 27 combinaciones")
        for motivo, cuantos in conteo.items():
            out(f"   {cuantos:2d}  {motivo}")
        for i, p in enumerate(puntos):
            lam = p["lam_inf"] + p["lam_sup"]
            marca = "  <-- OPTIMO GLOBAL" if i == 0 else ""
            out(f"   KKT{i + 1}: z = {fmt(p['z'])}  x = {fmt(p['x'], 2)}  "
                f"eta = {100 * p['eta']:.4f} %{marca}")
            out(f"         f = {p['f']:.6f}  multiplicadores = {fmt(lam, 5)}  "
                f"residuo KKT = {p['residuo_kkt']:.1e}")
            out(f"         {p['clase']}; valores propios de G_FF = "
                f"{fmt(p['valores_propios_GFF'], 6)}")
            filas_kkt.append([n, f"KKT{i + 1}", *np.round(p["z"], 6), *np.round(p["x"], 4),
                              round(p["f"], 8), round(100 * p["eta"], 4),
                              *np.round(p["lam_inf"], 6), *np.round(p["lam_sup"], 6),
                              p["clase"], i == 0])
    guardar_csv("puntos_kkt_referencia.csv",
                ["n", "punto", "z1", "z2", "z3", "alfa", "dj", "Nsod", "f", "eta_%",
                 "lam_inf1", "lam_inf2", "lam_inf3", "lam_sup1", "lam_sup2", "lam_sup3",
                 "clase", "optimo_global"], filas_kkt)
    guardar_csv("enumeracion_27_combinaciones.csv",
                ["n", "estado_z1", "estado_z2", "estado_z3", "z1", "z2", "z3", "resultado"],
                filas_27)
    return referencia


# ---------------------------------------------------------------------------
# 3. Algoritmo principal: SLSQP desde varios puntos iniciales
# ---------------------------------------------------------------------------
def ejecutar_slsqp(out, referencia):
    """Ejecuta SLSQP desde todos los puntos iniciales y guarda una fila por ejecucion."""
    out.titulo("3. ALGORITMO PRINCIPAL: SQP CON LA IMPLEMENTACION SLSQP DE SCIPY")
    resultados, filas = {}, []
    for n in (1, 2):
        resultados[n] = []
        for etiqueta, z0 in puntos_iniciales():
            r = resolver(z0, n)
            r["etiqueta"] = etiqueta
            r["ref"] = indice_referencia(r["z"], referencia[n])
            resultados[n].append(r)
            lam = r["lam_inf"] + r["lam_sup"]
            filas.append([n, etiqueta, *np.round(z0, 4), *np.round(r["z"], 6),
                          *np.round(r["x"], 4), round(r["f"], 8), round(100 * r["eta"], 4),
                          r["estado"], r["iteraciones"], r["eval_f"], r["eval_grad"],
                          f"{1e3 * r['tiempo_s']:.3f}", f"{r['residuo_kkt']:.2e}",
                          f"{r['violacion']:.1e}", *np.round(lam, 6),
                          f"KKT{r['ref'] + 1}" if r["ref"] >= 0 else "ninguno", r["clase"]])
    guardar_csv("slsqp_ejecuciones.csv",
                ["n", "inicio", "z0_1", "z0_2", "z0_3", "z1", "z2", "z3", "alfa", "dj", "Nsod",
                 "f", "eta_%", "estado", "iteraciones", "eval_f", "eval_grad", "tiempo_ms",
                 "residuo_kkt", "violacion", "lam_z1", "lam_z2", "lam_z3", "punto_referencia",
                 "clase"], filas)

    for n in (1, 2):
        rs = resultados[n]
        out(f"\nSLSQP, n = {n}: {len(rs)} ejecuciones")
        out(f"   terminacion exitosa (estado 0 de SciPy): {sum(r['convergio'] for r in rs)} de {len(rs)}")
        it = [r["iteraciones"] for r in rs]
        out(f"   iteraciones: min {min(it)}, media {np.mean(it):.2f}, max {max(it)}")
        out(f"   evaluaciones de f: media {np.mean([r['eval_f'] for r in rs]):.2f}; "
            f"de grad f: media {np.mean([r['eval_grad'] for r in rs]):.2f}")
        out(f"   tiempo por ejecucion: media {1e3 * np.mean([r['tiempo_s'] for r in rs]):.3f} ms")
        out(f"   ejecuciones con una sola evaluacion de f por iteracion (nfev = nit, es "
            f"decir, paso completo alfa = 1 aceptado siempre): "
            f"{sum(r['historial_exacto'] for r in rs)} de {len(rs)}")
        out(f"   residuo KKT maximo: {max(r['residuo_kkt'] for r in rs):.2e} "
            f"(tolerancia {TOL_KKT:g})")
        out(f"   violacion maxima de cotas: {max(r['violacion'] for r in rs):.1e} en el punto "
            f"final, {max(r['violacion_max_iterados'] for r in rs):.1e} en todos los iterados")
        for i, p in enumerate(referencia[n]):
            cuantos = sum(r["ref"] == i for r in rs)
            out(f"   terminan en KKT{i + 1} {fmt(p['z'])}: {cuantos}")
        out(f"   terminan fuera de la lista de referencia: {sum(r['ref'] < 0 for r in rs)}")
        mejor = min(rs, key=lambda r: r["f"])
        lam = mejor["lam_inf"] + mejor["lam_sup"]
        out(f"   mejor: z = {fmt(mejor['z'], 6)}, x = {fmt(mejor['x'], 3)}, "
            f"eta = {100 * mejor['eta']:.4f} %  (desde {mejor['etiqueta']})")
        out(f"          multiplicadores = {fmt(lam, 5)}; {mejor['clase']}")
    return resultados


def criterio_exito(out, res, referencia):
    """Evalua el criterio de exito y reporta la solucion del problema."""
    out.titulo("4. CRITERIO DE EXITO")
    for n in (1, 2):
        rs = res[n]
        todas = all(r["ref"] >= 0 and r["es_kkt"] for r in rs)
        mejor = min(rs, key=lambda r: r["f"])
        out(f"n = {n}: todas las ejecuciones terminan en un punto KKT de la lista de referencia: "
            f"{'SI' if todas else 'NO'}")
        out(f"       la mejor coincide con el optimo global certificado: "
            f"{'SI' if mejor['ref'] == 0 else 'NO'}  "
            f"(diferencia en z: {np.max(np.abs(mejor['z'] - referencia[n][0]['z'])):.1e}, "
            f"en f: {abs(mejor['f'] - referencia[n][0]['f']):.1e})")

    # Solucion del problema: el mejor punto final de SLSQP para cada n, y
    # entre los dos el de menor f (es decir, mayor eficiencia).
    mejores = {n: min(res[n], key=lambda r: r["f"]) for n in (1, 2)}
    n_opt = min((1, 2), key=lambda n: mejores[n]["f"])
    p = mejores[n_opt]
    lam = p["lam_inf"] + p["lam_sup"]
    estados = modelo.estado_variables(p["z"])
    activas = [f"{modelo.NOMBRES_FISICOS[j]} en cota {'inferior' if estados[j] < 0 else 'superior'}"
               for j in range(3) if estados[j] != 0]
    coincide = "coincide" if p["ref"] == 0 else "NO coincide"
    out(f"\nSOLUCION DEL PROBLEMA: n* = {n_opt} boquillas "
        f"(mejor punto final de SLSQP; {coincide} con el optimo global certificado)")
    out(f"   z* = {fmt(p['z'], 6)}")
    out(f"   alfa = {p['x'][0]:.2f} grados, dj = {p['x'][1]:.2f} mm, Nsod = {p['x'][2]:.2f} mm")
    out(f"   eficiencia predicha = {100 * p['eta']:.2f} %  (f = {p['f']:.6f})")
    out(f"   cotas activas: {'; '.join(activas)}")
    out(f"   multiplicadores = {fmt(lam, 5)}; {p['clase']}")
    otro = 1 if n_opt == 2 else 2
    out(f"   ventaja sobre el optimo de n = {otro}: "
        f"{100 * (p['eta'] - mejores[otro]['eta']):.2f} puntos porcentuales")


# ---------------------------------------------------------------------------
# 5. Figuras
# ---------------------------------------------------------------------------
COLORES = ["#1f77b4", "#d95f02", "#7f7f7f"]   # por punto final: KKT1, KKT2, KKT3


def figura_evolucion(res, referencia, n):
    """Evolucion de SLSQP desde el centro y los 8 vertices: f, residuo, paso."""
    fig, ejes = plt.subplots(1, 3, figsize=(13, 3.8))
    piso = 1e-18  # un residuo exactamente cero se dibuja en este valor (escala log)
    for r in res[n][:9]:
        h = r["historial"]
        color = COLORES[r["ref"]] if r["ref"] >= 0 else "black"
        estilo = dict(color=color, marker="o", ms=3.5, lw=1.3, alpha=0.85)
        if r["etiqueta"] == "centro":
            estilo.update(lw=2.4, marker="s", ms=5, alpha=1.0)
        ejes[0].plot(range(len(h["f"])), h["f"], **estilo)
        ejes[1].semilogy(range(len(h["residuo_kkt"])),
                         np.maximum(h["residuo_kkt"], piso), **estilo)
        if len(h["paso"]):
            ejes[2].semilogy(range(1, len(h["paso"]) + 1), h["paso"], **estilo)
    ejes[0].set_ylabel(r"$f_n(z_k)=-\eta_n(z_k)$")
    ejes[0].set_title("Valor objetivo")
    ejes[1].set_ylabel(r"residuo KKT  $r(z_k)$  (0 se dibuja en $10^{-18}$)")
    ejes[1].set_title("Residuo KKT")
    ejes[1].axhline(TOL_KKT, color="gray", ls=":", lw=1)
    ejes[2].set_ylabel(r"$\|z_k-z_{k-1}\|_2$")
    ejes[2].set_title("Tamaño del paso")
    for eje in ejes:
        eje.set_xlabel("iteración $k$")
        eje.grid(True, alpha=0.3)
        eje.xaxis.get_major_locator().set_params(integer=True)
    manijas = [plt.Line2D([], [], color=COLORES[i], marker="o", ms=4,
                          label=f"termina en KKT{i + 1} {fmt(p['z'], 2)}")
               for i, p in enumerate(referencia[n])
               if any(r["ref"] == i for r in res[n][:9])]
    manijas.append(plt.Line2D([], [], color=COLORES[res[n][0]["ref"]], marker="s",
                              ms=5, lw=2.4, label="inicio en el centro"))
    fig.legend(handles=manijas, loc="lower center", ncol=len(manijas), frameon=False)
    fig.suptitle(f"SLSQP, $n={n}$: inicios en el centro y en los 8 vértices", y=0.99)
    fig.tight_layout(rect=(0, 0.07, 1, 0.97))
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(DIR_SALIDA, f"evolucion_slsqp_n{n}.{ext}"), dpi=200)
    plt.close(fig)


def figura_cortes(referencia):
    """Mapa de eta_n sobre la cara z3 = -1 (Nsod = 40 mm) con los puntos KKT."""
    fig, ejes = plt.subplots(1, 2, figsize=(10, 4))
    t = np.linspace(-1, 1, 201)
    Z1, Z2 = np.meshgrid(t, t)
    for eje, n in zip(ejes, (1, 2)):
        E = np.array([[100 * modelo.eta([a, b, -1.0], n) for a in t] for b in t])
        cs = eje.contourf(92.5 + 2.5 * Z1, 12 + 2 * Z2, E, levels=18, cmap="viridis")
        fig.colorbar(cs, ax=eje, label=r"$\eta_n$ [%]")
        for i, p in enumerate(referencia[n]):
            if abs(p["z"][2] + 1) < 1e-9:
                eje.plot(p["x"][0], p["x"][1], marker="*" if i == 0 else "o",
                         ms=15 if i == 0 else 7, color="white", mec="black", clip_on=False)
                if p["x"][0] < 93:
                    desplazamiento, alineacion = (8, 8), "left"
                elif p["x"][0] > 94.99:
                    desplazamiento, alineacion = (0, 22), "right"
                else:
                    desplazamiento, alineacion = (-6, 8), "right"
                eje.annotate(f"KKT{i + 1}", (p["x"][0], p["x"][1]), textcoords="offset points",
                             xytext=desplazamiento, ha=alineacion, color="white",
                             fontweight="bold")
        eje.set_xlabel(r"$\alpha$ [grados]")
        eje.set_ylabel(r"$d_j$ [mm]")
        eje.set_title(rf"$n={n}$, $N_{{sod}}=40$ mm")
    fig.suptitle("Eficiencia predicha en la cara $z_3=-1$ y puntos KKT (estrella: óptimo global)")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(DIR_SALIDA, f"mapa_eficiencia.{ext}"), dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 6. Analisis complementario
# ---------------------------------------------------------------------------
def optimo_con_diametro_fijo(n, z2):
    """Optimo global con el diametro fijo (z2 dado): enumeracion en (z1, z3).

    Mismo metodo de referencia, con 3^2 = 9 combinaciones. z2 no es una cota
    sino un dato, asi que no se le exige signo de multiplicador.
    """
    G, c = modelo.G, modelo.c_lineal(n)
    mejor = None
    for e1, e3 in itertools.product((-1, 0, 1), repeat=2):
        z = np.array([e1, z2, e3], dtype=float)
        F = [j for j, e in ((0, e1), (2, e3)) if e == 0]
        A = [j for j in range(3) if j not in F]
        if F:
            z[F] = np.linalg.solve(G[np.ix_(F, F)], -c[F] - G[np.ix_(F, A)] @ z[A])
        if not modelo.es_factible(z):
            continue
        g = modelo.grad_f(z, n)
        if any((e == -1 and g[j] < -1e-9) or (e == 1 and g[j] > 1e-9)
               for j, e in ((0, e1), (2, e3))):
            continue
        if mejor is None or modelo.f(z, n) < modelo.f(mejor, n):
            mejor = z
    return mejor


def analisis_complementario(out, referencia):
    """Configuracion de SLSQP, comparacion con los autores, diametros y sensibilidad."""
    out.titulo("6. ANALISIS COMPLEMENTARIO")

    # 6.1 Decisiones de configuracion de SLSQP
    out(f"6.1 Efecto de la configuracion de SLSQP ({len(puntos_iniciales())} inicios por n)")
    configuraciones = [
        ("ftol = 1e-12, gradiente exacto (usada)", {}, True),
        ("ftol = 1e-6 (defecto), gradiente exacto", {"ftol": 1e-6}, True),
        ("ftol = 1e-12, gradiente por diferencias finitas", {}, False),
    ]
    filas = []
    no_kkt = []   # puntos finales que no son KKT, con la tolerancia por defecto
    for nombre, opciones, exacto in configuraciones:
        for n in (1, 2):
            rs = [resolver(z0, n, opciones, exacto) for _, z0 in puntos_iniciales()]
            if opciones.get("ftol") == 1e-6:
                eta_opt = referencia[n][0]["eta"]
                for (etiqueta, _), r in zip(puntos_iniciales(), rs):
                    if not r["es_kkt"]:
                        no_kkt.append([n, etiqueta] + [round(float(v), 6) for v in r["z"]]
                                      + [round(100 * r["eta"], 4), r["iteraciones"],
                                         f"{r['residuo_kkt']:.2e}",
                                         round(100 * (eta_opt - r["eta"]), 4)])
            it = [r["iteraciones"] for r in rs]
            ok = sum(r["convergio"] for r in rs)
            # Distancia de cada punto final al punto KKT de referencia mas cercano
            dist = [min(float(np.max(np.abs(r["z"] - p["z"]))) for p in referencia[n])
                    for r in rs]
            kkt_ok = sum(r["es_kkt"] for r in rs)
            ev = float(np.mean([r["eval_f"] for r in rs]))
            res_max = max(r["residuo_kkt"] for r in rs)
            out(f"   {nombre:<48s} n = {n}: estado 0 en {ok}/{len(rs)}, iter media {np.mean(it):5.2f}, "
                f"eval f media {ev:6.2f}")
            out(f"   {'':<48s}        residuo KKT max {res_max:.1e}, pasan la verificacion KKT "
                f"{kkt_ok}/{len(rs)}, distancia max a un punto KKT {max(dist):.1e}")
            filas.append([nombre, n, ok, round(float(np.mean(it)), 2), max(it), round(ev, 2),
                          f"{res_max:.2e}", kkt_ok, f"{max(dist):.2e}"])
    guardar_csv("efecto_configuracion.csv",
                ["configuracion", "n", "estado_0", "iter_media", "iter_max", "eval_f_media",
                 "residuo_kkt_max", "pasan_verificacion_kkt", "distancia_max_a_punto_kkt"],
                filas)
    out(f"   Con ftol = 1e-6, puntos finales que NO son KKT (estado 0 en todos): {len(no_kkt)}")
    for fila in no_kkt:
        out(f"      n = {fila[0]}, {fila[1]:<13s}: z = ({fila[2]:.4f}, {fila[3]:.4f}, {fila[4]:.4f}), "
            f"eta = {fila[5]:.4f} %, {fila[6]} iter, residuo {fila[7]}, "
            f"{fila[8]:.4f} puntos bajo el optimo")
    guardar_csv("ftol_defecto_no_kkt.csv",
                ["n", "inicio", "z1", "z2", "z3", "eta_%", "iteraciones", "residuo_kkt",
                 "puntos_bajo_el_optimo"], no_kkt)

    # 6.2 Comparacion con la solucion reportada por los autores (n = 2)
    out("\n6.2 Comparacion con los autores (n = 2): alfa = 95, dj = 14, Nsod = 40")
    z_aut = modelo.a_codificadas([95.0, 14.0, 40.0])
    opt = referencia[2][0]
    out(f"   autores : z = {fmt(z_aut, 1)}, eta = {100 * modelo.eta(z_aut, 2):.2f} %, "
        f"residuo KKT = {modelo.residuo_kkt(z_aut, 2):.4f} (no es punto KKT)")
    out(f"   gradiente de f en ese punto: {fmt(modelo.grad_f(z_aut, 2), 5)}")
    out(f"   optimo  : z = {fmt(opt['z'])}, x = {fmt(opt['x'], 2)}, eta = {100 * opt['eta']:.2f} %")
    out(f"   diferencia: {100 * (opt['eta'] - modelo.eta(z_aut, 2)):.2f} puntos porcentuales")

    # 6.3 Diametros disponibles
    out("\n6.3 Diametros disponibles (10, 12 y 14 mm) frente al optimo continuo")
    filas = []
    for n in (1, 2):
        opt = referencia[n][0]
        out(f"   n = {n}: optimo continuo dj = {opt['x'][1]:.2f} mm, eta = {100 * opt['eta']:.4f} %")
        for dj in (10.0, 12.0, 14.0):
            z = optimo_con_diametro_fijo(n, (dj - 12.0) / 2.0)
            x = modelo.a_fisicas(z)
            e = modelo.eta(z, n)
            out(f"      dj = {dj:4.0f} mm: alfa = {x[0]:.2f}, Nsod = {x[2]:.2f}, "
                f"eta = {100 * e:.4f} %  (pierde {100 * (opt['eta'] - e):.4f} puntos)")
            filas.append([n, dj, round(x[0], 4), round(x[2], 4), round(100 * e, 4),
                          round(100 * (opt["eta"] - e), 4)])
    guardar_csv("diametros_discretos.csv",
                ["n", "dj_mm", "alfa", "Nsod", "eta_%", "perdida_puntos"], filas)

    # 6.4 Sensibilidad: multiplicadores en unidades fisicas
    out("\n6.4 Sensibilidad en el optimo global (multiplicadores)")
    out("   lam = mejora de eta por unidad codificada al relajar la cota; se divide por")
    out("   la escala para expresarla por grado o por mm. Solo es valida DENTRO del modelo.")
    for n in (1, 2):
        opt = referencia[n][0]
        for j in range(3):
            for lam, cual in ((opt["lam_inf"][j], "inferior"), (opt["lam_sup"][j], "superior")):
                if lam > 1e-9:
                    out(f"   n = {n}: cota {cual} de {modelo.NOMBRES_FISICOS[j]}: lam = {lam:.5f} "
                        f"-> {100 * lam / modelo.ESCALA[j]:.3f} puntos de eficiencia por unidad fisica")


# ---------------------------------------------------------------------------
def main():
    """Ejecuta todos los experimentos en orden y escribe la carpeta resultados/."""
    os.makedirs(DIR_SALIDA, exist_ok=True)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    out = Informe(os.path.join(DIR_SALIDA, "resumen.txt"))

    out("Optimizacion de la eficiencia hidraulica de una turbina Turgo (tercera entrega)")
    out(f"Algoritmo: scipy.optimize.minimize(method='SLSQP'), opciones {OPCIONES_SLSQP}")
    out(f"Tolerancia del residuo KKT en el punto final: {TOL_KKT:g}")
    out(f"Puntos iniciales: centro, 8 vertices y {N_ALEATORIOS} aleatorios (semilla {SEMILLA})")
    out(f"Versiones: Python {sys.version.split()[0]}, NumPy {np.__version__}, "
        f"SciPy {scipy.__version__}, Matplotlib {matplotlib.__version__}")

    verificar_modelo(out)
    referencia = ejecutar_enumeracion(out)
    res = ejecutar_slsqp(out, referencia)
    criterio_exito(out, res, referencia)

    out.titulo("5. FIGURAS")
    for n in (1, 2):
        figura_evolucion(res, referencia, n)
    figura_cortes(referencia)
    out("Guardadas en resultados/: evolucion_slsqp_n1, evolucion_slsqp_n2, "
        "mapa_eficiencia (PNG y PDF)")

    # Historial detallado de la ejecucion desde el centro (para una tabla del informe)
    filas = []
    for n in (1, 2):
        h = res[n][0]["historial"]
        for k in range(len(h["f"])):
            filas.append([n, k, *np.round(h["z"][k], 6), round(float(h["f"][k]), 8),
                          f"{h['residuo_kkt'][k]:.3e}",
                          f"{h['paso'][k - 1]:.3e}" if k >= 1 else ""])
    guardar_csv("slsqp_historial_centro.csv",
                ["n", "k", "z1", "z2", "z3", "f", "residuo_kkt", "paso"], filas)

    analisis_complementario(out, referencia)
    out("\nListo. Archivos en la carpeta resultados/")
    out.cerrar()


if __name__ == "__main__":
    main()
