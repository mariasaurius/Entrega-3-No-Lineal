"""
sqp_scipy.py
============
Algoritmo principal: programacion cuadratica secuencial con la implementacion
SLSQP de SciPy (scipy.optimize.minimize con method="SLSQP").

SLSQP (Sequential Least SQuares Programming) es el metodo SQP de Kraft (1988).
En cada iteracion:
  1. Construye un subproblema cuadratico con la funcion objetivo aproximada
     por un modelo cuadratico (con una matriz B_k definida positiva) y las
     restricciones linealizadas. En este problema las restricciones son las
     cotas, que pasan al subproblema como cotas sobre el paso.
  2. Resuelve el subproblema como un problema de minimos cuadrados con
     restricciones (de ahi el nombre), con los algoritmos de Lawson y Hanson.
  3. Hace una busqueda lineal sobre una funcion de merito.
  4. Actualiza B_k con una formula BFGS modificada que la mantiene definida
     positiva aunque falle la condicion de curvatura.

Este modulo NO implementa el metodo: lo configura, lo ejecuta y registra lo
que SciPy no entrega (la trayectoria, el residuo KKT y los multiplicadores de
las cotas, que SciPy no devuelve y se calculan con modelo.py).

La descripcion corresponde a SciPy 1.18.1, la version con la que se
obtuvieron los resultados del informe.

Decisiones de configuracion
---------------------------
  jac      gradiente exacto (G z + c). Sin el, SciPy lo aproxima por
           diferencias finitas, con mas evaluaciones y menos precision.
  bounds   las seis restricciones se pasan como cotas, no como restricciones
           generales.
  ftol     1e-12 en lugar del valor por defecto 1e-6. SLSQP se detiene cuando
           |grad f(z_k)'p_k| < ftol (antes de la busqueda lineal), o cuando
           |f(z_{k+1}) - f(z_k)| < ftol o ||z_{k+1} - z_k|| < ftol (despues).
           Ninguna de esas pruebas es el residuo KKT: con el valor por defecto
           SciPy reporta exito en puntos que no son KKT (ver el analisis
           complementario). Por eso se usa 1e-12 y se verifica aparte.
  maxiter  100 (valor por defecto). Un problema de 3 variables debe converger
           en muchas menos; funciona como proteccion.
"""
import time

import numpy as np
from scipy.optimize import minimize

import modelo

OPCIONES_SLSQP = {"ftol": 1e-12, "maxiter": 100}
TOL_KKT = 1e-6   # tolerancia con la que se acepta el punto final como punto KKT


def resolver(z0, n, opciones=None, gradiente_exacto=True):
    """Ejecuta SLSQP desde z0 para n boquillas (n = 1 o 2).

    Parametros
    ----------
    z0 : punto inicial en variables codificadas (debe estar en el cubo).
    n : numero de boquillas.
    opciones : diccionario que reemplaza valores de OPCIONES_SLSQP.
    gradiente_exacto : si es False, SciPy aproxima el gradiente por
        diferencias finitas (solo se usa en el analisis complementario).

    Devuelve un diccionario con el punto final, el valor objetivo, el estado
    de terminacion, los contadores de SciPy, el tiempo, la verificacion KKT y
    el historial por iteracion.
    """
    z0 = np.array(z0, dtype=float)
    if not modelo.es_factible(z0):
        raise ValueError("El punto inicial debe ser factible")
    opc = dict(OPCIONES_SLSQP)
    if opciones:
        opc.update(opciones)

    # SciPy llama a `callback` una vez por iteracion, con el punto de prueba
    # del paso completo (alfa = 1). Ese punto es el iterado aceptado siempre
    # que la busqueda lineal no reduzca el paso, lo que se comprueba abajo con
    # los contadores (historial_exacto).
    trayectoria = [z0.copy()]

    t0 = time.perf_counter()
    res = minimize(
        fun=modelo.f,                                   # funcion objetivo f_n(z)
        x0=z0,                                          # punto inicial
        args=(n,),
        jac=modelo.grad_f if gradiente_exacto else None,  # gradiente exacto
        method="SLSQP",
        bounds=list(zip(modelo.COTA_INF, modelo.COTA_SUP)),  # -1 <= z_j <= 1
        options=opc,
        callback=lambda zk: trayectoria.append(np.array(zk, dtype=float)),
    )
    tiempo = time.perf_counter() - t0

    z = np.array(res.x, dtype=float)

    # La ultima iteracion de SLSQP solo comprueba el criterio de parada, sin
    # mover el punto, y el callback lo repite: se quita ese duplicado. Asi el
    # historial tiene los iterados z_0, ..., z_final y solo pasos reales.
    if len(trayectoria) >= 2 and np.array_equal(trayectoria[-1], trayectoria[-2]):
        trayectoria.pop()
    # Si cada busqueda lineal acepto el paso completo, SciPy evalua f una vez
    # por iteracion (nfev == nit) y la trayectoria son los iterados aceptados.
    historial_exacto = bool(res.nfev == res.nit) if gradiente_exacto else None

    # Historial para las graficas: valor objetivo, residuo KKT y tamano del paso
    tray = np.array(trayectoria)
    historial = {
        "z": tray,
        "f": np.array([modelo.f(zk, n) for zk in tray]),
        "residuo_kkt": np.array([modelo.residuo_kkt(zk, n) for zk in tray]),
        "violacion": np.array([modelo.violacion(zk) for zk in tray]),
        "paso": np.linalg.norm(np.diff(tray, axis=0), axis=1),   # ||z_{k+1} - z_k||
    }

    # Verificacion del punto final, independiente de SciPy
    residuo = modelo.residuo_kkt(z, n)
    es_kkt = bool(modelo.es_factible(z) and residuo <= TOL_KKT)
    lam_inf, lam_sup = modelo.multiplicadores(z, n)
    clase, _, estricta = modelo.clasificar_segundo_orden(z, n)
    if not es_kkt:
        clase = "no es punto KKT"   # la clasificacion solo vale en puntos KKT
    return {
        "z0": z0,
        "z": z,
        "x": modelo.a_fisicas(z),
        "f": float(res.fun),
        "eta": -float(res.fun),
        "estado": f"{res.status}: {res.message}",
        "codigo_estado": int(res.status),
        "convergio": bool(res.success),
        "iteraciones": int(res.nit),
        "eval_f": int(res.nfev),
        "eval_grad": int(res.njev),
        "tiempo_s": tiempo,
        "violacion": modelo.violacion(z),
        "residuo_kkt": residuo,
        "violacion_max_iterados": float(np.max(historial["violacion"])),
        "es_kkt": es_kkt,
        "historial_exacto": historial_exacto,
        "lam_inf": lam_inf,
        "lam_sup": lam_sup,
        "clase": clase,
        "complementariedad_estricta": estricta,
        "historial": historial,
    }


if __name__ == "__main__":
    r = resolver(np.zeros(3), 2)
    print("estado:", r["estado"], "| iteraciones:", r["iteraciones"],
          "| evaluaciones f/grad:", r["eval_f"], r["eval_grad"])
    print("z =", r["z"], " x =", r["x"], " eta =", r["eta"])
    print("residuo KKT:", r["residuo_kkt"], "| multiplicadores:", r["lam_inf"], r["lam_sup"])
