"""Pruebas del análisis grupal (grupal.py) y de los datos de demostración."""

import unittest
from datetime import date

from bienestar_digital import grupal, reglas
from bienestar_digital.datos_demo import generar_datos_demo

FECHA = date(2026, 12, 6)


class PruebasDatosDemo(unittest.TestCase):
    def test_son_reproducibles(self):
        self.assertEqual(generar_datos_demo(FECHA), generar_datos_demo(FECHA))

    def test_todo_queda_marcado_como_demo(self):
        usuarios, registros, cuestionarios = generar_datos_demo(FECHA)
        self.assertEqual(len(usuarios), 12)
        self.assertTrue(all(u.origen == "demo" and "(demo)" in u.nombre for u in usuarios))
        self.assertEqual(len(cuestionarios), 12)
        self.assertTrue(all(len(c.respuestas) == len(reglas.PREGUNTAS) for c in cuestionarios))
        self.assertTrue(all(1 <= v <= 5 for c in cuestionarios for v in c.respuestas))

    def test_los_registros_son_validos(self):
        _, registros, _ = generar_datos_demo(FECHA)
        for r in registros:
            self.assertIn(r.categoria, reglas.CATEGORIAS)
            self.assertTrue(0 < r.minutos <= reglas.MINUTOS_MAX_DIA)
            self.assertTrue(0 <= r.nocturno_min <= r.minutos)


class PruebasAnalisisGrupal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.usuarios, cls.registros, cls.cuestionarios = generar_datos_demo(FECHA)
        cls.analisis = grupal.analizar_grupo(cls.usuarios, cls.registros, cls.cuestionarios)

    def test_cuenta_personas_y_perfiles(self):
        a = self.analisis
        self.assertEqual(a.n_usuarios, 12)
        self.assertEqual(a.n_dias_persona, 12 * 14)
        self.assertEqual(set(a.promedios_por_perfil), {"estudiante", "trabajador", "otro"})

    def test_cada_perfil_tiene_semaforos_que_suman_sus_dias(self):
        for perfil, conteo in self.analisis.semaforo_por_perfil.items():
            self.assertEqual(sum(conteo.values()), 4 * 14, perfil)

    def test_similitudes_y_diferencias_son_complementarias(self):
        a = self.analisis
        categorias = {c for c, _ in a.similitudes} | {fila[0] for fila in a.diferencias}
        self.assertEqual(categorias, set(reglas.CATEGORIAS))
        self.assertEqual(len(a.similitudes) + len(a.diferencias), len(reglas.CATEGORIAS))

    def test_las_diferencias_estan_ordenadas_por_brecha(self):
        brechas = [fila[5] for fila in self.analisis.diferencias]
        self.assertEqual(brechas, sorted(brechas, reverse=True))
        self.assertTrue(all(b >= reglas.UMBRAL_SIMILITUD_MIN for b in brechas))

    def test_los_estudiantes_usan_mas_ocio_que_los_trabajadores(self):
        p = self.analisis.promedios_por_perfil
        ocio = lambda perfil: sum(p[perfil][c] for c in reglas.CATEGORIAS_OCIO)
        self.assertGreater(ocio("estudiante"), ocio("trabajador"))

    def test_correlaciones_validas_y_hallazgos_con_advertencia(self):
        for nombre, r, descripcion, n in self.analisis.correlaciones:
            self.assertIsNotNone(r, nombre)
            self.assertTrue(-1.0 <= r <= 1.0)
            self.assertEqual(n, 12)
        self.assertTrue(any("Advertencia" in h for h in self.analisis.hallazgos))   # 12 < 30 personas

    def test_filtrar_un_solo_perfil_no_rompe(self):
        solo_estudiantes = [u for u in self.usuarios if u.perfil == "estudiante"]
        a = grupal.analizar_grupo(solo_estudiantes, self.registros, self.cuestionarios)
        self.assertEqual(a.n_usuarios, 4)
        self.assertEqual(a.similitudes, ())     # con un solo perfil no hay con quién comparar
        self.assertEqual(a.diferencias, ())

    def test_sin_datos_devuelve_analisis_vacio(self):
        a = grupal.analizar_grupo([], [], [])
        self.assertEqual((a.n_usuarios, a.n_dias_persona), (0, 0))


class PruebasTextos(unittest.TestCase):
    def test_describir_correlacion(self):
        self.assertEqual(grupal.describir_correlacion(None), "sin datos suficientes")
        self.assertEqual(grupal.describir_correlacion(0.05), "muy débil o nula")
        self.assertEqual(grupal.describir_correlacion(-0.3), "débil negativa")
        self.assertEqual(grupal.describir_correlacion(0.5), "moderada positiva")
        self.assertEqual(grupal.describir_correlacion(-0.7), "fuerte negativa")
        self.assertEqual(grupal.describir_correlacion(0.95), "muy fuerte positiva")

    def test_unir_con_y(self):
        self.assertEqual(grupal.unir_con_y([]), "")
        self.assertEqual(grupal.unir_con_y(["a"]), "a")
        self.assertEqual(grupal.unir_con_y(["a", "b"]), "a y b")
        self.assertEqual(grupal.unir_con_y(["a", "b", "c"]), "a, b y c")


if __name__ == "__main__":
    unittest.main()
