"""analisis.py - Núcleo funcional del sistema (Unidad 4: programación funcional).

Todas las funciones de este módulo son PURAS: dado el mismo argumento devuelven
siempre el mismo resultado, no modifican sus entradas y no leen ni escriben
archivos ni la consola. Eso las hace fáciles de probar y de combinar.

Técnicas funcionales que se usan aquí (cada una está señalada en su función):
  * funciones de orden superior: map, filter, reduce, sorted(key=...), starmap
  * funciones lambda
  * clausuras (closures) y aplicación parcial (functools.partial)
  * composición de funciones (compose)
  * comprensiones de listas / diccionarios / conjuntos
  * recursión (racha_verde)
  * inmutabilidad: se devuelven valores nuevos, nunca se modifica el original
"""

from functools import partial, reduce
from itertools import groupby, starmap
from math import sqrt

from . import reglas


# --------------------------------------------------------------------------
# Utilidades funcionales genéricas
# --------------------------------------------------------------------------
def compose(*funciones):
    """Compone funciones de derecha a izquierda: compose(f, g, h)(x) == f(g(h(x)))."""
    return reduce(lambda f, g: lambda x: f(g(x)), funciones)


def promedio(valores):
    """Promedio aritmético; devuelve 0.0 si no hay valores (evita dividir entre cero)."""
    valores = tuple(valores)
    return sum(valores) / len(valores) if valores else 0.0


def filtrar_por(predicado, elementos):
    """Devuelve una tupla nueva con los elementos que cumplen el predicado."""
    return tuple(filter(predicado, elementos))


def agrupar_por(clave, elementos):
    """Agrupa los elementos según `clave` y devuelve {valor_clave: (elementos...)}.

    itertools.groupby solo junta elementos CONSECUTIVOS con la misma clave,
    por eso primero se ordena con la misma clave.
    """
    ordenados = sorted(elementos, key=clave)
    return {k: tuple(grupo) for k, grupo in groupby(ordenados, key=clave)}


def contar_por(clave, elementos):
    """Cuenta cuántos elementos hay por cada valor de `clave`."""
    return {k: len(grupo) for k, grupo in agrupar_por(clave, elementos).items()}


# --------------------------------------------------------------------------
# Predicados creados con clausuras (cada función devuelve otra función)
# --------------------------------------------------------------------------
def del_usuario(usuario_id):
    """Devuelve un predicado que es verdadero para los registros de ese usuario."""
    return lambda registro: registro.usuario_id == usuario_id


def de_la_fecha(fecha):
    """Devuelve un predicado que es verdadero para los registros de esa fecha."""
    return lambda registro: registro.fecha == fecha


def crear_detector_exceso(limites=reglas.LIMITES_DIARIOS):
    """Clausura: devuelve una función `excede(categoria, minutos)` que recuerda los límites."""

    def excede(categoria, minutos):
        limite = limites.get(categoria)
        return limite is not None and minutos > limite

    return excede


# --------------------------------------------------------------------------
# Totales con reduce
# --------------------------------------------------------------------------
def sumar_minutos(registros):
    """Suma los minutos de todos los registros (reduce con acumulador)."""
    return reduce(lambda acumulado, r: acumulado + r.minutos, registros, 0)


def sumar_nocturno(registros):
    """Suma los minutos de uso nocturno de todos los registros."""
    return reduce(lambda acumulado, r: acumulado + r.nocturno_min, registros, 0)


def minutos_por_categoria(registros):
    """Devuelve {categoria: minutos}. Se construye un diccionario NUEVO en cada paso."""

    def acumular(acumulado, registro):
        total = acumulado.get(registro.categoria, 0) + registro.minutos
        return {**acumulado, registro.categoria: total}

    return reduce(acumular, registros, {})


# --------------------------------------------------------------------------
# Índice de bienestar digital (0 a 100)
# --------------------------------------------------------------------------
def penalizacion_categoria(categoria, minutos, limites=reglas.LIMITES_DIARIOS):
    """Puntos que resta una categoría por exceder su límite diario.

    Ejemplo: límite 90 min y uso 108 min -> exceso del 20 % -> resta 20 % de 25 = 5 puntos.
    """
    limite = limites.get(categoria)
    if limite is None or minutos <= limite:
        return 0.0
    exceso_relativo = (minutos - limite) / limite
    return min(reglas.PENALIZACION_MAX_CATEGORIA, exceso_relativo * reglas.PENALIZACION_MAX_CATEGORIA)


def penalizacion_nocturna(nocturno_min):
    """Puntos que resta el uso de pantallas después de las 23:00."""
    limite = reglas.LIMITE_NOCTURNO_MIN
    if nocturno_min <= limite:
        return 0.0
    exceso_relativo = (nocturno_min - limite) / limite
    return min(reglas.PENALIZACION_MAX_NOCTURNO, exceso_relativo * reglas.PENALIZACION_MAX_NOCTURNO)


def bonus_productivo(por_categoria):
    """Puntos que suma tener una buena proporción de uso productivo (estudio, trabajo, aprendizaje)."""
    total = sum(por_categoria.values())
    if total == 0:
        return 0.0
    productivos = sum(por_categoria.get(c, 0) for c in reglas.CATEGORIAS_PRODUCTIVAS)
    return (productivos / total) * reglas.BONUS_MAX_PRODUCTIVO


def calcular_indice(registros_dia, limites=reglas.LIMITES_DIARIOS):
    """Índice de bienestar digital de UN día: 100 - penalizaciones + bono, acotado a 0..100.

    `partial` fija el argumento `limites` y `starmap` aplica la función a cada
    par (categoria, minutos) del diccionario.
    """
    por_categoria = minutos_por_categoria(registros_dia)
    penalizar = partial(penalizacion_categoria, limites=limites)
    penalizacion_total = sum(starmap(penalizar, por_categoria.items()))
    penalizacion_total += penalizacion_nocturna(sumar_nocturno(registros_dia))
    indice = 100.0 - penalizacion_total + bonus_productivo(por_categoria)
    return round(max(0.0, min(100.0, indice)), 1)


def indices_por_dia(registros):
    """Devuelve ((fecha, indice), ...) ordenado por fecha, para los registros de un usuario."""
    por_fecha = agrupar_por(lambda r: r.fecha, registros)
    return tuple((fecha, calcular_indice(regs)) for fecha, regs in por_fecha.items())


def racha_verde(indices, umbral=reglas.UMBRAL_VERDE):
    """Cuenta, de forma RECURSIVA, cuántos días consecutivos terminan en verde.

    Caso base: no hay días o el último día no es verde -> la racha es 0.
    Caso recursivo: el último día es verde -> 1 + racha de los días anteriores.
    (Se espera un historial de pocos días; Python limita la recursión a ~1000.)
    """
    if not indices or indices[-1] < umbral:
        return 0
    return 1 + racha_verde(indices[:-1], umbral)


# --------------------------------------------------------------------------
# Promedios para el análisis grupal
# --------------------------------------------------------------------------
def _usuario_dias(registros):
    """Conjunto de pares (usuario, fecha): cada par es un "día-persona" observado."""
    return {(r.usuario_id, r.fecha) for r in registros}


def promedio_diario_por_categoria(registros):
    """Minutos promedio por día-persona en cada categoría: {categoria: minutos}."""
    n_dias = len(_usuario_dias(registros))
    totales = minutos_por_categoria(registros)
    if n_dias == 0:
        return {c: 0.0 for c in reglas.CATEGORIAS}
    return {c: totales.get(c, 0) / n_dias for c in reglas.CATEGORIAS}


def promedio_nocturno_diario(registros):
    """Minutos nocturnos promedio por día-persona."""
    n_dias = len(_usuario_dias(registros))
    return sumar_nocturno(registros) / n_dias if n_dias else 0.0


def promedio_ocio_diario(registros):
    """Minutos promedio por día-persona en redes sociales + entretenimiento."""
    promedios = promedio_diario_por_categoria(registros)
    return sum(promedios[c] for c in reglas.CATEGORIAS_OCIO)


# --------------------------------------------------------------------------
# Estadística básica
# --------------------------------------------------------------------------
def correlacion_pearson(xs, ys):
    """Coeficiente de correlación de Pearson (-1 a 1). None si no se puede calcular.

    Mide si dos series suben o bajan juntas. No demuestra causalidad.
    """
    xs, ys = tuple(xs), tuple(ys)
    n = len(xs)
    if n < 3 or n != len(ys):
        return None
    mx, my = promedio(xs), promedio(ys)
    covarianza = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    desvio_x = sqrt(sum((x - mx) ** 2 for x in xs))
    desvio_y = sqrt(sum((y - my) ** 2 for y in ys))
    if desvio_x == 0 or desvio_y == 0:
        return None
    return covarianza / (desvio_x * desvio_y)


# --------------------------------------------------------------------------
# Cuestionario de percepción
# --------------------------------------------------------------------------
def puntaje_cuestionario(respuestas, preguntas=reglas.PREGUNTAS):
    """Convierte las respuestas (1 a 5) en puntajes de 0 a 100.

    Devuelve {"beneficio": ..., "control": ..., "global": ...}.
    Las preguntas invertidas se puntúan al revés (6 - respuesta).
    """
    # 1) Se corrige el sentido de cada respuesta.
    valores = tuple(
        (6 - valor) if pregunta.invertida else valor
        for pregunta, valor in zip(preguntas, respuestas)
    )

    # 2) Se pasa la escala 1..5 a 0..100.
    def escala(valor):
        return (valor - 1) / 4 * 100

    # 3) Promedio de la escala para las preguntas de una dimensión.
    def puntaje_dimension(dimension):
        return promedio(
            escala(v) for p, v in zip(preguntas, valores) if p.dimension == dimension
        )

    return {
        "beneficio": puntaje_dimension("beneficio"),
        "control": puntaje_dimension("control"),
        "global": promedio(map(escala, valores)),
    }
