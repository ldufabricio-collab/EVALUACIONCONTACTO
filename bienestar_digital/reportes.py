"""reportes.py - Presentación: convierte resultados en texto legible.

Las funciones de este módulo reciben datos ya calculados y devuelven una LISTA
DE LÍNEAS de texto. Así la misma salida sirve para mostrarse en la consola y
para exportarse a un archivo, y se puede probar sin simular el teclado.
"""

import csv
import io
import textwrap

from . import reglas, servicios

ANCHO = 64

BIENVENIDA = (
    "Bienestar Digital - Proyecto Integrador\n"
    "Registra cuánto usas la tecnología, recibe un semáforo y recomendaciones,\n"
    "y compara patrones entre perfiles. Los límites son de referencia educativa,\n"
    "no un diagnóstico médico."
)

# Párrafos de la opción "Acerca del proyecto" (se ajustan solos al ancho de la consola).
TEXTO_ACERCA = (
    "La tecnología amplía el acceso a la información, al estudio y al trabajo, y mantiene a las "
    "personas conectadas. Pero también puede restar descanso, atención y tiempo presencial cuando "
    "el uso no se controla. El primer paso para equilibrarlo es tener datos propios: saber cuánto, "
    "cuándo y en qué usamos las pantallas.",
    "Este sistema aplica ese paso: mide el uso, lo compara con límites de referencia, ofrece "
    "recomendaciones y, a nivel de grupo, busca patrones entre perfiles.",
    "Limitaciones: los datos son autoinformados, los límites son orientativos y una correlación "
    "nunca prueba causa y efecto.",
)


def titulo(texto):
    """Encabezado con líneas de '=' arriba y abajo."""
    return ["", "=" * ANCHO, f" {texto}", "=" * ANCHO]


def parrafo(texto, sangria="  ", ancho=ANCHO):
    """Ajusta un texto largo al ancho de la consola; las líneas siguientes quedan con sangría."""
    return textwrap.wrap(texto, width=ancho, initial_indent=sangria, subsequent_indent=sangria + "   ") or [sangria]


def barra(valor, maximo, ancho=20):
    """Barra de progreso en texto: barra(50, 100, 10) -> '█████░░░░░'."""
    proporcion = 0.0 if maximo <= 0 else max(0.0, min(1.0, valor / maximo))
    llenos = round(proporcion * ancho)
    return "█" * llenos + "░" * (ancho - llenos)


def formato_duracion(minutos):
    """135 -> '2 h 15 min'."""
    minutos = int(round(minutos))
    horas, resto = divmod(minutos, 60)
    return f"{horas} h {resto:02d} min" if horas else f"{resto} min"


def tabla(encabezados, filas):
    """Tabla de texto con columnas alineadas (la primera a la izquierda, el resto a la derecha)."""
    filas = [[str(celda) for celda in fila] for fila in filas]
    anchos = [max(len(str(h)), *(len(f[i]) for f in filas)) if filas else len(str(h))
              for i, h in enumerate(encabezados)]

    def formatear(fila):
        celdas = [fila[0].ljust(anchos[0])] + [c.rjust(anchos[i]) for i, c in enumerate(fila) if i > 0]
        return "  " + "  ".join(celdas)

    lineas = [formatear([str(h) for h in encabezados]), "  " + "  ".join("-" * a for a in anchos)]
    lineas.extend(formatear(f) for f in filas)
    return lineas


# --------------------------------------------------------------------------
# Reportes de una persona
# --------------------------------------------------------------------------
def reporte_dia(usuario, resumen, recomendaciones=()):
    lineas = titulo(f"Resumen del día {resumen.fecha} - {usuario.nombre}")
    lineas.append(f" Índice de bienestar: {resumen.indice:.1f} / 100   [{resumen.semaforo.upper()}]")
    lineas.append(f" {barra(resumen.indice, 100, 40)}")
    lineas.append(f" Total en pantalla: {formato_duracion(resumen.total_min)} ({resumen.total_min} min)")
    lineas.append(f" Uso después de las 23:00: {resumen.nocturno_min} min "
                  f"(referencia: hasta {reglas.LIMITE_NOCTURNO_MIN} min)")
    lineas.append("")

    filas = []
    for categoria, minutos in resumen.por_categoria:
        limite = reglas.LIMITES_DIARIOS.get(categoria)
        if limite is None:
            estado, texto_limite = "sin límite", "-"
        elif minutos > limite:
            estado, texto_limite = "EXCEDE", str(limite)
        else:
            estado, texto_limite = "ok", str(limite)
        filas.append([reglas.CATEGORIAS[categoria], minutos, texto_limite, estado])
    lineas.extend(tabla(["Categoría", "Minutos", "Límite", "Estado"], filas))

    if recomendaciones:
        lineas.append("")
        lineas.append(" Recomendaciones:")
        for numero, texto in enumerate(recomendaciones, start=1):
            lineas.extend(parrafo(f"{numero}. {texto}"))
    return lineas


def reporte_semana(usuario, resumenes, racha):
    lineas = titulo(f"Últimos 7 días - {usuario.nombre}")
    filas = [
        [r.fecha, formato_duracion(r.total_min), r.nocturno_min, f"{r.indice:.1f}", barra(r.indice, 100, 16), r.semaforo]
        for r in resumenes
    ]
    lineas.extend(tabla(["Fecha", "Total", "Noche(min)", "Índice", "", "Semáforo"], filas))
    promedio_indice = sum(r.indice for r in resumenes) / len(resumenes)
    lineas.append("")
    lineas.append(f" Índice promedio de la semana: {promedio_indice:.1f}")
    lineas.append(f" Racha: {racha} día(s) registrado(s) seguidos en verde.")
    return lineas


def reporte_percepcion(usuario, puntajes, clasificacion, cuadrante):
    lineas = titulo(f"Tu percepción de la tecnología - {usuario.nombre}")
    for clave, etiqueta in (("beneficio", "Beneficio percibido"), ("control", "Control sobre tu uso"),
                            ("global", "Percepción global")):
        lineas.append(f" {etiqueta:<22} {puntajes[clave]:5.1f} / 100  {barra(puntajes[clave], 100, 20)}")
    lineas.append(f" Clasificación: {clasificacion}")
    lineas.extend(parrafo(servicios.MENSAJES_CUADRANTE[cuadrante], sangria=" "))
    return lineas


# --------------------------------------------------------------------------
# Reporte grupal
# --------------------------------------------------------------------------
def reporte_grupal(analisis_grupal, etiqueta_origen):
    a = analisis_grupal
    # Solo los perfiles con datos, en el orden definido en reglas.PERFILES.
    perfiles = [p for p in reglas.PERFILES if p in a.promedios_por_perfil]
    nombres = [reglas.PERFILES[p] for p in perfiles]

    lineas = titulo(f"ANÁLISIS GRUPAL - {a.n_usuarios} personas, {a.n_dias_persona} días-persona")
    lineas.append(f" Datos analizados: {etiqueta_origen}")

    lineas += ["", " 1) Uso promedio por día (minutos)"]
    filas = [[reglas.CATEGORIAS[c]] + [f"{a.promedios_por_perfil[p][c]:.0f}" for p in perfiles] for c in reglas.CATEGORIAS]
    filas.append(["Uso nocturno (después de 23:00)"] + [f"{a.nocturno_por_perfil[p]:.0f}" for p in perfiles])
    lineas += tabla(["Categoría"] + nombres, filas)

    lineas += ["", " 2) Índice de bienestar y semáforo por perfil (días-persona)"]
    filas = [
        [reglas.PERFILES[p], f"{a.indice_por_perfil[p]:.1f}"]
        + [a.semaforo_por_perfil[p][color] for color in ("verde", "amarillo", "rojo")]
        for p in perfiles
    ]
    lineas += tabla(["Perfil", "Índice", "Verde", "Amarillo", "Rojo"], filas)

    if a.percepcion_por_perfil:
        lineas += ["", " 3) Percepción promedio por perfil (0 a 100)"]
        filas = [
            [reglas.PERFILES[p]] + [f"{a.percepcion_por_perfil[p][k]:.0f}" for k in ("beneficio", "control", "global")]
            for p in perfiles if p in a.percepcion_por_perfil
        ]
        lineas += tabla(["Perfil", "Beneficio", "Control", "Global"], filas)

    lineas += ["", " 4) Similitudes y diferencias entre perfiles"]
    if a.similitudes:
        for categoria, valor in a.similitudes:
            lineas.append(f"  = {reglas.CATEGORIAS[categoria]}: uso parecido (≈ {valor:.0f} min/día en todos)")
    else:
        lineas.append("  = No hay categorías con uso parecido entre todos los perfiles.")
    for categoria, p_max, v_max, p_min, v_min, brecha in a.diferencias:
        lineas.append(
            f"  ≠ {reglas.CATEGORIAS[categoria]}: {reglas.PERFILES[p_max]} {v_max:.0f} vs "
            f"{reglas.PERFILES[p_min]} {v_min:.0f} (brecha {brecha:.0f} min)"
        )

    lineas += ["", " 5) Relaciones entre variables (correlación de Pearson, r)"]
    for nombre, r, descripcion, n in a.correlaciones:
        valor = "n/d" if r is None else f"{r:+.2f}"
        lineas.append(f"  • {nombre}: r = {valor} ({descripcion}, n = {n})")

    lineas += ["", " 6) Hallazgos principales"]
    for texto in a.hallazgos:
        lineas.extend(parrafo(f"- {texto}"))
    return lineas


# --------------------------------------------------------------------------
# Exportación a CSV
# --------------------------------------------------------------------------
def registros_a_csv(registros):
    """Devuelve el texto CSV de una lista de registros de uso."""
    salida = io.StringIO()
    escritor = csv.writer(salida, lineterminator="\n")
    escritor.writerow(["usuario_id", "fecha", "categoria", "minutos", "nocturno_min"])
    for r in sorted(registros, key=lambda r: (r.usuario_id, r.fecha, r.categoria)):
        escritor.writerow([r.usuario_id, r.fecha, r.categoria, r.minutos, r.nocturno_min])
    return salida.getvalue()
