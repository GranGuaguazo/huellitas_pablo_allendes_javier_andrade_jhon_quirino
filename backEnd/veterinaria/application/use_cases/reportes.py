"""
Caso de uso del reporte de la clínica: ingresos por servicio en un rango de fechas.

Ingreso = lo cobrado: solo cuentan las atenciones en estado 'pagada'. El
rango se aplica a la fecha de la atención (en hora de Chile), con ambos
extremos incluidos. Por cada servicio se suman las líneas del detalle:

    cantidad    = unidades aplicadas (suma de `cantidad`)
    atenciones  = en cuántas atenciones pagadas aparece
    ingresos    = suma de los subtotales (cantidad × precio_unitario)

Solo depende del puerto AtencionRepository: el cálculo se hace aquí, no en
Oracle ni en la vista.
"""
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from veterinaria.application.exceptions import RangoFechasInvalido
from veterinaria.domain.entities.atencion import PAGADA
from veterinaria.domain.ports.atencion_repository import AtencionRepository


@dataclass
class IngresoServicio:
    servicio_id: int
    servicio_nombre: str | None
    cantidad: int = 0
    atenciones: int = 0
    ingresos: Decimal = Decimal("0")


@dataclass
class ReporteIngresos:
    desde: date
    hasta: date
    atenciones_pagadas: int
    total_ingresos: Decimal
    servicios: list[IngresoServicio] = field(default_factory=list)


class ReporteIngresosPorServicio:
    def __init__(self, repo: AtencionRepository):
        self.repo = repo

    def ejecutar(self, desde: date, hasta: date) -> ReporteIngresos:
        if desde > hasta:
            raise RangoFechasInvalido(desde, hasta)

        pagadas = self.repo.listar(estado=PAGADA, desde=desde, hasta=hasta)

        por_servicio: dict[int, IngresoServicio] = {}
        for atencion in pagadas:
            for linea in atencion.detalles:
                fila = por_servicio.setdefault(
                    linea.servicio_id,
                    IngresoServicio(linea.servicio_id, linea.servicio_nombre),
                )
                fila.cantidad += linea.cantidad
                fila.atenciones += 1
                fila.ingresos += linea.subtotal

        # Mayor ingreso primero; a igual ingreso, por nombre
        servicios = sorted(
            por_servicio.values(), key=lambda f: (-f.ingresos, f.servicio_nombre or "")
        )
        return ReporteIngresos(
            desde=desde,
            hasta=hasta,
            atenciones_pagadas=len(pagadas),
            total_ingresos=sum((f.ingresos for f in servicios), Decimal("0")),
            servicios=servicios,
        )
