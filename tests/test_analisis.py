"""Pruebas del núcleo funcional (analisis.py)."""

import unittest

from bienestar_digital import analisis
from bienestar_digital.modelos import RegistroUso


def reg(categoria, minutos, nocturno=0, usuario="u1", fecha="2026-12-01"):
    return RegistroUso(usuario, fecha, categoria, minutos, nocturno)


class PruebasUtilidadesFuncionales(unittest.TestCase):
    def test_compose_aplica_de_derecha_a_izquierda(self):
        sumar_uno = lambda x: x + 1
        duplicar = lambda x: x * 2
        self.assertEqual(analisis.compose(sumar_uno, duplicar)(5), 11)   # sumar_uno(duplicar(5))
        self.assertEqual(analisis.compose(duplicar, sumar_uno)(5), 12)   # duplicar(sumar_uno(5))

    def test_promedio_de_lista_vacia_es_cero(self):
        self.assertEqual(analisis.promedio([]), 0.0)
        self.assertEqual(analisis.promedio([2, 4, 6]), 4.0)

    def test_agrupar_y_contar(self):
        palabras = ["sol", "luna", "mar", "tierra"]
        grupos = analisis.agrupar_por(len, palabras)
        self.assertEqual(grupos[3], ("sol", "mar"))        # se conserva el orden original dentro del grupo
        self.assertEqual(analisis.contar_por(len, palabras), {3: 2, 4: 1, 6: 1})

    def test_las_funciones_no_modifican_la_entrada(self):
        registros = (reg("redes_sociales", 30), reg("mensajeria", 20))
        copia = tuple(registros)
        analisis.minutos_por_categoria(registros)
        analisis.calcular_indice(registros)
        self.assertEqual(registros, copia)


class PruebasTotales(unittest.TestCase):
    def test_minutos_por_categoria_suma_repetidas(self):
        registros = [reg("redes_sociales", 30), reg("redes_sociales", 45), reg("mensajeria", 10)]
        self.assertEqual(
            analisis.minutos_por_categoria(registros),
            {"redes_sociales": 75, "mensajeria": 10},
        )

    def test_sumas(self):
        registros = [reg("redes_sociales", 30, 10), reg("mensajeria", 20, 5)]
        self.assertEqual(analisis.sumar_minutos(registros), 50)
        self.assertEqual(analisis.sumar_nocturno(registros), 15)
        self.assertEqual(analisis.sumar_minutos([]), 0)

    def test_detector_de_exceso(self):
        excede = analisis.crear_detector_exceso({"redes_sociales": 90, "estudio_trabajo": None})
        self.assertTrue(excede("redes_sociales", 91))
        self.assertFalse(excede("redes_sociales", 90))
        self.assertFalse(excede("estudio_trabajo", 1000))     # sin límite
        self.assertFalse(excede("desconocida", 1000))


class PruebasIndice(unittest.TestCase):
    def test_sin_exceso_el_indice_es_100(self):
        self.assertEqual(analisis.calcular_indice([reg("estudio_trabajo", 100), reg("redes_sociales", 60)]), 100.0)

    def test_exceso_del_20_por_ciento_resta_5_puntos(self):
        # límite de redes = 90; 108 min = +20 % -> 20 % de 25 = 5 puntos
        self.assertEqual(analisis.calcular_indice([reg("redes_sociales", 108)]), 95.0)

    def test_uso_nocturno_penaliza(self):
        # 45 min nocturnos, tolerancia 30: exceso 50 % -> 12.5 puntos
        self.assertEqual(analisis.calcular_indice([reg("redes_sociales", 60, nocturno=45)]), 87.5)

    def test_la_penalizacion_por_categoria_tiene_tope(self):
        self.assertEqual(analisis.penalizacion_categoria("redes_sociales", 10_000), 25.0)

    def test_el_indice_nunca_baja_de_cero(self):
        extremo = [reg(c, 1400, nocturno=1400) for c in ("redes_sociales", "entretenimiento", "mensajeria", "otros")]
        self.assertEqual(analisis.calcular_indice(extremo), 0.0)

    def test_el_uso_productivo_suma_bono(self):
        # 100 % productivo = +10, pero el índice se acota a 100.
        self.assertEqual(analisis.bonus_productivo({"estudio_trabajo": 100}), 10.0)
        self.assertEqual(analisis.bonus_productivo({}), 0.0)
        mejorado = analisis.calcular_indice([reg("redes_sociales", 108), reg("estudio_trabajo", 108)])
        self.assertEqual(mejorado, 100.0)   # 100 - 5 + 5

    def test_indices_por_dia_ordena_por_fecha(self):
        registros = [reg("redes_sociales", 108, fecha="2026-12-02"), reg("redes_sociales", 60, fecha="2026-12-01")]
        self.assertEqual(analisis.indices_por_dia(registros), (("2026-12-01", 100.0), ("2026-12-02", 95.0)))


class PruebasRacha(unittest.TestCase):
    def test_racha_recursiva(self):
        self.assertEqual(analisis.racha_verde((80, 90, 60, 80, 90)), 2)
        self.assertEqual(analisis.racha_verde((80, 80, 80)), 3)
        self.assertEqual(analisis.racha_verde((90, 60)), 0)
        self.assertEqual(analisis.racha_verde(()), 0)


class PruebasEstadistica(unittest.TestCase):
    def test_correlacion_perfecta(self):
        self.assertAlmostEqual(analisis.correlacion_pearson([1, 2, 3, 4], [2, 4, 6, 8]), 1.0)
        self.assertAlmostEqual(analisis.correlacion_pearson([1, 2, 3, 4], [8, 6, 4, 2]), -1.0)

    def test_correlacion_no_calculable(self):
        self.assertIsNone(analisis.correlacion_pearson([1, 2], [1, 2]))            # pocos datos
        self.assertIsNone(analisis.correlacion_pearson([5, 5, 5], [1, 2, 3]))      # sin variación
        self.assertIsNone(analisis.correlacion_pearson([1, 2, 3], [1, 2]))         # largos distintos

    def test_promedios_diarios_por_categoria(self):
        registros = [
            reg("redes_sociales", 100, 20, usuario="a", fecha="2026-12-01"),
            reg("redes_sociales", 50, 0, usuario="b", fecha="2026-12-01"),
            reg("entretenimiento", 30, 10, usuario="b", fecha="2026-12-01"),
        ]
        promedios = analisis.promedio_diario_por_categoria(registros)
        self.assertEqual(promedios["redes_sociales"], 75.0)        # 150 min / 2 días-persona
        self.assertEqual(promedios["entretenimiento"], 15.0)
        self.assertEqual(promedios["otros"], 0.0)
        self.assertEqual(analisis.promedio_nocturno_diario(registros), 15.0)
        self.assertEqual(analisis.promedio_ocio_diario(registros), 90.0)
        self.assertEqual(analisis.promedio_diario_por_categoria([])["redes_sociales"], 0.0)


class PruebasCuestionario(unittest.TestCase):
    def test_respuestas_ideales_dan_100(self):
        # 5 en las preguntas normales y 1 en las invertidas (preguntas 2 y 3).
        puntajes = analisis.puntaje_cuestionario((5, 1, 1, 5, 5, 5))
        self.assertEqual(puntajes, {"beneficio": 100.0, "control": 100.0, "global": 100.0})

    def test_respuestas_neutras_dan_50(self):
        puntajes = analisis.puntaje_cuestionario((3, 3, 3, 3, 3, 3))
        self.assertEqual(puntajes["global"], 50.0)

    def test_pregunta_invertida_puntua_al_reves(self):
        alto = analisis.puntaje_cuestionario((3, 5, 3, 3, 3, 3))["control"]
        bajo = analisis.puntaje_cuestionario((3, 1, 3, 3, 3, 3))["control"]
        self.assertLess(alto, bajo)


if __name__ == "__main__":
    unittest.main()
