# Diagramas de flujo editables en RAPTOR

Esta carpeta contiene la versión **editable y ejecutable en RAPTOR** de los diagramas de flujo del proyecto
*Bienestar Digital* (Unidad 2). Los diagramas en Mermaid de `docs/diagramas/` siguen siendo la versión para
leer; los archivos `.rap` sirven para **abrirlos, modificarlos y ejecutarlos paso a paso** en RAPTOR.

**Autor:** Pablo Benavides · **Asignatura:** Lógica de Programación · **Docente:** Msc. Lilian Aman ·
**Universidad Internacional del Ecuador**

## Archivos

| Archivo `.rap` | Equivale a los diagramas | Hojas (pestañas) | Qué modela |
|---|---|---|---|
| `02_flujo_menu_principal.rap` | 02 Menú principal | `main`, `mostrar_menu`, `ejecutar_accion` | Ciclo del menú hasta escribir 0, opción no válida y aviso de error sin cerrar el programa. |
| `03_flujo_registro_uso.rap` | 03a y 03b Registrar uso | `main`, `categorias` | Validación de la fecha, registro existente, ciclo por las seis categorías (minutos de 0 a 1440 y minutos nocturnos) y guardado. |
| `04_flujo_indice_y_semaforo.rap` | 04a y 04b Índice y semáforo | `main`, `semaforo` | Cálculo del índice de 0 a 100 (penalizaciones, bono productivo, límites) y clasificación verde, amarillo o rojo. |
| `05_flujo_analisis_grupal.rap` | 05 Análisis grupal | `main`, `cuadrante` | Núcleo del análisis: compara dos perfiles (similares y diferentes), ubica el cuadrante de percepción y advierte si hay pocos usuarios. |

La carpeta `vista_previa/` tiene una imagen de cada hoja, dibujada por RAPTOR, para ver el diagrama sin abrirlo.

## Cómo abrirlos

1. Abre **RAPTOR** (se usó la versión de 2019).
2. Menú **File → Open** y elige el archivo `.rap`, o haz doble clic sobre él.
3. Las hojas están en las pestañas de la parte superior. Los módulos (`mostrar_menu`, `categorias`, `semaforo`, ...) se llaman desde `main` con el símbolo de **Call**.
4. Para ejecutar, usa el botón de ejecución (triángulo verde) de la barra de herramientas. RAPTOR pide los datos en una ventana y muestra los resultados en su consola.

## Casos de prueba para ejecutarlos

Escribe los valores **en el orden indicado**; cada uno responde a una entrada (`Input`) del diagrama.

**02 Menú principal**

| Entradas | Resultado esperado |
|---|---|
| `5`, `0`, `12`, `2`, `1`, `0` | Ejecuta la opción 5 (sin error), rechaza la 12 con «Opción no válida», ejecuta la 2 con error simulado y muestra el aviso, y termina con 0. |

**03 Registrar uso**

| Camino | Entradas | Resultado esperado |
|---|---|---|
| Se guarda el día | `1`, `1`, `1`, `2000`, `120`, `200`, `10`, `0`, `95`, `40`, `0`, `-5`, `30`, `0`, `0` | Rechaza 2000, 200 y -5 y vuelve a preguntar; termina con «Día guardado». |
| Fecha no válida | `0` | «Fecha no válida: aviso» y vuelve al menú. |
| Sin datos | `1`, `0`, `0`, `0`, `0`, `0`, `0`, `0` | «Nada que guardar». |
| No reemplaza | `1`, `1`, `0` | «Se conserva el registro». |

**04 Índice y semáforo** (6 minutos de uso, uno por categoría, y al final los minutos nocturnos)

| Entradas | Índice | Semáforo |
|---|---|---|
| `120 60 100 160 130 70` y `50` | 75.5 | VERDE |
| `60 30 110 170 130 80` y `45` | 69.7 | AMARILLO |
| `60 0 120 180 150 90` y `60` | 43.9 | ROJO |
| `30 0 400 500 300 200` y `150` | 0.0 | ROJO |
| `240 120 60 30 45 10` y `0` | 100.0 | VERDE |
| `0 0 0 0 0 0` y `0` | 100.0 | VERDE |

**05 Análisis grupal** (usuarios; seis pares de promedios del perfil A y B; beneficio y control)

| Entradas | Resultado esperado |
|---|---|
| `12`; `100 110`, `30 45`, `90 150`, `200 80`, `120 125`, `40 10`; `56`, `38` | 2 similares, 4 diferentes, mayor diferencia 120 (categoría 4), «Bajo en ambos» y advertencia por pocos usuarios. |
| `40`; `100 100`, `50 50`, `60 60`, `70 70`, `80 80`, `90 90`; `70`, `65` | 6 similares, mayor diferencia 0, «Equilibrado», sin advertencia. |
| `30`; `10 200` y cinco pares `0 0`; `40`, `75` | 5 similares, mayor diferencia 190 (categoría 1), «Control sin beneficio». |
| `5`; `10 11`, `20 30`, `40 50`, `60 70`, `80 90`, `100 100`; `80`, `30` | 6 similares, mayor diferencia 10 (categoría 2), «Beneficio sin control» y advertencia. |

## Relación con el código en Python

- Los límites diarios, el tope de 25 puntos por categoría y por uso nocturno, el bono de hasta 10 puntos y los umbrales del
  semáforo (75 y 50) son los mismos de `bienestar_digital/reglas.py`.
- Se comprobó que los resultados del diagrama 04 coinciden con `analisis.calcular_indice` y que los del diagrama 05 coinciden
  con `servicios.cuadrante_percepcion` en los 10 casos de las tablas anteriores.
- El diagrama 05 de Mermaid describe la tubería completa (promedios, correlaciones de Pearson, hallazgos). En RAPTOR se
  modela su **núcleo ejecutable** (comparación de perfiles, cuadrante y advertencia); el resto queda en el código Python.
- El módulo `ejecutar_accion` del diagrama 02 es un marcador: pregunta si se simula un error para mostrar la rama de aviso.
  El detalle de cada acción está en los diagramas 03 a 05 y en `interfaz_cli.py`.

## Cómo se generaron y verificaron

Los archivos se construyeron con las librerías de RAPTOR 2019 y se guardaron en su formato nativo (`.rap`), por lo que
RAPTOR los abre y los edita como cualquier diagrama propio. Cada archivo se cargó y se ejecutó con RAPTOR para comprobar
los casos de prueba de arriba. Los resultados son datos de ejemplo, no medidas reales de personas.
