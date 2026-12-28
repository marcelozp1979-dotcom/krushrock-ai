# TASKS.md — Cola de trabajo

Estados: `PENDIENTE` · `EN CURSO` · `HECHA` · `BLOQUEADA`

El agente trabaja **en orden**, de arriba hacia abajo. No reordena la cola.
Reglas del ciclo en `WORKFLOW.md`. Prohibiciones en `WORKFLOW.md` sección 6.

Última actualización: 13-oct-2026

---

## T-01 · Corregir el conteo de flota en el ranking · HECHA

**Problema:** en `app/services/recommender.py`, la función `_rank_key` ordena por
`r["n_units"] * len(r["equipos"])`. Eso multiplica unidades por etapas, así que "2 mandíbulas
solas" (=2) le gana a "1 mandíbula + 1 cono + 1 seleccionadora" (=3), aunque la segunda sea
mejor solución.

**Qué hacer:** que el criterio compare el número real de máquinas del circuito, no el producto.

**Cómo se sabe que quedó bien:** test que arme los dos casos anteriores y verifique que gana
el tren de 3 etapas con 1 unidad cada una. Los 235 tests existentes siguen verdes.

**Referencia:** REQUISITOS.md RF-7.

---

## T-02 · Mensaje claro cuando el volumen pedido es imposible · HECHA

**Problema:** cuando ningún circuito alcanza el volumen en el plazo, el usuario recibe un
resultado vacío o confuso.

**Qué hacer:** devolver el tph requerido, el tph máximo alcanzable con la mejor configuración,
y las salidas concretas: cuántos meses más, cuántas horas más de jornada, o cuántos equipos más
harían falta. Texto entendible por alguien sin formación técnica.

**Cómo se sabe que quedó bien:** test con un caso deliberadamente imposible (volumen enorme,
plazo corto) que verifique que la respuesta trae los tres números y no viene vacía.

**Referencia:** REQUISITOS.md RF-8.

---

## T-03 · Módulo único de reglas de descarte (Etapa 2 del Plan Maestro) · HECHA

**Qué hacer:** crear `app/services/selection_rules.py` que concentre, en un solo lugar, todas
las reglas físicas que descartan un equipo. Cada regla debe devolver: si pasa o no, y **un motivo
en lenguaje simple** que se pueda mostrar al usuario.

Reglas mínimas a implementar (las tres primeras ya existen dispersas en `recommender.py`; moverlas
aquí sin cambiar su comportamiento):

1. Boca de entrada ≥ tamaño máximo real de la roca.
2. Razón de reducción por etapa dentro del límite del tipo de chancador.
3. La seleccionadora soporta el caudal y la malla pedida.
4. **Nueva:** un cono debe poder trabajar cerca del **80%** de su alimentación máxima
   (choke feed). Si quedaría muy por debajo, se descarta o se advierte.
5. **Nueva:** calce de cámara del cono con la alimentación: 90–100% pasante de la boca,
   40–60% a mitad de cámara, 0–10% del CSS.

**Importante:** las reglas 4 y 5 son nuevas y pueden cambiar qué equipos se recomiendan.
Implementarlas primero como **advertencia** (no descartan), y dejar anotado en `MEMORY.md`
qué casos cambiarían si pasaran a descartar. La decisión de activarlas la toma Marcelo.

**Cómo se sabe que quedó bien:** tests unitarios de cada regla por separado, con un caso que
pasa y uno que no. Los 235 tests existentes siguen verdes.

**Referencia:** REQUISITOS.md RF-5 · NOTAS_SELECCION_EQUIPOS.md · PLAN_MAESTRO.md Etapa 2.

---

## T-04 · Eliminar el catálogo duplicado del frontend · HECHA

**Problema:** `krushrock-app/src/.../catalogo.js` tiene una copia local de equipos (`EQ_LOCAL`)
que puede desincronizarse del backend.

**Qué hacer:** que el frontend consuma únicamente el catálogo del backend. Eliminar la copia local.

**Cuidado:** si algún componente depende de `EQ_LOCAL` para renderizar antes de que responda la
API, resolverlo con un estado de carga, no reintroduciendo datos locales.

**Cómo se sabe que quedó bien:** no queda ninguna referencia a `EQ_LOCAL` en el código.
Los tests siguen verdes. (El frontend no tiene tests automáticos: dejar anotado en `MEMORY.md`
que requiere prueba visual de Marcelo antes de integrar.)

**Referencia:** REQUISITOS.md RC-4.

---

## T-05 · Documentar las reglas del recommender que hoy no tienen fuente · HECHA

**Problema:** `recommender.py` tiene constantes decididas sin referencia escrita:
`capR = 0.80` (factor de capacidad efectiva), `_MAX_RATIO` (razones de reducción por tipo),
`_P100_FACTOR`, `_JAW_ONLY_MIN_MM = 50`, `_JAW_SCREEN_MIN_MM = 20`, `HOURS_PER_MONTH = 500`.

**Qué hacer:** para cada constante, agregar un comentario con su justificación y su fuente si
existe. Las que **no** tengan fuente identificable se listan en `MEMORY.md` bajo
"BLOQUEOS PARA MARCELO" para que él confirme o corrija el valor.

**No cambiar ningún valor.** Esta tarea es solo de documentación.

**Cómo se sabe que quedó bien:** todas las constantes comentadas; lista de las sin fuente en
`MEMORY.md`. Los tests siguen verdes.

**Referencia:** REQUISITOS.md RF-10.

---

## T-06 · Conectar las dos reglas de conos al recommender (cierra T-03) · HECHA

**Problema:** `check_cone_choke_feed` y `check_cone_chamber_fit` existen en
`app/services/selection_rules.py` con sus tests, pero `recommender.py` **no las importa ni las
llama**. Son código muerto: nunca producen una advertencia en el flujo real.

**Qué hacer:**

1. Importarlas y llamarlas en `recommender.py` donde se evalúa cada cono candidato.
2. Su resultado **no descarta** el equipo: se acumula el mensaje en una lista de advertencias
   que viaja con el resultado, para que el usuario pueda verla.
3. Anotar en `MEMORY.md` cuántos casos de los tests existentes generarían advertencia si las
   reglas pasaran a descartar. Eso es lo que Marcelo necesita para decidir si las activa.

**Cómo se sabe que quedó bien:** un test que simule un caso con cono sub-alimentado y verifique
que la advertencia aparece en el resultado. Los 262 tests existentes siguen verdes.

**Referencia:** REQUISITOS.md RF-5 · MEMORY.md B-05.

---

## T-07 · Horas de operación como dato de entrada · HECHA

**Qué hacer:** `HOURS_PER_MONTH = 500` deja de ser constante. Pasa a ser un campo que el usuario
puede ingresar en la simulación, con 500 h/mes como valor por defecto. El valor usado debe
aparecer en el PDF de propuesta como supuesto declarado.

**Cómo se sabe que quedó bien:** test que corra el mismo caso con 500 y con 400 h/mes y verifique
que el plazo calculado cambia en la proporción correcta.

**Referencia:** DECISIONS.md D-12.

---

## T-08 · Revisar el criterio de calce de cámara del cono · HECHA

**Problema:** `check_cone_chamber_fit` implementa un criterio simplificado (P80 de alimentación
entre 40% y 90% de la boca) que **no es** el acordado en D-05: 90–100% pasante de la boca,
40–60% a mitad de cámara, 0–10% del CSS.

**Qué hacer:** implementar el criterio real usando la curva granulométrica completa de la
alimentación, no solo el P80. Si falta el dato de "punto medio de cámara" por modelo, decirlo
y dejarlo anotado en vez de aproximarlo.

**Referencia:** DECISIONS.md D-05 · MEMORY.md B-05.

---

## T-09 · Umbral de mandíbula sola: de constante global a dato por modelo · HECHA

**Problema:** `_JAW_ONLY_MIN_MM = 50` es una constante única para todas las mandíbulas. En la
realidad cada modelo tiene un tamaño mínimo de producto útil distinto, según su cámara.

**Qué hacer:**

1. Agregar el campo `min_product_mm` a cada mandíbula del catálogo (`app/routers/equipment.py`),
   con estos valores confirmados por Marcelo:

   | Modelo | `min_product_mm` |
   |---|---|
   | J-960 | 50 |
   | J-1160 | 50 |
   | J-1170 | 75 |
   | J-1175 | 75 |
   | J-1280 | 75 |
   | J-1480 | 100 |

2. En `recommender.py`, reemplazar el uso de `_JAW_ONLY_MIN_MM` por el campo del equipo.
3. Para las mandíbulas del catálogo que **no** tienen este dato (las 14 restantes, sin manual),
   no inventar un valor: dejar el campo en `None` y aplicar el comportamiento actual, anotando
   en `MEMORY.md` cuáles quedaron sin dato.

**Cómo se sabe que quedó bien:** test que verifique que un J-1480 no se propone solo para un
producto de 60 mm, y que un J-960 sí. Los 262 tests existentes siguen verdes.

**Cuidado:** esta tarea toca el catálogo. Los valores de la tabla son de Marcelo y no se
modifican ni se extrapolan a otros modelos.

**Referencia:** DECISIONS.md D-14.

---

## T-10 · Corregir los datos del C-1540 en el catálogo · HECHA · regresión en test_casos_reales reportada en MEMORY.md

**Problema:** el catálogo declara valores que no coinciden con el manual oficial. El software
sobreestima la capacidad de la máquina hasta en un 36% y permite cerrar el cono al doble de lo
que admite.

**Qué hacer:** en `app/routers/equipment.py`, entrada `C-1540`, reemplazar por los valores del
manual (configuración excéntrico largo, cóncavo Medium Coarse — ver DECISIONS.md D-15):

| Campo | Valor actual | Valor correcto |
|---|---|---|
| `css_min_mm` | 10 | **19** |
| `css_max_mm` | 44 | **32** |
| `cap_min_tph` | 150 | **125** |
| `cap_max_tph` | 300 | **220** |
| `feed_max_mm` | 215 | **160** |

Agregar además la curva real de capacidad:

```
"curves": {"css": [19, 22, 25, 28, 32], "tph": [135.0, 160.0, 170.0, 180.0, 190.0]}
```

(punto medio de cada rango de la Tabla 3.4, mismo criterio que se usó con las mandíbulas)

Y la fuente:

```
"capacity_source": "Manual Terex Finlay C-1540 Rev 2.7 (16-04-2025), Tabla 3.4 p.3-14 — excéntrico largo, cóncavo Medium Coarse; punto medio de rangos"
```

**Cuidado:** este cambio va a alterar qué equipos recomienda el sistema en casos que hoy usan
el C-1540. Es lo correcto, pero hay que revisar qué tests de validación cambian de resultado y
**no ajustar los casos de validación para que calcen** — si un caso se rompe, se reporta.

**Cómo se sabe que quedó bien:** los tests de coherencia del catálogo siguen verdes y el C-1540
aparece con `capacity_source`. Anotar en `MEMORY.md` qué casos cambiaron de resultado.

**Referencia:** `docs/DATOS_MANUAL_C-1540.md` · DECISIONS.md D-15 · REQUISITOS.md RF-10.

---

## T-11 · Digitalizar las curvas de producto del C-1540 · HECHA
*(digitalizadas el 17-ago en `docs/DATOS_MANUAL_C-1540.md`; cargadas al catálogo en T-19)*

**Problema:** las curvas de producto del manual (Tablas 3.5, 3.8, 3.11, 3.14) son **gráficos**,
no tablas. Las lecturas que hay en `docs/DATOS_MANUAL_C-1540.md` son aproximadas (±5 puntos) y
**no deben cargarse al catálogo tal cual**.

**Qué hacer:** digitalizar la curva de la Tabla 3.5 (excéntrico largo) leyendo el % pasante de
cada una de las 5 curvas en los tamaños de tamiz del eje: 1,18 · 1,70 · 2,36 · 3,35 · 5,0 · 6,3 ·
10 · 14 · 20 · 28 · 40 · 50 · 63 · 75 mm.

**No estimar ni interpolar valores que no se puedan leer del gráfico.** Si un punto no es
legible, dejarlo fuera y anotarlo.

**Hallazgo a verificar:** la razón P80/CSS crece de ~0,98 (CSS 19) a ~1,46 (CSS 32). Si la
digitalización lo confirma, significa que la curva normalizada única del motor pierde precisión
al abrir el CSS, y hay que anotarlo en `PENDIENTES_PRECISION.md`.

**Referencia:** `docs/DATOS_MANUAL_C-1540.md` sección 3.

---

## T-12 · Corregir los tres conos Finlay con datos de manual · HECHA

Reemplaza y amplía T-10, que cubría solo el C-1540.

**Qué hacer:** actualizar en `app/routers/equipment.py` las entradas C-1540, C-1545 y C-1550
con los valores de `docs/DATOS_MANUALES_CONOS.md`, cada uno con su `capacity_source`.

Cargar además la curva de capacidad del C-1550+ (15 puntos de CSS, la tabla más completa que
hay) y la del C-1540 (5 puntos). El **C-1545 no tiene tabla tph vs CSS** en su manual: solo
rangos globales. No inventarle una curva.

Marcar el **C-1554** como sin fuente: no hay manual.

**Cuidado:** los errores van en las dos direcciones. El C-1550+ pasa de 180–370 a 250–589 tph;
eso puede cambiar qué equipo gana en varios casos. Anotar en `MEMORY.md` cuáles cambiaron y
**no ajustar ningún caso de validación** para que calce.

**Referencia:** `docs/DATOS_MANUALES_CONOS.md` · `docs/PROCEDIMIENTO_EXTRACCION_MANUALES.md`.

---

## T-13 · Extraer datos de mandíbulas, seleccionadoras, scalpers, impactores y conveyor · HECHA PARCIAL
*(faltan 4 manuales: I-120, I-130RS, I-140 y 893+)*

**Qué hacer:** aplicar `docs/PROCEDIMIENTO_EXTRACCION_MANUALES.md` a los 20 manuales restantes
de `manuales/`, generando un documento por familia en `docs/`, igual que se hizo con los conos.
**No modificar el catálogo en esta tarea** — solo extraer y documentar, con la tabla
comparativa "catálogo actual vs manual" para cada modelo.

Orden sugerido por impacto:

1. **Seleccionadoras** (595, 683, 684, 694+, 696) — hoy ningún modelo tiene fuente, y es la
   mayor fuente de imprecisión según `PENDIENTES_PRECISION.md`.
2. **Mandíbulas** (J-960, J-1160, J-1170, J-1175, J-1480) — verificar los datos ya cargados y
   resolver la inconsistencia del J-1175 (bloqueo B-02).
3. **Impactores** (I-110RS, I-120, I-130RS, I-140, IC-100) — los 16 del catálogo no declaran CSS.
4. **Scalpers** (863+, 873+, 883+, 893+) — no existen en el catálogo.
5. **Conveyor** (TC-80) — no existe la categoría.

**Regla que no se rompe:** si un dato no está en el manual, no se carga. Se anota qué falta.

**Nota de rendimiento:** son ~2 GB de PDF. Conviene ejecutarlo en el computador de Marcelo
(Claude Code), no en un entorno remoto.

---

## T-14 · Reactivar los casos de validación que quedaron sin ejecutar · HECHA
*(883+ cargado; el caso de Argentina volvió a ejecutarse. El caso Mina El Pleito sigue SKIPPED a propósito — faltan specs Minyu/MEKA)*

**Contexto:** se eliminaron las sustituciones de equipos del archivo de tests (violaban la
regla 9 de CLAUDE.md). Como consecuencia, dos de los tres casos de validación real ya no se
ejecutan: sus equipos no están en el catálogo con especificaciones reales.

| Caso | Equipos que faltan | Cómo reactivarlo |
|---|---|---|
| ROM Botadero Argentina | Terex Finlay **883+** | Marcelo ya aportó el manual: `manuales/Scalpers/883+ Operations Manual Revision 5.1 (Spanish).pdf`. Cargar sus specs reales. |
| Mina El Pleito Fase 3 | **Minyu MS 4230**, **Minyu MSP 300 F**, **Minyu MOP2460D**, **MEKA 90/2000 ROS** | No hay manuales. Marcelo debe conseguirlos o el caso queda archivado. |

**Qué hacer:** cargar el 883+ al catálogo desde su manual, siguiendo
`docs/PROCEDIMIENTO_EXTRACCION_MANUALES.md`. Eso reactiva el primer caso.

**Prohibido:** sustituir el 883+ por una 694+ ni por ninguna otra seleccionadora, y
**prohibido ajustar los valores esperados** de los casos. Los números del JSON son la fuente
de verdad; si un caso falla con equipos reales, el error está en el motor.

**Referencia:** CLAUDE.md regla 9 · `tests/test_casos_reales.py`.

---

## T-15 · Capacidad de seleccionadoras por método VSMA — Etapa 1 · HECHA

**Problema:** los campos `cap_min_tph` y `cap_max_tph` de las cinco seleccionadoras del catálogo
no tienen fuente. Ningún manual publica tph porque la capacidad no es una propiedad del equipo:
depende de la malla, del material y de la eficiencia exigida.

**Qué hacer — solo los factores clásicos B a F en esta tarea:**

1. Crear `app/services/screen_capacity.py` con la fórmula del método
   (`docs/METODO_CAPACIDAD_SELECCIONADORAS.md`), calculando la capacidad **por piso**.
2. Digitalizar del paper los factores B, S, D, V, H, T, K, O, W, F. Verificar la digitalización
   contra los puntos exactos que el paper da en texto: B = 5,50 tph/ft² para malla 1" y 3,80
   para ½"; D = 1,0 / 0,9 / 0,8; V = 1,00 al 25% retenido; H = 1,00 al 40% bajo media abertura;
   F = 1,00 al 90% de eficiencia.
3. En el catálogo de seleccionadoras: **eliminar** `cap_min_tph` y `cap_max_tph`, y dejar área
   por piso, número de pisos y rpm de cribado (ya extraídos de los manuales Finlay).
4. Conectar `screen()` en el motor para que use la capacidad calculada en vez del 80% fijo.

**Fuera de alcance de esta tarea:** los factores NEA, BED, TYP, STR, TIM y RPM. Van en T-16.

**Cómo se sabe que quedó bien:** reproducir el ejemplo trabajado del paper (sección 
"Comparison of screen sizing") y obtener 13,16 tph/ft² en el piso superior y 3,97 en el
inferior, dentro de ±5%. Ese ejemplo es la prueba de que la digitalización quedó bien.
Los 285 tests existentes siguen verdes.

**Cuidado:** este cambio altera la capacidad de todos los circuitos con seleccionadora, que son
casi todos. Anotar en `MEMORY.md` qué casos cambian. **No ajustar ningún caso de validación.**

**Referencia:** `docs/METODO_CAPACIDAD_SELECCIONADORAS.md` · PENDIENTES_PRECISION.md punto 1.

---

## T-16 · Factores NEA y BED — Etapa 2 · HECHA PARCIAL
*(NEA operativo; BED devuelve 1,0 hasta tener ancho, rpm, carrera e inclinación por seleccionadora — bloqueo B-BED01)*

Los dos factores que más cambian el resultado en circuito cerrado, que es el caso habitual de
KrushRock. En el ejemplo del paper, `NEA` = 0,59 redujo la capacidad del piso inferior de
476 a 215 tph.

- **NEA** (material de tamaño cercano, ±25% de la abertura): se calcula desde la curva de
  alimentación, que el motor ya propaga completa. No requiere datos nuevos.
- **BED** (espesor de cama): requiere ancho de piso y velocidad de transporte.
  El ancho está en los manuales; la velocidad se estima desde rpm, carrera e inclinación.

**Referencia:** `docs/METODO_CAPACIDAD_SELECCIONADORAS.md` sección 2.

---

## T-17 · Aprovechamiento en vez de umbral de tamaño · HECHA

**Qué hacer:**

1. Eliminar la constante `_JAW_SCREEN_MIN_MM = 20` de `recommender.py`.
2. En su lugar, calcular desde la curva el porcentaje real de material que cae dentro del
   producto pedido para esa configuración.
3. Si el aprovechamiento queda **bajo 70%**, no descartar: devolver una advertencia con el
   número real y, si existe una configuración con cono que lo mejore, la comparación.
   Ejemplo del texto esperado: *"Esta configuración aprovecha solo el 12% del material.
   Agregando un cono terciario subiría al 80%."*
4. Eliminar también el criterio C2 de `check_cone_chamber_fit` (mitad de cámara).

**Cómo se sabe que quedó bien:** test con un caso de mandíbula + seleccionadora pidiendo
producto fino, que verifique que la configuración **no** se descarta y que la advertencia trae
el porcentaje real. Los tests existentes siguen verdes.

**No agregar costos.** El software no cotiza (DECISIONS.md D-20).

**Referencia:** DECISIONS.md D-18 y D-19.

---

## T-18 · Optimización conjunta de CSS (Etapa 3 del Plan Maestro) · HECHA

Es la función central que pidió Marcelo. Hasta ahora el CSS se deriva del producto pedido y
queda fijo; nunca se busca la mejor combinación.

**Principio (DECISIONS.md D-06):** el óptimo **no** es cerrar cada chancador al mínimo. Cerrar
la mandíbula fuerza su razón de reducción al máximo, hunde su producción y crea el cuello de
botella, aunque el cono siguiente quede holgado. Hay que evaluar el **tren completo**.

**Qué hacer:**

1. Crear `app/services/css_optimizer.py`.
2. Para un tren de equipos ya elegido, recorrer una grilla de valores de CSS por etapa, dentro
   del rango real de cada modelo (`css_min_mm` a `css_max_mm` del catálogo). Sugerencia de paso:
   2 mm, o 10 puntos por etapa, lo que dé menos combinaciones.
3. Para cada combinación, simular el tren completo con el motor de curvas existente y medir los
   **tph de los productos pedidos** (no el tph total: el material fuera de rango no cuenta).
4. Devolver la combinación que maximiza esos tph, más las siguientes mejores como alternativas.
5. Descartar combinaciones que violen las reglas de `selection_rules.py` (boca de entrada,
   razón de reducción). Las advertencias de cono no descartan, se acumulan.

**Restricciones:**

- Usar el motor de curvas existente. **No** tocar `granulometry.py` ni `equipment_models.py`.
- Si el número de combinaciones se dispara, reducir la grilla, no simplificar el modelo.
- El resultado debe traer el CSS elegido por etapa y el porqué en lenguaje simple, para poder
  mostrarlo al usuario y ponerlo en el PDF.

**Cómo se sabe que quedó bien:**

1. Test que arme un tren mandíbula + cono + seleccionadora y verifique que la combinación
   elegida produce **más tph que cerrar ambos chancadores al mínimo**. Ese es el caso que
   justifica la tarea entera.
2. Test que verifique que el CSS elegido está dentro del rango del catálogo en cada etapa.
3. Los casos de validación real siguen dentro de ±15%. **No ajustar ningún caso.**
4. Los 306 tests existentes siguen verdes.

**Referencia:** DECISIONS.md D-06 · REQUISITOS.md RF-6 · PLAN_MAESTRO.md Etapa 3.

---

## T-19 · Cargar la curva de producto real del C-1540 · HECHA

**Desbloquea T-11.** Las curvas ya están digitalizadas en `docs/DATOS_MANUAL_C-1540.md`,
sección "Curvas digitalizadas", con precisión declarada de ±3 puntos.

**Qué hacer:**

1. Convertir la tabla a curva normalizada `product_curve` del C-1540, en el formato del catálogo
   `{d/CSS: % pasante}`, usando la columna de **CSS 19 mm** como referencia — es la abertura
   donde más se opera y donde el modelo del motor es más exacto.
2. Cargarla en la entrada `C-1540` de `app/routers/equipment.py` con su fuente:
   `"product_curve_source": "Manual Terex Finlay C-1540 Rev 2.7, Tabla 3.5 p.3-14, digitalizado ±3 puntos"`.
3. **No extrapolar la curva a otros modelos de cono.** Solo el C-1540.

**Cuidado:** hoy todos los conos usan `CONE_PRODUCT_NORMALIZED`, calibrada desde un reporte
AggFlow. La curva del manual es **más gruesa en los finos**. Cambiar el C-1540 puede mover
resultados de casos de validación. Anotar cuáles cambian y **no ajustar ningún caso**.

**Hallazgo a documentar en `PENDIENTES_PRECISION.md`:** la razón P80/CSS del C-1540 crece de
~0,98 en CSS 19 a ~1,46 en CSS 32. La suposición de una curva normalizada única por tipo de
equipo pierde precisión al abrir el CSS. No es un error del motor, es una limitación conocida
del enfoque.

**Referencia:** `docs/DATOS_MANUAL_C-1540.md`.

---

## T-20 · Eliminar el motor duplicado del frontend · HECHA PARCIAL
*(engine.js eliminado; runSimulation → simulation.js; buildAnalysis → analysis.js; modo campaña deshabilitado con aviso hasta implementar en backend — ver MEMORY.md)*

**Esto es corrección, no limpieza.** `krushrock-app/src/engine.js` (672 líneas) contiene lógica
de simulación que corre en el navegador, en paralelo al backend. **Está en uso:**

- `App.jsx` importa `runSimulation`
- `components/Resultados.jsx` importa `buildAnalysis`, `coneFactor`, `calcYieldsForCSS`,
  `computeCampaign` y `campaignUnoptTime`, y los llama en las líneas 69, 127, 137 y 154.

`coneFactor` es la función que `DIAGNOSTICO_MOTOR_KRUSHROCK.md` identificó como errónea: usa
P80 = CSS × 1,40–1,90 cuando el valor real es ≈ 0,9–1,0. **Sobreestima el P80 hasta en 83%.**
Es decir, la pantalla de resultados puede estar mostrando números que el backend ya no calcula
así. El software tiene dos verdades distintas según qué pantalla se mire.

**Qué hacer:**

1. Para cada función de `engine.js` que se use, verificar si el backend ya entrega ese dato en
   la respuesta de la API. Si lo entrega, usar el dato del backend.
2. Si el backend **no** lo entrega, **no reimplementarlo en el frontend**: agregar el campo a la
   respuesta de la API y anotarlo en `MEMORY.md`.
3. Eliminar `engine.js` por completo.
4. Verificar que no quede ninguna referencia a `runSimulation`, `buildAnalysis`, `coneFactor`,
   `calcYieldsForCSS`, `computeCampaign` ni `campaignUnoptTime` en el frontend.

**Cómo se sabe que quedó bien:** no queda ninguna importación desde `engine.js` y el archivo no
existe. Los tests de backend siguen verdes. **Requiere prueba visual de Marcelo** antes de
integrar: el frontend no tiene tests automáticos todavía.

**Referencia:** REQUISITOS.md RC-4 · `DIAGNOSTICO_MOTOR_KRUSHROCK.md` punto 4.

---

## T-21 · Red de seguridad mínima para el frontend · PENDIENTE

Hoy el frontend son 10.728 líneas sin un solo test. Es más de la mitad del sistema y está
completamente descubierto.

**Qué hacer:** montar Playwright y escribir **tres o cuatro** pruebas de extremo a extremo, no
más. Cada una abre la aplicación, completa un caso y verifica que los números aparezcan:

1. Modo simple: un producto, roca dura, y verificar que aparece una recomendación con tph.
2. Modo simple: caso imposible (volumen enorme, plazo corto) y verificar que sale el mensaje
   explicativo, no una pantalla vacía.
3. Modo avanzado: armar un circuito y verificar que la tabla de resultados se llena.
4. Descargar el PDF de propuesta y verificar que se genera.

**No escribir tests unitarios de componentes.** El objetivo es detectar "se rompió la app", que
es el riesgo real, no cubrir líneas.

**Referencia:** REQUISITOS.md RC-5.

---

## T-22 · Dividir los dos archivos gigantes del frontend · PENDIENTE · BLOQUEADA POR T-21

`Wizard.jsx` (3.848 líneas) y `Resultados.jsx` (3.534 líneas) son demasiado grandes para
modificarlos con seguridad: nadie tiene una vista completa de qué depende de qué.

**No hacer esta tarea antes de T-21.** Dividir sin red de seguridad cambia un riesgo por otro.

**Qué hacer, una vez que existan los tests:** separar por pantalla o por paso del asistente, un
archivo por bloque funcional. Después de cada división, correr los tests de T-21.
Objetivo orientativo: ningún archivo sobre 500 líneas.

**Regla:** dividir **sin cambiar comportamiento**. Si aparece un bug durante la división, se
anota, no se arregla en la misma tarea.

---

## T-23 · El recomendador obliga a usar mandíbula · HECHA

**Caso real que lo destapó (07-oct-2026, modo simple):**
granito, alimentación con el 100% pasando 38 mm (material pre-chancado), producto 0–12,7 mm,
30.000 t en 2 meses. El sistema proponía un **J-960 con CSS 40 mm** — una mandíbula abierta más
que todo el material de entrada. No chanca nada: el material le pasa de largo.

**Lo que se hizo:**

1. `_viable_jaws()` ahora descarta mandíbulas cuyo CSS mínimo >= feed_max (no reducen nada).
2. Eliminado el bloqueo B-04: `if not jaws: return []` — cuando no hay mandíbula viable
   se siguen generando las configs sin mandíbula.
3. Nuevas configuraciones: `cone_screen` (cono + seleccionadora), `screen_only` (solo
   seleccionadora, cuando el material ya es más fino que el producto) y `hsi_screen`
   (impactor + seleccionadora).
4. Nuevas funciones: `_viable_hsi()` y `_make_hsi_node()`.
5. 5 tests nuevos en `tests/test_t23_no_jaw_precrushed.py` (todos verdes).
6. Suite completa: 333 passed, 1 skipped.

**Commit:** `e2c5dfb` en rama `trabajo/2026-10-07b`, fusionado a main.

---

## T-24 · Diez seleccionadoras quedaron sin capacidad calculable · HECHA

**Caso real que lo destapó (07-oct-2026, modo simple):** la Opción B mostró "0 tph" junto a
"100% de material en rango". La seleccionadora era una **Astec M6x20-3D**.

**Causa raíz:** T-15 eliminó `cap_min_tph` y `cap_max_tph` de las 27 seleccionadoras del
catálogo —correcto, no tenían fuente— pero solo cargó `area_m2_per_deck` para 17. Las otras 10
quedaron sin ningún dato con el que calcular capacidad: la fórmula VSMA necesita el área.
El recomendador las sigue proponiendo y la producción da cero.

Sin área: Astec M6x20-3D · Powerscreen Warrior 600 · Powerscreen Warrior 2100 ·
Kleemann MS 402i · Kleemann MOBISCREEN HF · Metso Outotec ST1.5 · Metso Outotec SF Series HF ·
Sandvik QA141 · Terex Finlay 883 HF · Terex Finlay 884 HF.

**Qué hacer:**

1. **Excluir del recomendador** toda seleccionadora sin `area_m2_per_deck`. No puede proponerse
   un equipo cuya capacidad no se sabe calcular.
2. Cargar el área de las dos Finlay (883 HF y 884 HF) desde los manuales de `manuales/`, si la
   publican. Si no la publican, dejarlas excluidas y anotarlo.
3. **No inventar el área de las otras ocho.** Son de marcas sin manual disponible. Quedan
   excluidas hasta tener fuente.
4. Agregar a `tests/test_catalogo_coherencia.py` un test que falle si alguna seleccionadora
   seleccionable carece de `area_m2_per_deck`. Esto es exactamente lo que la Etapa 1 debía
   atrapar y no atrapó.

**Lo que se hizo:**

1. `_viable_screens()` ahora excluye seleccionadoras donde `nominal_tph() == 0` (sin área).
2. **M6x20-3D (Astec)** retirada del catálogo (sin manual disponible). Ver bloqueo `B-T24-M6x20` en MEMORY.md.
3. 883 HF y 884 HF: no hay manuales en `manuales/Seleccionadoras/` — quedan excluidas del recomendador.
4. Test `test_screens_seleccionables_tienen_area()` agregado a `tests/test_catalogo_coherencia.py`.
5. Suite completa: 333 passed, 1 skipped.

**Commit:** `14abd20` en rama `trabajo/2026-10-07c`, fusionado a main.

**Cómo se sabe que quedó bien:** repetir el caso de arriba y verificar que ninguna opción
muestra 0 tph con porcentaje de aprovechamiento positivo. Los tests existentes siguen verdes.

**Referencia:** REQUISITOS.md RF-10 y RC-2 · `docs/METODO_CAPACIDAD_SELECCIONADORAS.md`.

---

## T-25 · Cerrar los dos cabos de T-20 y T-24 · PENDIENTE · PRIORIDAD ALTA

**a) Rescatar T-20.** El commit `8e5bcd5` de la rama `trabajo/2026-10-07` elimina `engine.js`
(motor duplicado del frontend) y nunca se fusionó a `main`. Verificar que `main` no tenga
`krushrock-app/src/engine.js` al terminar. **Antes de cerrar cualquier tarea, comprobar con
`git log main` que el commit está realmente en `main`** — se ha reportado dos veces como
integrado sin estarlo.

**b) Ampliar el test de T-24.** `test_screens_seleccionables_tienen_area` solo recorre
`_FALLBACK["screen"]`. Debe recorrer también `screen_1d` y `screen_hf`, donde hay 9 equipos sin
`area_m2_per_deck`: Warrior 600, MS 402i, ST1.5, QA141, 883 HF, 884 HF, Warrior 2100,
MOBISCREEN HF y SF Series HF.

Para esos 9: cargar el área solo si está en un manual de `manuales/` (las Finlay 883 HF y 884 HF
podrían tenerla). Los que no tengan fuente se retiran del catálogo con comentario, igual que se
hizo con la Astec M6x20-3D. **No inventar áreas.**

**Cómo se sabe que quedó bien:** `engine.js` no existe en `main`; el test cubre los tres grupos
y pasa; ningún equipo del catálogo queda sin capacidad calculable. Suite completa verde.

---

## T-28 · Completar los cuatro datos que faltan para las clases · HECHA PARCIAL · (08-oct-2026)
*(pendientes y confirmados contra manual: J-1280 sin manual en la carpeta; J-1160 y J-1480 no
publican tabla de tph; C-1545 solo rangos globales; impactores sin curva de capacidad)*

Previo obligatorio de T-26. Todos los datos están en `manuales/`. **Si alguno no aparece en el
manual, se anota en `MEMORY.md` y no se inventa.**

1. **Abertura de boca** (ancho × alto, mm) del **J-1175** y del **J-1280**.
2. **Diámetro de cabeza del cono** del **C-1545** y del **C-1550+**.
3. **Curva de capacidad** (tph vs CSS) del **J-1480** y del **J-1160** — hoy no tienen tabla con
   fuente, solo curva de producto.
4. **Rango de CSS** de los impactores Finlay (I-110RS, I-120, I-130RS, I-140, IC-100). Procesar
   de paso los 4 manuales que quedaron sin extraer: I-120, I-130RS, I-140 y el scalper 893+.

Actualizar con lo encontrado: el catálogo, `docs/CLASES_DE_EQUIPO.md` y los documentos de
`docs/DATOS_MANUALES_*.md` correspondientes, siempre con la página del manual citada.

**Referencia:** `docs/CLASES_DE_EQUIPO.md` sección 5 · DECISIONS.md D-25.

---

## T-26 · Clases de equipo en el modo simple · HECHA · (09-oct-2026)

**Diez clases completas disponibles** (dimensión física + curva de capacidad con fuente):

- Mandíbulas: **900×600** (ref J-960) · **1100×700** (ref J-1170) · **1070×762** (ref J-1175)
- Conos: **1000 mm / 3 pies** (ref C-1540) · **1300 mm / 4¼ pies** (ref C-1550+)
- Seleccionadoras: **3,65×1,5 · 2 decks** · **4,3×1,7 · 2 decks** · **4,3×1,7 · 3 decks** ·
  **6,1×1,52 · 3 decks** · **6,1×1,70 · 3 decks**

Sin clase por falta de dato, confirmado contra manual: J-1160 y J-1480 (sus manuales no publican
tabla de tph), J-1280 (falta abertura), C-1545 (su manual solo da rangos globales), C-1554 (sin
manual). Impactores: ninguna clase, sin curva de capacidad.

Implementa D-23 y D-25. Lista de clases aprobada en `docs/CLASES_DE_EQUIPO.md`.

**Reglas de presentación (D-25):**

- Nomenclatura en **pies y milímetros**: "Cono de 3 pies (1000 mm) · CSS 12 mm".
- **La máquina de referencia no se muestra nunca** al cliente: ni en pantalla ni en el PDF.
  Vive solo en el código como ancla de los cálculos.

**Qué hará:**

1. Crear `app/services/equipment_classes.py` con las clases definidas por tamaño físico, cada
   una anclada a los datos de manual de una máquina real de referencia (curva de capacidad,
   rango de CSS, boca de entrada, área de criba).
2. El recomendador del modo simple devuelve **clases**, no modelos: "Cono de 3 pies · CSS 12 mm".
3. Puede incluirse la máquina de referencia como dato informativo, claramente etiquetado como
   referencia y no como recomendación.
4. El PDF de propuesta refleja lo mismo.

**No tocar el modo avanzado** en esta tarea: sigue trabajando con modelos (D-24).

**Referencia:** DECISIONS.md D-23.

---

## T-27 · Marcar los equipos sin fuente en el modo avanzado · HECHA · (08-oct-2026, commit `fa36b0a`)

Implementa D-24. Todo equipo del catálogo sin `capacity_source` debe mostrarse marcado como
**"datos no verificados"** en pantalla y en el PDF de propuesta. Hoy son 74 de 79.

Mismo tratamiento que RF-4 definió para los equipos que carga el cliente.

**Cómo se sabe que quedó bien:** test que verifique que un equipo sin `capacity_source` viene
con la marca en la respuesta de la API. Suite completa verde.

**Referencia:** DECISIONS.md D-24 · REQUISITOS.md RF-4 y RF-10.

---

## T-30 · Mostrar las clases de equipo en pantalla y en el PDF · HECHA · (12-oct-2026)

**T-26 quedó solo en el backend.** La API ya sabe devolver clases, pero el usuario sigue viendo
marcas y modelos. Verificado el 12-oct-2026 con un caso real: la pantalla muestra
"Powerscreen Maxtrak 1000 · Chancador de cono · CSS 12 mm".

Dos causas:

1. `ModoSimple.jsx` **no envía `mode: "simple"`** en la petición a `/simulations/recommend`.
   Sin ese dato el backend responde en modo avanzado, con marca y modelo.
2. Aunque llegara la clase, la pantalla no la lee: sigue mostrando `e.marca` y `e.modelo`.

**Qué hacer — el criterio es qué ve el usuario, no qué devuelve la API:**

1. `ModoSimple.jsx` envía `mode: "simple"` en la petición.
2. Las tarjetas de recomendación muestran la **clase**, con la nomenclatura de D-25:
   `Cono de 3 pies (1000 mm) · CSS 12 mm`, `Seleccionadora 4,3×1,7 m · 2 decks · malla 12,7 mm`.
3. **Desaparece el "o equipo equivalente"**: ya no hay equipo que equivaler.
4. El PDF de propuesta muestra lo mismo que la pantalla.
5. **La máquina de referencia no aparece en ninguna parte** (D-25).

**Cómo se sabe que quedó bien:** correr en la app el caso de granito con alimentación 100% bajo
38 mm y producto 0–12,7 mm, y verificar que **no aparece ninguna marca** en las tarjetas ni en el
PDF. Requiere prueba visual de Marcelo hasta que exista T-21.

**No tocar el modo avanzado:** sigue mostrando marca y modelo (D-24).

**Referencia:** DECISIONS.md D-23 y D-25 · T-26.

---

## T-31 · El modo simple no cubre los productos finos · HECHA

**Regresión detectada el 13-oct-2026 con un caso real:** granito, alimentación máxima 38,1 mm,
producto 0–12,7 mm, 3 meses. Respuesta: *"No se encontraron configuraciones para esos
parámetros"*. Antes de T-26 el mismo caso se resolvía con un cono cerrando a CSS 12 mm.

**Causa:** las dos clases de cono disponibles en modo simple son C-1540 (CSS mínimo **19 mm**) y
C-1550+ (CSS mínimo **22 mm**). Ninguna puede producir bajo 19 mm. **El modo simple quedó sin
poder resolver 0–12,7 mm ni 0–19 mm, que son los áridos más vendidos.**

**Solución, con datos ya extraídos:** el manual del C-1540 documenta la configuración
**Autosand** con cóncavo de finos (`docs/DATOS_MANUALES_CONOS.md` sección 2.3):

| Configuración | Alimentación máx. | CSS | tph |
|---|---|---|---|
| Autosand, excéntrico largo | 63 mm | 13–19 mm | 85–150 |
| Autosand, excéntrico corto | 63 mm | 13–19 mm | 70–125 |

Es la misma máquina con otra cámara, y cubre exactamente el hueco.

**Qué hacer:**

1. Agregar la clase **"Cono de 3 pies, cámara de finos"** anclada a la configuración Autosand del
   C-1540, con sus datos de manual y fuente citada. Ojo: alimentación máxima 63 mm, mucho menor
   que la configuración estándar.
2. Revisar si falta cobertura en el extremo grueso o en impactores, y anotarlo sin inventar clases.
3. **Corregir el mensaje de "no hay configuraciones".** Hoy sugiere aumentar el tonelaje o cambiar
   la roca, que no tiene relación con la causa. Debe decir qué restricción impidió el resultado:
   por ejemplo *"ningún equipo disponible puede producir material bajo 19 mm"*.

**Cómo se sabe que quedó bien:** el caso de arriba devuelve una recomendación con la clase de
cámara de finos. Probar también 0–19 mm. Suite completa verde.

**Referencia:** `docs/DATOS_MANUALES_CONOS.md` sección 2.3 · DECISIONS.md D-23 · REQUISITOS.md RF-8.

---

## T-32 · Factor de disponibilidad mecánica · HECHA

Implementa D-26. Hoy `horas_dia × dias_mes` se usa al 100%: 12 × 30 = 360 h/mes productivas.

**Qué hacer:**

1. Agregar el campo **disponibilidad mecánica**, por defecto **85%**, editable por el usuario,
   junto a horas por día y días por mes.
2. Las horas efectivas pasan a ser `horas_dia × dias_mes × disponibilidad`.
3. Mostrar en pantalla las dos cifras, para que el usuario vea de dónde sale el plazo:
   *"360 h programadas · 306 h efectivas (85% disponibilidad)"*.
4. El PDF declara el supuesto de disponibilidad usado.

**Cuidado:** esto alarga todos los plazos calculados en torno al 18%. Es el comportamiento
correcto, pero cambia resultados. Anotar en `MEMORY.md` qué casos de validación se mueven y
**no ajustar ningún caso** — los casos AggFlow usan sus propias horas y no deben verse afectados
si el factor se aplica solo cuando el usuario no entrega horas efectivas explícitas.

**No tocar `capR = 0,80`**: es capacidad del equipo, no tiempo (D-26).

**Cómo se sabe que quedó bien:** test que corra el mismo caso con disponibilidad 100% y 85% y
verifique que el plazo crece en la proporción correcta. Los casos de validación real siguen
dentro de ±15%.

**Referencia:** DECISIONS.md D-26 y D-12.

---

## T-33 · Declarar el producto fuera de especificación · HECHA

Implementa D-27. El motor propaga la curva completa y puede calcularlo, pero no lo reporta.

**Qué hacer:**

1. Calcular, desde la curva del producto final, el **porcentaje que queda fuera del rango pedido**:
   cuánto por sobre el tamaño máximo y cuánto por bajo el mínimo.
2. Mostrarlo en la tarjeta de resultado junto al aprovechamiento. Ejemplo:
   *"Producto 0–12,7 mm · 4,2% sobre 12,7 mm"*.
3. Incluirlo en el PDF de propuesta, como dato técnico declarado.
4. Si el porcentaje supera un umbral razonable, advertir en lenguaje simple que puede no cumplir
   una especificación estricta y sugerir bajar la malla.

**Contexto para entender el número:** la malla se fija exactamente en el tamaño máximo pedido, sin
holgura, y la fórmula VSMA asume 90% de eficiencia de clasificación. Algo de sobretamaño es
inevitable; el punto es declararlo, no eliminarlo.

**Cómo se sabe que quedó bien:** test con un producto 0–12,7 mm que verifique que el resultado
trae el porcentaje fuera de rango y que es mayor que cero. Suite completa verde.

**Referencia:** DECISIONS.md D-27 · REQUISITOS.md RC-5.

---

## T-34 · Retirar el modo Campaña de la interfaz · HECHA

Implementa D-29. El selector "Campaña — Optimizar por producto" vive en
`krushrock-app/src/components/Resultados.jsx` (línea ~1850 el selector, ~2642 el aviso de
"próximamente").

**Qué hacer:**

1. Eliminar la opción `campana` del selector de modos de la pantalla de resultados.
2. Eliminar el bloque que muestra "Modo Campaña — próximamente".
3. Verificar que los modos **Producción** y **Plazo** siguen funcionando.
4. **No tocar nada más del modo avanzado.**
5. Dejar anotado en `docs/` que la funcionalidad se retiró a propósito y qué haría, para poder
   reponerla si un cliente del piloto la pide. Mantener el bloqueo B-campana01 como referencia.

**Cómo se sabe que quedó bien:** el selector ya no ofrece Campaña y no queda ninguna referencia
a "próximamente" en el frontend. Suite completa verde. Requiere prueba visual de Marcelo.

**Referencia:** DECISIONS.md D-29 · MEMORY.md B-campana01.

---

## T-35 · Cerrar los endpoints abiertos (hito piloto) · HECHA

Primer tramo de D-28. **No incluye pagos ni límites por plan** — eso viene después.

**Lo que YA está bien** (verificado el 13-oct-2026, no rehacerlo):

- Autenticación completa en `app/routers/auth.py`: registro, login, refresh, `get_current_user`
  y `require_plan`.
- Aislamiento por usuario correcto en `projects.py`: todas las consultas filtran por `user_id`.
- Ya exigen login: guardar/listar/borrar simulaciones, proyectos, `reports/generate` y opex.

**El problema real: el motor completo está abierto sin cuenta.** Endpoints sin autenticación:

| Endpoint | Qué expone |
|---|---|
| `POST /simulations/calculate` | el motor de simulación |
| `POST /simulations/recommend` | la recomendación de equipos |
| `POST /simulations/compare-configs` | comparación de configuraciones |
| `POST /simulations/compare-simple` | comparación modo simple |
| `POST /reports/proposal` | el PDF de propuesta — el código dice "público, sin auth" |
| `app/routers/ai.py` (1 endpoint) | el endpoint de IA |
| `app/routers/equipment.py` (4 endpoints) | el catálogo completo |

**Qué hacer:**

1. Exigir `get_current_user` en los endpoints de cálculo, en el PDF de propuesta y en el de IA.
2. **El catálogo de equipos es decisión de Marcelo:** es su activo de datos, pero el frontend lo
   necesita antes de que el usuario entre en algunas pantallas. Por defecto exigir login; si eso
   rompe la carga inicial, dejarlo abierto solo para lectura y anotarlo en `MEMORY.md`.
3. Verificar que el frontend envía el token en todas esas llamadas. **Si no lo hace, la app deja
   de funcionar** — es la parte riesgosa de esta tarea.
4. Eliminar el comentario "público, sin auth" de `reports.py`.

**Cómo se sabe que quedó bien:** test que verifique que cada endpoint cerrado responde 401 sin
credenciales y funciona con ellas. Suite completa verde. **Requiere prueba visual de Marcelo:**
iniciar sesión, correr una simulación y descargar el PDF.

**Cuidado:** esta tarea puede dejar la app inutilizable si el frontend no manda el token. Probar
de extremo a extremo antes de fusionar.

**Referencia:** REQUISITOS.md RS-1 y RS-2 · PLAN_MAESTRO.md Etapa 5 · DECISIONS.md D-28.

---

## T-36 · Control de acceso del piloto: invitación real y vigencia · HECHA

**Dos agujeros detectados el 13-oct-2026 al probar el login.**

**a) La invitación es cosmética.** La pantalla dice "acceso por invitación", pero
`POST /auth/register` sigue abierto sin autenticación. Cualquiera que conozca la dirección del
servidor puede crearse una cuenta llamando al endpoint directamente.

**b) No existe forma de representar que un cliente pagó.** El usuario tiene `plan`
(free/pro/enterprise) y `sim_count_month`, pero **no tiene fecha de vencimiento ni estado**.
No se puede decir "pagó hasta el 30 de noviembre" ni suspender a alguien sin borrarlo.

**Qué hacer:**

1. **Cerrar `/auth/register`.** En el modelo de piloto (D-28) las cuentas las crea Marcelo.
   Opciones: exigir credencial de administrador, o deshabilitarlo. Decidir y documentar.
2. Agregar al usuario dos campos: **`estado`** (activo · suspendido) y **`vence_el`** (fecha).
3. **Verificar ambos en el login y en cada petición**: si está suspendido o venció, se rechaza
   con un mensaje claro — *"Tu suscripción venció el 30-11-2026. Contacta al administrador."*
4. Crear una forma simple de que Marcelo dé de alta un cliente sin entrar a Supabase: un
   endpoint de administrador o un script. Mínimo: correo, nombre, empresa, plan y vencimiento.
5. `require_plan` ya existe en `auth.py` pero no se usa en ningún endpoint. Dejarlo anotado para
   la fase de límites por plan; **no cablearlo todavía**.

**Cómo se sabe que quedó bien:** tests que verifiquen que el registro público responde 401 o 404,
que un usuario suspendido no puede entrar, y que un usuario con fecha vencida tampoco.
Suite completa verde. **Prueba visual de Marcelo:** crear un cliente, entrar con él, suspenderlo
y confirmar que deja de entrar.

**Referencia:** DECISIONS.md D-28 · REQUISITOS.md RS-2 · T-35.

---

## T-37 · El recomendador sugería equipos que la tabla de comparación mostraba de más · HECHA · (28-dic-2026)

**Problema (jul-2026, sin datos para reproducir):** el recomendador sugería un equipo que la tabla
de comparación mostraba innecesario. Se resolvió barriendo casos en vez de esperar los datos.

**Causas encontradas y corregidas:**
1. La tabla de comparación y el PDF ignoraban la disponibilidad mecánica (T-32). Con 85% la tabla
   daba plazos ~18% más cortos y la opción sugerida parecía sobrar.
2. La tabla armaba el impactor como cono: otro plazo para la misma planta.
3. Modo simple: conos e impactores sin clase competían en el ranking y después se borraban; el
   usuario quedaba solo con la opción más débil, o sin ninguna.
4. Modo simple: la tabla rechazaba la opción sugerida (llega con clase, sin modelo) con error 422,
   y la pantalla la mandaba como circuito cerrado aunque se calculó abierta.

**Pruebas:** `tests/test_recomendador_vs_comparacion.py` (87 casos). Sin la corrección fallan 46.

**Pendiente de criterio de Marcelo:** el recomendador da por cumplido un plazo hasta 2% más largo
(98%); la tabla exige el plazo exacto. Decidir cuál de los dos manda.

---

## Fuera del alcance nocturno — requiere diseño con Marcelo

### Reemplazar el factor 80% por producción calculada
`capR = 0.80` es un multiplicador general que tapa la falta de modelo. Debe calcularse la
producción efectiva desde CSS, granulometría de alimentación, granulometría de los productos,
aberturas de malla y carga circulante. **Es un cambio de motor, necesita su propia etapa en el
Plan Maestro.** Ver DECISIONS.md D-13.

---

## Tareas fuera del alcance nocturno

Estas **no** se ejecutan sin supervisión. Están aquí para que no se pierdan.

| Tarea | Por qué no de noche |
|---|---|
| Cargar curvas de conos Finlay C-1540/1545/1550 | Los folletos públicos no traen tablas tph vs CSS. Verificado 28-jul-2026. Marcelo debe subir los manuales. |
| Cargar datos Metso Nordberg C | Requiere validar que la fuente sea real y citable, y decidir cómo tratar diferencias de definición de CSS. |
| Optimización conjunta de CSS (Etapa 3) | Depende de datos de conos que hoy no existen. Optimizaría sobre números aproximados. |
| Cuentas y límites por plan (Etapa 5) | Decisión comercial de Marcelo. |
| Conectar Vercel ↔ GitHub | Requiere entrar a la cuenta de Marcelo. |
| Corregir la inconsistencia del J-1175 | Requiere consultar el manual físico que tiene Marcelo. |
