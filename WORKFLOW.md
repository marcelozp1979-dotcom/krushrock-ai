# WORKFLOW.md — Trabajo autónomo de KrushRock

Este archivo define **cómo** trabaja el agente cuando avanza sin supervisión.
`CLAUDE.md` define **quién es y qué reglas nunca rompe**. Ese archivo manda sobre este.

---

## 0. Cómo se activa (importante)

Este documento no se ejecuta solo. Marcelo debe iniciar una sesión de **Claude Code en VS Code**
con bypass de permisos activo y darle la instrucción de arranque (ver sección 8). El agente
entonces avanza solo hasta terminar la cola o quedarse bloqueado.

---

## 1. Objetivo

Avanzar de forma continua por la cola de tareas, sin intervención humana, tomando decisiones
razonadas y dejando todo trazable para que Marcelo lo revise en la mañana y decida si lo
integra a la rama principal.

---

## 2. Antes de empezar — lectura obligatoria

En este orden, en cada arranque y después de cada tarea completada:

1. `CLAUDE.md` — identidad y reglas que nunca se rompen.
2. `REQUISITOS.md` — qué debe hacer el software. Toda decisión se justifica contra este archivo.
3. `PLAN_MAESTRO.md` — en qué etapa vamos y por qué ese orden.
4. `TASKS.md` — la cola de trabajo.
5. `MEMORY.md` — contexto vivo: hipótesis, hallazgos y tareas descubiertas en iteraciones previas.
6. `DECISIONS.md` — decisiones ya tomadas. No se vuelven a discutir.

---

## 3. Rama de trabajo

- **Nunca** trabajar directamente sobre `main`: el trabajo va siempre en una rama.
  La fusión a `main` al final la hace el agente, con la condición de la sección 6 punto 4.
  **Marcelo no ejecuta comandos de git.** El agente se encarga de guardar, fusionar y subir.
- Nombre de rama: `nocturno/AAAA-MM-DD` en modo autónomo y `trabajo/AAAA-MM-DD` en modo supervisado.
- Un commit por tarea completada, con el número de tarea en el mensaje.
- `git push` de la rama al terminar cada tarea, no al final de la noche.

```
git checkout -b nocturno/2026-07-29
```

Si la rama ya existe:

```
git checkout nocturno/2026-07-29
```

---

## 4. Ciclo por tarea

Para cada tarea de `TASKS.md`, en orden:

1. **Leer** la tarea y verificar que no esté bloqueada.
2. **Registrar** en `MEMORY.md` que se inicia, con la hipótesis de solución.
3. **Implementar** el cambio mínimo que la resuelve. Nada más.
4. **Escribir o ampliar tests** que demuestren que quedó resuelta.
5. **Correr `python -m pytest -q`.** Debe quedar todo verde.
   - Si falla, corregir. Si tras 3 intentos sigue fallando: revertir el cambio, marcar la
     tarea como BLOQUEADA en `TASKS.md` con el error textual, y pasar a la siguiente.
6. **Commit y push** en la rama nocturna.
7. **Actualizar** `TASKS.md` (tarea cerrada), `MEMORY.md` (qué se aprendió) y `DECISIONS.md`
   si se tomó una decisión de diseño que afecta el futuro.
8. **Continuar automáticamente** con la siguiente tarea. No pedir confirmación.

---

## 4-bis. Cierre de sesión (obligatorio antes de terminar)

Cuando la cola se termina, o cuando todas las tareas quedan bloqueadas, o cuando se agota la
cuota: **antes de detenerse**, dejar `MEMORY.md` listo para que Marcelo lo lea en 2 minutos.

1. Mover la sesión anterior (sección 1 y 3 del `MEMORY.md` actual) al inicio de
   `docs/MEMORY_ARCHIVO.md`, bajo su fecha.
2. Reescribir la sección **1 · PARTE DE LA ÚLTIMA SESIÓN** de `MEMORY.md` con:
   - fecha, rama y modo;
   - una frase de resultado (cuántas tareas hechas, cuántos tests verdes);
   - una tabla: tarea · qué se logró **en lenguaje de negocio** · commit;
   - la lista numerada de **lo que se necesita de Marcelo**, en orden de importancia;
   - si algo quedó a medias o bloqueado, decirlo explícitamente.
3. Actualizar la sección **2 · BLOQUEOS ABIERTOS** con los bloqueos nuevos.
4. Reescribir la sección **3 · DETALLE** con el paso a paso de esta sesión únicamente.
5. Commit y push de la rama.

**Regla de oro del parte:** la sección 1 no debe pasar de una pantalla, y debe entenderse sin
abrir ningún otro archivo ni saber programar. Si Marcelo tiene que buscar para saber qué pasó,
el parte está mal escrito.

**`MEMORY.md` nunca acumula sesiones.** Solo tiene la última. El histórico vive en el archivo.

---

## 5. Cuándo detenerse (única condición)

El agente se detiene y deja constancia solo si falta **información crítica que no puede
obtener por sí mismo**. Ejemplos:

- Un dato de equipo que no está en ningún manual disponible.
- Una decisión de negocio que cambia el alcance (precio, planes, alcance comercial).
- Una tarea que exigiría tocar `granulometry.py` o `equipment_models.py`.

En ese caso: escribir la pregunta exacta en `MEMORY.md` bajo "BLOQUEOS PARA MARCELO",
marcar la tarea como BLOQUEADA y **seguir con la siguiente tarea de la cola.**
Solo si toda la cola queda bloqueada, terminar la sesión.

---

## 6. Prohibiciones absolutas en modo autónomo

Estas no se negocian, ni siquiera con buena justificación. Las reglas 2, 3, 4, 6 y la de
comandos destructivos están además **forzadas por un candado automático**
(`.claude/hooks/guardian.py`): si el agente lo intenta, Claude Code bloquea la acción.
Si el candado bloquea algo, el agente no busca otra vía: anota el bloqueo en `MEMORY.md` y
sigue con la siguiente tarea.

1. **No inventar ni estimar datos de equipos.** Marca, modelo, capacidad, CSS, curvas y boca
   de entrada solo se cargan desde una fuente citable, con la referencia exacta guardada en
   el campo correspondiente. Sin fuente → no se carga, se anota en `MEMORY.md` y se sigue.
2. **No ajustar los casos de validación** para que calce el código. Nunca.
3. **No tocar** `app/services/granulometry.py` ni `app/services/equipment_models.py`.
4. **Fusionar a `main` solo con la suite completa verde.** Desde el 06-oct-2026 el agente sí puede
   fusionar y hacer push a `main`, pero únicamente si `python -m pytest -q` pasa **entero** —no una
   corrida parcial— y ninguna tarea quedó a medias. Si algo falla, el trabajo se queda en la rama y
   se reporta. Nunca fusionar para "dejarlo andando".
5. **No desplegar** a Railway ni a Vercel.
6. **No modificar** `CLAUDE.md`, `REQUISITOS.md` ni `PLAN_MAESTRO.md`. Si algo de ahí parece
   equivocado, se anota en `MEMORY.md` como propuesta y se sigue.
7. **No borrar archivos** del proyecto.
8. **No crear alias ni equivalencias** entre equipos distintos.

---

## 7. Archivos de contexto vivo

### `TASKS.md` — la cola
Tareas ordenadas, con estado: `PENDIENTE`, `EN CURSO`, `HECHA`, `BLOQUEADA`.
El agente actualiza el estado y **no reordena** la cola por su cuenta.

### `MEMORY.md` — memoria de trabajo
Es lo primero que Marcelo lee en la mañana, y **solo debe contener la última sesión**.
Estructura fija de tres secciones, en este orden:

1. **PARTE DE LA ÚLTIMA SESIÓN** — resumen corto, en lenguaje de negocio, con lo que se necesita
   de Marcelo. Se reemplaza entero cada sesión.
2. **BLOQUEOS ABIERTOS** — lo que el agente no pudo resolver solo.
3. **DETALLE DE LA ÚLTIMA SESIÓN** — hipótesis probadas, hallazgos, tareas nuevas descubiertas.

Durante el trabajo el agente escribe en la sección 3 a medida que avanza. La sección 1 se
redacta al final, en el cierre de sesión (ver 4-bis).

### `docs/MEMORY_ARCHIVO.md` — histórico
Sesiones ya cerradas, la más reciente primero. Marcelo no lo lee salvo que necesite auditar algo.

### `DECISIONS.md` — decisiones firmes
Solo decisiones de diseño que ya no se vuelven a discutir, con fecha y motivo.
Formato: qué se decidió, por qué, qué alternativa se descartó.

---

## 8. Instrucción de arranque

Lo que Marcelo pega en Claude Code antes de irse a dormir:

```
Lee WORKFLOW.md y síguelo al pie de la letra.
Trabaja de forma autónoma en la rama nocturna hasta terminar la cola de TASKS.md
o hasta que todas las tareas queden bloqueadas.
No me preguntes nada: si falta información, anótala en MEMORY.md y sigue con la siguiente tarea.
Fusiona a main solo si se cumple la sección 6 punto 4 (suite completa verde, nada a medias).
```

---

## 9. Revisión de la mañana (Marcelo)

Marcelo no escribe comandos de git. La revisión es solo esto:

1. Abrir `MEMORY.md` en GitHub y leer la sección 1. Ahí está el resumen y lo que se necesita de él.
2. En GitHub, pestaña **Actions**: la última ejecución de la rama debe tener un ticket verde ✓.
   Si tiene una X roja, decírselo al agente en la próxima sesión y no aceptar nada de esa noche.
3. Hacer la prueba visual que pida el parte, en la web de KrushRock.
4. Si algo no convence, decírselo al agente. Él revierte o corrige; Marcelo no toca git.
