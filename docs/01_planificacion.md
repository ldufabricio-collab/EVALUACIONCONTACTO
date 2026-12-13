# 1. Planificación del proyecto

## 1.1 Problema que se desea resolver

La tecnología está presente en el estudio, el trabajo y la vida social, pero la mayoría de las personas **no sabe cuánto tiempo dedica a cada tipo de uso** (productivo, ocio, comunicación) ni **qué tan tarde en la noche** lo hace. Sin ese dato es difícil notar un desequilibrio: el uso excesivo de redes sociales o entretenimiento y el uso de pantallas antes de dormir pueden restar descanso, atención y tiempo presencial.

**Pregunta guía:** ¿cómo puede una herramienta sencilla ayudar a una persona a ver su propio uso de la tecnología y, a la vez, permitir que un grupo compare patrones entre perfiles?

## 1.2 Alcance del sistema

**Incluye**

- Registro diario del uso de tecnología en 6 categorías, con minutos nocturnos (después de las 23:00).
- Índice de bienestar digital (0 a 100) y semáforo (verde, amarillo, rojo).
- Cuestionario de percepción (beneficio percibido y control percibido).
- Recomendaciones personalizadas.
- Análisis grupal: patrones, diferencias y similitudes entre perfiles, con correlaciones y advertencias.
- Exportación de reportes (texto y CSV) y datos de demostración simulados.
- Pruebas automáticas.

**No incluye** (queda como proyección futura)

- Medición automática del uso desde el sistema operativo o el celular.
- Aplicación móvil o web, cuentas con contraseña y almacenamiento en la nube.
- Diagnóstico médico o psicológico: los límites son de referencia educativa.

## 1.3 Objetivos

**General:** desarrollar un sistema funcional que registre y analice el uso de la tecnología para promover un uso equilibrado y reflexionar sobre su impacto en la sociedad.

**Específicos**

1. Diseñar los diagramas de funcionalidad y la arquitectura del sistema (Unidad 1).
2. Configurar el entorno, el repositorio en GitHub y los diagramas de flujo (Unidad 2).
3. Implementar la lógica con estructuras condicionales y repetitivas, comentando lo complejo (Unidad 3).
4. Aplicar técnicas de programación funcional en el análisis de datos (Unidad 4).
5. Evaluar el sistema, discutir sus limitaciones e implicaciones y presentar el resultado.

## 1.4 Cronograma de actividades (semanas 1 a 8)

Basado en el calendario de la asignatura. Cada bloque indica la actividad autónoma, lo que se hizo en el proyecto y la evidencia en el repositorio.

| Semanas | Unidad y temas | Actividad de la asignatura | Qué se hace en el proyecto | Evidencia en el repositorio |
|---|---|---|---|---|
| **1 y 2** | Unidad 1 · Temas 1 y 2 | **Actividad autónoma 1:** selección del programa a desarrollar y generación de diagramas funcionales y arquitectura de software | Investigar los tipos de diagramas (casos de uso, flujo, clases, secuencia) y de arquitectura. Elegir el problema, resolverlo en pasos, diseñar el sistema y dibujar el diagrama de arquitectura a nivel macro. | `docs/01_planificacion.md`, `docs/diagramas/` (casos de uso, arquitectura, clases, secuencia) |
| **3 y 4** | Unidad 2 · Temas 3 y 4 | **Actividad autónoma 2:** inicio del desarrollo de software y configuración del entorno | Configurar GitHub y el entorno de desarrollo. Hacer los diagramas de flujo de las funcionalidades identificadas. Entregar un avance de la codificación. | Repositorio y commits, diagramas de flujo (`02`, `03`, `04`), `modelos.py`, `reglas.py`, `repositorio.py` |
| **5 y 6** | Unidad 3 · Temas 5 y 6 | **Actividad autónoma 3:** desarrollo del programa seleccionado | Implementar **estructuras lógicas** (condicionales) y **repetitivas** (ciclos) y comentar las funcionalidades más complejas. | `servicios.py`, `interfaz_cli.py`, pruebas en `tests/` |
| **7** | Unidad 4 · Tema 7 | **Actividad autónoma 4:** foro de dudas y comentarios, presentaciones del proyecto, aplicación de técnicas de **programación funcional** | Aplicar programación funcional al análisis. Evaluar el código de otro estudiante y participar al menos 3 veces (una opción de optimización por participación y exponer dudas). | `analisis.py`, `grupal.py`, sección 1.5 de este documento |
| **8** | Unidad 4 · Tema 8 | **Entrega final:** software funcional terminado integrando las 4 unidades | Completar el repositorio con README, documento del proyecto y presentación con video demostrativo. | `README.md`, `docs/documento_proyecto.docx`, `docs/presentacion_proyecto.pptx`, `docs/03_guion_video.md` |

> **Nota:** el calendario original no trae fechas, solo semanas. Si tu docente asignó fechas concretas, agrégalas en una columna adicional.

## 1.5 Semana 7: revisión de código entre pares

En el foro de la semana 7 se evalúa el código de otro estudiante. Esta lista sirve para preparar las 3 participaciones y también para revisar el propio proyecto:

- [ ] **Claridad:** ¿los nombres de funciones y variables dicen lo que hacen?
- [ ] **Funciones pequeñas:** ¿cada función hace una sola cosa?
- [ ] **Validación:** ¿se controla qué pasa si la persona escribe letras, números negativos o nada?
- [ ] **Repetición de código:** ¿hay bloques copiados que podrían ser una función?
- [ ] **Pruebas:** ¿existen pruebas para los casos límite (cero, máximo, lista vacía)?
- [ ] **Optimización posible (una por participación):** por ejemplo, reemplazar un ciclo con acumulador por `sum` o `reduce`, mover un valor fijo a un archivo de reglas, o separar el cálculo de la impresión.
- [ ] **Duda a exponer:** una pregunta concreta sobre una decisión de diseño.

## 1.6 Riesgos y cómo se manejan

| Riesgo | Cómo se maneja |
|---|---|
| Datos autoinformados e inexactos | Se declara como limitación; los reportes hablan de «referencia» y no de diagnóstico. |
| Pocos datos reales para el análisis grupal | El sistema advierte cuando hay menos de 30 personas; los datos simulados se marcan siempre como «demo». |
| Que los patrones simulados se tomen por reales | La opción 6 muestra «de demostración (SIMULADOS)» y el documento lo explica. |
| Pérdida de datos por un corte al guardar | El repositorio escribe un archivo temporal y luego lo reemplaza. |
