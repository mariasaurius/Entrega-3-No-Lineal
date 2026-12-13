"""
enumeracion.py
==============
Metodo de referencia: enumeracion de los 27 conjuntos activos con solucion
directa del sistema KKT (seccion 4.2 del informe). Usa solo NumPy.

Idea
----
Lo dificil de las condiciones KKT es no saber que cotas estan activas. Pero
cada variable solo puede estar en tres estados (cota inferior, cota superior
o libre), asi que con 3 variables hay 3^3 = 27 combinaciones. En cada una el
conjunto activo se supone conocido y lo que queda es un sistema LINEAL:

    G_FF z_F = -c_F - G_FA z_A        (estacionariedad en las variables libres)

donde F son las variables libres y A las fijas en una cota. La solucion es un
punto KKT solo si pasa dos filtros: factibilidad (-1 <= z_F <= 1) y
multiplicadores no negativos en las cotas activas.

Como el minimo global es un punto KKT (la LICQ se cumple en todo punto), esta
lista lo contiene: el optimo global es el punto KKT con menor valor de f.
"""
import itertools

import numpy as np

import modelo

TOL_ENUM = 1e-9  # tolerancia de los dos filtros (factibilidad y signo)


def enumerar_puntos_kkt(n, tol=TOL_ENUM):
    """Revisa las 27 combinaciones y devuelve la lista de puntos KKT.

    Cada punto es un diccionario con el patron de cotas, el punto z, el valor
    de f y de eta, los multiplicadores y su clasificacion de segundo orden.
    Tambien devuelve un registro de las 27 combinaciones (para el informe).
    """
    G = modelo.G
    c = modelo.c_lineal(n)
    puntos, registro = [], []

    # patron[j] = -1 (cota inferior), 0 (libre), +1 (cota superior)
    for patron in itertools.product((-1, 0, 1), repeat=3):
        F = [j for j in range(3) if patron[j] == 0]   # variables libres
        A = [j for j in range(3) if patron[j] != 0]   # variables en una cota
        z = np.array(patron, dtype=float)             # las fijas ya valen -1 o 1

        # 1) Resolver el sistema lineal en las variables libres
        if F:
            G_FF = G[np.ix_(F, F)]
            lado_derecho = -c[F] - G[np.ix_(F, A)] @ z[A]
            z[F] = np.linalg.solve(G_FF, lado_derecho)

        # 2) Filtro de factibilidad
        if not modelo.es_factible(z, tol):
            registro.append((patron, z.copy(), "descartado: no factible"))
            continue
        # Si una variable "libre" cae en una cota, el mismo punto aparece en
        # otro patron (con esa variable fija). Se descarta aqui para no
        # repetirlo.
        if any(abs(abs(z[j]) - 1.0) <= tol for j in F):
            registro.append((patron, z.copy(), "descartado: repetido en otro patron"))
            continue

        # 3) Filtro de multiplicadores: lam = g_j en cota inferior, -g_j en superior
        g = modelo.grad_f(z, n)
        lam = np.array([g[j] if patron[j] == -1 else -g[j] for j in A])
        if np.any(lam < -tol):
            registro.append((patron, z.copy(), "descartado: multiplicador negativo"))
            continue

        # 4) Es un punto KKT: clasificarlo con las condiciones de segundo orden
        clase, vp, estricta = modelo.clasificar_segundo_orden(z, n)
        lam_inf, lam_sup = modelo.multiplicadores(z, n)
        puntos.append({
            "patron": patron,
            "z": z.copy(),
            "x": modelo.a_fisicas(z),
            "f": modelo.f(z, n),
            "eta": modelo.eta(z, n),
            "lam_inf": lam_inf,
            "lam_sup": lam_sup,
            "residuo_kkt": modelo.residuo_kkt(z, n),
            "clase": clase,
            "valores_propios_GFF": vp,
            "complementariedad_estricta": estricta,
        })
        registro.append((patron, z.copy(), "punto KKT"))

    puntos.sort(key=lambda p: p["f"])  # el primero es el optimo global
    return puntos, registro


def optimo_global(n):
    """Punto KKT con menor f: el optimo global certificado."""
    puntos, _ = enumerar_puntos_kkt(n)
    return puntos[0]


def determinantes_GFF():
    """Determinantes de las 7 submatrices G_FF (F no vacio).

    Si todos son distintos de cero, cada sistema tiene solucion unica y la
    lista de puntos KKT es completa.
    """
    salida = {}
    for tam in (1, 2, 3):
        for F in itertools.combinations(range(3), tam):
            salida[F] = float(np.linalg.det(modelo.G[np.ix_(F, F)]))
    return salida


if __name__ == "__main__":
    for n in (1, 2):
        puntos, registro = enumerar_puntos_kkt(n)
        print(f"n = {n}: {len(puntos)} puntos KKT de {len(registro)} combinaciones")
        for p in puntos:
            print("  z =", np.round(p["z"], 4), " eta =", round(p["eta"], 6), " ", p["clase"])
