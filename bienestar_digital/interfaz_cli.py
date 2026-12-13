"""interfaz_cli.py - Menú de consola (capa de presentación).

Muestra el menú, pide datos con ciclos de validación y delega todo el trabajo
en `servicios`, `grupal` y `repositorio`. No contiene reglas de negocio.

Para poder probarla sin teclado, la clase recibe como parámetros las funciones
de entrada (`entrada`), salida (`salida`) y fecha actual (`hoy`).
"""

import argparse
import sys
from datetime import date
from pathlib import Path

from . import analisis, datos_demo, grupal, reglas, reportes, servicios
from .repositorio import ErrorDatos, RepositorioJSON
from .servicios import ErrorValidacion

RUTA_DATOS = Path("datos") / "bienestar.json"
CARPETA_REPORTES = Path("reportes")


class AplicacionCLI:
    def __init__(self, repo, entrada=input, salida=print, hoy=date.today, carpeta_reportes=CARPETA_REPORTES):
        self.repo = repo
        self._entrada = entrada
        self._salida = salida
        self._hoy = hoy
        self.carpeta_reportes = Path(carpeta_reportes)
        self.usuario = None   # usuario activo (None hasta que se elija uno)

        # Opciones del menú: clave -> (texto, método que la ejecuta).
        self.acciones = {
            "1": ("Crear o elegir usuario", self.accion_usuario),
            "2": ("Registrar uso tecnológico del día", self.accion_registrar_uso),
            "3": ("Ver semáforo de bienestar (día y semana)", self.accion_semaforo),
            "4": ("Responder cuestionario de percepción", self.accion_cuestionario),
            "5": ("Ver recomendaciones personalizadas", self.accion_recomendaciones),
            "6": ("Análisis grupal: patrones, diferencias y similitudes", self.accion_analisis_grupal),
            "7": ("Exportar reportes", self.accion_exportar),
            "8": ("Cargar datos de demostración (simulados)", self.accion_cargar_demo),
            "9": ("Acerca del proyecto e impacto tecnológico", self.accion_acerca),
        }

    # ------------------------------------------------------------------
    # Entrada y salida
    # ------------------------------------------------------------------
    def decir(self, texto=""):
        self._salida(texto)

    def mostrar(self, lineas):
        for linea in lineas:
            self._salida(linea)

    def preguntar(self, mensaje):
        return self._entrada(f"{mensaje}: ").strip()

    def pedir_entero(self, mensaje, minimo, maximo, por_defecto=None):
        """Repite la pregunta hasta recibir un entero válido en el rango [minimo, maximo]."""
        while True:
            texto = self.preguntar(mensaje)
            if texto == "" and por_defecto is not None:
                return por_defecto
            try:
                valor = int(texto)
            except ValueError:
                self.decir("  Escribe un número entero.")
                continue
            if minimo <= valor <= maximo:
                return valor
            self.decir(f"  El valor debe estar entre {minimo} y {maximo}.")

    def confirmar(self, mensaje):
        """Pregunta sí/no hasta recibir 's' o 'n'."""
        while True:
            respuesta = self.preguntar(f"{mensaje} (s/n)").lower()
            if respuesta in ("s", "si", "sí"):
                return True
            if respuesta in ("n", "no"):
                return False
            self.decir("  Responde 's' para sí o 'n' para no.")

    # ------------------------------------------------------------------
    # Ciclo principal
    # ------------------------------------------------------------------
    def mostrar_menu(self):
        activo = self.usuario.nombre if self.usuario else "(ninguno)"
        self.decir()
        self.decir("=" * reportes.ANCHO)
        self.decir(f"  BIENESTAR DIGITAL   |   Usuario activo: {activo}")
        self.decir("=" * reportes.ANCHO)
        for clave, (texto, _) in self.acciones.items():
            self.decir(f"  {clave}. {texto}")
        self.decir("  0. Salir")

    def ejecutar(self):
        self.decir(reportes.BIENVENIDA)
        try:
            while True:  # el programa vuelve al menú hasta que se elija salir
                self.mostrar_menu()
                opcion = self.preguntar("Elige una opción")
                if opcion == "0":
                    break
                if opcion not in self.acciones:
                    self.decir("  Opción no válida. Escribe uno de los números del menú.")
                    continue
                _, accion = self.acciones[opcion]
                try:
                    accion()
                except ErrorValidacion as error:
                    self.decir(f"  Aviso: {error}")
                except OSError as error:
                    self.decir(f"  No se pudo leer o guardar un archivo: {error}")
        except (EOFError, KeyboardInterrupt):
            self.decir()   # fin de la entrada o Ctrl+C: salir sin mostrar errores técnicos
        self.decir("¡Gracias por usar Bienestar Digital! Hasta pronto.")

    def exigir_usuario(self):
        """Devuelve el usuario activo; si no hay, ofrece elegir o crear uno."""
        if self.usuario is None:
            self.decir("  Primero necesitas un usuario activo.")
            self.accion_usuario()
        return self.usuario

    # ------------------------------------------------------------------
    # Opciones del menú
    # ------------------------------------------------------------------
    def accion_usuario(self):
        usuarios = self.repo.listar_usuarios()
        crear_nuevo = not usuarios
        if usuarios:
            self.decir("\nUsuarios registrados:")
            for numero, u in enumerate(usuarios, start=1):
                self.decir(f"  {numero}. {u.nombre} - {reglas.PERFILES[u.perfil]}, {u.edad} años")
            self.decir("  N. Crear un usuario nuevo")
            eleccion = self.preguntar("Elige un número o N").lower()
            if eleccion == "n":
                crear_nuevo = True
            elif eleccion.isdigit() and 1 <= int(eleccion) <= len(usuarios):
                self.usuario = usuarios[int(eleccion) - 1]
                self.decir(f"  Usuario activo: {self.usuario.nombre}")
                return
            else:
                raise ErrorValidacion("Esa opción no está en la lista.")
        else:
            self.decir("\nTodavía no hay usuarios. Vamos a crear el primero.")

        if crear_nuevo:
            self._crear_usuario_nuevo()

    def _crear_usuario_nuevo(self):
        while True:  # se repite hasta que el nombre no esté vacío
            nombre = self.preguntar("Nombre")
            if nombre.strip():
                break
            self.decir("  El nombre no puede estar vacío.")

        self.decir("Perfil:")
        claves_perfil = list(reglas.PERFILES)
        for numero, clave in enumerate(claves_perfil, start=1):
            self.decir(f"  {numero}. {reglas.PERFILES[clave]}")
        perfil = claves_perfil[self.pedir_entero("Elige tu perfil", 1, len(claves_perfil)) - 1]
        edad = self.pedir_entero("Edad", 5, 110)

        usuario = servicios.crear_usuario(nombre, perfil, edad, self.repo.ids_usuarios())
        self.repo.agregar_usuario(usuario)
        self.usuario = usuario
        self.decir(f"  Usuario creado y activo: {usuario.nombre} (id: {usuario.id})")

    def accion_registrar_uso(self):
        usuario = self.exigir_usuario()
        if usuario is None:
            return

        fecha = servicios.validar_fecha(self.preguntar("Fecha (AAAA-MM-DD, Enter = hoy)"), self._hoy())
        if self.repo.hay_registros_en(usuario.id, fecha):
            if not self.confirmar(f"Ya hay un registro del {fecha}. ¿Quieres reemplazarlo?"):
                self.decir("  No se hicieron cambios.")
                return

        self.decir("\nEscribe los minutos de uso de cada categoría (Enter = 0).")
        registros = []
        for clave, nombre in reglas.CATEGORIAS.items():   # una pregunta por categoría
            minutos = self.pedir_entero(f"  {nombre}", 0, reglas.MINUTOS_MAX_DIA, por_defecto=0)
            if minutos == 0:
                continue
            nocturno = self.pedir_entero("    ¿Cuántos fueron después de las 23:00?", 0, minutos, por_defecto=0)
            registros.append(servicios.crear_registro(usuario.id, fecha, clave, minutos, nocturno))

        if not registros:
            self.decir("  No registraste minutos, así que no se guardó nada.")
            return

        self.repo.reemplazar_dia(usuario.id, fecha, registros)
        resumen = servicios.resumir_dia(registros, fecha)
        self.decir("  Registro guardado.")
        self.mostrar(reportes.reporte_dia(usuario, resumen, servicios.generar_recomendaciones(resumen)))

    def accion_semaforo(self):
        usuario = self.exigir_usuario()
        if usuario is None:
            return
        registros = self.repo.registros_de(usuario.id)
        if not registros:
            self.decir("  Aún no tienes registros. Usa la opción 2 para registrar tu primer día.")
            return

        self.mostrar(reportes.reporte_dia(usuario, servicios.ultimo_resumen(registros)))

        semana = servicios.resumir_ultimos_dias(registros, self._hoy(), dias=7)
        if not semana:
            self.decir("\n  No hay registros en los últimos 7 días.")
            return
        indices = tuple(indice for _, indice in analisis.indices_por_dia(registros))
        self.mostrar(reportes.reporte_semana(usuario, semana, analisis.racha_verde(indices)))

    def accion_cuestionario(self):
        usuario = self.exigir_usuario()
        if usuario is None:
            return
        self.decir("\nCuestionario de percepción. Responde del 1 al 5:")
        self.decir("  1 = muy en desacuerdo   3 = neutral   5 = muy de acuerdo\n")
        respuestas = []
        for numero, pregunta in enumerate(reglas.PREGUNTAS, start=1):   # una pregunta por vuelta
            self.decir(f"  {numero}. {pregunta.texto}")
            respuestas.append(self.pedir_entero("     Tu respuesta (1-5)", 1, 5))

        respuesta = servicios.crear_respuesta_cuestionario(usuario.id, self._hoy().isoformat(), respuestas)
        self.repo.agregar_cuestionario(respuesta)
        puntajes, clasificacion, cuadrante = servicios.evaluar_percepcion(respuesta)
        self.mostrar(reportes.reporte_percepcion(usuario, puntajes, clasificacion, cuadrante))

    def accion_recomendaciones(self):
        usuario = self.exigir_usuario()
        if usuario is None:
            return
        resumen = servicios.ultimo_resumen(self.repo.registros_de(usuario.id))
        cuestionario = self.repo.ultimo_cuestionario(usuario.id)
        if resumen is None and cuestionario is None:
            self.decir("  Todavía no hay datos. Registra tu uso (opción 2) o responde el cuestionario (opción 4).")
            return

        self.mostrar(reportes.titulo(f"Recomendaciones para {usuario.nombre}"))
        if resumen is not None:
            self.decir(f" Según tu día más reciente ({resumen.fecha}, semáforo {resumen.semaforo}):")
            for numero, texto in enumerate(servicios.generar_recomendaciones(resumen), start=1):
                self.mostrar(reportes.parrafo(f"{numero}. {texto}"))
        if cuestionario is not None:
            _, _, cuadrante = servicios.evaluar_percepcion(cuestionario)
            self.mostrar(reportes.parrafo(f"Según tu percepción: {servicios.MENSAJES_CUADRANTE[cuadrante]}", sangria=" "))

    def _elegir_origen(self):
        """Pregunta qué datos analizar. Devuelve (origen, etiqueta) o (None, etiqueta) para todos."""
        self.decir("\n¿Qué datos quieres analizar?")
        self.decir("  1. Solo datos reales (los ingresados por personas)")
        self.decir("  2. Solo datos de demostración (simulados)")
        self.decir("  3. Todos")
        eleccion = self.pedir_entero("Elige una opción", 1, 3)
        return {1: ("real", "reales"), 2: ("demo", "de demostración (SIMULADOS)"), 3: (None, "reales + demostración")}[eleccion]

    def _calcular_analisis_grupal(self, origen):
        usuarios = self.repo.listar_usuarios(origen)
        return grupal.analizar_grupo(usuarios, self.repo.todos_los_registros(), self.repo.todos_los_cuestionarios())

    def accion_analisis_grupal(self):
        origen, etiqueta = self._elegir_origen()
        resultado = self._calcular_analisis_grupal(origen)
        if resultado.n_usuarios < 2:
            self.decir("  Se necesitan al menos 2 personas con registros. Carga datos de demostración (opción 8) "
                       "o registra más usuarios.")
            return
        self.mostrar(reportes.reporte_grupal(resultado, etiqueta))

    def _guardar_texto(self, nombre_archivo, texto):
        self.carpeta_reportes.mkdir(parents=True, exist_ok=True)
        ruta = self.carpeta_reportes / nombre_archivo
        ruta.write_text(texto, encoding="utf-8")
        self.decir(f"  Archivo guardado: {ruta}")

    def accion_exportar(self):
        self.decir("\n¿Qué quieres exportar?")
        self.decir("  1. Mi reporte personal (último día y semana)")
        self.decir("  2. Reporte del análisis grupal")
        self.decir("  3. Todos los registros en CSV")
        eleccion = self.pedir_entero("Elige una opción", 1, 3)
        hoy = self._hoy().isoformat()

        if eleccion == 1:
            usuario = self.exigir_usuario()
            registros = self.repo.registros_de(usuario.id) if usuario else ()
            if not registros:
                self.decir("  No hay registros para exportar.")
                return
            lineas = reportes.reporte_dia(usuario, servicios.ultimo_resumen(registros))
            semana = servicios.resumir_ultimos_dias(registros, self._hoy(), dias=7)
            if semana:
                indices = tuple(i for _, i in analisis.indices_por_dia(registros))
                lineas += reportes.reporte_semana(usuario, semana, analisis.racha_verde(indices))
            self._guardar_texto(f"reporte_{usuario.id}_{hoy}.txt", "\n".join(lineas) + "\n")
        elif eleccion == 2:
            origen, etiqueta = self._elegir_origen()
            resultado = self._calcular_analisis_grupal(origen)
            if resultado.n_usuarios < 2:
                self.decir("  Se necesitan al menos 2 personas con registros para exportar el análisis grupal.")
                return
            self._guardar_texto(f"reporte_grupal_{hoy}.txt", "\n".join(reportes.reporte_grupal(resultado, etiqueta)) + "\n")
        else:
            registros = self.repo.todos_los_registros()
            if not registros:
                self.decir("  No hay registros para exportar.")
                return
            self._guardar_texto(f"registros_{hoy}.csv", reportes.registros_a_csv(registros))

    def accion_cargar_demo(self):
        self.decir("\nSe agregarán 12 personas simuladas (4 por perfil) con 14 días de uso.")
        self.decir("Sirven para probar el análisis grupal. Quedan marcadas como (demo).")
        if not self.confirmar("¿Cargar datos de demostración?"):
            self.decir("  No se cargó nada.")
            return
        usuarios, registros, cuestionarios = datos_demo.generar_datos_demo(fecha_fin=self._hoy())
        self.repo.importar(usuarios, registros, cuestionarios)
        self.decir(f"  Listo: {len(usuarios)} personas y {len(registros)} registros de demostración. "
                   "Prueba la opción 6.")

    def accion_acerca(self):
        self.mostrar(reportes.titulo("Acerca del proyecto: el impacto de las nuevas tecnologías"))
        for texto in reportes.TEXTO_ACERCA:
            self.mostrar(reportes.parrafo(texto, sangria=" "))
            self.decir()


# --------------------------------------------------------------------------
# Punto de entrada
# --------------------------------------------------------------------------
def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="bienestar_digital",
        description="Bienestar Digital: registra y analiza tu uso de la tecnología.",
    )
    parser.add_argument("--db", default=str(RUTA_DATOS), help=f"archivo JSON de datos (por defecto: {RUTA_DATOS})")
    parser.add_argument("--demo", action="store_true",
                        help="modo demostración: datos simulados solo en memoria (no se guarda nada)")
    parser.add_argument("--recorrido", action="store_true",
                        help="recorrido automático por todas las funciones (útil para el video)")
    parser.add_argument("--pausa", type=float, default=0.0,
                        help="segundos de espera entre respuestas del recorrido (por defecto: 0)")
    args = parser.parse_args(argv)

    # Garantiza que tildes y barras se vean bien aunque la consola use otra codificación.
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8")

    try:
        if args.recorrido:
            from .recorrido import ejecutar_recorrido
            ejecutar_recorrido(pausa=args.pausa)
            return 0
        repo = RepositorioJSON(None if args.demo else args.db)
        if args.demo:
            repo.importar(*datos_demo.generar_datos_demo())
        AplicacionCLI(repo).ejecutar()
    except ErrorDatos as error:
        print(f"Error de datos: {error}")
        return 1
    return 0
