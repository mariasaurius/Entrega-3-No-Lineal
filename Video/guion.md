# Guion del video

Duración objetivo: 17 a 18 minutos (el enunciado pide entre 15 y 20). El orden
es el del documento técnico. Cada escena tiene lo que se ve en pantalla y el
texto que se narra. El texto es un borrador: cámbialo para que suene a ti.

Convenciones: **[A]** escena animada con Manim, **[F]** imagen fija o captura
con zoom. Los tiempos son aproximados; el clip se ajusta a la duración real del
audio.

| # | Escena | Sección del informe | Tiempo |
|---|---|---|---|
| 1 | Colombia sin red eléctrica | 1. Contexto | 0:50 |
| 2 | Una central pico-hidroeléctrica | 1. Contexto | 0:50 |
| 3 | Pelton frente a Turgo y el artículo | 1. Antecedentes | 1:15 |
| 4 | Qué es la eficiencia hidráulica | 1. Qué se optimiza | 1:00 |
| 5 | Las tres variables y sus rangos | 1. Decisiones | 0:50 |
| 6 | Variables codificadas y modelo definitivo | 2. Formulación | 1:30 |
| 7 | Una superficie que no es convexa | 3. Propiedades | 1:10 |
| 8 | Por qué LICQ, KKT y segundo orden | 3. KKT | 2:15 |
| 9 | El algoritmo, línea por línea | 4. Algoritmo | 2:15 |
| 10 | Los 27 conjuntos activos | 4. Método de referencia | 0:55 |
| 11 | El código | 5. Implementación | 1:00 |
| 12 | SLSQP en acción | 6. Resultados | 1:15 |
| 13 | Verificación de la solución | 7. Verificación | 1:20 |
| 14 | Análisis complementario | 8. Complementario | 1:10 |
| 15 | La turbina óptima y conclusiones | 9. Conclusiones | 1:00 |
| | **Total** | | **18:35** |

Si al grabar se pasa de 19 minutos, se recorta en las escenas 5, 11 y 14.

---

## 1. Colombia sin red eléctrica [A]

**Se ve:** el mapa de Colombia aparece dibujándose. Al lado, cien casillas
que representan viviendas: 93 se encienden y 7 quedan en rojo. Aparece la
cifra 93,12 % y, debajo, la fuente. Las casillas no indican ubicación
geográfica.

**Narración:**
Hola, soy [tu nombre]. Este es el proyecto final de Programación No Lineal.
En Colombia, la cobertura de energía eléctrica es del 93 por ciento de las
viviendas. Eso quiere decir que cerca de siete de cada cien viviendas todavía
no tienen electricidad. Casi todas están en zonas rurales y apartadas, las
llamadas Zonas No Interconectadas, donde llevar la red nacional es muy costoso.

> Fuente en pantalla: UPME, Índice de Cobertura de Energía Eléctrica 2024.
> Pendiente de confirmar antes de grabar: si se quiere decir qué fracción del
> territorio son las Zonas No Interconectadas (el IPSE habla de cerca de la
> mitad), hay que verificar la cifra exacta en la fuente.

## 2. Una central pico-hidroeléctrica [A]

**Se ve:** una quebrada baja por una montaña. Parte del agua entra a una
tubería, cae, sale por una boquilla como un chorro y hace girar un rodete. Un
generador se enciende y se ilumina una casa. Aparece "menos de 5 kW".

**Narración:**
Una solución para esos lugares son las centrales pico-hidroeléctricas:
instalaciones muy pequeñas, de menos de cinco kilovatios, que aprovechan una
caída de agua. El agua baja por una tubería, sale por una boquilla como un
chorro a alta velocidad y golpea los álabes de un rodete, que gira y mueve un
generador.
En estas centrales el caudal y la altura los pone el sitio: no se puede
conseguir más agua ni más caída. La única forma de obtener más energía es
aprovechar mejor la que ya llega. Por eso importa cada punto de eficiencia.

## 3. Pelton frente a Turgo y el artículo [A + F]

**Se ve:** dos rodetes esquemáticos girando, lado a lado. En el Pelton el
chorro entra de frente y se parte en dos. En el Turgo entra de lado y sale por
el otro. Etiqueta "esquema". Luego, las fotos reales de los rodetes impresos
en 3D (Figura 3 del artículo) y el montaje (Figura 2). Después, la página del
artículo con zoom, y se subraya la frase donde concluyen que el Turgo es más
eficiente.

**Narración:**
En este rango de potencia se usan dos tipos de rodete de impulso. En el
Pelton, el chorro golpea la cuchara de frente y se divide en dos. En el Turgo,
el chorro entra por un lado del rodete y sale por el otro.
El trabajo se basa en un artículo de Lakdawala y coautores, de 2025. Ellos
construyeron los dos rodetes con álabes impresos en 3D y hicieron ochenta
ensayos, con una cabeza constante de diez metros.
En sus datos, el Turgo alcanzó las mayores eficiencias, y los autores concluyen
que es el más eficiente de los dos. Por eso este trabajo se centra en el rodete
Turgo.

> Animado: los dos esquemas, las Figuras 2 y 3 y las eficiencias máximas
> (0,7165 frente a 0,6925, Tabla 6). Opcional: con el PDF del artículo se puede
> añadir la página con zoom y la frase subrayada.

## 4. Qué es la eficiencia hidráulica [A]

**Se ve:** una barra azul que representa la potencia del agua, con la fórmula
ρ g Q H. Una parte se convierte en una barra verde, la potencia en el eje,
T·ω. El resto se desprende como salpicaduras. Se arma la fracción η = P_d/P_h
y la barra marca 70 %.

**Narración:**
Lo que se quiere maximizar es la eficiencia hidráulica. El agua trae cierta
potencia, que depende del caudal y de la altura. El eje del rodete entrega
otra, que es el torque por la velocidad de giro. La eficiencia es la división
entre las dos.
Una eficiencia de cero punto siete significa que el setenta por ciento de la
potencia del agua se convierte en potencia útil. El resto se pierde en
salpicaduras, en la dispersión del chorro y en fricción.

## 5. Las tres variables y sus rangos [A]

**Se ve:** vista superior de la boquilla y los álabes (el esquema del
informe). Se mueve el ángulo entre 90° y 95°, luego el diámetro del chorro
entre 10 y 14 mm, luego la distancia entre 40 y 60 mm. Al final, una o dos
boquillas.

**Narración:**
Hay tres decisiones. El ángulo de la boquilla, entre noventa y noventa y cinco
grados. El diámetro de la boquilla, entre diez y catorce milímetros. Y la
distancia entre la boquilla y el álabe, entre cuarenta y sesenta milímetros.
Esos rangos son los que ensayaron los autores, y son las restricciones del
problema.
También está el número de boquillas, que puede ser una o dos. Como solo tiene
dos valores, se resuelve un problema para cada uno y se comparan los
resultados.

## 6. Variables codificadas y modelo definitivo [A]

**Se ve:** la fórmula no muestra cómo depende η de las variables; aparece el
polinomio cuadrático del artículo. La caja física (grados y milímetros) se
transforma en el cubo de −1 a 1. Un punto se evalúa mal en unidades físicas
(valor absurdo, en rojo) y bien en codificadas (66,19 %, en verde). Al final,
el problema en forma estándar.

**Narración:**
La fórmula de la eficiencia sirve para medirla, pero no dice cómo cambia con
el ángulo, el diámetro o la distancia. Para eso los autores ajustaron a sus
ensayos un modelo empírico: un polinomio de grado dos, uno para cada número de
boquillas.
Aquí está el hallazgo más importante de la segunda entrega. Los coeficientes
del artículo no están en grados y milímetros, sino en variables codificadas,
que valen menos uno en el extremo inferior del rango y uno en el superior. Si
se evalúa el polinomio en unidades físicas, da valores sin sentido. En
variables codificadas, el punto que reportan los autores da exactamente su
eficiencia: sesenta y seis coma diecinueve por ciento.
El modelo definitivo queda así: minimizar el negativo de la eficiencia, que es
una función cuadrática, con las tres variables entre menos uno y uno. Son seis
restricciones de cota.

## 7. Una superficie que no es convexa [A]

**Se ve:** la matriz G y sus tres valores propios, dos negativos y uno
positivo. La superficie de eficiencia sobre una cara del cubo, girando: se ve
que sube hacia los bordes. Aparecen los tres puntos KKT.

**Narración:**
Antes de escoger un algoritmo hay que entender la forma del problema. La
segunda derivada de la función objetivo es una matriz constante, y sus valores
propios tienen signos distintos: dos negativos y uno positivo. La matriz es
indefinida, y eso quiere decir que el problema no es convexo.
En la práctica significa que puede haber varios mínimos locales, y que el
óptimo tiende a quedar en los bordes de la región. Un método que solo ve lo
que pasa cerca de un punto puede quedarse en una solución que no es la mejor.

## 8. Por qué LICQ, KKT y segundo orden [A]

**Se ve:** una cadena de tres eslabones que se arma: LICQ → KKT → segundo
orden. Para cada uno, un dibujo sobre el cubo. LICQ: las normales de las caras
activas, siempre perpendiculares. KKT: en el óptimo, el gradiente empuja
contra dos paredes y los multiplicadores son la fuerza de cada pared; en la
variable libre, la derivada es cero. Segundo orden: en un punto la curva hacia
la variable libre abre hacia arriba (mínimo) y en otro hacia abajo (no es
mínimo).

**Narración:**
El análisis teórico tiene tres pasos, y cada uno responde una pregunta.
Primero, la LICQ. Pide que los gradientes de las restricciones activas sean
linealmente independientes. Aquí las restricciones son las caras de un cubo, y
sus normales siempre son perpendiculares entre sí, así que se cumple en todo
punto. ¿Para qué sirve? Garantiza que cualquier mínimo local cumple las
condiciones KKT. Sin ella, el óptimo podría no aparecer entre los candidatos.
Segundo, las condiciones KKT. Dicen que, en una solución, la función ya no
puede mejorar sin salirse de la región. En una variable que está en el
interior, la derivada debe ser cero. En una variable que está en una cota, la
función empuja contra esa pared, y el multiplicador de Lagrange mide con qué
fuerza. Los multiplicadores no pueden ser negativos, y solo son distintos de
cero en las cotas activas.
Pero las condiciones KKT son necesarias, no suficientes. Como el problema no
es convexo, un punto KKT puede ser un mínimo o no serlo. Por eso el tercer
paso son las condiciones de segundo orden: se mira la curvatura solo en las
variables libres. Si es positiva, el punto es un mínimo local estricto. Si es
negativa, no lo es.
De aquí sale un resultado que se confirma después: en toda solución, el ángulo
y la distancia deben estar en una cota, y el diámetro sí puede quedar en un
valor intermedio.

## 9. El algoritmo, línea por línea [A]

**Se ve:** a la izquierda, el pseudocódigo, que aparece línea a línea y se
resalta la línea activa. A la derecha, el dibujo de esa línea: el modelo
cuadrático convexo sobre el punto actual, su mínimo dentro del cubo, el paso,
la comprobación de Armijo y la matriz B que se actualiza.

**Narración:**
El algoritmo principal es programación cuadrática secuencial, con la
implementación SLSQP de SciPy. La idea es reemplazar un problema difícil por
una sucesión de problemas fáciles.
Se parte de un punto inicial y de una matriz B, que al comienzo es la
identidad.
En cada iteración se arma un subproblema: una función cuadrática que aproxima
a la objetivo alrededor del punto actual, con las mismas cotas. Ese
subproblema sí es convexo, porque B siempre es definida positiva.
Al resolverlo se obtiene una dirección, que es de descenso.
Luego se decide cuánto avanzar. Se prueba el paso completo, y se acepta si la
función baja lo suficiente: esa es la condición de Armijo. Si no, el paso se
reduce.
Después se actualiza B con la fórmula BFGS, usando cuánto cambió el gradiente.
Aquí hay una dificultad. Como la Hessiana real es indefinida, la condición de
curvatura que BFGS necesita puede fallar. SLSQP lo resuelve con la versión
amortiguada de Powell, que corrige la actualización para que B siga siendo
definida positiva.
El costo es que el método no ve la curvatura negativa: llega a puntos KKT,
pero no distingue por sí solo si son mínimos. Y es un método local. Por eso se
ejecuta desde veintinueve puntos iniciales: el centro, los ocho vértices y
veinte puntos al azar.

## 10. Los 27 conjuntos activos [A]

**Se ve:** el cubo con sus 27 regiones (interior, 6 caras, 12 aristas, 8
vértices). Se iluminan una por una. Unas se apagan en gris ("no factible"),
otras en rojo ("multiplicador negativo"). Quedan tres puntos; el mejor se
convierte en estrella.

**Narración:**
Para saber si el resultado es el óptimo global se usa un segundo método, de
referencia. Cada variable puede estar en su cota inferior, en la superior o
libre. Con tres variables son veintisiete combinaciones.
En cada una, las condiciones KKT se vuelven un sistema lineal, que se resuelve
de forma directa. Se descartan las soluciones que se salen del cubo y las que
tienen un multiplicador negativo.
Lo que queda son todos los puntos KKT del problema. El mínimo global tiene que
ser uno de ellos, así que el mejor de la lista es el óptimo global,
certificado.

## 11. El código [F con resaltado]

**Se ve:** la lista de archivos. Luego la llamada a `minimize`, con cada
argumento resaltado mientras se nombra. Al final, el comando de ejecución y la
carpeta de resultados.

**Narración:**
El código está en Python, en cuatro archivos. Uno tiene el modelo: los
coeficientes, la función, el gradiente exacto y las funciones de verificación.
Otro tiene la enumeración. Otro ejecuta SLSQP. Y el último corre todos los
experimentos y genera las tablas y las figuras del informe.
La llamada a SciPy tiene cuatro decisiones. El método, SLSQP. El gradiente
exacto, en lugar de diferencias finitas. Las cotas. Y la tolerancia, diez a la
menos doce, mucho más estricta que la que trae por defecto; más adelante se ve
por qué.
SciPy no devuelve los multiplicadores de las cotas, así que los multiplicadores
y el residuo KKT se calculan con código propio.

## 12. SLSQP en acción [A]

**Se ve:** el mapa de eficiencia con las trayectorias avanzando desde el
centro y los vértices; al lado, el residuo KKT cayendo. Se marcan las tres
etapas. Luego, el conteo: 27 y 2.

**Narración:**
Estos son los resultados con dos boquillas. Cada línea es una ejecución desde
un punto inicial distinto.
Se ven tres etapas. Al principio los pasos son muy cortos, porque la matriz B
empieza en la identidad y todavía no conoce la escala del problema. Después el
método encuentra las cotas: primero la del ángulo y luego la de la distancia.
Al final solo queda por ajustar el diámetro, y el residuo KKT cae hasta la
precisión de la máquina.
Las cincuenta y ocho ejecuciones terminaron con éxito, en unas doce
iteraciones cada una y sin salir nunca de la región factible. Con dos
boquillas, veintisiete llegan al óptimo global y dos se quedan en un mínimo
local, en la esquina opuesta.

## 13. Verificación de la solución [A]

**Se ve:** el cubo con la solución. El gradiente descompuesto en dos flechas
contra las paredes del ángulo y la distancia, con los valores de los
multiplicadores. La tabla de las cuatro condiciones KKT se va marcando. Luego,
los multiplicadores en unidades físicas. Al final, la lista de tres puntos KKT
y la estrella.

**Narración:**
La solución se verifica sin depender de SciPy. Es factible. El residuo KKT es
menor que diez a la menos doce. Están activas dos cotas, la del ángulo y la de
la distancia, y sus multiplicadores son positivos. En la variable libre, el
diámetro, la curvatura es positiva, así que es un mínimo local estricto.
Los multiplicadores dicen cuánto mejoraría la eficiencia si se relajara cada
cota: uno coma seis puntos por cada grado menos de ángulo, y cerca de cero coma dos por
cada milímetro menos de distancia. El ángulo es lo que más limita. Eso no es
una recomendación de usar ochenta y nueve grados, porque el modelo no vale
fuera del rango ensayado; indica dónde valdría la pena hacer nuevos ensayos.
¿Y es el óptimo global? Sí. La enumeración encontró todos los puntos KKT, y
este es el mejor. Los dos métodos, que son independientes, coinciden.

## 14. Análisis complementario [A + F]

**Se ve:** tres bloques. Uno: con la tolerancia por defecto, once puntos
finales se marcan en rojo aunque SciPy dice "éxito". Dos: la curva de
eficiencia contra el diámetro, casi plana, con los puntos de 10, 12 y 14 mm.
Tres: el punto de los autores y el óptimo sobre el mapa, con una flecha y la
diferencia.

**Narración:**
Tres análisis adicionales. Primero, la tolerancia. Con el valor por defecto de
SciPy, once de las cincuenta y ocho ejecuciones reportan éxito en puntos que
no cumplen las condiciones KKT. El estado de terminación de una biblioteca no
reemplaza la verificación.
Segundo, el diámetro. El óptimo matemático es diez coma sesenta y siete
milímetros, que no es un diámetro ensayado. Pero la eficiencia casi no cambia
con el diámetro: con la boquilla de diez milímetros se pierden solo tres
centésimas de punto.
Tercero, la comparación con los autores. La configuración que ellos reportan
tiene una eficiencia predicha de sesenta y seis coma diecinueve por ciento, y
no es un punto KKT de este problema. El óptimo del mismo modelo es cinco coma
siete puntos más alto. Ellos usaron otro procedimiento y pudieron tener otros
criterios; lo que se puede afirmar es que esa configuración no maximiza el
modelo de eficiencia.

## 15. La turbina óptima y conclusiones [A]

**Se ve:** el rodete Turgo esquemático con dos boquillas a 90°, de 10 mm y a
40 mm. El agua sale, golpea los álabes y el rodete gira. Aparecen los valores
y "71,9 % (predicho por el modelo)". Luego, tres conclusiones en texto.

**Narración:**
La solución es esta: dos boquillas, a noventa grados, a cuarenta milímetros
del álabe, con una eficiencia predicha de setenta y uno coma nueve por ciento.
En la práctica, la boquilla de diez milímetros da casi lo mismo.
Tres conclusiones. Trabajar en variables codificadas fue lo que hizo correcta
la formulación. Como el problema no es convexo, un método local no basta por
sí solo: hizo falta combinar varios puntos iniciales con la enumeración para
certificar el óptimo global. Y este es el óptimo de un modelo empírico, no una
medición de la turbina: el siguiente paso sería ensayar esa configuración.
Gracias.

---

# Añadidos para llegar a 15 minutos

Cinco tramos cortos. Cada uno se graba en un audio aparte, con el nombre que
se indica, y se guarda en `Video/audio/`.

## 0. Presentación (antes de la escena 1) — audio `00.m4a`

**Se ve:** el título del proyecto, el curso y la universidad. Luego, el
recorrido del video en siete pasos que aparecen uno por uno.

**Narración:**
Este video resume mi proyecto final de Programación No Lineal: la optimización
de la eficiencia hidráulica de una turbina Turgo, a partir de un modelo de
superficie de respuesta.
El recorrido es el mismo del documento técnico. Primero, el contexto y el
problema. Después, la formulación. Luego, el análisis teórico con las
condiciones KKT. Después, el algoritmo y su implementación. Y al final, los
resultados, su verificación y las conclusiones.

## 6b. Cambios y supuestos (después de la escena 6) — audio `06b.m4a`

**Se ve:** a la izquierda, "Entrega 1" con el modelo en grados y milímetros,
que se tacha, y "Entrega 3" con el modelo en variables codificadas. A la
derecha, los cuatro supuestos, uno por uno.

**Narración:**
Este es el único cambio frente a la primera entrega: antes evaluaba el modelo
en grados y milímetros, y ahora lo evalúo en variables codificadas. Las
variables, la función objetivo y las seis cotas son las mismas; el cambio de
escala no altera el problema, solo lo escribe en las unidades correctas.
El modelo descansa en cuatro supuestos. Es un modelo empírico, ajustado a
ochenta ensayos, y solo vale dentro de los rangos ensayados. Los coeficientes
se toman como fijos. El diámetro se trata como continuo, aunque solo se
ensayaron diez, doce y catorce milímetros. Y la cabeza es constante, de diez
metros.

## 9b. Por qué SLSQP (después de la escena 9) — audio `09b.m4a`

**Se ve:** dos columnas, "Ventajas" y "Limitaciones", que se llenan una línea
a la vez. Abajo, la respuesta a cada limitación.

**Narración:**
¿Por qué este método? Tiene tres ventajas para este problema. No necesita
convexidad, porque trabaja con una matriz definida positiva. Solo necesita la
función y su gradiente, que conozco de forma exacta. Y trata las cotas dentro
del subproblema, así que todos los iterados son factibles.
También tiene limitaciones. Es un método local: el punto donde termina depende
del punto inicial. Y el mensaje de terminación exitosa no certifica un punto
KKT, ni devuelve los multiplicadores de las cotas.
Por eso lo ejecuto desde veintinueve puntos iniciales para cada número de
boquillas, verifico las condiciones KKT con código propio y comparo con el
método de referencia.

## 11b. El código corriendo (después de la escena 11) — video `11b.mp4`

**Se graba la pantalla con tu voz** (con la herramienta Recortes de Windows:
Win + Mayús + R, o con OBS). Pasos:

1. Abre una terminal en la carpeta `Codigo` y ejecuta `python experimentos.py`.
2. Mientras corre, di: "Con un solo comando se ejecuta todo: la verificación
   del modelo, la enumeración de los veintisiete conjuntos activos, las
   cincuenta y ocho ejecuciones de SLSQP y el análisis complementario."
3. Abre `resultados/resumen.txt` y muestra la sección 3: "Aquí están el estado
   de terminación, las iteraciones, las evaluaciones y el residuo KKT."
4. Baja a la sección 4: "Y aquí el criterio de éxito: todas las ejecuciones
   terminan en un punto de la lista de referencia, y la mejor coincide con el
   óptimo global."
5. Abre la carpeta `resultados` y muestra los archivos CSV y una figura: "Las
   tablas y figuras del informe salen de estos archivos."

Duración: cerca de un minuto.

## 12b. Tabla de resultados (después de la escena 12) — audio `12b.m4a`

**Se ve:** una tabla con una columna para una boquilla y otra para dos. Las
filas aparecen una por una: ejecuciones, terminación exitosa, iteraciones,
evaluaciones, tiempo, residuo KKT, violación de cotas y a qué punto llegan.

**Narración:**
Estos son los resultados de las cincuenta y ocho ejecuciones. Todas terminan
con estado cero, es decir, terminación exitosa. En promedio necesitan cerca de
doce iteraciones, con máximo de quince para una boquilla y diecisiete para
dos. En cada iteración se evalúa una vez la función y una vez el gradiente:
la búsqueda lineal siempre aceptó el paso completo. Cada ejecución tarda
menos de un milisegundo.
El residuo KKT en los puntos finales es prácticamente cero, y ninguna cota se
viola en ningún iterado.
Con una boquilla, veinticinco ejecuciones llegan al óptimo global y cuatro a
otro mínimo local. Con dos boquillas, veintisiete llegan al óptimo global y
dos al otro mínimo. Ninguna termina fuera de la lista de referencia.
