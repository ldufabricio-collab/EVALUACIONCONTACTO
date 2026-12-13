"""grupal.py - Análisis grupal: patrones, diferencias y similitudes.

Toma los datos de varias personas y responde preguntas como:
  * ¿En qué se parecen y en qué se diferencian los perfiles (estudiante,
    trabajador, otro) en su uso de la tecnología?
  * ¿Quienes usan más pantallas de noche sienten menos control sobre su uso?
  * ¿Cuántas personas valoran la tecnología pero sienten poco control?

Combina funciones puras de `analisis` con reglas de decisión de `servicios`.
Una correlación NUNCA demuestra causa y efecto: solo indica que dos medidas
suben o bajan juntas en este grupo.
"""

from dataclasses import dataclass
from typing import Optional, Tuple

from . import analisis, reglas, servicios

SEMAFOROS = ("verde", "amarillo", "rojo")


@dataclass(frozen=True)
class MetricasUsuario:
    """Resumen de una persona: sus promedios diarios y, si respondió, su percepción."""

    id: str
    perfil: str
    nocturno: float                 # minutos nocturnos promedio por día
    ocio: float                     # minutos de ocio (redes + entretenimiento) promedio por día
    indice: float                   # índice de bienestar promedio
    puntajes: Optional[dict] = None   # {"beneficio", "control", "global"} o None
    cuadrante: Optional[str] = None


@dataclass(frozen=True)
class AnalisisGrupal:
    n_usuarios: int
    n_dias_persona: int
    promedios_por_perfil: dict       # perfil -> {categoria: minutos/día}
    nocturno_por_perfil: dict        # perfil -> minutos nocturnos/día
    indice_por_perfil: dict          # perfil -> índice promedio
    semaforo_por_perfil: dict        # perfil -> {"verde": n, "amarillo": n, "rojo": n}
    percepcion_por_perfil: dict      # perfil -> {"beneficio", "control", "global"}
    similitudes: Tuple               # ((categoria, minutos_promedio_general), ...)
    diferencias: Tuple               # ((categoria, perfil_max, max, perfil_min, min, brecha), ...)
    cuadrantes: dict                 # cuadrante -> cantidad de personas
    correlaciones: Tuple             # ((nombre, r, descripcion, n), ...)
    hallazgos: Tuple                 # textos redactados automáticamente


def describir_correlacion(r):
    """Traduce un coeficiente r a palabras: débil, moderada, fuerte..."""
    if r is None:
        return "sin datos suficientes"
    fuerza = abs(r)
    if fuerza < 0.2:
        return "muy débil o nula"
    elif fuerza < 0.4:
        nivel = "débil"
    elif fuerza < 0.6:
        nivel = "moderada"
    elif fuerza < 0.8:
        nivel = "fuerte"
    else:
        nivel = "muy fuerte"
    return f"{nivel} {'positiva' if r > 0 else 'negativa'}"


def unir_con_y(elementos):
    """['a', 'b', 'c'] -> 'a, b y c' (lista legible en español)."""
    elementos = list(elementos)
    if len(elementos) <= 1:
        return "".join(elementos)
    return ", ".join(elementos[:-1]) + " y " + elementos[-1]


def _ultimos_cuestionarios(cuestionarios, ids):
    """El cuestionario más reciente de cada persona: {usuario_id: RespuestaCuestionario}."""
    propios = (c for c in cuestionarios if c.usuario_id in ids)
    # Al ordenar por fecha, el diccionario conserva el último (el más reciente) de cada persona.
    return {c.usuario_id: c for c in sorted(propios, key=lambda c: c.fecha)}


def _metricas_de_usuarios(usuarios, registros, ultimos):
    """Calcula MetricasUsuario para cada persona que tenga registros de uso."""
    metricas = []
    for usuario in usuarios:
        propios = analisis.filtrar_por(analisis.del_usuario(usuario.id), registros)
        if not propios:
            continue  # sin registros no se puede promediar nada
        indices = [indice for _, indice in analisis.indices_por_dia(propios)]
        puntajes, cuadrante = None, None
        cuestionario = ultimos.get(usuario.id)
        if cuestionario is not None:
            puntajes = analisis.puntaje_cuestionario(cuestionario.respuestas)
            cuadrante = servicios.cuadrante_percepcion(puntajes["beneficio"], puntajes["control"])
        metricas.append(
            MetricasUsuario(
                id=usuario.id,
                perfil=usuario.perfil,
                nocturno=analisis.promedio_nocturno_diario(propios),
                ocio=analisis.promedio_ocio_diario(propios),
                indice=analisis.promedio(indices),
                puntajes=puntajes,
                cuadrante=cuadrante,
            )
        )
    return metricas


def _correlacion(nombre, metricas, medida_x, medida_y):
    """Correlación entre dos medidas, usando solo a quienes respondieron el cuestionario."""
    con_cuestionario = [m for m in metricas if m.puntajes is not None]
    r = analisis.correlacion_pearson(
        [medida_x(m) for m in con_cuestionario],
        [medida_y(m) for m in con_cuestionario],
    )
    return (nombre, r, describir_correlacion(r), len(con_cuestionario))


def _comparar_perfiles(promedios_por_perfil):
    """Separa las categorías en SIMILARES y DIFERENTES entre perfiles.

    Para cada categoría se mira la brecha entre el perfil que más la usa y el que menos.
    """
    similitudes, diferencias = [], []
    perfiles = list(promedios_por_perfil)
    if len(perfiles) < 2:
        return (), ()

    for categoria in reglas.CATEGORIAS:
        valores = {p: promedios_por_perfil[p][categoria] for p in perfiles}
        perfil_max = max(valores, key=valores.get)
        perfil_min = min(valores, key=valores.get)
        brecha = valores[perfil_max] - valores[perfil_min]
        if brecha < reglas.UMBRAL_SIMILITUD_MIN:
            similitudes.append((categoria, analisis.promedio(valores.values())))
        else:
            diferencias.append((categoria, perfil_max, valores[perfil_max], perfil_min, valores[perfil_min], brecha))

    diferencias.sort(key=lambda fila: fila[5], reverse=True)   # la mayor brecha primero
    return tuple(similitudes), tuple(diferencias)


def _redactar_hallazgos(n_usuarios, promedios, nocturno, indice, similitudes, correlaciones, cuadrantes):
    """Convierte los números en frases (patrones principales encontrados)."""
    nombre = lambda perfil: reglas.PERFILES.get(perfil, perfil)  # noqa: E731
    hallazgos = []

    perfiles = list(promedios)
    if len(perfiles) >= 2:
        # Patrón 1: quién dedica más tiempo al ocio digital.
        ocio = {p: sum(promedios[p][c] for c in reglas.CATEGORIAS_OCIO) for p in perfiles}
        mayor, menor = max(ocio, key=ocio.get), min(ocio, key=ocio.get)
        hallazgos.append(
            f"Ocio digital (redes + entretenimiento): «{nombre(mayor)}» registra {ocio[mayor]:.0f} min/día, "
            f"frente a {ocio[menor]:.0f} min/día de «{nombre(menor)}»."
        )

        # Patrón 2: uso nocturno.
        mayor_n, menor_n = max(nocturno, key=nocturno.get), min(nocturno, key=nocturno.get)
        hallazgos.append(
            f"Uso después de las 23:00: «{nombre(mayor_n)}» llega a {nocturno[mayor_n]:.0f} min/día; "
            f"«{nombre(menor_n)}» a {nocturno[menor_n]:.0f} min/día."
        )

        # Patrón 3: mejor y peor índice.
        mejor, peor = max(indice, key=indice.get), min(indice, key=indice.get)
        hallazgos.append(
            f"Índice de bienestar: el más alto es «{nombre(mejor)}» ({indice[mejor]:.1f}) y el más bajo "
            f"«{nombre(peor)}» ({indice[peor]:.1f})."
        )

        # Similitudes entre perfiles.
        if similitudes:
            nombres = unir_con_y(reglas.CATEGORIAS[c].lower() for c, _ in similitudes)
            hallazgos.append(
                f"Similitud: el uso de {nombres} es parecido en todos los perfiles "
                f"(diferencia menor a {reglas.UMBRAL_SIMILITUD_MIN} min/día)."
            )
        else:
            hallazgos.append("Similitud: ninguna categoría resulta parecida en todos los perfiles.")

    # Relaciones entre hábitos y percepción (solo las que tienen una fuerza apreciable).
    for etiqueta, r, descripcion, n in correlaciones:
        if r is not None and abs(r) >= 0.4:
            hallazgos.append(f"Relación {descripcion} entre «{etiqueta}» (r = {r:.2f}, n = {n}).")

    # Cuadrante de percepción más común.
    if cuadrantes:
        principal = max(cuadrantes, key=cuadrantes.get)
        hallazgos.append(
            f"Percepción: el grupo más numeroso es «{principal.replace('_', ' ')}» "
            f"({cuadrantes[principal]} de {sum(cuadrantes.values())} personas)."
        )

    # Advertencia de representatividad.
    if n_usuarios < reglas.USUARIOS_MINIMOS_CONFIABLES:
        hallazgos.append(
            f"Advertencia: con {n_usuarios} personas los resultados son solo orientativos "
            f"(se recomiendan al menos {reglas.USUARIOS_MINIMOS_CONFIABLES}) y no permiten concluir causas."
        )
    return tuple(hallazgos)


def analizar_grupo(usuarios, registros, cuestionarios):
    """Calcula el análisis grupal completo para las personas indicadas."""
    usuarios = tuple(usuarios)
    ids = {u.id for u in usuarios}
    registros = analisis.filtrar_por(lambda r: r.usuario_id in ids, registros)
    ultimos = _ultimos_cuestionarios(cuestionarios, ids)
    metricas = _metricas_de_usuarios(usuarios, registros, ultimos)

    por_perfil = analisis.agrupar_por(lambda u: u.perfil, usuarios)
    promedios, nocturno, indice, semaforos, percepcion = {}, {}, {}, {}, {}

    for perfil, miembros in por_perfil.items():
        ids_perfil = {u.id for u in miembros}
        regs = analisis.filtrar_por(lambda r: r.usuario_id in ids_perfil, registros)
        if not regs:
            continue  # perfil sin datos de uso: no entra en la comparación
        promedios[perfil] = analisis.promedio_diario_por_categoria(regs)
        nocturno[perfil] = analisis.promedio_nocturno_diario(regs)

        # Índice de cada día-persona de este perfil.
        indices_dia = [
            i
            for uid in ids_perfil
            for _, i in analisis.indices_por_dia(analisis.filtrar_por(analisis.del_usuario(uid), regs))
        ]
        indice[perfil] = analisis.promedio(indices_dia)
        conteo = analisis.contar_por(servicios.clasificar_semaforo, indices_dia)
        semaforos[perfil] = {color: conteo.get(color, 0) for color in SEMAFOROS}

        # Percepción promedio del perfil (solo quienes respondieron).
        puntajes = [m.puntajes for m in metricas if m.perfil == perfil and m.puntajes is not None]
        if puntajes:
            percepcion[perfil] = {
                clave: analisis.promedio(p[clave] for p in puntajes) for clave in ("beneficio", "control", "global")
            }

    similitudes, diferencias = _comparar_perfiles(promedios)
    cuadrantes = analisis.contar_por(lambda c: c, [m.cuadrante for m in metricas if m.cuadrante])

    correlaciones = (
        _correlacion("uso nocturno y control percibido", metricas, lambda m: m.nocturno, lambda m: m.puntajes["control"]),
        _correlacion("ocio digital y control percibido", metricas, lambda m: m.ocio, lambda m: m.puntajes["control"]),
        _correlacion("índice de bienestar y percepción global", metricas, lambda m: m.indice, lambda m: m.puntajes["global"]),
    )

    return AnalisisGrupal(
        n_usuarios=len(metricas),
        n_dias_persona=len({(r.usuario_id, r.fecha) for r in registros}),
        promedios_por_perfil=promedios,
        nocturno_por_perfil=nocturno,
        indice_por_perfil=indice,
        semaforo_por_perfil=semaforos,
        percepcion_por_perfil=percepcion,
        similitudes=similitudes,
        diferencias=diferencias,
        cuadrantes=cuadrantes,
        correlaciones=correlaciones,
        hallazgos=_redactar_hallazgos(len(metricas), promedios, nocturno, indice, similitudes, correlaciones, cuadrantes),
    )
