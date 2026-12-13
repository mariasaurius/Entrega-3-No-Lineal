# Optimización no lineal de la eficiencia hidráulica de una turbina Turgo pico-hidro

Tercera entrega del proyecto final de Programación No Lineal (Universidad
Nacional de Colombia, sede Medellín, 2026-2): informe técnico en LaTeX y
código en Python.

## Descripción

Se maximiza el modelo de superficie de respuesta de la eficiencia hidráulica
de un rodete Turgo, tomado de Lakdawala et al. (2025), para una y dos
boquillas. Las variables de decisión son el ángulo de la boquilla (90° a 95°),
el diámetro de la boquilla (10 a 14 mm) y la distancia boquilla-álabe
(40 a 60 mm).

En variables codificadas el problema es un programa cuadrático no convexo con
seis cotas. Se resuelve con dos métodos:

- **Algoritmo principal:** programación cuadrática secuencial con la
  implementación SLSQP de SciPy, desde 29 puntos iniciales.
- **Método de referencia:** enumeración de los 27 conjuntos activos con
  solución directa del sistema KKT, que certifica el óptimo global.

## Resultado

| | Una boquilla | Dos boquillas |
|---|---|---|
| Ángulo de la boquilla | 90° | 90° |
| Diámetro de la boquilla | 11.68 mm | 10.67 mm |
| Distancia boquilla-álabe | 40 mm | 40 mm |
| Eficiencia predicha | 69.41 % | 71.90 % |

El óptimo es la configuración con dos boquillas. Son valores predichos por un
modelo empírico, válido solo dentro de los rangos ensayados.

## Contenido del repositorio

| Carpeta o archivo | Contenido |
|---|---|
| [`Codigo/`](Codigo) | Código en Python y sus instrucciones de ejecución ([README](Codigo/README.md)) |
| [`Codigo/resultados/`](Codigo/resultados) | Tablas (CSV), figuras y resumen que genera el código |
| `main.tex` | Archivo principal del informe |
| `Secciones/` | Una sección del informe por archivo |
| `Config/` | Preámbulo, portada y fuentes del informe |
| `Imágenes/` | Figuras del informe |

## Cómo reproducir los resultados

```
cd Codigo
pip install -r requirements.txt
python experimentos.py
```

Se necesita Python 3.11 o posterior. Los detalles están en
[`Codigo/README.md`](Codigo/README.md).

## Cómo compilar el informe

El informe se compila con XeLaTeX a partir de `main.tex` (por ejemplo, en
Overleaf).

## Referencia principal

Lakdawala, H. N., Patel, V. K., Bakhru, G. P. y Modi, D. N. (2025).
Performance optimization of low-head vertical axis impulse turbine runners for
nozzle angle, nozzle diameter, and nozzle standoff distance using response
surface methodology. *Journal of Thermal Engineering*, 11(5), 1392-1419.
https://doi.org/10.14744/thermal.0000983
