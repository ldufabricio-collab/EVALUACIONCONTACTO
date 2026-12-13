"""reglas.py - Reglas de negocio y constantes configurables.

Todos los umbrales viven en este archivo para poder ajustarlos sin tocar la
lógica del programa. Son valores de REFERENCIA definidos por el equipo con fines
educativos: no constituyen un diagnóstico médico ni una norma oficial.
"""

from .modelos import Pregunta

# Categorías de uso: clave interna -> nombre para mostrar al usuario.
CATEGORIAS = {
    "estudio_trabajo": "Estudio / trabajo",
    "aprendizaje": "Aprendizaje en línea",
    "redes_sociales": "Redes sociales",
    "entretenimiento": "Entretenimiento (video, juegos)",
    "mensajeria": "Mensajería y llamadas",
    "otros": "Otros usos",
}

# Límite diario de referencia en minutos. None = sin límite (uso productivo).
LIMITES_DIARIOS = {
    "estudio_trabajo": None,
    "aprendizaje": None,
    "redes_sociales": 90,
    "entretenimiento": 150,
    "mensajeria": 120,
    "otros": 60,
}

CATEGORIAS_PRODUCTIVAS = ("estudio_trabajo", "aprendizaje")
CATEGORIAS_OCIO = ("redes_sociales", "entretenimiento")

# Uso después de las 23:00 que se tolera antes de penalizar el índice.
LIMITE_NOCTURNO_MIN = 30

# Cálculo del índice de bienestar (0 a 100).
PENALIZACION_MAX_CATEGORIA = 25.0   # máximo que resta cada categoría excedida
PENALIZACION_MAX_NOCTURNO = 25.0    # máximo que resta el uso nocturno
BONUS_MAX_PRODUCTIVO = 10.0         # máximo que suma el uso productivo

# Semáforo: verde si índice >= UMBRAL_VERDE; amarillo si >= UMBRAL_AMARILLO; si no, rojo.
UMBRAL_VERDE = 75.0
UMBRAL_AMARILLO = 50.0

# Dos perfiles se consideran "similares" en una categoría si su promedio
# diario difiere en menos de estos minutos.
UMBRAL_SIMILITUD_MIN = 15

# Cantidad mínima de usuarios para no advertir que los resultados son orientativos.
USUARIOS_MINIMOS_CONFIABLES = 30

MINUTOS_MAX_DIA = 1440   # 24 horas

PERFILES = {
    "estudiante": "Estudiante",
    "trabajador": "Persona trabajadora",
    "otro": "Otro perfil",
}

# Cuestionario de percepción: 6 afirmaciones, escala 1 (muy en desacuerdo) a 5 (muy de acuerdo).
# Dimensión "beneficio": cuánto valor aporta la tecnología.
# Dimensión "control": cuánto control siente la persona sobre su propio uso.
# Las preguntas "invertidas" puntúan al revés (estar de acuerdo es negativo).
PREGUNTAS = (
    Pregunta("La tecnología me ayuda a ser más productivo/a en mis tareas.", "beneficio"),
    Pregunta("Siento que uso el celular más tiempo del que quisiera.", "control", invertida=True),
    Pregunta("Reviso mis dispositivos justo antes de dormir.", "control", invertida=True),
    Pregunta("La tecnología me mantiene cerca de las personas importantes para mí.", "beneficio"),
    Pregunta("Puedo dejar las pantallas a un lado cuando lo necesito.", "control"),
    Pregunta("Gracias a la tecnología aprendo cosas nuevas con frecuencia.", "beneficio"),
)

# Percepción global (0 a 100): equilibrada si >= 70; mixta si >= 40; si no, preocupante.
UMBRAL_PERCEPCION_EQUILIBRADA = 70.0
UMBRAL_PERCEPCION_MIXTA = 40.0

# Para decidir si un puntaje de dimensión es "alto" al ubicar a la persona en un cuadrante.
UMBRAL_DIMENSION_ALTA = 60.0
