# 2. Dónde se aplica cada unidad en el código

Esta guía ayuda a evidenciar que el proyecto integra los contenidos de las cuatro unidades. Los números de línea corresponden al código actual.

## Unidad 1 · Diagramas de funcionalidad y arquitectura

| Concepto | Evidencia |
|---|---|
| Diagrama de casos de uso | [`docs/diagramas/01_casos_de_uso.png`](diagramas/01_casos_de_uso.png) |
| Arquitectura por capas | [`docs/diagramas/06_arquitectura.png`](diagramas/06_arquitectura.png) y la estructura de carpetas del repositorio |
| Diagrama de clases y de secuencia | [`07_clases.png`](diagramas/07_clases.png), [`08_secuencia_registrar_uso.png`](diagramas/08_secuencia_registrar_uso.png) |
| Separación de responsabilidades | Cada módulo tiene una sola tarea y su primera línea (docstring) la explica |

## Unidad 2 · Diagramas de flujo, GitHub y entorno de desarrollo

| Concepto | Evidencia |
|---|---|
| Diagramas de flujo de las funcionalidades | [`02`](diagramas/02_flujo_menu_principal.png), [`03a`](diagramas/03a_flujo_registro_preparacion.png), [`03b`](diagramas/03b_flujo_registro_ciclo.png), [`04a`](diagramas/04a_flujo_indice.png), [`04b`](diagramas/04b_flujo_semaforo.png), [`05`](diagramas/05_flujo_analisis_grupal.png). Versión editable y ejecutable en RAPTOR: [`docs/raptor`](raptor/README.md) |
| Control de versiones con GitHub | Este repositorio y su historial de commits |
| Entorno de desarrollo | `requirements.txt`, `.gitignore`, ejecución con `python main.py`, pruebas con `python -m unittest discover` |

## Unidad 3 · Estructuras lógicas y repetitivas

**Condicionales (`if / elif / else`)**

| Dónde | Qué decide |
|---|---|
| [`servicios.py:102`](../bienestar_digital/servicios.py) `clasificar_semaforo` | Verde, amarillo o rojo según el índice |
| [`servicios.py:152`](../bienestar_digital/servicios.py) `generar_recomendaciones` | Qué consejos mostrar (exceso por categoría, uso nocturno, poco uso productivo, color del día) |
| [`servicios.py:216`](../bienestar_digital/servicios.py) `cuadrante_percepcion` | En qué cuadrante de beneficio/control cae una persona |
| [`servicios.py:83`](../bienestar_digital/servicios.py) `crear_registro` | Rechaza categorías desconocidas, minutos fuera de rango y nocturnos mayores al total |
| [`grupal.py:121`](../bienestar_digital/grupal.py) `_comparar_perfiles` | Si una categoría es «similar» o «diferente» entre perfiles |

**Ciclos (`for`, `while`)**

| Dónde | Qué repite |
|---|---|
| [`interfaz_cli.py:96`](../bienestar_digital/interfaz_cli.py) `ejecutar` | `while True`: el menú se repite hasta que se elige salir |
| [`interfaz_cli.py:58`](../bienestar_digital/interfaz_cli.py) `pedir_entero` | `while True`: repite la pregunta hasta recibir un entero válido |
| [`interfaz_cli.py:170`](../bienestar_digital/interfaz_cli.py) `accion_registrar_uso` | `for`: una pregunta por cada categoría |
| [`servicios.py:24`](../bienestar_digital/servicios.py) `generar_id` | `while`: busca un identificador que no exista |
| [`servicios.py:130`](../bienestar_digital/servicios.py) `resumir_ultimos_dias` | `for` con cuenta regresiva sobre los últimos 7 días |

**Comentarios en lo complejo:** `generar_id` (normalización de tildes), `calcular_indice` (reglas del índice) y `agrupar_por` (por qué se ordena antes de agrupar) explican el *por qué*, no solo el *qué*.

## Unidad 4 · Programación funcional

Todas estas funciones están en [`analisis.py`](../bienestar_digital/analisis.py) y son **puras**: no modifican sus entradas ni leen o escriben archivos. Los datos son **inmutables** (`@dataclass(frozen=True)` en [`modelos.py`](../bienestar_digital/modelos.py)).

| Técnica | Dónde |
|---|---|
| `map` | `puntaje_cuestionario` (conversión de respuestas) y comprensiones en `grupal.py` |
| `filter` | `filtrar_por` ([línea 37](../bienestar_digital/analisis.py)) |
| `reduce` | `sumar_minutos`, `sumar_nocturno` y `minutos_por_categoria` ([línea 94](../bienestar_digital/analisis.py)), que construye un diccionario nuevo en cada paso |
| `lambda` | `del_usuario`, `de_la_fecha`, `agrupar_por(lambda r: r.fecha, ...)` |
| Funciones de orden superior | `agrupar_por(clave, elementos)`, `contar_por(clave, ...)` reciben una función como argumento |
| Clausuras | `crear_detector_exceso` ([línea 71](../bienestar_digital/analisis.py)) devuelve una función que «recuerda» los límites |
| Aplicación parcial | `partial(penalizacion_categoria, limites=limites)` en `calcular_indice` |
| `starmap` y `groupby` | `calcular_indice` y `agrupar_por` (módulo `itertools`) |
| Composición de funciones | `compose` ([línea 27](../bienestar_digital/analisis.py)), probada en `tests/test_analisis.py` |
| Recursión | `racha_verde` ([línea 157](../bienestar_digital/analisis.py)) |
| Comprensiones | `{k: len(g) for ...}`, `{c: totales.get(c, 0) / n_dias for c in ...}` |
| Estadística pura | `correlacion_pearson` ([línea 201](../bienestar_digital/analisis.py)) |

## Cómo verificar que todo funciona

```bash
python -m unittest discover -v     # 78 pruebas
python main.py --recorrido         # recorrido automático de todas las funciones
```
