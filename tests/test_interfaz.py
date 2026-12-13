"""Pruebas de la interfaz de consola y del recorrido automático."""

import tempfile
import unittest
from datetime import date
from pathlib import Path

from bienestar_digital import reportes
from bienestar_digital.interfaz_cli import AplicacionCLI
from bienestar_digital.recorrido import GUION, ejecutar_recorrido
from bienestar_digital.repositorio import RepositorioJSON

HOY = date(2026, 12, 13)


def sesion(entradas, repo=None, carpeta_reportes=None):
    """Ejecuta el menú con respuestas escritas de antemano. Devuelve (repo, texto_de_salida)."""
    repo = repo if repo is not None else RepositorioJSON(None)
    salida, pendientes = [], iter(entradas)

    def entrada(mensaje):
        try:
            texto = next(pendientes)
        except StopIteration:
            raise EOFError from None
        salida.append(f"{mensaje}{texto}")   # la salida incluye lo que se preguntó y lo que se respondió
        return texto

    AplicacionCLI(repo, entrada=entrada, salida=salida.append, hoy=lambda: HOY,
                  carpeta_reportes=carpeta_reportes or "reportes_prueba").ejecutar()
    return repo, "\n".join(salida)


class PruebasMenu(unittest.TestCase):
    def test_salir_inmediatamente(self):
        _, texto = sesion(["0"])
        self.assertIn("Hasta pronto", texto)

    def test_opcion_invalida_no_rompe_el_menu(self):
        _, texto = sesion(["x", "99", "0"])
        self.assertEqual(texto.count("Opción no válida"), 2)

    def test_fin_de_entrada_termina_sin_error(self):
        _, texto = sesion([])      # equivale a Ctrl+Z / Ctrl+D
        self.assertIn("Hasta pronto", texto)

    def test_crear_usuario_repite_hasta_datos_validos(self):
        repo, texto = sesion(["1", "", "Luis", "9", "2", "abc", "300", "40", "0"])
        self.assertIn("El nombre no puede estar vacío", texto)
        self.assertIn("El valor debe estar entre 1 y 3", texto)
        self.assertIn("Escribe un número entero", texto)
        self.assertIn("El valor debe estar entre 5 y 110", texto)
        usuario = repo.listar_usuarios()[0]
        self.assertEqual((usuario.nombre, usuario.perfil, usuario.edad), ("Luis", "trabajador", 40))

    def test_registrar_uso_guarda_y_muestra_semaforo(self):
        entradas = ["1", "Eva", "1", "20",
                    "2", "", "120", "0", "0", "100", "40", "0", "0", "0", "",   # 120 estudio, 100 redes (40 nocturnos)
                    "0"]
        repo, texto = sesion(entradas)
        registros = repo.registros_de("eva")
        self.assertEqual({r.categoria: r.minutos for r in registros},
                         {"estudio_trabajo": 120, "redes_sociales": 100})
        self.assertIn("Registro guardado", texto)
        self.assertIn("Resumen del día 2026-12-13", texto)

    def test_registrar_dia_existente_pide_confirmacion(self):
        primer_dia = ["1", "Eva", "1", "20", "2", "", "60", "0", "", "", "", "", ""]
        # Segunda vez: responde "n" -> no cambia nada.
        repo, texto = sesion(primer_dia[:4] + ["2", "", "60", "0", "", "", "", "", "",
                                              "2", "", "n", "0"])
        self.assertIn("¿Quieres reemplazarlo?", texto)
        self.assertIn("No se hicieron cambios", texto)

    def test_fecha_futura_muestra_aviso_y_vuelve_al_menu(self):
        _, texto = sesion(["1", "Eva", "1", "20", "2", "2030-01-01", "0"])
        self.assertIn("Aviso: No se pueden registrar fechas futuras", texto)
        self.assertIn("Hasta pronto", texto)

    def test_sin_usuario_las_opciones_piden_uno(self):
        _, texto = sesion(["3", "Ana", "1", "30", "0"])
        self.assertIn("Primero necesitas un usuario activo", texto)

    def test_cuestionario_se_guarda(self):
        repo, texto = sesion(["1", "Eva", "1", "20", "4", "5", "1", "1", "5", "5", "5", "0"])
        self.assertEqual(repo.ultimo_cuestionario("eva").respuestas, (5, 1, 1, 5, 5, 5))
        self.assertIn("Percepción global", texto)
        self.assertIn("equilibrada", texto)

    def test_analisis_grupal_sin_datos_da_instrucciones(self):
        _, texto = sesion(["6", "3", "0"])
        self.assertIn("Se necesitan al menos 2 personas", texto)

    def test_cargar_demo_y_analizar(self):
        repo, texto = sesion(["8", "s", "6", "2", "0"])
        self.assertEqual(len(repo.listar_usuarios("demo")), 12)
        self.assertIn("ANÁLISIS GRUPAL - 12 personas", texto)
        self.assertIn("SIMULADOS", texto)

    def test_rechazar_la_demo_no_carga_nada(self):
        repo, texto = sesion(["8", "n", "0"])
        self.assertEqual(repo.listar_usuarios(), ())
        self.assertIn("No se cargó nada", texto)

    def test_exportar_csv(self):
        with tempfile.TemporaryDirectory() as carpeta:
            sesion(["8", "s", "7", "3", "0"], carpeta_reportes=carpeta)
            archivo = Path(carpeta) / "registros_2026-12-13.csv"
            self.assertTrue(archivo.exists())
            primera_linea = archivo.read_text(encoding="utf-8").splitlines()[0]
            self.assertEqual(primera_linea, "usuario_id,fecha,categoria,minutos,nocturno_min")


class PruebasRecorrido(unittest.TestCase):
    def test_el_recorrido_completo_funciona_de_principio_a_fin(self):
        lineas = []
        with tempfile.TemporaryDirectory() as carpeta:
            repo = ejecutar_recorrido(salida=lineas.append, carpeta_reportes=carpeta)
            self.assertTrue(list(Path(carpeta).glob("reporte_grupal_*.txt")))
        texto = "\n".join(lineas)
        self.assertEqual([u.nombre for u in repo.listar_usuarios("real")], ["Ana Torres"])
        self.assertEqual(len(repo.listar_usuarios("demo")), 12)
        for fragmento in ("Acerca del proyecto", "Resumen del día", "Últimos 7 días", "Tu percepción",
                          "Recomendaciones para", "ANÁLISIS GRUPAL", "Archivo guardado", "Hasta pronto"):
            self.assertIn(fragmento, texto)

    def test_el_guion_termina_en_salir(self):
        self.assertEqual(GUION[-1], "0")


class PruebasReportes(unittest.TestCase):
    def test_barra(self):
        self.assertEqual(reportes.barra(50, 100, 10), "█████░░░░░")
        self.assertEqual(reportes.barra(500, 100, 4), "████")      # se acota al máximo
        self.assertEqual(reportes.barra(5, 0, 4), "░░░░")          # máximo inválido

    def test_formato_duracion(self):
        self.assertEqual(reportes.formato_duracion(45), "45 min")
        self.assertEqual(reportes.formato_duracion(135), "2 h 15 min")

    def test_tabla_alinea_columnas(self):
        lineas = reportes.tabla(["Nombre", "Min"], [["Ana", 5], ["Beatriz", 120]])
        self.assertEqual(len({len(linea) for linea in lineas}), 1)   # todas del mismo largo

    def test_parrafo_ajusta_al_ancho(self):
        lineas = reportes.parrafo("palabra " * 30, ancho=40)
        self.assertTrue(all(len(linea) <= 40 for linea in lineas))


if __name__ == "__main__":
    unittest.main()
