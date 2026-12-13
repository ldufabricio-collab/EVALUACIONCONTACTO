"""servicios.py - Lógica de negocio (Unidad 3: estructuras lógicas y repetitivas).

Aquí viven las reglas "de decisión" del sistema: validar lo que escribe la
persona, clasificar el semáforo, decidir qué recomendaciones mostrar, etc.
Se usan condicionales (if / elif / else) y ciclos (for / while). Los cálculos
numéricos se delegan al módulo `analisis`, que es puramente funcional.
"""

import re
import unicodedata
from datetime import date, timedelta

from . import analisis, reglas
from .modelos import RegistroUso, RespuestaCuestionario, ResumenDia, Usuario


class ErrorValidacion(ValueError):
    """Se lanza cuando un dato ingresado no es válido; el mensaje es apto para mostrar."""


# --------------------------------------------------------------------------
# Usuarios
# --------------------------------------------------------------------------
def generar_id(nombre, existentes):
    """Crea un identificador único a partir del nombre ("Ana Pérez" -> "ana_perez").

    Si el identificador ya existe se agrega un número (ana_perez_2, ana_perez_3...).
    """
    # Quita tildes y símbolos: NFKD separa la letra de su tilde y luego se descarta la tilde.
    sin_tildes = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode("ascii")
    base = re.sub(r"[^a-z0-9]+", "_", sin_tildes.lower()).strip("_") or "usuario"

    candidato = base
    contador = 1
    while candidato in existentes:  # ciclo: se repite hasta encontrar un id libre
        contador += 1
        candidato = f"{base}_{contador}"
    return candidato


def convertir_entero(valor, campo):
    """Convierte a int o lanza ErrorValidacion con un mensaje claro."""
    try:
        return int(str(valor).strip())
    except (TypeError, ValueError):
        raise ErrorValidacion(f"{campo} debe ser un número entero.") from None


def crear_usuario(nombre, perfil, edad, existentes_ids=(), origen="real"):
    """Valida los datos y devuelve un Usuario nuevo."""
    nombre = " ".join(str(nombre).split())  # quita espacios sobrantes
    if not nombre:
        raise ErrorValidacion("El nombre no puede estar vacío.")
    if len(nombre) > 40:
        raise ErrorValidacion("El nombre no puede superar los 40 caracteres.")
    if perfil not in reglas.PERFILES:
        raise ErrorValidacion("Perfil no válido. Opciones: " + ", ".join(reglas.PERFILES) + ".")

    edad = convertir_entero(edad, "La edad")
    if not 5 <= edad <= 110:
        raise ErrorValidacion("La edad debe estar entre 5 y 110 años.")

    return Usuario(generar_id(nombre, existentes_ids), nombre, perfil, edad, origen)


# --------------------------------------------------------------------------
# Registros de uso
# --------------------------------------------------------------------------
def validar_fecha(texto, hoy):
    """Devuelve la fecha ISO (AAAA-MM-DD). Texto vacío = hoy. No acepta fechas futuras."""
    texto = (texto or "").strip()
    if texto == "":
        return hoy.isoformat()
    try:
        fecha = date.fromisoformat(texto)
    except ValueError:
        raise ErrorValidacion("Fecha no válida. Usa el formato AAAA-MM-DD, por ejemplo 2026-12-13.") from None
    if fecha > hoy:
        raise ErrorValidacion("No se pueden registrar fechas futuras.")
    return fecha.isoformat()


def crear_registro(usuario_id, fecha, categoria, minutos, nocturno_min=0):
    """Valida un registro de uso y lo devuelve como RegistroUso."""
    if categoria not in reglas.CATEGORIAS:
        raise ErrorValidacion(f"Categoría desconocida: {categoria}.")

    minutos = convertir_entero(minutos, "Los minutos")
    nocturno_min = convertir_entero(nocturno_min, "Los minutos nocturnos")

    if not 0 <= minutos <= reglas.MINUTOS_MAX_DIA:
        raise ErrorValidacion(f"Los minutos deben estar entre 0 y {reglas.MINUTOS_MAX_DIA}.")
    if not 0 <= nocturno_min <= minutos:
        raise ErrorValidacion("Los minutos nocturnos no pueden ser negativos ni mayores al total de la categoría.")

    return RegistroUso(usuario_id, fecha, categoria, minutos, nocturno_min)


# --------------------------------------------------------------------------
# Evaluación: semáforo y resúmenes
# --------------------------------------------------------------------------
def clasificar_semaforo(indice):
    """Traduce el índice (0-100) a un color: verde, amarillo o rojo."""
    if indice >= reglas.UMBRAL_VERDE:
        return "verde"
    elif indice >= reglas.UMBRAL_AMARILLO:
        return "amarillo"
    else:
        return "rojo"


def resumir_dia(registros, fecha):
    """Evalúa un día. Devuelve un ResumenDia, o None si no hay registros ese día."""
    del_dia = analisis.filtrar_por(analisis.de_la_fecha(fecha), registros)
    if not del_dia:
        return None

    indice = analisis.calcular_indice(del_dia)
    por_categoria = analisis.minutos_por_categoria(del_dia)
    return ResumenDia(
        fecha=fecha,
        total_min=analisis.sumar_minutos(del_dia),
        por_categoria=tuple((c, por_categoria[c]) for c in reglas.CATEGORIAS if c in por_categoria),
        nocturno_min=analisis.sumar_nocturno(del_dia),
        indice=indice,
        semaforo=clasificar_semaforo(indice),
    )


def resumir_ultimos_dias(registros, hasta, dias=7):
    """Resúmenes (del más antiguo al más reciente) de los últimos `dias` hasta la fecha `hasta`."""
    resumenes = []
    for retroceso in range(dias - 1, -1, -1):  # cuenta regresiva: dias-1, ..., 1, 0
        fecha = (hasta - timedelta(days=retroceso)).isoformat()
        resumen = resumir_dia(registros, fecha)
        if resumen is not None:  # los días sin registro simplemente se omiten
            resumenes.append(resumen)
    return resumenes


def ultimo_resumen(registros):
    """Resumen del día más reciente con registros, o None si no hay ninguno."""
    if not registros:
        return None
    fecha_reciente = max(r.fecha for r in registros)
    return resumir_dia(registros, fecha_reciente)


# --------------------------------------------------------------------------
# Recomendaciones personalizadas
# --------------------------------------------------------------------------
def generar_recomendaciones(resumen):
    """Devuelve una lista de textos de recomendación según el resumen de un día."""
    recomendaciones = []
    por_categoria = dict(resumen.por_categoria)
    excede = analisis.crear_detector_exceso()

    # 1) Un consejo por cada categoría que supera su límite de referencia.
    for categoria, minutos in por_categoria.items():
        if excede(categoria, minutos):
            limite = reglas.LIMITES_DIARIOS[categoria]
            recomendaciones.append(
                f"Reduce {reglas.CATEGORIAS[categoria].lower()}: usaste {minutos} min y la referencia "
                f"es {limite} min. Prueba bloques con pausas o límites de tiempo en la app."
            )

    # 2) Uso de pantallas por la noche.
    if resumen.nocturno_min > reglas.LIMITE_NOCTURNO_MIN:
        recomendaciones.append(
            f"Tuviste {resumen.nocturno_min} min de uso después de las 23:00. Deja el celular lejos de "
            "la cama y activa el modo no molestar para proteger tu descanso."
        )

    # 3) Proporción de uso productivo.
    productivos = sum(por_categoria.get(c, 0) for c in reglas.CATEGORIAS_PRODUCTIVAS)
    if resumen.total_min > 0 and productivos / resumen.total_min < 0.2:
        recomendaciones.append(
            "Menos del 20 % de tu tiempo en pantalla fue estudio, trabajo o aprendizaje. "
            "Reserva un bloque diario para usar la tecnología a favor de tus metas."
        )

    # 4) Mensaje según el color del semáforo.
    if resumen.semaforo == "verde" and not recomendaciones:
        recomendaciones.append("¡Buen equilibrio! Mantén tus hábitos actuales.")
    elif resumen.semaforo == "rojo":
        recomendaciones.append(
            "Tu día quedó en rojo. Elige UN cambio pequeño para mañana y revisa tu avance en una semana."
        )

    return recomendaciones


# --------------------------------------------------------------------------
# Cuestionario de percepción
# --------------------------------------------------------------------------
def crear_respuesta_cuestionario(usuario_id, fecha, respuestas):
    """Valida que haya una respuesta (1 a 5) por cada pregunta."""
    respuestas = tuple(respuestas)
    if len(respuestas) != len(reglas.PREGUNTAS):
        raise ErrorValidacion(f"Debes responder las {len(reglas.PREGUNTAS)} preguntas.")
    for numero, valor in enumerate(respuestas, start=1):
        if not isinstance(valor, int) or not 1 <= valor <= 5:
            raise ErrorValidacion(f"La respuesta {numero} debe ser un entero entre 1 y 5.")
    return RespuestaCuestionario(usuario_id, fecha, respuestas)


def clasificar_percepcion(puntaje_global):
    """Nombre de la percepción global: equilibrada, mixta o preocupante."""
    if puntaje_global >= reglas.UMBRAL_PERCEPCION_EQUILIBRADA:
        return "equilibrada"
    elif puntaje_global >= reglas.UMBRAL_PERCEPCION_MIXTA:
        return "mixta"
    return "preocupante"


def cuadrante_percepcion(beneficio, control):
    """Ubica a la persona según cuánto beneficio percibe y cuánto control siente."""
    beneficio_alto = beneficio >= reglas.UMBRAL_DIMENSION_ALTA
    control_alto = control >= reglas.UMBRAL_DIMENSION_ALTA
    if beneficio_alto and control_alto:
        return "equilibrado"
    if beneficio_alto:
        return "beneficio_sin_control"
    if control_alto:
        return "control_sin_beneficio"
    return "bajo_en_ambos"


MENSAJES_CUADRANTE = {
    "equilibrado": "Ves valor en la tecnología y sientes control sobre tu uso.",
    "beneficio_sin_control": "Aprovechas la tecnología, pero sientes poco control sobre tu uso: "
                             "conviene fijar límites y horarios.",
    "control_sin_beneficio": "Controlas tu uso, pero aprovechas poco sus beneficios: "
                             "explora herramientas de estudio, trabajo o aprendizaje.",
    "bajo_en_ambos": "Percibes poco beneficio y poco control: empieza por un hábito pequeño, "
                     "como una hora diaria sin pantallas.",
}


def evaluar_percepcion(respuesta):
    """Devuelve (puntajes, clasificacion, cuadrante) para una RespuestaCuestionario."""
    puntajes = analisis.puntaje_cuestionario(respuesta.respuestas)
    clasificacion = clasificar_percepcion(puntajes["global"])
    cuadrante = cuadrante_percepcion(puntajes["beneficio"], puntajes["control"])
    return puntajes, clasificacion, cuadrante
