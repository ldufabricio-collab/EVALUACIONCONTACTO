"""Pruebas de la lógica de negocio (servicios.py)."""

import unittest
from datetime import date

from bienestar_digital import servicios
from bienestar_digital.modelos import RegistroUso
from bienestar_digital.servicios import ErrorValidacion

HOY = date(2026, 12, 13)


def reg(categoria, minutos, nocturno=0, fecha="2026-12-13"):
    return RegistroUso("u1", fecha, categoria, minutos, nocturno)


class PruebasUsuarios(unittest.TestCase):
    def test_generar_id_quita_tildes_y_simbolos(self):
        self.assertEqual(servicios.generar_id("Ñandú Pérez!", set()), "nandu_perez")
        self.assertEqual(servicios.generar_id("!!!", set()), "usuario")

    def test_generar_id_evita_repetidos(self):
        self.assertEqual(servicios.generar_id("Ana", {"ana"}), "ana_2")
        self.assertEqual(servicios.generar_id("Ana", {"ana", "ana_2"}), "ana_3")

    def test_crear_usuario_valido(self):
        u = servicios.crear_usuario("  Ana   Torres ", "estudiante", "21", existentes_ids={"otro"})
        self.assertEqual((u.id, u.nombre, u.perfil, u.edad, u.origen), ("ana_torres", "Ana Torres", "estudiante", 21, "real"))

    def test_crear_usuario_rechaza_datos_invalidos(self):
        casos = [
            ("", "estudiante", 20),
            ("x" * 41, "estudiante", 20),
            ("Ana", "marciano", 20),
            ("Ana", "estudiante", "veinte"),
            ("Ana", "estudiante", 2),
            ("Ana", "estudiante", 200),
        ]
        for nombre, perfil, edad in casos:
            with self.subTest(nombre=nombre[:5], perfil=perfil, edad=edad):
                with self.assertRaises(ErrorValidacion):
                    servicios.crear_usuario(nombre, perfil, edad)


class PruebasRegistros(unittest.TestCase):
    def test_validar_fecha(self):
        self.assertEqual(servicios.validar_fecha("", HOY), "2026-12-13")
        self.assertEqual(servicios.validar_fecha("2026-12-01", HOY), "2026-12-01")
        for texto in ("13/12/2026", "hola", "2026-12-14"):
            with self.subTest(texto=texto):
                with self.assertRaises(ErrorValidacion):
                    servicios.validar_fecha(texto, HOY)

    def test_crear_registro_valido(self):
        r = servicios.crear_registro("u1", "2026-12-13", "redes_sociales", "60", "10")
        self.assertEqual((r.minutos, r.nocturno_min), (60, 10))

    def test_crear_registro_rechaza_datos_invalidos(self):
        casos = [
            ("inventada", 10, 0),
            ("redes_sociales", -1, 0),
            ("redes_sociales", 1441, 0),
            ("redes_sociales", "abc", 0),
            ("redes_sociales", 30, 31),     # más minutos nocturnos que minutos totales
            ("redes_sociales", 30, -1),
        ]
        for categoria, minutos, nocturno in casos:
            with self.subTest(categoria=categoria, minutos=minutos, nocturno=nocturno):
                with self.assertRaises(ErrorValidacion):
                    servicios.crear_registro("u1", "2026-12-13", categoria, minutos, nocturno)


class PruebasSemaforo(unittest.TestCase):
    def test_limites_del_semaforo(self):
        casos = {100: "verde", 75: "verde", 74.9: "amarillo", 50: "amarillo", 49.9: "rojo", 0: "rojo"}
        for indice, esperado in casos.items():
            with self.subTest(indice=indice):
                self.assertEqual(servicios.clasificar_semaforo(indice), esperado)

    def test_resumir_dia_sin_registros_devuelve_none(self):
        self.assertIsNone(servicios.resumir_dia([reg("redes_sociales", 10)], "2026-01-01"))
        self.assertIsNone(servicios.ultimo_resumen([]))

    def test_resumir_dia_calcula_totales(self):
        resumen = servicios.resumir_dia([reg("redes_sociales", 108, 40), reg("estudio_trabajo", 60)], "2026-12-13")
        self.assertEqual(resumen.total_min, 168)
        self.assertEqual(resumen.nocturno_min, 40)
        self.assertEqual(dict(resumen.por_categoria), {"estudio_trabajo": 60, "redes_sociales": 108})
        self.assertIn(resumen.semaforo, ("verde", "amarillo", "rojo"))

    def test_ultimo_resumen_toma_la_fecha_mas_reciente(self):
        registros = [reg("redes_sociales", 10, fecha="2026-12-01"), reg("redes_sociales", 20, fecha="2026-12-10")]
        self.assertEqual(servicios.ultimo_resumen(registros).fecha, "2026-12-10")

    def test_resumir_ultimos_dias_omite_dias_sin_registro(self):
        registros = [reg("redes_sociales", 10, fecha="2026-12-13"), reg("redes_sociales", 10, fecha="2026-12-11"),
                     reg("redes_sociales", 10, fecha="2026-11-01")]
        fechas = [r.fecha for r in servicios.resumir_ultimos_dias(registros, HOY, dias=7)]
        self.assertEqual(fechas, ["2026-12-11", "2026-12-13"])


class PruebasRecomendaciones(unittest.TestCase):
    def test_dia_equilibrado_recibe_felicitacion(self):
        resumen = servicios.resumir_dia([reg("estudio_trabajo", 120), reg("mensajeria", 30)], "2026-12-13")
        self.assertEqual(servicios.generar_recomendaciones(resumen), ["¡Buen equilibrio! Mantén tus hábitos actuales."])

    def test_exceso_y_uso_nocturno_generan_consejos(self):
        resumen = servicios.resumir_dia(
            [reg("redes_sociales", 200, 90), reg("entretenimiento", 300, 90), reg("estudio_trabajo", 30)], "2026-12-13"
        )
        texto = " ".join(servicios.generar_recomendaciones(resumen))
        self.assertIn("redes sociales", texto)
        self.assertIn("entretenimiento", texto)
        self.assertIn("23:00", texto)
        self.assertIn("20 %", texto)           # poco uso productivo
        self.assertIn("rojo", texto)           # día en rojo


class PruebasPercepcion(unittest.TestCase):
    def test_respuestas_deben_ser_completas_y_validas(self):
        with self.assertRaises(ErrorValidacion):
            servicios.crear_respuesta_cuestionario("u1", "2026-12-13", (3, 3, 3))
        with self.assertRaises(ErrorValidacion):
            servicios.crear_respuesta_cuestionario("u1", "2026-12-13", (3, 3, 3, 3, 3, 6))
        valida = servicios.crear_respuesta_cuestionario("u1", "2026-12-13", [3] * 6)
        self.assertEqual(valida.respuestas, (3,) * 6)

    def test_clasificacion_y_cuadrantes(self):
        self.assertEqual(servicios.clasificar_percepcion(70), "equilibrada")
        self.assertEqual(servicios.clasificar_percepcion(69.9), "mixta")
        self.assertEqual(servicios.clasificar_percepcion(39.9), "preocupante")
        self.assertEqual(servicios.cuadrante_percepcion(80, 80), "equilibrado")
        self.assertEqual(servicios.cuadrante_percepcion(80, 20), "beneficio_sin_control")
        self.assertEqual(servicios.cuadrante_percepcion(20, 80), "control_sin_beneficio")
        self.assertEqual(servicios.cuadrante_percepcion(20, 20), "bajo_en_ambos")

    def test_evaluar_percepcion_devuelve_tres_valores(self):
        respuesta = servicios.crear_respuesta_cuestionario("u1", "2026-12-13", (5, 1, 1, 5, 5, 5))
        puntajes, clasificacion, cuadrante = servicios.evaluar_percepcion(respuesta)
        self.assertEqual((puntajes["global"], clasificacion, cuadrante), (100.0, "equilibrada", "equilibrado"))


if __name__ == "__main__":
    unittest.main()
