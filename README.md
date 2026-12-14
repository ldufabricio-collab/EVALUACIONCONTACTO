# Bienestar Digital

**Proyecto Integrador:** *El impacto de las nuevas tecnologías en la sociedad: desarrollo y proyección de soluciones informáticas*

| | |
|---|---|
| **Nombre del proyecto** | Bienestar Digital: registro y análisis del uso de la tecnología |
| **Integrante** | Pablo Benavides |
| **Asignatura** | Lógica de Programación |
| **Docente** | Msc. Lilian Aman |
| **Institución** | Universidad Internacional del Ecuador |
| **Fecha** | 13 de diciembre de 2026 |
| **Lenguaje** | Python 3.9 o superior (no necesita instalar ninguna librería) |

---

## Objetivo del sistema

Ayudar a las personas a **tomar conciencia de cómo usan la tecnología** y a equilibrar su uso, y permitir que un grupo **compare patrones, diferencias y similitudes** entre perfiles (estudiantes, personas trabajadoras y otros).

La tecnología amplía el acceso a la información, al estudio y al trabajo, pero un uso sin control puede restar descanso, atención y tiempo presencial. El primer paso para equilibrarlo es tener datos propios; este sistema los recoge, los evalúa con un **semáforo** y devuelve **recomendaciones**.

## Descripción de funcionalidades

| # | Funcionalidad | Qué hace |
|---|---|---|
| 1 | Crear o elegir usuario | Registra nombre, perfil y edad con validación. Cada persona tiene un identificador único. |
| 2 | Registrar uso del día | Pregunta los minutos de uso en 6 categorías (estudio/trabajo, aprendizaje, redes sociales, entretenimiento, mensajería, otros) y cuántos fueron después de las 23:00. |
| 3 | Semáforo de bienestar | Calcula un **índice de 0 a 100** y lo clasifica en verde, amarillo o rojo. Muestra el último día, los últimos 7 días y la racha en verde. |
| 4 | Cuestionario de percepción | Seis afirmaciones (escala 1 a 5) que miden el **beneficio percibido** y el **control** que la persona siente sobre su uso. |
| 5 | Recomendaciones | Consejos personalizados según los excesos detectados, el uso nocturno y la percepción. |
| 6 | **Análisis grupal** | Compara perfiles y detecta **patrones, diferencias y similitudes**, correlaciones entre hábitos y percepción, y redacta hallazgos con sus advertencias. |
| 7 | Exportar reportes | Guarda reportes en texto y los registros en CSV. |
| 8 | Datos de demostración | Carga 12 personas **simuladas** para probar el análisis grupal (siempre marcadas como «demo»). |
| 9 | Acerca del proyecto | Resume el impacto de la tecnología y las limitaciones del sistema. |

## Cómo ejecutarlo

Necesitas [Python 3.9+](https://www.python.org/downloads/). No hay que instalar nada más.

```bash
# Modo normal: guarda tus datos en datos/bienestar.json
python main.py

# Modo demostración: 12 personas simuladas, nada se guarda
python main.py --demo

# Recorrido automático por todas las funciones (ideal para el video)
python main.py --recorrido --pausa 1

# Pruebas automáticas (78 pruebas)
python -m unittest discover
```

> En Windows, si `python` no funciona, prueba con `py main.py`.

### Ejemplo de resultado

```
 Resumen del día 2026-12-13 - Ana Torres
 Índice de bienestar: 59.3 / 100   [AMARILLO]
 Total en pantalla: 9 h 20 min (560 min)
 Uso después de las 23:00: 110 min (referencia: hasta 30 min)

  Categoría                        Minutos  Límite      Estado
  Entretenimiento (video, juegos)      180     150      EXCEDE
  Redes sociales                       140      90      EXCEDE
  ...
 Recomendaciones:
  1. Reduce redes sociales: usaste 140 min y la referencia es 90 min. ...
```

## Estructura del repositorio

```
├── main.py                    Punto de entrada
├── bienestar_digital/         Código del sistema, organizado por capas
│   ├── interfaz_cli.py        Presentación: menú de consola
│   ├── reportes.py            Presentación: tablas, barras y CSV
│   ├── recorrido.py           Recorrido automático para la demostración
│   ├── servicios.py           Lógica de negocio: validaciones, semáforo, recomendaciones
│   ├── grupal.py              Lógica de negocio: análisis del grupo
│   ├── analisis.py            Núcleo funcional: funciones puras (map, filter, reduce...)
│   ├── modelos.py             Datos inmutables
│   ├── reglas.py              Límites y umbrales configurables
│   ├── repositorio.py         Datos: lectura y escritura en JSON
│   └── datos_demo.py          Datos: generador de datos simulados
├── tests/                     78 pruebas automáticas
└── docs/
    ├── 01_planificacion.md    Alcance, problema y cronograma de las 8 semanas
    ├── 02_unidades_y_codigo.md  Dónde se aplica cada unidad en el código
    ├── 03_guion_video.md      Guion del video demostrativo
    ├── diagramas/             Casos de uso, flujos, arquitectura, clases, secuencia
    ├── raptor/                Diagramas de flujo editables en RAPTOR (.rap)
    ├── documento_proyecto.docx  Documento del proyecto
    └── presentacion_proyecto.pptx  Presentación final
```

## Diagramas

Los diagramas están en [`docs/diagramas`](docs/diagramas/README.md) y GitHub los dibuja directamente:

- Casos de uso · Flujo del menú · Flujo de registro · Flujo del índice y semáforo · Flujo del análisis grupal · **Arquitectura por capas** · Clases · Secuencia

Los diagramas de flujo también están hechos en **RAPTOR** (archivos `.rap` editables y ejecutables) en [`docs/raptor`](docs/raptor/README.md).

```mermaid
flowchart TB
    persona(["Persona usuaria (consola)"])
    P["1. Presentación: interfaz_cli · reportes · recorrido"]
    L["2. Lógica de negocio: servicios · grupal"]
    F["3. Núcleo funcional: analisis (funciones puras)"]
    D["4. Dominio: modelos · reglas"]
    A["5. Datos: repositorio · datos_demo"]
    J[("datos/bienestar.json")]
    persona <--> P
    P --> L
    L --> F
    F --> D
    P --> A
    A --> D
    A <--> J
```

## Integración de las cuatro unidades

| Unidad | Contenido aplicado | Dónde verlo |
|---|---|---|
| 1 | Diagramas de funcionalidad y arquitectura de software | [`docs/diagramas`](docs/diagramas/README.md) |
| 2 | Diagramas de flujo, GitHub y configuración del entorno | [Diagramas de flujo](docs/diagramas/README.md), [archivos RAPTOR](docs/raptor/README.md), historial de commits, este repositorio |
| 3 | Estructuras lógicas (`if/elif/else`) y repetitivas (`for`, `while`), con comentarios | [`servicios.py`](bienestar_digital/servicios.py), [`interfaz_cli.py`](bienestar_digital/interfaz_cli.py) |
| 4 | Programación funcional: funciones puras, `map`, `filter`, `reduce`, `lambda`, composición, clausuras, recursión | [`analisis.py`](bienestar_digital/analisis.py), [`grupal.py`](bienestar_digital/grupal.py) |

Más detalle en [`docs/02_unidades_y_codigo.md`](docs/02_unidades_y_codigo.md).

## Relación con el impacto de la tecnología en la sociedad

El proyecto se centra en un aspecto concreto y medible: **el equilibrio entre el uso productivo y el uso de ocio de las pantallas, y su efecto en el descanso**. El sistema no juzga a las personas: les da información propia y compara grupos para entender patrones. La reflexión completa está en el [documento del proyecto](docs/documento_proyecto.docx).

## Limitaciones importantes

- Los **límites del semáforo son valores de referencia educativos** definidos por el equipo (se pueden cambiar en [`reglas.py`](bienestar_digital/reglas.py)). **No son un diagnóstico médico ni una norma oficial.**
- Los datos son **autoinformados**: la persona escribe sus minutos de uso, por lo que pueden ser inexactos.
- Los **datos de demostración son simulados**: los patrones que muestran reflejan los supuestos del generador, **no evidencia sobre personas reales**.
- Con pocas personas el análisis grupal es **solo orientativo**, y una correlación nunca demuestra causa y efecto. El sistema lo advierte en sus resultados.

## Tecnologías y herramientas

Python (biblioteca estándar), `unittest`, Git y GitHub, Mermaid y RAPTOR (diagramas de flujo).
