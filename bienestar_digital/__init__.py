"""Bienestar Digital: registro y análisis del uso de la tecnología.

Proyecto Integrador - "El impacto de las nuevas tecnologías en la sociedad:
desarrollo y proyección de soluciones informáticas".

Arquitectura por capas (de arriba hacia abajo):

    interfaz_cli / reportes   -> Presentación (menú de consola y textos)
    servicios / grupal        -> Lógica de negocio (validaciones, semáforo, hallazgos)
    analisis                  -> Núcleo funcional (funciones puras, map/filter/reduce)
    modelos / reglas          -> Datos inmutables y umbrales configurables
    repositorio / datos_demo  -> Persistencia en JSON y datos de ejemplo
"""

__version__ = "1.0.0"
