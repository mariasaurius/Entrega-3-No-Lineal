"""
modelo.py
=========
Modelo de superficie de respuesta de la eficiencia hidraulica del rodete Turgo
(Lakdawala et al., 2025, ecuaciones 8 y 9) y las funciones basicas que usan
todos los algoritmos.

Idea central
------------
Los coeficientes del articulo estan en VARIABLES CODIFICADAS z en [-1, 1]^3:

    z1 = (alfa - 92.5) / 2.5     alfa  en [90, 95]  grados
    z2 = (dj   - 12.0) / 2.0     dj    en [10, 14]  mm
    z3 = (Nsod - 50.0) / 10.0    Nsod  en [40, 60]  mm

El modelo NUNCA se evalua en grados y milimetros. Todo se resuelve en z y solo
al final se convierte a unidades fisicas con `a_fisicas`.

Problema en forma estandar (para n = 1 o n = 2 boquillas):

    minimizar   f_n(z) = -eta_n(z) = 1/2 z'Gz + c_n'z - beta0_n
    sujeto a    -1 <= z_j <= 1,   j = 1, 2, 3.

G es la Hessiana de f_n: es constante, igual para n = 1 y n = 2, e indefinida.
"""
import numpy as np

# ---------------------------------------------------------------------------
# Datos de entrada: coeficientes del articulo (variables codificadas)
# ---------------------------------------------------------------------------
# Terminos que dependen del numero de boquillas n: constante y lineales.
BETA0 = {1: 0.646587, 2: 0.668212}
BETA_LIN = {
    1: np.array([-0.020450, -0.006575, -0.013190]),
    2: np.array([-0.022850, -0.009425, -0.012910]),
}
# Terminos comunes a n = 1 y n = 2: interacciones y cuadraticos.
BETA_12, BETA_13, BETA_23 = -0.003719, -0.001906, -0.001969
BETA_11, BETA_22, BETA_33 = 0.011317, -0.002808, 0.004367

# Transformacion entre variables codificadas y fisicas: x = CENTRO + ESCALA * z
CENTRO = np.array([92.5, 12.0, 50.0])
ESCALA = np.array([2.5, 2.0, 10.0])
NOMBRES_FISICOS = ("alfa [grados]", "dj [mm]", "Nsod [mm]")

# Cotas del problema en variables codificadas
COTA_INF = -np.ones(3)
COTA_SUP = np.ones(3)

# Hessiana de eta (constante). El termino beta_jj z_j^2 aporta 2*beta_jj a la
# diagonal; el termino beta_jk z_j z_k aporta beta_jk fuera de la diagonal.
_HESS_ETA = np.array([
    [2 * BETA_11, BETA_12, BETA_13],
    [BETA_12, 2 * BETA_22, BETA_23],
    [BETA_13, BETA_23, 2 * BETA_33],
])
# Como f = -eta, la Hessiana de f es G = -Hess(eta).
G = -_HESS_ETA


def c_lineal(n):
    """Vector c_n del termino lineal de f_n (c_n = -beta_lineal)."""
    return -BETA_LIN[n]


# ---------------------------------------------------------------------------
# Funcion objetivo y derivadas
# ---------------------------------------------------------------------------
def eta(z, n):
    """Eficiencia hidraulica predicha (fraccion entre 0 y 1) en z codificado."""
    z = np.asarray(z, dtype=float)
    return BETA0[n] + BETA_LIN[n] @ z + 0.5 * z @ _HESS_ETA @ z


def f(z, n):
    """Funcion objetivo en forma estandar: f_n(z) = -eta_n(z)."""
    return -eta(z, n)


def grad_f(z, n):
    """Gradiente exacto: grad f_n(z) = G z + c_n."""
    return G @ np.asarray(z, dtype=float) + c_lineal(n)


def hess_f():
    """Hessiana exacta de f_n (constante, no depende de z ni de n)."""
    return G.copy()


def eta_termino_a_termino(z, n):
    """El mismo modelo escrito termino a termino, como en el articulo.

    Solo se usa para comprobar que `eta` (forma matricial) esta bien armada.
    """
    z1, z2, z3 = (float(v) for v in z)
    b1, b2, b3 = BETA_LIN[n]
    return (BETA0[n] + b1 * z1 + b2 * z2 + b3 * z3
            + BETA_12 * z1 * z2 + BETA_13 * z1 * z3 + BETA_23 * z2 * z3
            + BETA_11 * z1 ** 2 + BETA_22 * z2 ** 2 + BETA_33 * z3 ** 2)


def verificar_gradiente(z, n, h=1e-6):
    """Compara el gradiente exacto con diferencias finitas centrales.

    Devuelve el error maximo. Como f es cuadratica, las diferencias centrales
    son exactas salvo redondeo, asi que el error debe ser del orden de 1e-10.
    """
    z = np.asarray(z, dtype=float)
    g_num = np.zeros(3)
    for j in range(3):
        e = np.zeros(3)
        e[j] = h
        g_num[j] = (f(z + e, n) - f(z - e, n)) / (2 * h)
    return float(np.max(np.abs(g_num - grad_f(z, n))))


# ---------------------------------------------------------------------------
# Cambio de variables
# ---------------------------------------------------------------------------
def a_fisicas(z):
    """Variables codificadas -> fisicas (alfa en grados, dj y Nsod en mm)."""
    return CENTRO + ESCALA * np.asarray(z, dtype=float)


def a_codificadas(x):
    """Variables fisicas -> codificadas."""
    return (np.asarray(x, dtype=float) - CENTRO) / ESCALA


# ---------------------------------------------------------------------------
# Verificacion de las condiciones de optimalidad en un punto
# ---------------------------------------------------------------------------
def es_factible(z, tol=1e-9):
    """Cumplimiento de las seis cotas, con tolerancia."""
    z = np.asarray(z, dtype=float)
    return bool(np.all(z >= COTA_INF - tol) and np.all(z <= COTA_SUP + tol))


def violacion(z):
    """Maxima violacion de las cotas (0 si el punto es factible)."""
    z = np.asarray(z, dtype=float)
    return float(max(0.0, np.max(COTA_INF - z), np.max(z - COTA_SUP)))


def estado_variables(z, tol=1e-8):
    """Estado de cada variable: -1 en cota inferior, +1 en superior, 0 libre."""
    z = np.asarray(z, dtype=float)
    estado = np.zeros(3, dtype=int)
    estado[z <= COTA_INF + tol] = -1
    estado[z >= COTA_SUP - tol] = 1
    return estado


def multiplicadores(z, n, tol=1e-8):
    """Multiplicadores de las cotas en z.

    De la estacionariedad grad f = lam_inf - lam_sup (con el multiplicador de
    la cota inactiva igual a cero):
        cota inferior activa (z_j = -1):  lam_inf_j =  df/dz_j
        cota superior activa (z_j = +1):  lam_sup_j = -df/dz_j
    Devuelve (lam_inf, lam_sup), cada uno de tamano 3.
    """
    g = grad_f(z, n)
    estado = estado_variables(z, tol)
    lam_inf = np.where(estado == -1, g, 0.0)
    lam_sup = np.where(estado == 1, -g, 0.0)
    return lam_inf, lam_sup


def residuo_kkt(z, n, tol=1e-8):
    """Residuo KKT (definido en la seccion 4.1 del informe).

    Por variable:
        libre            -> |g_j|          (debe ser g_j = 0)
        en cota inferior -> max(0, -g_j)   (debe ser lam = g_j >= 0)
        en cota superior -> max(0,  g_j)   (debe ser lam = -g_j >= 0)
    El residuo es el maximo de los tres. Solo usa el gradiente exacto, asi
    que no depende de nada interno del algoritmo de optimizacion.
    """
    g = grad_f(z, n)
    estado = estado_variables(z, tol)
    r = np.where(estado == 0, np.abs(g),
                 np.where(estado == -1, np.maximum(0.0, -g), np.maximum(0.0, g)))
    return float(np.max(r))


def clasificar_segundo_orden(z, n, tol=1e-8):
    """Clasifica un punto KKT con las condiciones de segundo orden.

    Con cotas, el cono critico se describe por componentes: una variable en
    una cota con multiplicador positivo no se puede mover (w_j = 0); una
    variable libre se mueve sin restriccion. Por eso basta revisar la
    Hessiana restringida a las variables libres, G_FF.

    Devuelve (clase, valores_propios_de_G_FF, complementariedad_estricta).
    """
    estado = estado_variables(z, tol)
    lam_inf, lam_sup = multiplicadores(z, n, tol)
    lam = lam_inf + lam_sup
    activas = estado != 0
    estricta = bool(np.all(lam[activas] > tol))
    # Solo se revisan las variables libres. Si alguna cota activa tiene
    # multiplicador cero (falla la complementariedad estricta), el cono
    # critico es mas grande y la funcion responde "indeterminado", salvo que
    # ya haya curvatura negativa en las variables libres.
    libres = [j for j in range(3) if estado[j] == 0]
    if not libres:
        if estricta:
            return "minimo local estricto (vertice)", np.array([]), estricta
        return "indeterminado", np.array([]), estricta
    vp = np.linalg.eigvalsh(G[np.ix_(libres, libres)])
    if np.all(vp > tol) and estricta:
        clase = "minimo local estricto"
    elif np.any(vp < -tol):
        clase = "no es minimo local"
    else:
        clase = "indeterminado"
    return clase, vp, estricta


if __name__ == "__main__":
    # Prueba rapida del modulo
    print("Valores propios de G:", np.linalg.eigvalsh(G))
    z = np.array([1.0, 1.0, -1.0])
    print("eta_2 en la configuracion de los autores (95, 14, 40):", eta(z, 2))
    print("Error del gradiente:", verificar_gradiente([0.3, -0.2, 0.7], 2))
