"""Logica de presupuestos para la version Arquitecto."""

from copy import deepcopy
from dataclasses import asdict, dataclass, field
from math import isfinite
from typing import Iterable, Mapping


def _numero(valor, nombre, minimo=0.0, maximo=None):
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"{nombre} debe ser numerico.")
    if not isfinite(numero):
        raise ValueError(f"{nombre} no debe ser infinito ni NaN.")
    if numero < minimo:
        raise ValueError(f"{nombre} debe ser mayor o igual a {minimo:g}.")
    if maximo is not None and numero > maximo:
        raise ValueError(f"{nombre} debe estar entre {minimo:g} y {maximo:g}.")
    return numero


def _texto(valor, nombre, requerido=False):
    texto = str(valor or "").strip()
    if requerido and not texto:
        raise ValueError(f"{nombre} es obligatorio.")
    return texto


@dataclass
class Recurso:
    nombre: str
    unidad: str = "unidad"
    cantidad: float = 0.0
    precio_unitario: float = 0.0

    def __post_init__(self):
        self.nombre = _texto(self.nombre, "El nombre del recurso", True)
        self.unidad = _texto(self.unidad, "La unidad del recurso", True)
        self.cantidad = _numero(self.cantidad, "La cantidad del recurso")
        self.precio_unitario = _numero(self.precio_unitario, "El precio unitario del recurso")

    @property
    def importe(self):
        return round(self.cantidad * self.precio_unitario, 2)


@dataclass
class Concepto:
    id: str
    nombre: str
    unidad: str
    cantidad_base: float = 1.0
    materiales: list = field(default_factory=list)
    mano_obra: list = field(default_factory=list)
    equipo: list = field(default_factory=list)
    gastos_extra: list = field(default_factory=list)
    descripcion: str = ""

    def __post_init__(self):
        self.id = _texto(self.id, "El identificador del concepto", True)
        self.nombre = _texto(self.nombre, "El nombre del concepto", True)
        self.unidad = _texto(self.unidad, "La unidad del concepto", True)
        self.cantidad_base = _numero(self.cantidad_base, "La cantidad base", 0.0001)
        self.descripcion = _texto(self.descripcion, "La descripcion")
        self.materiales = _recursos(self.materiales)
        self.mano_obra = _recursos(self.mano_obra)
        self.equipo = _recursos(self.equipo)
        self.gastos_extra = _recursos(self.gastos_extra)

    def calcular(self, cantidad):
        cantidad = _numero(cantidad, "La cantidad del concepto", 0.0)
        recursos = self.materiales + self.mano_obra + self.equipo + self.gastos_extra
        costo_unitario = sum(recurso.importe for recurso in recursos)
        costo_total = round(costo_unitario * cantidad / self.cantidad_base, 2)
        return {
            "concepto_id": self.id,
            "concepto": self.nombre,
            "unidad": self.unidad,
            "cantidad": round(cantidad, 6),
            "cantidad_base": round(self.cantidad_base, 6),
            "costo_unitario": round(costo_unitario, 2),
            "costo_total": costo_total,
            "materiales": round(sum(r.importe for r in self.materiales), 2),
            "mano_obra": round(sum(r.importe for r in self.mano_obra), 2),
            "equipo": round(sum(r.importe for r in self.equipo), 2),
            "gastos_extra": round(sum(r.importe for r in self.gastos_extra), 2),
        }


def _recursos(valores):
    recursos = []
    for valor in valores or []:
        if isinstance(valor, Recurso):
            recursos.append(valor)
        elif isinstance(valor, Mapping):
            recursos.append(Recurso(**valor))
        else:
            raise ValueError("Cada recurso debe ser un objeto con nombre, unidad, cantidad y precio.")
    return recursos


@dataclass
class PresupuestoArquitecto:
    cliente: str
    obra: str
    ubicacion: str = ""
    elaborado: str = ""
    folio: str = ""
    moneda: str = "MXN"
    empresa: str = ""
    telefono: str = ""
    email: str = ""
    color: str = "#1F4E79"
    notas: str = ""
    utilidad_porcentaje: float = 15.0
    iva_porcentaje: float = 16.0
    conceptos: list = field(default_factory=list)
    partidas: list = field(default_factory=list)

    def __post_init__(self):
        self.cliente = _texto(self.cliente, "El cliente", True)
        self.obra = _texto(self.obra, "El nombre de la obra", True)
        self.ubicacion = _texto(self.ubicacion, "La ubicacion")
        self.elaborado = _texto(self.elaborado, "El nombre de quien elaboro")
        self.folio = _texto(self.folio, "El folio")
        self.moneda = _texto(self.moneda, "La moneda", True).upper()
        self.empresa = _texto(self.empresa, "El nombre de la empresa")
        self.telefono = _texto(self.telefono, "El telefono")
        self.email = _texto(self.email, "El email")
        self.color = _texto(self.color, "El color")
        self.notas = _texto(self.notas, "Las notas")
        self.utilidad_porcentaje = _numero(
            self.utilidad_porcentaje, "El porcentaje de utilidad", 0.0, 100.0
        )
        self.iva_porcentaje = _numero(
            self.iva_porcentaje, "El porcentaje de IVA", 0.0, 100.0
        )
        self.conceptos = [c if isinstance(c, Concepto) else Concepto(**c) for c in self.conceptos]
        self.partidas = [p if isinstance(p, dict) else dict(p) for p in self.partidas]
        self._validar_indices()

    def _validar_indices(self):
        ids = [concepto.id for concepto in self.conceptos]
        if len(ids) != len(set(ids)):
            raise ValueError("Los conceptos no pueden tener identificadores repetidos.")

    def calcular(self):
        por_id = {concepto.id: concepto for concepto in self.conceptos}
        partidas = []
        for partida in self.partidas:
            if not isinstance(partida, Mapping):
                raise ValueError("Cada partida debe ser un objeto.")
            concepto_id = _texto(partida.get("concepto_id"), "El concepto de la partida", True)
            if concepto_id not in por_id:
                raise ValueError(f"Concepto desconocido: {concepto_id}")
            cantidad = partida.get("cantidad", 0)
            calculada = por_id[concepto_id].calcular(cantidad)
            calculada["partida"] = _texto(partida.get("nombre") or por_id[concepto_id].nombre, "La partida")
            partidas.append(calculada)

        subtotal = round(sum(partida["costo_total"] for partida in partidas), 2)
        utilidad = round(subtotal * self.utilidad_porcentaje / 100.0, 2)
        base_iva = round(subtotal + utilidad, 2)
        iva = round(base_iva * self.iva_porcentaje / 100.0, 2)
        total = round(base_iva + iva, 2)
        return {
            "cliente": self.cliente,
            "obra": self.obra,
            "ubicacion": self.ubicacion,
            "elaborado": self.elaborado,
            "folio": self.folio,
            "moneda": self.moneda,
            "empresa": self.empresa,
            "telefono": self.telefono,
            "email": self.email,
            "color": self.color,
            "notas": self.notas,
            "utilidad_porcentaje": self.utilidad_porcentaje,
            "iva_porcentaje": self.iva_porcentaje,
            "partidas": partidas,
            "subtotal": subtotal,
            "utilidad": utilidad,
            "base_iva": base_iva,
            "iva": iva,
            "total": total,
        }

    def to_dict(self):
        return {
            "cliente": self.cliente,
            "obra": self.obra,
            "ubicacion": self.ubicacion,
            "elaborado": self.elaborado,
            "folio": self.folio,
            "moneda": self.moneda,
            "empresa": self.empresa,
            "telefono": self.telefono,
            "email": self.email,
            "color": self.color,
            "notas": self.notas,
            "utilidad_porcentaje": self.utilidad_porcentaje,
            "iva_porcentaje": self.iva_porcentaje,
            "conceptos": [
                {
                    **asdict(concepto),
                    "materiales": [asdict(r) for r in concepto.materiales],
                    "mano_obra": [asdict(r) for r in concepto.mano_obra],
                    "equipo": [asdict(r) for r in concepto.equipo],
                    "gastos_extra": [asdict(r) for r in concepto.gastos_extra],
                }
                for concepto in self.conceptos
            ],
            "partidas": deepcopy(self.partidas),
        }


def crear_desde_dict(datos):
    return PresupuestoArquitecto(**deepcopy(datos))
