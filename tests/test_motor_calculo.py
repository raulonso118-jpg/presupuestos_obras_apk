import unittest

from motor_calculo import calcular_arquitecto, calcular_maestro
from presupuesto_architecto import Concepto, PresupuestoArquitecto


class MotorCalculoTests(unittest.TestCase):
    def test_maestro_usa_formulas_del_prototipo(self):
        r = calcular_maestro({"largo": "10", "alto": "2", "pago_peon": "350", "cobro_m2": "300"})
        self.assertEqual(r["area_m2"], 20)
        self.assertEqual(r["piezas_block"], 262)
        self.assertEqual(r["sacos_cemento"], 4.4)
        self.assertEqual(r["cobro_mano_obra"], 6000)
        self.assertEqual(r["ganancia_neta"], round(6000 - 20 / 7 * 350, 2))

    def test_arquitecto_desglosa_utilidad_e_iva(self):
        r = calcular_arquitecto({"largo": 10, "alto": 2.5, "pago_peon": 400, "cobro_m2": 380})
        self.assertEqual(r["subtotal_obra"], r["costo_total_materiales"] + 9500)
        self.assertEqual(r["monto_utilidad"], round(r["subtotal_obra"] * 0.15, 2))
        self.assertEqual(r["monto_iva"], round(r["subtotal_mas_utilidad"] * 0.16, 2))
        self.assertEqual(r["total_con_iva"], round(r["subtotal_mas_utilidad"] + r["monto_iva"], 2))
        self.assertEqual(r["ganancia_neta"], round(9500 - 25 / 7 * 400, 2))

    def test_precios_unitarios_editables_cambian_costo_materiales(self):
        precios = {
            "precio_block": 20,
            "precio_cemento": 300,
            "precio_arena": 800,
            "precio_varilla": 150,
            "precio_alambre": 50,
        }
        r = calcular_maestro({"largo": 10, "alto": 2, **precios})
        self.assertEqual(r["costo_block"], r["piezas_block"] * 20)
        self.assertEqual(r["costo_total_materiales"], sum(
            r[k] for k in ("costo_block", "costo_cemento", "costo_arena", "costo_varilla", "costo_alambre")
        ))

    def test_rechaza_entradas_invalidas(self):
        for datos in ({"largo": -1}, {"alto": "abc"}, {"pago_peon": "nan"}, {"pct_iva": 101}):
            with self.subTest(datos=datos), self.assertRaises(ValueError):
                calcular_arquitecto(datos)


class PresupuestoArquitectoTests(unittest.TestCase):
    def test_calcula_partidas_materiales_mano_obra_extra_utilidad_e_iva(self):
        concepto = Concepto(
            id="muro-block",
            nombre="Muro de block",
            unidad="m2",
            cantidad_base=1,
            materiales=[
                {"nombre": "Block", "unidad": "pieza", "cantidad": 12.5, "precio_unitario": 15},
                {"nombre": "Cemento", "unidad": "saco", "cantidad": 0.22, "precio_unitario": 220},
            ],
            mano_obra=[
                {"nombre": "Albanil", "unidad": "jor", "cantidad": 0.15, "precio_unitario": 500},
            ],
            gastos_extra=[
                {"nombre": "Flete", "unidad": "global", "cantidad": 1, "precio_unitario": 100},
            ],
        )
        presupuesto = PresupuestoArquitecto(
            cliente="Cliente Ejemplo",
            obra="Casa residencial",
            ubicacion="Centro",
            conceptos=[concepto],
            partidas=[{"concepto_id": "muro-block", "cantidad": 20}],
            utilidad_porcentaje=10,
            iva_porcentaje=16,
        )

        r = presupuesto.calcular()
        costo_m2 = 12.5 * 15 + 0.22 * 220 + 0.15 * 500 + 100
        self.assertEqual(r["subtotal"], round(costo_m2 * 20, 2))
        self.assertEqual(r["utilidad"], round(r["subtotal"] * 0.10, 2))
        self.assertEqual(r["base_iva"], round(r["subtotal"] + r["utilidad"], 2))
        self.assertEqual(r["iva"], round(r["base_iva"] * 0.16, 2))
        self.assertEqual(r["total"], round(r["base_iva"] + r["iva"], 2))
        self.assertEqual(r["partidas"][0]["cantidad"], 20)
        self.assertEqual(r["partidas"][0]["partida"], "Muro de block")

    def test_acepta_tabuladores_serializados_reutilizables(self):
        presupuesto = PresupuestoArquitecto(
            cliente="Cliente",
            obra="Obra",
            conceptos=[{
                "id": "piso",
                "nombre": "Piso",
                "unidad": "m2",
                "cantidad_base": 1,
                "materiales": [{
                    "nombre": "Concreto",
                    "unidad": "m3",
                    "cantidad": 0.05,
                    "precio_unitario": 2500,
                }],
            }],
            partidas=[{"concepto_id": "piso", "cantidad": 100}],
        )

        copia = PresupuestoArquitecto(**presupuesto.to_dict())
        self.assertEqual(copia.calcular()["subtotal"], 12500)

    def test_rechaza_conceptos_repetidos_o_partidas_desconocidas(self):
        concepto = Concepto("banos", "Remodelacion", "pieza")
        with self.assertRaises(ValueError):
            PresupuestoArquitecto(
                cliente="C",
                obra="O",
                conceptos=[concepto, concepto],
                partidas=[],
            )
        with self.assertRaises(ValueError):
            PresupuestoArquitecto(
                cliente="C",
                obra="O",
                conceptos=[concepto],
                partidas=[{"concepto_id": "otro", "cantidad": 1}],
            ).calcular()


if __name__ == "__main__":
    unittest.main()
