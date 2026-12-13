"""Pruebas de persistencia (repositorio.py)."""

import tempfile
import unittest
from pathlib import Path

from bienestar_digital.modelos import RegistroUso, RespuestaCuestionario, Usuario
from bienestar_digital.repositorio import ErrorDatos, RepositorioJSON

ANA = Usuario("ana", "Ana", "estudiante", 21)


class PruebasRepositorio(unittest.TestCase):
    def setUp(self):
        self._carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(self._carpeta.cleanup)
        self.ruta = Path(self._carpeta.name) / "datos" / "prueba.json"

    def test_guardar_y_volver_a_cargar_conserva_todo(self):
        repo = RepositorioJSON(self.ruta)
        repo.agregar_usuario(ANA)
        repo.reemplazar_dia("ana", "2026-12-13", [RegistroUso("ana", "2026-12-13", "redes_sociales", 90, 10)])
        repo.agregar_cuestionario(RespuestaCuestionario("ana", "2026-12-13", (1, 2, 3, 4, 5, 1)))

        otro = RepositorioJSON(self.ruta)     # lee el archivo recién escrito
        self.assertEqual(otro.listar_usuarios(), (ANA,))
        self.assertEqual(otro.registros_de("ana")[0].minutos, 90)
        self.assertEqual(otro.ultimo_cuestionario("ana").respuestas, (1, 2, 3, 4, 5, 1))

    def test_reemplazar_dia_borra_lo_anterior(self):
        repo = RepositorioJSON(None)
        repo.reemplazar_dia("ana", "2026-12-13", [RegistroUso("ana", "2026-12-13", "redes_sociales", 90)])
        repo.reemplazar_dia("ana", "2026-12-13", [RegistroUso("ana", "2026-12-13", "mensajeria", 20)])
        self.assertEqual([r.categoria for r in repo.registros_de("ana")], ["mensajeria"])
        self.assertTrue(repo.hay_registros_en("ana", "2026-12-13"))
        self.assertFalse(repo.hay_registros_en("ana", "2026-12-14"))

    def test_modo_memoria_no_crea_archivos(self):
        repo = RepositorioJSON(None)
        repo.agregar_usuario(ANA)
        self.assertFalse(self.ruta.exists())
        self.assertEqual(repo.ids_usuarios(), {"ana"})

    def test_archivo_inexistente_empieza_vacio(self):
        self.assertEqual(RepositorioJSON(self.ruta).listar_usuarios(), ())

    def test_archivo_danado_lanza_error_claro(self):
        self.ruta.parent.mkdir(parents=True)
        self.ruta.write_text("{ esto no es json", encoding="utf-8")
        with self.assertRaises(ErrorDatos):
            RepositorioJSON(self.ruta)

    def test_archivo_con_formato_inesperado_lanza_error(self):
        self.ruta.parent.mkdir(parents=True)
        self.ruta.write_text('{"usuarios": [{"campo_raro": 1}]}', encoding="utf-8")
        with self.assertRaises(ErrorDatos):
            RepositorioJSON(self.ruta)

    def test_listar_usuarios_filtra_por_origen_y_ordena(self):
        repo = RepositorioJSON(None)
        repo.importar(
            [Usuario("z", "Zoe", "otro", 30, "demo"), Usuario("b", "bruno", "otro", 31), ANA], [], []
        )
        self.assertEqual([u.nombre for u in repo.listar_usuarios()], ["Ana", "bruno", "Zoe"])
        self.assertEqual([u.nombre for u in repo.listar_usuarios("demo")], ["Zoe"])
        self.assertEqual(len(repo.listar_usuarios("real")), 2)

    def test_ultimo_cuestionario_es_el_mas_reciente(self):
        repo = RepositorioJSON(None)
        repo.agregar_cuestionario(RespuestaCuestionario("ana", "2026-12-01", (1,) * 6))
        repo.agregar_cuestionario(RespuestaCuestionario("ana", "2026-12-10", (5,) * 6))
        self.assertEqual(repo.ultimo_cuestionario("ana").fecha, "2026-12-10")
        self.assertIsNone(repo.ultimo_cuestionario("nadie"))


if __name__ == "__main__":
    unittest.main()
