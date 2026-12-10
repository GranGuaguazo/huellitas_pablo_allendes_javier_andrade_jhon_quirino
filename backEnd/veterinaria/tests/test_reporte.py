"""
Pruebas del reporte «ingresos por servicio» con repositorios falsos en memoria.

No usan Django ni Oracle. Se ejecutan con:
    python -m unittest veterinaria.tests.test_reporte -v
"""
import unittest
from datetime import date, datetime
from decimal import Decimal

from veterinaria.application.exceptions import RangoFechasInvalido
from veterinaria.application.use_cases.atenciones import CambiarEstadoAtencion, CrearAtencion
from veterinaria.application.use_cases.reportes import ReporteIngresosPorServicio
from veterinaria.tests.test_atenciones import (
    CONSULTA,
    MICHI,
    ROCKY,
    VACUNA,
    AtencionRepoFalso,
    MascotaRepoFalso,
    ServicioRepoFalso,
)


class TestReporteIngresos(unittest.TestCase):
    def setUp(self):
        self.repo = AtencionRepoFalso()
        self.crear = CrearAtencion(
            self.repo, MascotaRepoFalso([ROCKY, MICHI]), ServicioRepoFalso([CONSULTA, VACUNA])
        )
        self.cambiar = CambiarEstadoAtencion(self.repo)
        self.reporte = ReporteIngresosPorServicio(self.repo)

    def atencion(self, dia, detalles, estado="pagada", mascota_id=1):
        a = self.crear.ejecutar(mascota_id, datetime(2026, 11, dia, 10, 0), "Control", detalles)
        if estado in ("realizada", "pagada"):
            self.cambiar.ejecutar(a.id, "realizada")
        if estado == "pagada":
            self.cambiar.ejecutar(a.id, "pagada")
        if estado == "cancelada":
            self.cambiar.ejecutar(a.id, "cancelada")
        return a

    def test_suma_por_servicio_solo_pagadas_del_rango(self):
        # Consulta 15000 · Vacuna 12000
        self.atencion(3, [{"servicio_id": 1, "cantidad": 1}, {"servicio_id": 2, "cantidad": 2}])
        self.atencion(10, [{"servicio_id": 2, "cantidad": 1}], mascota_id=2)
        self.atencion(11, [{"servicio_id": 1, "cantidad": 1}], estado="realizada")  # no cobrada
        self.atencion(12, [{"servicio_id": 1, "cantidad": 1}], estado="cancelada")
        self.atencion(25, [{"servicio_id": 1, "cantidad": 3}])  # fuera del rango

        r = self.reporte.ejecutar(date(2026, 11, 1), date(2026, 11, 20))

        self.assertEqual(r.atenciones_pagadas, 2)
        self.assertEqual(r.total_ingresos, Decimal("51000"))
        vacuna, consulta = r.servicios  # mayor ingreso primero
        self.assertEqual(
            (vacuna.servicio_nombre, vacuna.cantidad, vacuna.atenciones, vacuna.ingresos),
            ("Vacuna antirrábica", 3, 2, Decimal("36000")),
        )
        self.assertEqual(
            (consulta.servicio_nombre, consulta.cantidad, consulta.atenciones, consulta.ingresos),
            ("Consulta general", 1, 1, Decimal("15000")),
        )

    def test_extremos_del_rango_incluidos(self):
        self.atencion(1, [{"servicio_id": 1, "cantidad": 1}])
        self.atencion(30, [{"servicio_id": 1, "cantidad": 1}], mascota_id=2)
        r = self.reporte.ejecutar(date(2026, 11, 1), date(2026, 11, 30))
        self.assertEqual(r.atenciones_pagadas, 2)

    def test_rango_sin_pagadas_entrega_reporte_vacio(self):
        r = self.reporte.ejecutar(date(2026, 1, 1), date(2026, 1, 31))
        self.assertEqual((r.atenciones_pagadas, r.total_ingresos, r.servicios), (0, Decimal("0"), []))

    def test_desde_posterior_a_hasta(self):
        with self.assertRaises(RangoFechasInvalido) as error:
            self.reporte.ejecutar(date(2026, 11, 30), date(2026, 11, 1))
        self.assertEqual(error.exception.campo, "hasta")


if __name__ == "__main__":
    unittest.main()
