# Proyecto: implementación y evaluación de MLFQ en XV6

## 1. Contexto y objetivo

En la tarea anterior, el grupo ejecutó XV6 mediante QEMU, identificó su planificador Round Robin (RR) y exploró los cambios necesarios para incorporar un planificador Multi-Level Feedback Queue (MLFQ).

En este proyecto:

- Implementará MLFQ, 
- Incorporará la selección del planificador durante la compilación y, 
- Comparará su comportamiento con RR utilizando una única prueba intensiva en CPU. 

La entrega debe permitir reproducir los resultados y relacionar las reglas del algoritmo con el código y sus evidencias de ejecución.

## 2. Entorno y alcance

- Utilizar XV6 para RISC-V del repositorio oficial: <https://github.com/mit-pdos/xv6-riscv>.
- Trabajar sobre una copia propia del repositorio y crear la rama `MLFQ`. Si la tarea anterior ya utiliza este repositorio, se puede continuar sobre esa copia.
- Registrar en el reporte el commit de referencia del repositorio oficial utilizado, las versiones de QEMU y del compilador, y el entorno de trabajo. Identificar el commit final al entregar el repositorio, como se indica en la sección 9.1. No es necesario actualizar el código durante el proyecto.
- Ejecutar todas las demostraciones y mediciones con **una CPU virtual**, mediante `CPUS=1`.
- Mantener en la misma rama las dos opciones de compilación: RR y MLFQ. No se deben intercambiar archivos manualmente para cambiar de algoritmo.
- No se exige soporte multiprocesador ni una prueba adicional con carga de entrada/salida.

## 3. Reglas obligatorias de MLFQ

### 3.1. Colas y quantums

Implementar tres colas de procesos listos:

| Cola | Prioridad | Quantum |
|---|---|---:|
| Q0 | Alta | 5 ticks de CPU |
| Q1 | Media | 10 ticks de CPU |
| Q2 | Baja | 15 ticks de CPU |

Un tick es una unidad del temporizador de XV6. **Estos valores no representan milisegundos**. El contador de consumo de un proceso aumenta únicamente cuando ese proceso está ejecutándose; el tiempo listo o bloqueado no consume su quantum.

Para simplificar el proyecto, el presupuesto acumulado de CPU que permite permanecer en un nivel es igual al quantum de ese nivel. El contador se conserva entre ejecuciones parciales hasta agotar ese presupuesto, salvo los reinicios expresamente indicados abajo.
El 'presupuesto acumulado de CPU' es el límite de ticks de CPU que un proceso puede consumir en una cola. 
Por ejemplo, en Q0 el límite es de 5 ticks. Si un proceso consume 2 ticks y luego se bloquea, al despertar le quedan 3, aunque haya pasado mucho tiempo bloqueado. Cuando consume esos 3, llega a 5 en total y baja a Q1.

### 3.2. Ingreso y selección

1. Todo proceso nuevo, incluidos los hijos creados con `fork`, ingresa al final de Q0 con consumo igual a cero. No hereda la prioridad ni el consumo de CPU del padre.
2. El planificador selecciona siempre un proceso de la cola no vacía de mayor prioridad.
3. Dentro de cada cola se aplica Round Robin, respetando el orden de incorporación y las reglas de reinserción.
4. El quantum es un máximo de ejecución antes de rotar o descender. No obliga a permanecer ejecutándose si el proceso se bloquea, termina o es desplazado por una prioridad superior.

### 3.3. Agotamiento del quantum y descenso

- Al consumir 5 ticks acumulados en Q0, el proceso pasa al final de Q1 y su contador se reinicia en cero.
- Al consumir 10 ticks acumulados en Q1, pasa al final de Q2 y su contador se reinicia en cero.
- Al consumir 15 ticks acumulados en Q2, permanece en Q2, pasa al final de esa cola y su contador se reinicia en cero.
- Un tick de temporizador no debe implicar automáticamente el vencimiento del quantum MLFQ. La implementación debe hacer efectivos los presupuestos de 5, 10 y 15 ticks.

### 3.4. Bloqueo y despertar

Cuando un proceso se bloquea, conserva su nivel y el consumo acumulado de su quantum. Mientras permanece bloqueado no pertenece a las colas de procesos listos. Cuando despierta, se incorpora al final de su misma cola y continúa con el presupuesto restante.

Bloquearse o despertar no reinicia el contador ni cambia la prioridad. Si un proceso cede voluntariamente la CPU sin bloquearse, también conserva su nivel y consumo, y vuelve al final de su cola. `exec` no se considera creación de un proceso nuevo y no reinicia estos datos.

### 3.5. Prevención de inanición

Implementar una recuperación global de prioridad (*priority boost*) cada **100 ticks del reloj del sistema**, contados desde el arranque:

- Los procesos listos y el proceso en ejecución pasan a Q0 y reinician su contador de consumo.
- Los procesos bloqueados mantienen sus datos y no participan en esa recuperación. Cuando despierten, se aplica la regla de la sección 3.4; podrán participar en una recuperación posterior mientras estén listos o ejecutándose.
- Para reconstruir Q0, concatenar los procesos listos de las antiguas Q0, Q1 y Q2, en ese orden, conservando el orden relativo dentro de cada cola. Agregar al final al proceso que estaba ejecutándose y volver a seleccionar un proceso.
- Si coinciden un vencimiento de quantum y una recuperación, contabilizar primero el tick y aplicar la recuperación, sin realizar además un descenso en ese mismo tick.

Este mecanismo da oportunidades periódicas de ejecución a los procesos listos que han descendido. No se exige implementar además un mecanismo de envejecimiento individual.

### 3.6. Desalojo por prioridad

Si aparece un proceso listo con mayor prioridad que el proceso en ejecución, debe ser seleccionado **a más tardar en la siguiente interrupción del temporizador**. No se exige desalojo inmediato dentro de `fork` o de la operación de despertar.

El proceso desplazado conserva su prioridad y el consumo acumulado, y queda al frente de su cola para continuar su turno cuando corresponda. La llegada de otro proceso de igual prioridad no interrumpe su quantum.

## 4. Selección del planificador durante la compilación

Modificar el sistema de construcción para admitir la variable `SCHEDULER`, con los valores `RR` y `MLFQ`:

```bash
# Ejecutar en el sistema anfitrión, desde la raíz del repositorio.
make clean
make qemu CPUS=1 SCHEDULER=MLFQ
```

```bash
make clean
make qemu CPUS=1 SCHEDULER=RR
```

Si no se especifica `SCHEDULER`, utilizar RR. Un valor no reconocido debe producir un error de compilación o construcción con un mensaje claro. Durante el arranque, mostrar el planificador seleccionado y, para MLFQ, sus parámetros.

RR debe conservar la política de planificación del XV6 original. Se permiten cambios comunes para medir y registrar eventos, pero no alterar su política de planificación para favorecer la comparación. La selección del planificador ocurre en compilación, no durante la ejecución.

## 5. Única prueba obligatoria: carga intensiva en CPU

### 5.1. Objetivo

Ejecutar tres procesos de cálculo concurrentes, con cantidades de trabajo distintas, para observar la alternancia dentro de las colas, el consumo de quantum, los descensos Q0 → Q1 → Q2 y al menos una recuperación de prioridad. Usar la misma prueba para comparar el tiempo en el sistema de cada proceso bajo MLFQ y RR.

Se trata de un único escenario, ejecutado con las dos políticas. Las ejecuciones de calibración o las modalidades con y sin trazas no constituyen pruebas adicionales.

### 5.2. Programa de prueba

Incorporar `user/mlfqtest.c` a la imagen de XV6 mediante la lista de programas del `Makefile`. Puede utilizarse el siguiente código de referencia o una implementación equivalente que conserve el escenario, la proporción de trabajo 1:2:4 y una liberación conjunta de los hijos.

Después de crear los **tres** hijos, el padre escribe **tres** bytes en la tubería en una sola llamada a `write`, un byte para que lo lea cada hijo. 
Cada hijo lee un byte antes de comenzar su cálculo. Esto aproxima su inicio bajo condiciones comparables; como tenemos una sola CPU todos los hijos son candidatos a comenzar a ejecutarse pero solo uno podrá hacerlo. 
La tubería se usa para coordinar el inicio. Después de leer su byte, cada hijo ejecuta su carga de cálculo intensiva en CPU.

```c
// 'user/mlfqtest.c'
#include "kernel/types.h"
#include "kernel/stat.h"
#include "user/user.h"

static void
cpuwork(int units)
{
  volatile uint value = 1;
  for (int u = 0; u < units; u++)
    for (int j = 0; j < 1000000; j++)
      value = value * 1664525U + 1013904223U;
}

int
main(int argc, char *argv[])
{
  int base = argc == 2 ? atoi(argv[1]) : 100;
  int gate[2];
  int pid[3];
  int factor[3] = {1, 2, 4};

  if (argc > 2 || base < 1 || base > 10000) {
    fprintf(2, "uso: mlfqtest [base entre 1 y 10000]\n");
    exit(1);
  }
  if (pipe(gate) < 0) {
    fprintf(2, "mlfqtest: error al crear tuberia\n");
    exit(1);
  }

  int created = 0;
  for (int i = 0; i < 3; i++) {
    int child = fork();
    if (child < 0)
      break;
    if (child == 0) {
      char token;
      close(gate[1]);
      if (read(gate[0], &token, 1) != 1)
        exit(1);
      close(gate[0]);
      cpuwork(base * factor[i]);
      exit(0);
    }
    pid[created++] = child;
  }

  close(gate[0]);
  if (created != 3) {
    fprintf(2, "mlfqtest: no se crearon los tres hijos\n");
    close(gate[1]);
    for (int i = 0; i < created; i++)
      wait(0);
    exit(1);
  }

  for (int i = 0; i < 3; i++)
    printf("trabajo=%d pid=%d unidades=%d\n",
           i + 1, pid[i], base * factor[i]);
  if (write(gate[1], "xxx", 3) != 3) {
    fprintf(2, "mlfqtest: error al liberar hijos\n");
    close(gate[1]);
    for (int i = 0; i < 3; i++)
      wait(0);
    exit(1);
  }
  close(gate[1]);
  for (int i = 0; i < 3; i++)
    wait(0);
  exit(0);
}
```

Este código es una base para incorporar y verificar en el commit de XV6 utilizado; no implementa el planificador, las trazas ni las mediciones del kernel.

En la consola de XV6 ejecutar:

```text
mlfqtest 100
```

El parámetro define la cantidad de trabajo, no una duración en ticks. 
Ir aumentando `base` (el valor de `100` en el ejemplo de ejecución) hasta que los tres hijos alcancen Q2 y se observe al menos una recuperación que afecte a un hijo aún activo. 
También deben observarse turnos entre hijos de igual prioridad y al menos una rotación de un hijo en Q2 por agotar su quantum de 15 ticks, como se pide en la sección 5.4. Si el parámetro inicial de `100`  ya cumple estas condiciones, conservarlo.

Registrar el parámetro final y utilizar exactamente el mismo programa, parámetro y configuración de CPU en RR y MLFQ. 
No usar un bucle que termine cuando hayan transcurrido cierta cantidad de ticks del reloj. Para comparar los tiempos de terminación, cada hijo debe realizar la misma cantidad de cálculo con RR y con MLFQ.

### 5.3. Comportamiento esperado

- Los hijos se crean en Q0, con consumo cero.
- Mientras están listos, compiten según la prioridad y el orden Round Robin establecidos.
- Un hijo que consume su presupuesto desciende al final de la cola siguiente, hasta Q2.
- En Q2, agotar el quantum produce rotación dentro de la misma cola.
- La recuperación periódica devuelve a Q0 a los hijos que en ese momento estén listos o ejecutándose.
- Los tres hijos terminan y el padre recoge sus terminaciones.
- Bajo RR no aparecen descensos ni recuperaciones de prioridad MLFQ.

La longitud exacta de un turno puede ser menor que el quantum por bloqueo, terminación, desalojo por prioridad o recuperación global. En esos casos debe identificarse el motivo y verificarse que los contadores se conservan o reinician según las reglas.

Esta prueba no caracteriza el comportamiento de cargas interactivas ni demuestra exhaustivamente la corrección de bloqueo/despertar o la ausencia de inanición para cualquier carga. Esas reglas se explicarán mediante el código y su diseño; las conclusiones experimentales deben limitarse al escenario observado.

### 5.4. Resultado observado y explicación

En el reporte, incluir los comandos utilizados, el parámetro definitivo, los PID de los hijos y fragmentos de trazas comentados. Identificar con valores concretos:

1. Una alternancia entre hijos de igual prioridad.
2. Un descenso Q0 → Q1 y otro Q1 → Q2 para cada hijo.
3. Una rotación por agotamiento de quantum en Q2.
4. Una recuperación de prioridad que afecte al menos a un hijo activo.
5. La terminación de los tres hijos.

Para cada observación, relacionar el resultado esperado con el observado y concluir si la regla se cumple. No sustituir las evidencias por mensajes que únicamente afirmen que el algoritmo funciona.

## 6. Trazabilidad y medición

### 6.1. Instrumentación del kernel

Modificar XV6 para registrar los eventos de planificación y los tiempos de creación y terminación. No basta con imprimir mensajes desde el programa de usuario, pues este no conoce todas las decisiones del planificador.

Según el commit de partida, revisar los archivos y funciones correspondientes a:

- Estructura y ciclo de vida del proceso: habitualmente `kernel/proc.h` y `kernel/proc.c`.
- Selección del siguiente proceso, bloqueo y despertar.
- Interrupciones del temporizador y contabilización del consumo: habitualmente `kernel/trap.c`, junto con los puntos de planificación relacionados.
- Opciones de compilación: `Makefile`.

Son puntos de referencia, no una lista obligatoria ni exhaustiva de archivos a modificar. Explicar qué cambió realmente el grupo y cómo evita inconsistencias en las colas, contadores y bloqueos del kernel.

### 6.2. Contenido de las trazas

Registrar, al menos, creación, despacho, salida de CPU, descenso, recuperación de prioridad y terminación. Para distinguir turnos interrumpidos, registrar también bloqueo y despertar. Cada evento debe permitir identificar:

- Planificador y tick del reloj.
- PID y evento.
- Cola anterior y nueva, cuando corresponda; en RR indicar que no aplica.
- Consumo acumulado del quantum, antes de reiniciarlo cuando corresponda.
- Motivo de la salida de CPU o del cambio de prioridad.

Ejemplo ilustrativo de formato —no corresponde a resultados reales—:

```text
tick=35 policy=MLFQ pid=4 event=DEMOTE from=Q0 to=Q1 used=5 reason=QUANTUM
```

No se exige imprimir una línea por cada tick: los registros de inicio y fin de turno y sus contadores deben bastar para reconstruir el comportamiento. No confundir tiempo de reloj transcurrido con ticks de CPU consumidos por un proceso.

### 6.3. Activación y captura

Incorporar la opción de compilación `TRACE=1` para activar los eventos detallados y `TRACE=0` para desactivarlos. El valor predeterminado será cero. Desactivar las trazas no debe desactivar la medición de creación y terminación.

Para demostrar MLFQ y guardar la salida de consola, ejecutar en el anfitrión:

```bash
make clean
make qemu CPUS=1 SCHEDULER=MLFQ TRACE=1 2>&1 | tee evidencia_mlfq.log
```

Dentro de XV6, ejecutar `mlfqtest` con el parámetro calibrado. Para salir de QEMU, utilizar `Ctrl-a` y luego `x`. Repetir para RR, cambiando `SCHEDULER=RR` y el nombre de salida a `evidencia_rr.log`.

El kernel puede imprimir los eventos de planificación directamente en la consola. 
También se permite guardarlos en memoria y exportarlos al finalizar la prueba.

Las trazas pueden obtenerse con instrumentación de consola en los eventos indicados; también se admite un registro en memoria exportado posteriormente. 
Cualquiera que sea el mecanismo, explicar los lugares del código del kernel donde se añadió el registro de eventos respetando la sincronización de XV6.

**NOTA** 'instrumentación' es el término usado para denotar la modificación de lugares del código para evidenciar la ocurrencia de  eventos de interés.

### 6.4. Tiempo en el sistema

Para cada hijo de la prueba registrar en el kernel:

- `t_creacion`: tick en que el hijo queda creado correctamente, antes de su primera ejecución.
- `t_terminacion`: tick al entrar en la ruta de salida del proceso, antes de imprimir su resumen y de pasar a estado zombi.
- `tiempo_sistema = t_terminacion - t_creacion`.

Utilizar los mismos puntos de medición bajo RR y MLFQ. La medida incluye la preparación mediante la tubería, las esperas y la ejecución: no representa únicamente tiempo de CPU. El instante en que el padre ejecuta `wait` no sustituye al instante de terminación del hijo.

Guardar los datos en el kernel y presentarlos al finalizar cada hijo o al recoger sus resultados. El resumen de medición debe estar disponible también con `TRACE=0`. No se exige una nueva llamada al sistema si el grupo puede obtener correctamente los datos mediante el mecanismo elegido.

Realizar la comparación temporal en ejecuciones con `TRACE=0`, usando el mismo esquema de resúmenes bajo ambos algoritmos. Así se reduce el efecto de las trazas detalladas o impresas en consola. Explicar que la instrumentación mínima y el entorno todavía pueden influir en los resultados.

```bash
make clean
make qemu CPUS=1 SCHEDULER=MLFQ TRACE=0 2>&1 | tee tiempos_mlfq.log
```

Repetir con `SCHEDULER=RR`, guardando `tiempos_rr.log`, y ejecutar dentro de XV6 la misma carga y parámetro.

## 7. Comparación y análisis

Presentar una tabla con datos reales. Emparejar los procesos por el trabajo asignado, no por igualdad de PID entre ejecuciones:

| Trabajo | Unidades de cálculo | Tiempo en el sistema RR (ticks) | Tiempo en el sistema MLFQ (ticks) | Diferencia MLFQ − RR (ticks) |
|---|---:|---:|---:|---:|
| 1 | base | | | |
| 2 | 2 × base | | | |
| 3 | 4 × base | | | |

Conservar también los ticks de creación y terminación que sustentan cada tiempo. Explicar las diferencias observadas en relación con los quantums, descensos, recuperación y competencia entre procesos. No se exige que MLFQ supere a RR en todos los resultados; se evalúan la implementación, la comparación bajo condiciones equivalentes y la interpretación sustentada.

Una ejecución temporal válida por política es suficiente. Si se realizan repeticiones, presentar sus resultados y explicar cómo se resumen, sin seleccionar únicamente la ejecución más favorable.

## 8. Evidencias y evaluación

Los porcentajes corresponden a la nota del proyecto.

| Criterio | Evidencia y aspectos evaluados | Peso |
|---|---|---:|
| Repositorio y versión entregada | Rama `MLFQ`, acceso al repositorio, commit base y final identificables. | 5 % |
| Implementación correcta de MLFQ | Tres colas, orden RR, contadores, descensos, bloqueo/despertar, recuperación y desalojo conforme a las reglas; explicación de estructuras, funciones y archivos. | 25 % |
| Prueba y trazabilidad | Integración de la carga, calibración, ejecución, logs y explicación del comportamiento esperado y observado. | 25 % |
| Selección durante la compilación | Compilación y arranque con RR y MLFQ, valor predeterminado y rechazo de valores inválidos. | 10 % |
| Comparación con RR | Medición correcta del tiempo en el sistema, condiciones equivalentes, tabla, análisis y limitaciones. | 15 % |
| Sustentación | Claridad, correspondencia entre explicación y evidencia, comprensión y participación relevante de todos los integrantes. | 20 % |
| **Total** | | **100 %** |

Los archivos modificados y nuevos deben explicarse por su función. No se otorgan puntos por aumentar su cantidad ni se exige crear archivos del kernel si el diseño no los necesita. El programa de prueba sí debe estar incluido en la entrega.

El reporte reúne y organiza las evidencias de los criterios anteriores; no tiene un porcentaje adicional. Mostrar una evidencia en el video y en el reporte no implica duplicar su puntuación.

## 9. Entregables

### 9.1. Repositorio

Proporcionar, en el medio de entrega y fuera del reporte versionado, el enlace al repositorio, la rama `MLFQ` y el hash del commit final (o un enlace permanente a ese commit). Obtener el hash una vez incorporados el reporte y las evidencias: editar el reporte para añadirlo generaría otro commit. El repositorio debe contener:

- Código de ambas opciones de planificación y selección en compilación.
- Programa `user/mlfqtest.c` integrado en la imagen.
- Instrumentación de trazas y medición.
- Instrucciones para reproducir la ejecución.
- Directorio `evidencias/` con `evidencia_mlfq.log`, `evidencia_rr.log`, `tiempos_mlfq.log` y `tiempos_rr.log`.
- Reporte y enlace al video.

Verificar que el docente pueda acceder al repositorio y al video. No es necesario publicar el repositorio si se proporciona el acceso correspondiente.

### 9.2. Reporte

Crear en la raíz del repositorio el archivo `reporte_implementacion_mlfq.md` con esta estructura:

1. **Integrantes y contribuciones:** nombres y responsabilidades.
2. **Entorno y versiones:** repositorio oficial de referencia, commit base, QEMU, compilador y una CPU virtual.
3. **Reglas y parámetros:** descripción de la variante implementada y correspondencia con este enunciado.
4. **Diseño e implementación:** estructuras de datos, funciones y lista completa de archivos modificados y nuevos, con su finalidad. Si no se agregan archivos del kernel, indicarlo y justificarlo. Incluir enlaces al código o fragmentos relevantes.
5. **Compilación y ejecución:** comandos para RR, MLFQ, trazas, captura de logs y ejecución de la prueba. Mostrar cómo se identifica el planificador activo.
6. **Prueba:** objetivo, programa utilizado, parámetro final, comportamiento esperado, resultado observado y explicación mediante fragmentos de trazas. Enlazar los logs completos.
7. **Comparación con RR:** puntos de medición, ticks registrados, tabla de tiempos y análisis.
8. **Limitaciones y problemas conocidos:** alcance de la prueba, reglas verificadas por inspección y dificultades pendientes, si existen.
9. **Referencias y herramientas utilizadas:** fuentes, código externo y herramientas de asistencia empleadas, indicando su contribución.
10. **Video de sustentación:** enlace al video.

### 9.3. Video de sustentación

- Duración máxima: **10 minutos**.
- Todos los integrantes deben aparecer con la cámara activa durante su intervención y presentar una contribución relevante.
- Se permite distribuir los temas: por ejemplo, un integrante explica una decisión técnica y otro presenta e interpreta una evidencia de funcionamiento. No se exige que cada integrante cubra ambos tipos de contenido.
- Explicar las reglas implementadas y mostrar los puntos principales del código, la selección de RR/MLFQ, una ejecución de la prueba, las trazas y la comparación de tiempos.
- La explicación debe corresponder con lo que aparece en pantalla. No basta con leer el reporte o mostrar resultados sin interpretarlos.
- Las demostraciones deben corresponder al commit final entregado. Se permite mostrar logs completos previamente obtenidos de ese commit para concentrar el video en los eventos relevantes.

## 10. Referencias de apoyo

- Repositorio oficial XV6 RISC-V: <https://github.com/mit-pdos/xv6-riscv>.
- Libro de XV6, capítulo de planificación: <https://mit-pdos.github.io/xv6-riscv-book/sched.html>.
- OSTEP, capítulo sobre MLFQ: <https://research.cs.wisc.edu/wind/OSTEP/cpu-sched-mlfq.pdf>.

Las reglas concretas exigidas para este proyecto son las de la sección 3. Cuando una referencia describa otra variante de MLFQ, no sustituye esta especificación.
