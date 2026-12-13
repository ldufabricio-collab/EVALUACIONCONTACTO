"""recorrido.py - Recorrido automático por todas las funciones del sistema.

Ejecuta el MISMO menú que usa una persona, pero "escribiendo" las respuestas
por ella desde un guion. Es útil para grabar el video de demostración y para
comprobar que todo el flujo funciona de principio a fin.

    python main.py --recorrido            # a toda velocidad
    python main.py --recorrido --pausa 1  # 1 segundo entre respuestas (ideal para el video)
"""

import time

from .interfaz_cli import CARPETA_REPORTES, AplicacionCLI
from .repositorio import RepositorioJSON

# Cada elemento es lo que "escribe" la persona cuando el programa le hace una pregunta.
GUION = (
    "9",                                                    # Acerca del proyecto
    "1", "Ana Torres", "1", "21",                           # Crear usuario: nombre, perfil (estudiante), edad
    "2", "",                                                # Registrar uso: fecha = hoy
    "150", "0",                                             #   estudio / trabajo (0 min nocturnos)
    "30", "0",                                              #   aprendizaje
    "140", "50",                                            #   redes sociales (50 min después de las 23:00)
    "180", "60",                                            #   entretenimiento (60 min nocturnos)
    "60", "0",                                              #   mensajería
    "",                                                     #   otros usos: Enter = 0
    "3",                                                    # Ver semáforo (día y semana)
    "4", "4", "4", "5", "4", "2", "4",                      # Cuestionario: seis respuestas
    "5",                                                    # Recomendaciones personalizadas
    "8", "s",                                               # Cargar datos de demostración
    "6", "2",                                               # Análisis grupal: solo datos de demostración
    "7", "2", "2",                                          # Exportar: reporte grupal, datos de demostración
    "0",                                                    # Salir
)


def ejecutar_recorrido(pausa=0.0, entradas=GUION, salida=print, carpeta_reportes=CARPETA_REPORTES):
    """Corre el menú con las respuestas del guion. Devuelve el repositorio (en memoria)."""
    pendientes = iter(entradas)

    def entrada_simulada(mensaje):
        try:
            texto = next(pendientes)
        except StopIteration:
            raise EOFError from None   # se acabó el guion: el menú termina con elegancia
        if pausa:
            time.sleep(pausa)
        salida(f"{mensaje}{texto}")     # se muestra la pregunta y la respuesta, como en una sesión real
        return texto

    repo = RepositorioJSON(None)        # solo memoria: el recorrido no toca tus datos reales
    AplicacionCLI(repo, entrada=entrada_simulada, salida=salida, carpeta_reportes=carpeta_reportes).ejecutar()
    return repo
