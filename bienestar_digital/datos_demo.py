"""datos_demo.py - Generador de datos de DEMOSTRACIÓN (simulados).

IMPORTANTE: estos datos son inventados por un generador aleatorio con semilla fija.
Sirven para probar el sistema y mostrar cómo funciona el análisis grupal cuando aún
no hay datos reales. Los patrones que aparecen reflejan los SUPUESTOS de simulación
escritos abajo, no evidencia sobre personas reales. Por eso todos los usuarios
generados llevan origen="demo" y "(demo)" en su nombre.

Con la misma semilla siempre se obtienen los mismos datos.
"""

import random
from datetime import date, timedelta

from . import reglas
from .modelos import RegistroUso, RespuestaCuestionario, Usuario

SEMILLA = 2026
DIAS = 14

# Supuestos de simulación por perfil: minutos promedio por día en cada categoría y
# proporción de ocio que se usa después de las 23:00.
PERFILES_SIMULADOS = {
    "estudiante": {
        "prefijo": "est", "etiqueta": "Estudiante", "cantidad": 4, "edades": (17, 25),
        "medias": {"estudio_trabajo": 150, "aprendizaje": 40, "redes_sociales": 130,
                   "entretenimiento": 170, "mensajeria": 90, "otros": 30},
        "ratio_nocturno": 0.22,
    },
    "trabajador": {
        "prefijo": "trab", "etiqueta": "Trabajador", "cantidad": 4, "edades": (26, 55),
        "medias": {"estudio_trabajo": 240, "aprendizaje": 15, "redes_sociales": 70,
                   "entretenimiento": 90, "mensajeria": 95, "otros": 30},
        "ratio_nocturno": 0.12,
    },
    "otro": {
        "prefijo": "otro", "etiqueta": "Otro perfil", "cantidad": 4, "edades": (30, 70),
        "medias": {"estudio_trabajo": 40, "aprendizaje": 20, "redes_sociales": 60,
                   "entretenimiento": 120, "mensajeria": 90, "otros": 40},
        "ratio_nocturno": 0.10,
    },
}


def _limitar(valor, minimo, maximo):
    return max(minimo, min(maximo, valor))


def _simular_registros(azar, usuario, config, propension, ratio_nocturno, fecha_fin, dias):
    """Genera los registros diarios de un usuario simulado."""
    registros = []
    for numero_dia in range(dias):  # un ciclo por cada día simulado
        fecha = (fecha_fin - timedelta(days=dias - 1 - numero_dia)).isoformat()
        for categoria, media in config["medias"].items():
            # La "propensión" hace que unas personas usen más el ocio que otras.
            factor = propension if categoria in reglas.CATEGORIAS_OCIO else 1.0
            esperado = media * factor
            minutos = int(_limitar(round(azar.gauss(esperado, esperado * 0.35)), 0, reglas.MINUTOS_MAX_DIA))
            if minutos == 0:
                continue
            nocturno = 0
            if categoria in reglas.CATEGORIAS_OCIO:
                nocturno = min(minutos, round(minutos * ratio_nocturno * azar.uniform(0.5, 1.5)))
            registros.append(RegistroUso(usuario.id, fecha, categoria, minutos, nocturno))
    return registros


def _simular_cuestionario(azar, usuario, config, propension, ratio_nocturno, fecha):
    """Respuestas simuladas, vinculadas de forma flexible a los hábitos de la persona."""
    z = (propension - 0.7) / 0.7                       # 0 (usa poco ocio) a 1 (usa mucho)
    z_nocturno = min(1.0, ratio_nocturno / 0.35)       # 0 a 1

    def responder(valor):
        return int(_limitar(round(valor), 1, 5))

    respuestas = (
        responder(3.6 + azar.gauss(0, 0.8)),                                   # me ayuda a ser productivo/a
        responder(1.8 + 3.0 * z + azar.gauss(0, 0.7)),                         # uso más de lo que quisiera
        responder(1.6 + 3.2 * z_nocturno + azar.gauss(0, 0.7)),                # reviso antes de dormir
        responder(3.8 + azar.gauss(0, 0.8)),                                   # me mantiene cerca de otras personas
        responder(4.4 - 2.4 * z + azar.gauss(0, 0.7)),                         # puedo dejar las pantallas
        responder(2.8 + config["medias"]["aprendizaje"] / 40 + azar.gauss(0, 0.8)),  # aprendo cosas nuevas
    )
    return RespuestaCuestionario(usuario.id, fecha, respuestas)


def generar_datos_demo(fecha_fin=None, semilla=SEMILLA, dias=DIAS):
    """Devuelve (usuarios, registros, cuestionarios) simulados, como tuplas."""
    fecha_fin = fecha_fin or date.today()
    azar = random.Random(semilla)   # generador propio: no afecta al azar global

    usuarios, registros, cuestionarios = [], [], []
    for perfil, config in PERFILES_SIMULADOS.items():
        for numero in range(1, config["cantidad"] + 1):
            usuario = Usuario(
                id=f"demo_{config['prefijo']}{numero:02d}",
                nombre=f"{config['etiqueta']} {numero:02d} (demo)",
                perfil=perfil,
                edad=azar.randint(*config["edades"]),
                origen="demo",
            )
            propension = azar.uniform(0.7, 1.4)                          # tendencia individual al ocio
            ratio_nocturno = config["ratio_nocturno"] * azar.uniform(0.5, 1.6)

            usuarios.append(usuario)
            registros.extend(_simular_registros(azar, usuario, config, propension, ratio_nocturno, fecha_fin, dias))
            cuestionarios.append(
                _simular_cuestionario(azar, usuario, config, propension, ratio_nocturno, fecha_fin.isoformat())
            )
    return tuple(usuarios), tuple(registros), tuple(cuestionarios)
