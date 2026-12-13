"""modelos.py - Estructuras de datos del sistema.

Todas las clases son *inmutables* (``frozen=True``): una vez creadas no se
pueden modificar. Esto es un principio de la programación funcional (Unidad 4)
y evita errores por cambios inesperados al pasar los datos entre funciones.
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Usuario:
    """Persona que registra su uso de tecnología."""

    id: str          # identificador único, p. ej. "ana_perez"
    nombre: str
    perfil: str      # "estudiante" | "trabajador" | "otro"
    edad: int
    origen: str = "real"   # "real" = dato ingresado | "demo" = dato de ejemplo


@dataclass(frozen=True)
class RegistroUso:
    """Minutos de uso de una categoría tecnológica en un día."""

    usuario_id: str
    fecha: str              # formato ISO: AAAA-MM-DD
    categoria: str          # clave de reglas.CATEGORIAS
    minutos: int
    nocturno_min: int = 0   # minutos (dentro de `minutos`) usados después de las 23:00


@dataclass(frozen=True)
class Pregunta:
    """Afirmación del cuestionario de percepción (escala 1 a 5)."""

    texto: str
    dimension: str           # "beneficio" o "control"
    invertida: bool = False  # True: estar de acuerdo es algo negativo


@dataclass(frozen=True)
class RespuestaCuestionario:
    """Respuestas (1 a 5) de un usuario al cuestionario, en el orden de las preguntas."""

    usuario_id: str
    fecha: str
    respuestas: Tuple[int, ...]


@dataclass(frozen=True)
class ResumenDia:
    """Resultado de evaluar un día de uso: totales, índice y semáforo."""

    fecha: str
    total_min: int
    por_categoria: Tuple[Tuple[str, int], ...]   # ((categoria, minutos), ...)
    nocturno_min: int
    indice: float            # 0 a 100 (más alto = más equilibrado)
    semaforo: str            # "verde" | "amarillo" | "rojo"
