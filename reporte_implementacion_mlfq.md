**Universidad del Valle**
Escuela de Ingeniería de Sistemas y Computación
**Curso:** Sistemas Operativos
**Docente:** John Alexander Sanabria Ordoñez

**Integrantes**

| Nombre | Código |
|---|---|
| Nicol Vanessa Serna Gómez | 2537866-3743 |
| Sara Giraldo Mosquera | 2417139-3743 |
| Nicolas Andres Ramirez Correa | 2415510-3743 |

**Repositorio:** https://github.com/Nicoramirezc/Tarea-SO-xv6-riscv-MLFQ

---

## 1. Integrantes y contribuciones

| Integrante | Rol principal |
|---|---|
| Sara Giraldo Mosquera | Compilación, trazas y medición |
| Nicolas Andres Ramirez Correa | Núcleo MLFQ |
| Nicol Vanessa Serna Gómez | Prueba, evidencias y reporte |

### Nicolas Andres Ramirez Correa: núcleo MLFQ (25 %)

- Implementó las tres colas de procesos listos con quantums de 5, 10 y 15 ticks y la selección por prioridad con Round Robin dentro de cada cola.
- Contabilizó el consumo de CPU en `trap.c`, implementó los descensos Q0 → Q1 → Q2 y la rotación en Q2 cuando se agota el quantum.
- Hizo que el bloqueo, el despertar y `yield` conservaran nivel y consumo acumulado; los hijos de `fork` entran a Q0 con consumo cero y `exec` no reinicia esos datos.
- Programó el *priority boost* cada 100 ticks: reordena Q0, Q1, Q2 y el proceso en ejecución, y no desciende a nadie cuando el *boost* coincide con un vencimiento de quantum.
- Implementó el desalojo por prioridad en la siguiente interrupción del temporizador y las llamadas `trace_ev`, `trace_created` y `trace_exit`.
- Redactó las secciones 3 y 4 del reporte.
- Usó OpenCode con el modelo DeepSeek V4.1 Flash 1214 Free (`deepseek-v4.1-flash-free`) como apoyo puntual. La revisión del *boost* confirmó que el tick debía contabilizarse antes de aplicar la recuperación y que, si el *boost* coincidía con un vencimiento de quantum, ese tick no debía producir un descenso; el código quedó con esa precedencia. En el desalojo se revisó el caso del proceso que pierde la CPU frente a uno de mayor prioridad: vuelve al frente de su cola con `qlevel` y `qused` intactos, y el cambio se aplica en la siguiente interrupción del temporizador.

### Sara Giraldo Mosquera: compilación, trazas y medición (10 % + parte del 15 %)

- Agregó `SCHEDULER=RR|MLFQ`, con RR por defecto y un mensaje de error claro cuando el valor no es válido.
- Agregó `TRACE=0|1` con 0 por defecto, incorporó `mlfqtest` a `UPROGS` y el mensaje de arranque con el planificador y sus parámetros.
- Implementó `trace.c` con el formato de eventos del enunciado y el resumen de `t_creacion`, `t_terminacion` y `tiempo_sistema`, que también funciona con `TRACE=0`.
- Verificó que RR conserve la política original de XV6.
- Redactó las secciones 2, 5 y 7 (puntos de medición) del reporte.
- Usó Claude Sonnet 5.5 como apoyo puntual. Al revisar `make` se precisó que cambiar `SCHEDULER` o `TRACE` no recompila los objetos por sí solo, porque esas banderas no son dependencias del objetivo; por eso los comandos de evidencia ejecutan `make clean` antes de cada compilación. También se revisó el formato de la línea de traza para que incluyera `tick`, `policy`, `pid`, `event`, `from`, `to`, `used` y `reason`, y se comprobó que el resumen de medición se imprimiera igual con `TRACE=0`.

### Nicol Vanessa Serna Gómez: prueba, evidencias y reporte (25 % + parte del 15 %)

- Preparó y verificó `user/mlfqtest.c` contra el commit base de XV6.
- Escribió un script en Python que lee los logs y detecta los cinco puntos de la sección 5.4 del enunciado: alternancia, descensos, rotación en Q2, *boost* y terminación.
- Preparó la carpeta `evidencias/` y la plantilla de la tabla de comparación.
- Armó el reporte: secciones 1, 6, 7 (tabla y análisis), 8 y 9.
- Usó Claude Sonnet 5.5 como apoyo puntual. La revisión de redacción y ortografía se aplicó a los borradores de las secciones 1, 6, 7, 8 y 9, con correcciones de puntuación, tildes y frases ambiguas. También se usó para interpretar la salida de `verificar_logs.py`, en particular el conteo de eventos y el resultado de los cinco puntos, y para comprobar que los nombres de los eventos coincidieran con los del enunciado.

Las herramientas y los modelos de IA usados en esos casos se detallan en la sección 9.

## 2. Entorno y versiones

| Elemento | Valor |
|---|---|
| Repositorio oficial de referencia | <https://github.com/mit-pdos/xv6-riscv> |
| Commit base de XV6 | `fa2ddcb7ca87a77af579380a6eafd5aff163b44f` (`usertests: bound the zero-length pipe read regression test`) |
| Repositorio del grupo | <https://github.com/Nicoramirezc/Tarea-SO-xv6-riscv-MLFQ> |
| Rama de trabajo | `MLFQ` |
| Commit final | El commit final es el apuntado por el tag `entrega-mlfq` en la rama `MLFQ`; su hash se entrega fuera del reporte, como pide la sección 9.1 |
| Sistema anfitrión | Windows con WSL2, Debian GNU/Linux 13 (trixie), kernel `6.18.58.1-microsoft-standard-WSL2` |
| Compilador cruzado | `riscv64-linux-gnu-gcc (Debian 14.2.0-19) 14.2.0` |
| Emulador | QEMU `10.0.13` (Debian `1:10.0.13+ds-0+deb13u1`) |
| Construcción | GNU Make `4.4.1` |
| CPU virtual | Siempre `CPUS=1` en todas las ejecuciones y mediciones |

El trabajo partió del repositorio de la tarea anterior, que ya tenía el historial del fork sobre el commit base; sobre ese estado se creó la rama `MLFQ`. En WSL no se instalaron paquetes con `sudo`: los binarios y bibliotecas de Debian de las mismas versiones (`riscv64-linux-gnu-gcc 14.2.0` y `qemu-system-riscv64 10.0.13`) se extrajeron en una carpeta local y se añadieron al `PATH` y `LD_LIBRARY_PATH`. Esas fueron las versiones que compilaron y ejecutaron el proyecto.

## 3. Reglas y parámetros

Se implementó la variante de MLFQ definida en la sección 3 del enunciado, con estos parámetros en [`kernel/param.h`](kernel/param.h):

| Parámetro | Valor | Significado |
|---|---:|---|
| Colas | 3 (`Q0`, `Q1`, `Q2`) | `Q0` alta prioridad, `Q1` media, `Q2` baja |
| Quantum de `Q0` | 5 ticks de CPU | Al acumular 5 ticks desciende al final de `Q1` y reinicia el contador |
| Quantum de `Q1` | 10 ticks de CPU | Al acumular 10 ticks desciende al final de `Q2` y reinicia el contador |
| Quantum de `Q2` | 15 ticks de CPU | Al acumular 15 ticks rota al final de `Q2` y reinicia el contador |
| Intervalo de *priority boost* | 100 ticks del reloj | Contados desde el arranque, sin importar la política de ejecución del momento |
| Unidad de tick | Interrupción del temporizador de XV6 | No representa milisegundos ni tiempo real |

Cómo se aplican las reglas:

- **Colas y quantums (3.1):** `qused` solo aumenta cuando el proceso está `RUNNING` y llega un tick del temporizador. Estar listo o bloqueado no consume quantum.
- **Ingreso y selección (3.2):** todo proceso nuevo, incluidos `userinit` y los hijos de `fork`, entra al final de `Q0` con `qused = 0`. El planificador elige el inicio de la primera cola no vacía (`Q0`, luego `Q1`, luego `Q2`) y aplica Round Robin dentro de cada cola. El quantum es un máximo: un bloqueo, una terminación, un desalojo o un *boost* pueden cortar el turno antes.
- **Agotamiento y descenso (3.3):** a los 5 ticks en `Q0`, el proceso pasa al final de `Q1` con contador 0; a los 10 en `Q1`, al final de `Q2` con contador 0; a los 15 en `Q2`, vuelve al final de `Q2` con contador 0. El descenso o la rotación ocurren al alcanzar el presupuesto, no en cada tick.
- **Bloqueo, despertar y `yield` (3.4):** cuando un proceso se bloquea sale de las colas, pero conserva `qlevel` y `qused`; al despertar entra al final de su misma cola con el presupuesto restante. `yield()` conserva nivel y consumo y lo reinserta al final de la cola. `exec()` no modifica esos campos, así que no reinicia prioridad ni consumo.
- **Prevención de inanición (3.5):** cada 100 ticks del reloj, `Q0` se reconstruye con los procesos listos de las antiguas `Q0`, `Q1` y `Q2` en ese orden y, al final, el proceso en ejecución; todos pasan a `Q0` con `qused = 0`. Los bloqueados no están en las colas y conservan sus datos. El tick se contabiliza antes de aplicar el *boost*, y en ese tick no hay descenso por quantum.
- **Desalojo por prioridad (3.6):** si en la interrupción del temporizador hay un proceso listo en una cola de mayor prioridad, el proceso en ejecución vuelve al frente de su propia cola con nivel y consumo intactos, y el planificador elige al de mayor prioridad. La comprobación se hace en cada tick, así que el desalojo se hace efectivo a más tardar en la siguiente interrupción. Un proceso nuevo de igual prioridad no interrumpe el turno.
- **Selección en compilación (4):** `SCHEDULER=RR` conserva la política original de XV6 (ceder la CPU en cada tick y recorrer `proc[]` en orden); `SCHEDULER=MLFQ` activa las colas. `RR` y `TRACE=0` son los valores por defecto.

## 4. Diseño e implementación

### 4.1. Estructuras de datos

En [`kernel/proc.h`](kernel/proc.h) se agregaron campos a `struct proc`:

```c
  // Measurement, valid under both policies.
  uint t_creation;    // Tick when the process was created
  uint t_termination; // Tick when the process entered kexit()

  // MLFQ state. qnext/qprev link RUNNABLE processes in their ready queue.
  int qlevel;  // Queue level: 0 (Q0), 1 (Q1), 2 (Q2)
  int qused;   // Ticks consumed in the current level
  int inqueue; // Non-zero while linked in a ready queue
  struct proc *qnext;
  struct proc *qprev;
```

Las colas listas son listas doblemente enlazadas mediante `qnext`/`qprev`, con cabecera y cola estáticas en [`kernel/proc.c`](kernel/proc.c):

```c
static struct proc *mlfq_head[MLFQ_NLEVELS];
static struct proc *mlfq_tail[MLFQ_NLEVELS];
```

Solo los procesos `RUNNABLE` están enlazados (`inqueue == 1`); `RUNNING`, `SLEEPING`, `ZOMBIE` y `UNUSED` no pertenecen a ninguna cola. Las operaciones `mlfq_push_tail`, `mlfq_push_front`, `mlfq_pop_head`, `mlfq_higher_ready`, `mlfq_boost` y `mlfq_next` comprueban esa invariante con `panic()` si se intenta encolar dos veces un proceso o si la cabeza de una cola no es un `RUNNABLE` del nivel correcto.

### 4.2. Funciones principales y sincronización

- **Selección (`scheduler`, `mlfq_next`):** en `SCHEDULER=MLFQ`, el planificador llama a `mlfq_next()`, que busca de `Q0` a `Q2` la primera cola no vacía, adquiere `p->lock`, saca la cabeza y la despacha. Si no hay procesos listos, ejecuta `wfi`. En `SCHEDULER=RR` se conserva el recorrido original `for (p = proc; p < &proc[NPROC]; p++)` y solo se añade el registro `DISPATCH`.
- **Temporizador (`timer_tick`):** se invoca desde [`kernel/trap.c`](kernel/trap.c) en `usertrap()` y `kerneltrap()` cuando `which_dev == 2`. En `RR` llama a `yield_reason("TIMER")`, que reproduce el yield por tick original. En `MLFQ` incrementa `p->qused` solo si el proceso está `RUNNING`, comprueba `ticks % MLFQ_BOOST_INTERVAL == 0`, aplica descenso, rotación o desalojo por prioridad y llama a `sched()` si debe cambiar de proceso. El tick se contabiliza antes del *boost*; si coincide con un vencimiento de quantum, el *boost* tiene prioridad y no hay descenso en ese tick.
- **Recuperación global (`mlfq_boost`):** toma las cabezas de las tres colas, las recorre en orden `Q0`, `Q1`, `Q2`, pone `qlevel = 0` y `qused = 0` en cada proceso listo y registra `BOOST`. Si el núcleo ejecuta un proceso (`with_running`), lo agrega al final de la nueva `Q0`. Los procesos dormidos no están en las colas y no se modifican. La reconstrucción se hace con interrupciones deshabilitadas en la ruta del temporizador y bajo `p->lock` del proceso en ejecución.
- **Bloqueo, despertar y terminación (`sleep`, `wakeup`, `kkill`, `kexit`, `yield_reason`):** el proceso que se duerme no se reinserta; al despertar en `wakeup()` o por `kkill()` entra al final de `p->qlevel` con su `qused` intacto. `yield_reason()` lo reinserta al final de su misma cola. `kexit()` registra `t_termination` y el resumen de medición al entrar en la ruta de salida, antes de cerrar archivos y pasar a `ZOMBIE`.
- **Creación (`userinit`, `kfork`, `allocproc`):** `allocproc` inicializa los campos MLFQ; `userinit` y `kfork` insertan el proceso en `Q0` con `qlevel = 0`, `qused = 0` y registran `t_creation = ticks` cuando el proceso queda creado, antes de su primera ejecución.
- **Trazas y resumen ([`kernel/trace.c`](kernel/trace.c)):** `trace_ev()` imprime el formato común solicitado cuando `TRACE_ON` es 1 y se compila a no-op con `TRACE=0`. `trace_created()` y `trace_exit()` adaptan `from`/`to`/`used` a `NA` en RR. `trace_summary()` no depende de `TRACE_ON`: siempre imprime `medicion policy=... pid=... name=... t_creacion=... t_terminacion=... tiempo_sistema=...`.
- **Consistencia:** con `CPUS=1`, las colas se modifican con las interrupciones deshabilitadas en el planificador o con `p->lock` adquirido en las rutas de proceso (`kfork`, `yield`, `sleep`, `wakeup`, `kkill`, temporizador). `inqueue` evita inserciones duplicadas y los `panic()` detectan corrupción de colas. No se añadió soporte SMP; es una limitación declarada en la sección 8.

Fragmento representativo del núcleo del temporizador MLFQ:

```c
  acquire(&p->lock);

  // Count the tick first: only a RUNNING process consumes CPU.
  p->qused++;

  if (boost_due) {
    // Global recovery: rebuild Q0, including the running process at the end.
    // No demotion is applied on this same tick.
    mlfq_boost(1, p);
    need_yield = 1;
  } else {
    int level = p->qlevel;
    int used = p->qused;

    if (used >= MLFQ_QUANTUM(level)) {
      if (level < MLFQ_NLEVELS - 1) {
        p->qlevel = level + 1;
        p->qused = 0;
        mlfq_push_tail(p, level + 1);
        trace_ev(p, "DEMOTE", qname(level), qname(level + 1), used, "QUANTUM");
      } else {
        p->qused = 0;
        mlfq_push_tail(p, MLFQ_NLEVELS - 1);
        trace_ev(p, "ROTATE", "Q2", "Q2", used, "QUANTUM");
      }
      need_yield = 1;
    } else if (mlfq_higher_ready(level)) {
      mlfq_push_front(p, level);
      trace_ev(p, "PREEMPT", qname(level), qname(level), used, "PREEMPT");
      need_yield = 1;
    }
  }

  if (need_yield) {
    p->state = RUNNABLE;
    sched();
  }
  release(&p->lock);
```

### 4.3. Archivos modificados y nuevos

| Archivo | Tipo | Finalidad |
|---|---|---|
| [`Makefile`](Makefile) | Modificado | Opciones `SCHEDULER` (por defecto `RR`) y `TRACE` (por defecto `0`) con errores claros; defines `-DSCHEDULER_RR`/`-DSCHEDULER_MLFQ` y `-DTRACE_ON=0/1`; agrega `kernel/trace.o` a `OBJS` y `user/_mlfqtest` a `UPROGS` |
| [`kernel/param.h`](kernel/param.h) | Modificado | Constantes `MLFQ_NLEVELS`, quantums 5/10/15, intervalo de boost 100 y macro `MLFQ_QUANTUM(level)` |
| [`kernel/proc.h`](kernel/proc.h) | Modificado | Campos de medición (`t_creation`, `t_termination`) y de MLFQ (`qlevel`, `qused`, `inqueue`, `qnext`, `qprev`) en `struct proc` |
| [`kernel/proc.c`](kernel/proc.c) | Modificado | Colas MLFQ, selección, boost, contabilidad por tick, descenso/rotación, desalojo, bloqueo/despertar/yield, hooks de creación/medición; traza de despacho en RR sin cambiar su política |
| [`kernel/trap.c`](kernel/trap.c) | Modificado | Llama a `timer_tick()` en interrupciones de temporizador de usuario y de kernel |
| [`kernel/main.c`](kernel/main.c) | Modificado | Imprime en el arranque `scheduler: MLFQ (...)` con parámetros o `scheduler: RR (quantum=1 tick, ...)` |
| [`kernel/defs.h`](kernel/defs.h) | Modificado | Prototipos de `timer_tick`, `qname` y funciones de traza/medición |
| [`kernel/trace.c`](kernel/trace.c) | Nuevo | Implementa el formato de eventos, el resumen de medición siempre activo y los nombres de política/cola; se separa del planificador para aislar la instrumentación de consola |
| [`user/mlfqtest.c`](user/mlfqtest.c) | Nuevo | Programa de prueba de la sección 5.2 con tres hijos y proporción de trabajo 1:2:4 liberados por tubería |
| [`verificar_logs.py`](verificar_logs.py) | Nuevo | Script de apoyo que lee los logs de traza y comprueba los cinco puntos observables de la sección 5.4 |
| [`evidencias/evidencia_mlfq.log`](evidencias/evidencia_mlfq.log) | Nuevo | Salida de consola de `SCHEDULER=MLFQ TRACE=1` con `mlfqtest 1000` |
| [`evidencias/evidencia_rr.log`](evidencias/evidencia_rr.log) | Nuevo | Salida de consola de `SCHEDULER=RR TRACE=1` con `mlfqtest 1000` |
| [`evidencias/tiempos_mlfq.log`](evidencias/tiempos_mlfq.log) | Nuevo | Salida de consola de `SCHEDULER=MLFQ TRACE=0` con `mlfqtest 1000` |
| [`evidencias/tiempos_rr.log`](evidencias/tiempos_rr.log) | Nuevo | Salida de consola de `SCHEDULER=RR TRACE=0` con `mlfqtest 1000` |
| [`evidencias/capturas/`](evidencias/capturas/) | Nuevo | Seis capturas de terminal (`01_compilacion_mlfq.png`, `02_traza_mlfq.png`, `03_traza_rr.png`, `04_tiempos_mlfq.png`, `05_tiempos_rr.png`, `06_verificacion.png`) renderizadas a partir de los logs reales y embebidas en el reporte |

El único archivo nuevo del kernel es `kernel/trace.c`: concentra las funciones de impresión de trazas y medición y evita mezclar el formato de salida con la lógica de colas de `proc.c`. El resto de la instrumentación quedó en los puntos existentes del ciclo de vida del proceso.

## 5. Compilación y ejecución

### 5.1. Comandos principales

Desde la raíz del repositorio, con la herramienta de RISC-V y QEMU disponibles en el entorno:

```bash
# MLFQ con trazas detalladas
make clean
make qemu CPUS=1 SCHEDULER=MLFQ TRACE=1 2>&1 | tee evidencias/evidencia_mlfq.log

# RR con trazas detalladas
make clean
make qemu CPUS=1 SCHEDULER=RR TRACE=1 2>&1 | tee evidencias/evidencia_rr.log

# MLFQ y RR para medir tiempos, sin trazas detalladas
make clean
make qemu CPUS=1 SCHEDULER=MLFQ TRACE=0 2>&1 | tee evidencias/tiempos_mlfq.log
make clean
make qemu CPUS=1 SCHEDULER=RR TRACE=0 2>&1 | tee evidencias/tiempos_rr.log
```

En las cuatro sesiones se ejecutó dentro de XV6:

```text
mlfqtest 1000
```

Para salir de QEMU se usó `Ctrl-a` seguido de `x`. Un script local automatizó las ejecuciones: espera el prompt `$ `, envía `mlfqtest 1000` y luego `Ctrl-a x`. Los comandos `make qemu ... | tee` y la entrada en XV6 son los mismos.

### 5.2. Valores por defecto y rechazo de valores inválidos

Sin variables, el `Makefile` compila con `SCHEDULER=RR` y `TRACE=0`; la línea de compilación incluye `-DSCHEDULER_RR -DTRACE_ON=0`. Cualquier valor inválido detiene la construcción con un mensaje explícito:

```text
$ make -n CPUS=1 SCHEDULER=INVALID
Makefile:94: *** Valor invalido para SCHEDULER='INVALID'. Use SCHEDULER=RR o SCHEDULER=MLFQ.  Stop.

$ make -n CPUS=1 TRACE=2
Makefile:102: *** Valor invalido para TRACE='2'. Use TRACE=0 o TRACE=1.  Stop.
```

### 5.3. Identificación del planificador activo

Al arrancar, el kernel muestra la política seleccionada y, en MLFQ, sus parámetros:

```text
scheduler: MLFQ (Q0 quantum=5, Q1 quantum=10, Q2 quantum=15, boost=100 ticks, trace=1)
```

```text
scheduler: RR (quantum=1 tick, trace=1)
```

Con `TRACE=0` el mensaje también aparece, con `trace=0`. Las líneas de traza llevan `policy=MLFQ` o `policy=RR`, y los resúmenes de medición llevan `policy=`.

### 5.4. Capturas de terminal

Las capturas de las secciones 5, 6 y 7 son extractos renderizados de los logs reales de `evidencias/`: muestran los comandos de terminal y el contenido exacto de los logs. Los archivos `.log` completos siguen enlazados para verificarlos.

![Compilación y arranque de MLFQ con TRACE=1](evidencias/capturas/01_compilacion_mlfq.png)

*Captura 1. Compilación con `SCHEDULER=MLFQ TRACE=1`, arranque del kernel y ejecución de `mlfqtest 1000`; el mensaje `scheduler: MLFQ (...)` confirma la política activa.*

Transcripción de la captura 1 para visores que no muestran imágenes:

```text
$ make clean
$ make qemu CPUS=1 SCHEDULER=MLFQ TRACE=1 2>&1 | tee evidencias/evidencia_mlfq.log
...
gcc -Wno-unknown-attributes -I. -o mkfs/mkfs mkfs/mkfs.c
mkfs/mkfs fs.img README user/_cat user/_echo user/_forktest user/_grep user/_init user/_kill user/_ln user/_ls user/_mkdir user/_rm user/_sh user/_spin user/_stressfs user/_usertests user/_grind user/_wc user/_zombie user/_logstress user/_forphan user/_dorphan user/_mlfqtest user/_sync
nmeta 47 (boot, super, log blocks 31, inode blocks 13, bitmap blocks 1) blocks 1953 total 2000
balloc: first 1034 blocks have been allocated
balloc: write bitmap block at sector 46
qemu-system-riscv64 -machine virt -bios none -kernel kernel/kernel -m 128M -smp 1 -nographic -global virtio-mmio.force-legacy=false -drive file=fs.img,if=none,format=raw,id=x0 -device virtio-blk-device,drive=x0,bus=virtio-mmio-bus.0

xv6 kernel is booting

scheduler: MLFQ (Q0 quantum=5, Q1 quantum=10, Q2 quantum=15, boost=100 ticks, trace=1)
...
init: starting sh
$ mlfqtest 1000
```

## 6. Prueba

### 6.1. Objetivo y programa

Se usó [`user/mlfqtest.c`](user/mlfqtest.c), tomado del código de referencia de la sección 5.2. El padre crea tres hijos con `fork()`; cada hijo lee un byte de una tubería y ejecuta trabajo de CPU con factores 1, 2 y 4. El padre imprime los trabajos y libera a los tres con una sola llamada `write(gate[1], "xxx", 3)`. La carga es de `base`, `2 × base` y `4 × base` unidades.

**Calibración del parámetro:** con `base=100` los hijos terminan demasiado rápido: alcanzan `Q1`, pero los trabajos 1 y 2 terminan antes de completar `Q2` y no se llega al primer *boost* en el tick 100. Se eligió `base=1000`, con el que los tres hijos alcanzan `Q2`, agotan el quantum de 15 ticks al menos una vez y el *boost* del tick 100 ocurre mientras siguen activos. El mismo programa, `base=1000` y `CPUS=1` se usaron en RR y MLFQ.

### 6.2. Comportamiento esperado

- Los tres hijos entran a `Q0` con consumo 0 y se alternan en orden de llegada.
- Cada hijo desciende `Q0 → Q1` al consumir 5 ticks y `Q1 → Q2` al consumir 10 ticks.
- En `Q2`, agotar 15 ticks sin terminar produce una rotación dentro de `Q2`.
- En los ticks 100 y 200, los hijos listos o en ejecución vuelven a `Q0` con consumo 0; los bloqueados conservan su estado.
- Los tres hijos terminan, el padre los recoge con `wait` y se registra un resumen de medición por proceso.
- Bajo RR no aparecen eventos MLFQ (`DEMOTE`, `ROTATE`, `BOOST`, `PREEMPT`); cada tick produce un `YIELD reason=TIMER`.

### 6.3. Resultado observado y fragmentos de traza

Los hijos tienen PID 4, 5 y 6 para los trabajos 1, 2 y 3; el padre `mlfqtest` es PID 3. Esos PID se mantuvieron en `evidencia_mlfq.log` y `evidencia_rr.log`. El log completo está en [`evidencias/evidencia_mlfq.log`](evidencias/evidencia_mlfq.log).

![Captura de terminal: traza MLFQ](evidencias/capturas/02_traza_mlfq.png)

*Captura 2. Traza MLFQ registrada en `evidencias/evidencia_mlfq.log` con la alternancia en Q0/Q1, los descensos, las rotaciones, los boosts de los ticks 100 y la terminación de los hijos.*

**1. Alternancia entre hijos de igual prioridad.** Líneas 307–317:

```text
tick=5 policy=MLFQ pid=3 event=SLEEP from=Q0 to=NONE used=1 reason=BLOCK
tick=5 policy=MLFQ pid=4 event=DISPATCH from=Q0 to=CPU used=0 reason=SCHED
tick=10 policy=MLFQ pid=4 event=DEMOTE from=Q0 to=Q1 used=5 reason=QUANTUM
tick=10 policy=MLFQ pid=5 event=DISPATCH from=Q0 to=CPU used=0 reason=SCHED
tick=15 policy=MLFQ pid=5 event=DEMOTE from=Q0 to=Q1 used=5 reason=QUANTUM
tick=15 policy=MLFQ pid=6 event=DISPATCH from=Q0 to=CPU used=0 reason=SCHED
tick=20 policy=MLFQ pid=6 event=DEMOTE from=Q0 to=Q1 used=5 reason=QUANTUM
tick=20 policy=MLFQ pid=4 event=DISPATCH from=Q1 to=CPU used=0 reason=SCHED
tick=30 policy=MLFQ pid=4 event=DEMOTE from=Q1 to=Q2 used=10 reason=QUANTUM
tick=30 policy=MLFQ pid=5 event=DISPATCH from=Q1 to=CPU used=0 reason=SCHED
```

En `Q0` se despachan 4, 5 y 6 en orden, cada uno por exactamente 5 ticks; cuando los tres están en `Q1`, se despachan 4, 5 y 6 en el mismo orden. El padre PID 3 se bloquea en el tick 5 con `used=1` y no consume quantum. Esto cumple la regla de Round Robin por cola.

**2. Descenso `Q0 → Q1` y `Q1 → Q2` para cada hijo.** Valores concretos del log:

| Hijo | `Q0 → Q1` | `used` | `Q1 → Q2` | `used` |
|---|---:|---:|---:|---:|
| PID 4 (trabajo 1) | tick 10 | 5 | tick 30 | 10 |
| PID 5 (trabajo 2) | tick 15 | 5 | tick 40 | 10 |
| PID 6 (trabajo 3) | tick 20 | 5 | tick 50 | 10 |

Las líneas 309–319 muestran los seis eventos: `tick=10 ... pid=4 event=DEMOTE from=Q0 to=Q1 used=5 reason=QUANTUM`, `tick=15 ... pid=5 ... Q0 to=Q1 used=5`, `tick=20 ... pid=6 ... Q0 to=Q1 used=5`, `tick=30 ... pid=4 ... Q1 to=Q2 used=10`, `tick=40 ... pid=5 ... Q1 to=Q2 used=10` y `tick=50 ... pid=6 ... Q1 to=Q2 used=10`. Los descensos y el reinicio del contador se cumplen para los tres hijos.

**3. Rotación por agotamiento del quantum en `Q2`.** Líneas 327–329 y siguientes:

```text
tick=76 policy=MLFQ pid=5 event=ROTATE from=Q2 to=Q2 used=15 reason=QUANTUM
tick=91 policy=MLFQ pid=6 event=ROTATE from=Q2 to=Q2 used=15 reason=QUANTUM
tick=145 policy=MLFQ pid=6 event=ROTATE from=Q2 to=Q2 used=15 reason=QUANTUM
tick=161 policy=MLFQ pid=6 event=ROTATE from=Q2 to=Q2 used=15 reason=QUANTUM
```

PID 5 rota en el tick 76, 15 ticks después de su despacho en el tick 61; PID 6 rota en los ticks 91, 145, 161, 176 y 191. La permanencia y la rotación en `Q2` se cumplen.

**4. Recuperación de prioridad sobre un hijo activo.** En el tick 100:

```text
tick=100 policy=MLFQ pid=6 event=BOOST from=Q2 to=Q0 used=0 reason=BOOST
tick=100 policy=MLFQ pid=5 event=BOOST from=Q2 to=Q0 used=9 reason=BOOST
tick=100 policy=MLFQ pid=6 event=DISPATCH from=Q0 to=CPU used=0 reason=SCHED
tick=105 policy=MLFQ pid=6 event=DEMOTE from=Q0 to=Q1 used=5 reason=QUANTUM
tick=105 policy=MLFQ pid=5 event=DISPATCH from=Q0 to=CPU used=0 reason=SCHED
tick=110 policy=MLFQ pid=5 event=DEMOTE from=Q0 to=Q1 used=5 reason=QUANTUM
```

En el tick 100, PID 6 estaba listo en `Q2` (`used=0` tras su rotación) y PID 5 estaba en ejecución (`used=9`). La recuperación concatenó primero el proceso listo de `Q2` (PID 6) y luego el que estaba en ejecución (PID 5); ambos pasaron a `Q0` con consumo 0. PID 4 ya había terminado en el tick 61. PID 5 termina en el tick 146 y PID 6 en el 213, así que ambos siguieron activos después del *boost*. En el tick 200 hay otro *boost* sobre PID 6 (`from=Q2 to=Q0 used=9`, termina en 213). La recuperación periódica y la inclusión del proceso en ejecución se cumplen. El padre bloqueado conserva su consumo: en el tick 5 tiene `SLEEP ... from=Q0 to=NONE used=1` y en el tick 61 aparece `WAKEUP from=NONE to=Q0 used=1`; mientras está dormido no entra en el *boost* del tick 100.

**5. Terminación de los tres hijos.** Líneas 321–365:

```text
tick=61 policy=MLFQ pid=4 event=EXIT from=Q2 to=NONE used=11 reason=EXIT
medicion policy=MLFQ pid=4 name=mlfqtest t_creacion=4 t_terminacion=61 tiempo_sistema=57
tick=146 policy=MLFQ pid=5 event=EXIT from=Q2 to=NONE used=1 reason=EXIT
medicion policy=MLFQ pid=5 name=mlfqtest t_creacion=4 t_terminacion=146 tiempo_sistema=142
tick=213 policy=MLFQ pid=6 event=EXIT from=Q1 to=NONE used=8 reason=EXIT
medicion policy=MLFQ pid=6 name=mlfqtest t_creacion=4 t_terminacion=213 tiempo_sistema=209
tick=213 policy=MLFQ pid=3 event=EXIT from=Q0 to=NONE used=1 reason=EXIT
medicion policy=MLFQ pid=3 name=mlfqtest t_creacion=4 t_terminacion=213 tiempo_sistema=209
```

Los tres hijos terminan, el padre los recoge y sale en el tick 213; cada `tiempo_sistema` cumple `t_terminacion - t_creacion`. La terminación y la medición se cumplen.

El script [`verificar_logs.py`](verificar_logs.py) comprueba automáticamente los cinco puntos (alternancia, descensos, rotación, *boost* activo y terminación). Se reproduce con:

```bash
uv run --python 3.12 python verificar_logs.py evidencias/evidencia_mlfq.log
uv run --python 3.12 python verificar_logs.py evidencias/evidencia_rr.log
```

El script solo usa la biblioteca estándar, así que también funciona con `python3 verificar_logs.py ...` si Python 3 está instalado. El resultado para MLFQ fue:

```text
Conteo de eventos: {'BOOST': 3, 'CREATED': 6, 'DEMOTE': 11, 'DISPATCH': 80, 'EXIT': 4, 'ROTATE': 6, 'SLEEP': 57, 'WAKEUP': 55}
1. Alternancia en una misma cola: CUMPLE
2. Descensos por hijo: CUMPLE
3. Rotacion en Q2 por quantum de 15: CUMPLE
4. Recuperacion de prioridad sobre hijo activo: CUMPLE
5. Terminacion de los tres hijos: CUMPLE
RESULTADO MLFQ: OK
```

![Verificación automática de los logs MLFQ y RR](evidencias/capturas/06_verificacion.png)

*Captura 3. Salida de `verificar_logs.py` sobre `evidencia_mlfq.log` y `evidencia_rr.log`.*

**Comportamiento bajo RR.** En [`evidencias/evidencia_rr.log`](evidencias/evidencia_rr.log), cada tick produce `YIELD reason=TIMER` y el siguiente despacho alterna entre los hijos listos; en los ticks 5–11, por ejemplo:

```text
tick=5 policy=RR pid=4 event=DISPATCH from=NA to=NA used=NA reason=SCHED
tick=6 policy=RR pid=4 event=YIELD from=NA to=NA used=NA reason=TIMER
tick=6 policy=RR pid=5 event=DISPATCH from=NA to=NA used=NA reason=SCHED
tick=7 policy=RR pid=5 event=YIELD from=NA to=NA used=NA reason=TIMER
tick=7 policy=RR pid=6 event=DISPATCH from=NA to=NA used=NA reason=SCHED
tick=8 policy=RR pid=6 event=YIELD from=NA to=NA used=NA reason=TIMER
tick=8 policy=RR pid=4 event=DISPATCH from=NA to=NA used=NA reason=SCHED
```

El conteo del log RR es `{'CREATED': 6, 'DISPATCH': 559, 'EXIT': 4, 'SLEEP': 60, 'WAKEUP': 58, 'YIELD': 495}` y no contiene `DEMOTE`, `ROTATE`, `BOOST` ni `PREEMPT`; el script reporta `RESULTADO RR: OK`. Algunas líneas de usuario se parten en el log RR por la impresión concurrente de trazas en consola (por ejemplo, `trabajo=1` queda dividido entre dos líneas); los eventos y los resúmenes de medición están completos. RR conserva la política original y no aplica reglas MLFQ.

![Captura de terminal: traza RR](evidencias/capturas/03_traza_rr.png)

*Captura 4. Traza RR registrada en `evidencias/evidencia_rr.log`: `YIELD reason=TIMER` y despacho Round Robin por tick, sin eventos MLFQ, y terminación de los tres hijos.*

## 7. Comparación con RR

### 7.1. Puntos de medición

RR y MLFQ usan la misma medición, tomada con `TRACE=0` para reducir la interferencia de las trazas:

- `t_creation`: se asigna `ticks` en `userinit()` y `kfork()` después de copiar memoria y descriptores, antes de que el proceso pueda ejecutarse por primera vez.
- `t_termination`: se asigna `ticks` al entrar en `kexit()`, antes de cerrar archivos, liberar la inode y pasar a `ZOMBIE`.
- `tiempo_sistema = t_terminacion - t_creacion`: lo imprime `trace_summary()` en el mismo punto para ambas políticas. Incluye creación, espera en la tubería, turnos de CPU y espera del padre; no mide solo tiempo de CPU ni el instante en que el padre hace `wait`.

### 7.2. Ticks registrados y tabla comparativa

Ambas ejecuciones usaron `base=1000` y `TRACE=0`. Los datos se emparejan por trabajo y no por PID; en estas dos ejecuciones los PID coincidieron, pero el análisis no depende de eso:

| Trabajo | Unidades | RR PID / `t_creacion` / `t_terminacion` | Tiempo RR (ticks) | MLFQ PID / `t_creacion` / `t_terminacion` | Tiempo MLFQ (ticks) | Diferencia MLFQ − RR (ticks) |
|---|---:|---|---:|---|---:|---:|
| 1 | 1000 | 4 / 4 / 191 | 187 | 4 / 5 / 185 | 180 | −7 |
| 2 | 2000 | 5 / 4 / 321 | 317 | 5 / 5 / 281 | 276 | −41 |
| 3 | 4000 | 6 / 4 / 445 | 441 | 6 / 5 / 408 | 403 | −38 |

Respecto a RR, MLFQ terminó los trabajos 1, 2 y 3 con 3,7 %, 12,9 % y 8,6 % menos ticks de tiempo en el sistema, respectivamente. Los logs fuente son [`evidencias/tiempos_rr.log`](evidencias/tiempos_rr.log) y [`evidencias/tiempos_mlfq.log`](evidencias/tiempos_mlfq.log).

![Captura de tiempos MLFQ con TRACE=0](evidencias/capturas/04_tiempos_mlfq.png)

*Captura 5. Ejecución de `mlfqtest 1000` con `SCHEDULER=MLFQ TRACE=0`.*

```text
$ make clean
$ make qemu CPUS=1 SCHEDULER=MLFQ TRACE=0 2>&1 | tee evidencias/tiempos_mlfq.log
...
scheduler: MLFQ (Q0 quantum=5, Q1 quantum=10, Q2 quantum=15, boost=100 ticks, trace=0)
init: starting sh
$ mlfqtest 1000
trabajo=1 pid=4 unidades=1000
trabajo=2 pid=5 unidades=2000
trabajo=3 pid=6 unidades=4000
medicion policy=MLFQ pid=4 name=mlfqtest t_creacion=5 t_terminacion=185 tiempo_sistema=180
medicion policy=MLFQ pid=5 name=mlfqtest t_creacion=5 t_terminacion=281 tiempo_sistema=276
medicion policy=MLFQ pid=6 name=mlfqtest t_creacion=5 t_terminacion=408 tiempo_sistema=403
medicion policy=MLFQ pid=3 name=mlfqtest t_creacion=5 t_terminacion=408 tiempo_sistema=403
```

![Captura de tiempos RR con TRACE=0](evidencias/capturas/05_tiempos_rr.png)

*Captura 6. Ejecución de `mlfqtest 1000` con `SCHEDULER=RR TRACE=0`.*

```text
$ make clean
$ make qemu CPUS=1 SCHEDULER=RR TRACE=0 2>&1 | tee evidencias/tiempos_rr.log
...
scheduler: RR (quantum=1 tick, trace=0)
init: starting sh
$ mlfqtest 1000
trabajo=1 pid=4 unidades=1000
trabajo=2 pid=5 unidades=2000
trabajo=3 pid=6 unidades=4000
medicion policy=RR pid=4 name=mlfqtest t_creacion=4 t_terminacion=191 tiempo_sistema=187
medicion policy=RR pid=5 name=mlfqtest t_creacion=4 t_terminacion=321 tiempo_sistema=317
medicion policy=RR pid=6 name=mlfqtest t_creacion=4 t_terminacion=445 tiempo_sistema=441
medicion policy=RR pid=3 name=mlfqtest t_creacion=4 t_terminacion=445 tiempo_sistema=441
```

### 7.3. Análisis

- **Condiciones equivalentes:** ambos usaron el mismo `mlfqtest 1000`, `CPUS=1`, `TRACE=0`, el mismo kernel salvo la opción de compilación del planificador y una ejecución temporal por política.
- **Orden y proporción:** en ambos casos los trabajos terminan en la secuencia 1, 2, 3, coherente con las proporciones 1:2:4. Bajo MLFQ los tres hijos sufren descensos y *boosts* periódicos, pero el trabajo total de CPU es el mismo y a largo plazo el reparto sigue siendo Round Robin entre los procesos que compiten, así que el orden de terminación no cambia.
- **Diferencia observada:** MLFQ registró tiempos de sistema menores en los tres trabajos (7, 41 y 38 ticks menos). Una explicación compatible con la implementación es que RR cede en cada tick y hace más cambios de contexto y pasos de planificador (en las ejecuciones con trazas, RR registró 559 `DISPATCH` y 495 `YIELD` por temporizador, frente a 80 `DISPATCH` en MLFQ, donde los cambios de turno por temporizador se registran como `DEMOTE`, `ROTATE` o `BOOST` y no como `YIELD`), mientras que MLFQ permite turnos de 5, 10 o 15 ticks. Ese trabajo de kernel y el cambio de contexto consumen tiempo dentro del sistema; con quantums mayores, una fracción mayor de los ticks se dedica al cálculo del usuario y la carga termina en menos ticks de reloj. El *boost* cada 100 ticks no frena los trabajos largos, pero tampoco les da más tiempo total: solo redistribuye prioridad.
- **Magnitud y cautela:** las diferencias son moderadas y salen de una sola ejecución por política; no conviene concluir que MLFQ sea siempre más rápido ni extrapolar a cargas con E/S o interactivas. La medición incluye la preparación por tubería y las esperas, y el temporizador de QEMU avanza con el tiempo real del anfitrión, por lo que la carga del equipo y la sobrecarga de instrumentación pueden mover los valores absolutos. Por eso la comparación usa solo los dos logs `TRACE=0` y no los tiempos de `TRACE=1`.

## 8. Limitaciones y problemas conocidos

- **Alcance de la prueba:** solo se ejecutó el escenario intensivo en CPU solicitado (`mlfqtest 1000`, tres hijos, proporción 1:2:4, `CPUS=1`). No caracteriza cargas interactivas ni con E/S, ni demuestra ausencia de inanición para cualquier carga; las conclusiones experimentales se limitan a este escenario.
- **Reglas verificadas por inspección:** el desalojo por prioridad (`mlfq_higher_ready` y `mlfq_push_front` con evento `PREEMPT`) está implementado, pero no apareció en la traza observada: los tres hijos avanzaron sincronizados por los mismos niveles y nunca hubo un proceso de mayor prioridad mientras corría uno de menor. La conservación de nivel y consumo en `exec` y en el despertar por `kkill` también se revisó en el código; el bloqueo y el despertar sí se observaron en el padre y en los hijos.
- **Un solo procesador:** las colas y el *boost* se diseñaron para `CPUS=1`, que es lo exigido. `mlfq_boost` recorre las colas listas sin adquirir el `lock` de cada proceso listo y se apoya en que las interrupciones están deshabilitadas en esa ruta; con más de una CPU habría condiciones de carrera y no se garantiza su corrección.
- **Variabilidad temporal:** los ticks de QEMU dependen del tiempo real del anfitrión y de la carga del equipo; con una sola ejecución por política, una diferencia de pocos ticks puede cambiar entre corridas. Las trazas detalladas también alteran los tiempos, por lo que no se usan en la comparación temporal.
- **Intercalación en consola:** con `TRACE=1`, las impresiones del kernel y del usuario pueden intercalarse en el log de RR y partir una línea de `printf`; los eventos y las mediciones del kernel no se afectan.
- **Script de verificación:** `verificar_logs.py` analiza el formato de texto de los logs con expresiones regulares y asume los nombres de eventos y el formato de medición implementados; si cambia el formato de la traza, hay que ajustarlo.

## 9. Referencias y herramientas utilizadas

- Repositorio oficial de XV6 para RISC-V: <https://github.com/mit-pdos/xv6-riscv>.
- Libro de XV6, capítulo de planificación: <https://mit-pdos.github.io/xv6-riscv-book/sched.html>.
- OSTEP, capítulo sobre MLFQ: <https://research.cs.wisc.edu/wind/OSTEP/cpu-sched-mlfq.pdf>.
- Enunciado del proyecto: [`Proyecto_XV6_MLFQ_v2.md`](Proyecto_XV6_MLFQ_v2.md), incluido en el repositorio.
- Herramientas: Debian GNU/Linux 13 (trixie) sobre WSL2, `riscv64-linux-gnu-gcc 14.2.0`, QEMU `10.0.13`, GNU Make `4.4.1` y Python 3.12 (ejecutado con `uv`) para el script de verificación.
- **Código externo:** [`user/mlfqtest.c`](user/mlfqtest.c) se tomó del bloque de referencia de la sección 5.2 de [`Proyecto_XV6_MLFQ_v2.md`](Proyecto_XV6_MLFQ_v2.md). Se omitió el comentario inicial `// 'user/mlfqtest.c'` y `clang-format` unió en una sola línea el `printf` de la salida de los trabajos; la lógica y los textos impresos no cambiaron. El planificador MLFQ, las trazas, la medición y `verificar_logs.py` se implementaron sobre el XV6 base indicado en la sección 2.
- **Uso de inteligencia artificial:** Nicolas Andres Ramirez Correa usó OpenCode con el modelo DeepSeek V4.1 Flash 1214 Free (`deepseek-v4.1-flash-free`), mientras que Sara Giraldo Mosquera y Nicol Vanessa Serna Gómez usaron Claude Sonnet 5.5. En el núcleo MLFQ, la revisión del *boost* fijó que el tick se contabiliza antes de la recuperación y que no hay descenso en el mismo tick; la revisión del desalojo precisó que el proceso desplazado vuelve al frente de su cola con `qlevel` y `qused` intactos. En compilación y trazas, se identificó que cambiar `SCHEDULER` o `TRACE` exige `make clean` para que los objetos se recompilen con las banderas nuevas, y se comprobó que la línea de traza incluyera los ocho campos del enunciado y que la medición se imprimiera con `TRACE=0`. En el reporte, se corrigieron puntuación, tildes y frases ambiguas de los borradores, y se interpretó la salida de `verificar_logs.py`.

## 10. Video de sustentación

falta grabarlo y adjuntarlo aun
