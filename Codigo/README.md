# Optimización de la eficiencia hidráulica de una turbina Turgo

Código de la tercera entrega del proyecto de Programación No Lineal
(Universidad Nacional de Colombia, sede Medellín, 2026-2).

Se maximiza el modelo de superficie de respuesta de la eficiencia hidráulica
del rodete Turgo de Lakdawala et al. (2025), para una y dos boquillas. En forma
estándar, para cada número de boquillas `n`:

    minimizar   f_n(z) = -eta_n(z) = 1/2 z'Gz + c_n'z - beta0_n
    sujeto a    -1 <= z_j <= 1,   j = 1, 2, 3

Las variables `z` son codificadas: `z1 = (alfa - 92.5)/2.5`,
`z2 = (dj - 12)/2`, `z3 = (Nsod - 50)/10`. El modelo nunca se evalúa en grados
y milímetros; la conversión a unidades físicas se hace al final.

## Archivos

| Archivo | Contenido |
|---|---|
| `modelo.py` | Coeficientes del artículo (datos de entrada), función objetivo, gradiente y Hessiana exactos, cambio de variables, multiplicadores, residuo KKT y condiciones de segundo orden |
| `enumeracion.py` | Método de referencia: enumeración de los 27 conjuntos activos con solución directa del sistema KKT. Certifica el óptimo global |
| `sqp_scipy.py` | Algoritmo principal: programación cuadrática secuencial con la implementación SLSQP de SciPy. Configura y ejecuta el método, y registra la trayectoria, el residuo KKT y los multiplicadores |
| `experimentos.py` | Ejecuta todo y genera las tablas, las figuras y el resumen del informe |
| `requirements.txt` | Bibliotecas necesarias |
| `resultados/` | Salida de `experimentos.py` |

## Instalación

Se necesita Python 3.11 o posterior (probado con 3.13) y SciPy 1.16 o
posterior. Las versiones exactas usadas en el informe (SciPy 1.18.1 y NumPy
2.5.4) necesitan Python 3.12 o posterior.

```
pip install -r requirements.txt
```

Lenguaje: Python. Bibliotecas: NumPy (álgebra lineal), SciPy (el algoritmo
de optimización, `scipy.optimize.minimize` con `method="SLSQP"`) y Matplotlib
(figuras). Versiones usadas para los resultados del informe: Python 3.13,
NumPy 2.5.4, SciPy 1.18.1 y Matplotlib 3.11.2.

## Ejecución

Desde esta carpeta:

```
python experimentos.py
```

Tarda pocos segundos. No requiere datos externos: los únicos datos de entrada
son los coeficientes del modelo, escritos en `modelo.py`. Los puntos iniciales
aleatorios usan una semilla fija (2026), de modo que los resultados son
reproducibles. La excepción son los tiempos de ejecución (columna `tiempo_ms`
y las líneas de tiempo de `resumen.txt`), que cambian de una ejecución a otra
y de un equipo a otro.

Cada módulo también se puede ejecutar por separado para una prueba rápida, por
ejemplo `python sqp_scipy.py`.

## Resultados que se generan

En `resultados/`:

| Archivo | Contenido |
|---|---|
| `resumen.txt` | Todo lo que se imprime en pantalla |
| `puntos_kkt_referencia.csv` | Puntos KKT de la enumeración, multiplicadores y clasificación |
| `enumeracion_27_combinaciones.csv` | Resultado de cada una de las 27 combinaciones |
| `slsqp_ejecuciones.csv` | Una fila por ejecución de SLSQP: punto inicial, punto final, valor objetivo, estado de terminación, iteraciones, evaluaciones, tiempo, residuo KKT, violación de cotas y multiplicadores |
| `slsqp_historial_centro.csv` | Iteración por iteración de SLSQP desde el centro |
| `efecto_configuracion.csv` | Efecto de `ftol` y del gradiente exacto frente a diferencias finitas |
| `ftol_defecto_no_kkt.csv` | Puntos finales que no son KKT cuando se usa `ftol = 1e-6` |
| `diametros_discretos.csv` | Óptimo con el diámetro fijo en 10, 12 y 14 mm |
| `evolucion_slsqp_n1`, `evolucion_slsqp_n2` (PNG y PDF) | Valor objetivo, residuo KKT y tamaño del paso por iteración |
| `mapa_eficiencia` (PNG y PDF) | Eficiencia predicha en la cara `Nsod = 40 mm` con los puntos KKT |

## Configuración del algoritmo

La configuración de SLSQP está en `sqp_scipy.py`.

En la llamada a `minimize` (función `resolver`):

- `jac`: gradiente exacto `G z + c`.
- `bounds`: las seis restricciones se pasan como cotas `-1 <= z_j <= 1`.

En el diccionario `OPCIONES_SLSQP`:

- `ftol = 1e-12` (el valor por defecto es `1e-6`): precisión de los criterios
  de parada.
- `maxiter = 100` (valor por defecto).

El punto final de cada ejecución se verifica aparte, con el residuo KKT y la
tolerancia `TOL_KKT = 1e-6`. Otras tolerancias: `TOL_ENUM = 1e-9` en los
filtros de la enumeración (`enumeracion.py`) y `TOL_COINCIDE = 1e-6` para
decidir que un punto final coincide con uno de referencia
(`experimentos.py`), y `tol = 1e-8` en `modelo.estado_variables` para decidir
que una variable está en una cota. SciPy no devuelve los multiplicadores de las
cotas; se calculan con el gradiente en `modelo.multiplicadores`.

Puntos iniciales (`puntos_iniciales` en `experimentos.py`): el centro del
cubo, los 8 vértices y 20 puntos uniformes con semilla 2026. Se usan varios
porque el método es local y el problema no es convexo.

## Referencias

- Lakdawala et al. (2025): modelo de superficie de respuesta (ecuaciones 8 y 9).
- Nocedal y Wright (2006), *Numerical Optimization*: capítulo 18 (SQP),
  sección 16.2 (solución directa del sistema KKT) y capítulo 12 (condiciones
  KKT y de segundo orden).
- Kraft (1988): algoritmo SLSQP. Lawson y Hanson (1995): solución del
  subproblema por mínimos cuadrados. Virtanen et al. (2020): SciPy.
- Harris et al. (2020): NumPy. Hunter (2007): Matplotlib.
