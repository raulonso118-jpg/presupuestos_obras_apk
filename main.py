"""Aplicacion Arquitecto para calcular, configurar y presentar presupuestos."""

import json
import os
from datetime import datetime

from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.textinput import TextInput

from presupuesto_architecto import Concepto, PresupuestoArquitecto


FONDO = (0.055, 0.075, 0.11, 1)
PANEL = (0.09, 0.14, 0.20, 1)
PANEL_SECUNDARIO = (0.12, 0.19, 0.25, 1)
ACENTO = (0.10, 0.62, 0.78, 1)
VERDE = (0.12, 0.64, 0.52, 1)
TEXTO = (0.94, 0.96, 0.98, 1)
TEXTO_SUAVE = (0.65, 0.73, 0.80, 1)


def boton(texto, accion, color=ACENTO, alto=dp(48)):
    widget = Button(
        text=texto,
        size_hint_y=None,
        height=alto,
        background_normal="",
        background_down="",
        background_color=(0, 0, 0, 0),
        color=TEXTO,
        font_size="15sp",
        bold=True,
    )
    _fondo_redondeado(widget, color, dp(14))
    widget.bind(on_release=accion)
    return widget


def _fondo_redondeado(widget, color, radio):
    with widget.canvas.before:
        widget._shape_color = Color(*color)
        widget._shape = RoundedRectangle(pos=widget.pos, size=widget.size, radius=[radio])
    widget.bind(
        pos=lambda obj, value: setattr(obj._shape, "pos", value),
        size=lambda obj, value: setattr(obj._shape, "size", value),
    )


def etiqueta(texto, alto=dp(34), tamano="15sp", color=TEXTO):
    widget = Label(
        text=texto,
        size_hint_y=None,
        height=alto,
        color=color,
        font_size=tamano,
        halign="left",
        valign="middle",
        text_size=(None, None),
    )
    widget.bind(width=lambda obj, width: setattr(obj, "text_size", (width, obj.height)))
    return widget


def panel(titulo=None, detalle=None, relleno=PANEL):
    widget = GridLayout(
        cols=1,
        spacing=dp(8),
        padding=(dp(16), dp(14)),
        size_hint_y=None,
    )
    widget.bind(minimum_height=widget.setter("height"))
    _fondo_redondeado(widget, relleno, dp(18))
    if titulo:
        widget.add_widget(etiqueta(titulo, dp(36), "17sp"))
    if detalle:
        widget.add_widget(etiqueta(detalle, dp(42), "13sp", TEXTO_SUAVE))
    return widget


def _entrada(texto, alto=dp(48), numerico=False, multiline=False):
    widget = TextInput(
        text=str(texto),
        multiline=multiline,
        size_hint_y=None,
        height=alto,
        padding=(dp(14), dp(12)),
        font_size="16sp",
        foreground_color=(0.08, 0.13, 0.18, 1),
        background_normal="",
        background_active="",
        background_color=(0, 0, 0, 0),
        cursor_color=ACENTO,
        selection_color=(0.1, 0.62, 0.78, 0.24),
    )
    _fondo_redondeado(widget, (0.94, 0.96, 0.97, 1), dp(12))
    if numerico:
        widget.input_filter = "float"
    return widget


def concepto_default(indice=1):
    return Concepto(
        id=f"concepto-{indice}",
        nombre=f"Concepto {indice}",
        unidad="m2",
        cantidad_base=1,
        materiales=[],
        mano_obra=[],
        equipo=[],
        gastos_extra=[],
        descripcion="",
    )


CATALOGO_INICIAL = [
    Concepto(
        id="muro-block",
        nombre="Muro de block",
        unidad="m2",
        cantidad_base=1,
        materiales=[
            {"nombre": "Block", "unidad": "pieza", "cantidad": 12.5, "precio_unitario": 15},
            {"nombre": "Cemento", "unidad": "saco", "cantidad": 0.22, "precio_unitario": 220},
            {"nombre": "Arena", "unidad": "m3", "cantidad": 0.025, "precio_unitario": 600},
        ],
        mano_obra=[
            {"nombre": "Albanil", "unidad": "jor", "cantidad": 0.15, "precio_unitario": 500},
            {"nombre": "Ayudante", "unidad": "jor", "cantidad": 0.15, "precio_unitario": 350},
        ],
        gastos_extra=[
            {"nombre": "Flete", "unidad": "global", "cantidad": 1, "precio_unitario": 100},
        ],
        descripcion="Levantar muro con block y acabados basicos.",
    ),
    Concepto(
        id="piso-firme",
        nombre="Piso firme",
        unidad="m2",
        cantidad_base=1,
        materiales=[
            {"nombre": "Concreto", "unidad": "m3", "cantidad": 0.08, "precio_unitario": 2500},
            {"nombre": "Acero", "unidad": "kg", "cantidad": 2, "precio_unitario": 27},
        ],
        mano_obra=[
            {"nombre": "Cuadrilla", "unidad": "jor", "cantidad": 0.12, "precio_unitario": 1200},
        ],
        gastos_extra=[],
        descripcion="Piso firme estructural sin acabado.",
    ),
]


class PresupuestosApp(App):
    title = "Presupuestos Arquitecto"

    def build(self):
        Window.clearcolor = FONDO
        Window.bind(on_keyboard=self._handle_keyboard)
        self.catalogo_path = os.path.join(self.user_data_dir, "catalogo_arquitecto.json")
        self.records_path = os.path.join(self.user_data_dir, "presupuestos_arquitecto.json")
        self.branding_path = os.path.join(self.user_data_dir, "membrete_arquitecto.json")
        self.catalogo = self._cargar_catalogo()
        self.records = self._load_json(self.records_path, [])
        self.branding = self._load_json(self.branding_path, {
            "empresa": "",
            "telefono": "",
            "email": "",
            "elaborado": "",
            "moneda": "MXN",
            "color": "#1F4E79",
            "notas": "La cotizacion tiene una vigencia de 15 dias.",
        })
        self.work_inputs = {}
        self.config_inputs = {}
        self.selected_concept_index = 0
        self.latest = None

        self.sm = ScreenManager()
        self.sm.add_widget(self._inicio_screen())
        self.sm.add_widget(self._config_screen())
        self.sm.add_widget(self._work_screen())
        self.sm.add_widget(self._quote_screen())
        self.sm.add_widget(self._history_screen())
        return self.sm

    def _handle_keyboard(self, _window, key, *_args):
        if key != 27:
            return False
        if self.sm.current == "inicio":
            return False
        if self.sm.current == "configuracion":
            self.sm.current = "inicio"
        elif self.sm.current in ("trabajo", "cotizacion", "historial"):
            self.sm.current = "inicio"
        return True

    def on_pause(self):
        return True

    def on_resume(self):
        return None

    @staticmethod
    def _load_json(path, default):
        try:
            with open(path, "r", encoding="utf-8") as archivo:
                return json.load(archivo)
        except (OSError, ValueError):
            return default

    @staticmethod
    def _save_json(path, value):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        temporal = path + ".tmp"
        with open(temporal, "w", encoding="utf-8") as archivo:
            json.dump(value, archivo, ensure_ascii=False, indent=2)
        os.replace(temporal, path)

    def _cargar_catalogo(self):
        datos = self._load_json(self.catalogo_path, None)
        if not isinstance(datos, list) or not datos:
            return [Concepto(**{
                "id": concepto.id,
                "nombre": concepto.nombre,
                "unidad": concepto.unidad,
                "cantidad_base": concepto.cantidad_base,
                "descripcion": concepto.descripcion,
                "materiales": [vars(recurso).copy() for recurso in concepto.materiales],
                "mano_obra": [vars(recurso).copy() for recurso in concepto.mano_obra],
                "equipo": [vars(recurso).copy() for recurso in concepto.equipo],
                "gastos_extra": [vars(recurso).copy() for recurso in concepto.gastos_extra],
            }) for concepto in CATALOGO_INICIAL]
        try:
            return [concepto if isinstance(concepto, Concepto) else Concepto(**concepto) for concepto in datos]
        except (TypeError, ValueError):
            return [concepto_default(1)]

    def _guardar_catalogo(self):
        datos = []
        for concepto in self.catalogo:
            datos.append({
                "id": concepto.id,
                "nombre": concepto.nombre,
                "unidad": concepto.unidad,
                "cantidad_base": concepto.cantidad_base,
                "descripcion": concepto.descripcion,
                "materiales": [vars(recurso).copy() for recurso in concepto.materiales],
                "mano_obra": [vars(recurso).copy() for recurso in concepto.mano_obra],
                "equipo": [vars(recurso).copy() for recurso in concepto.equipo],
                "gastos_extra": [vars(recurso).copy() for recurso in concepto.gastos_extra],
            })
        self._save_json(self.catalogo_path, datos)

    def _page(self, name):
        screen = Screen(name=name)
        scroll = ScrollView(do_scroll_x=False)
        layout = GridLayout(cols=1, spacing=dp(14), padding=(dp(18), dp(20)), size_hint_y=None)
        layout.bind(minimum_height=layout.setter("height"))
        scroll.add_widget(layout)
        screen.add_widget(scroll)
        screen.content = layout
        return screen

    def _inicio_screen(self):
        screen = self._page("inicio")
        layout = screen.content
        layout.add_widget(etiqueta("PRESUPUESTOS DE OBRA", dp(36), "13sp", ACENTO))
        layout.add_widget(etiqueta("Cotiza con claridad.\nConstruye con confianza.", dp(106), "27sp"))

        hero = panel(
            "Tu espacio de trabajo",
            "Tus conceptos, precios y presupuestos se guardan en este dispositivo.",
            PANEL_SECUNDARIO,
        )
        hero.add_widget(boton("＋   CREAR PRESUPUESTO", self.open_work, color=VERDE, alto=dp(56)))
        layout.add_widget(hero)

        layout.add_widget(etiqueta("HERRAMIENTAS", dp(34), "13sp", TEXTO_SUAVE))
        layout.add_widget(boton("Tabuladores y membrete", self.open_config, color=PANEL, alto=dp(54)))
        layout.add_widget(boton("Presupuestos guardados", self.show_history, color=PANEL, alto=dp(54)))
        layout.add_widget(etiqueta(
            "Calculo local · Editable para tu zona y especialidad",
            dp(52), "13sp", TEXTO_SUAVE,
        ))
        return screen

    def _config_screen(self):
        screen = self._page("configuracion")
        self.config_layout = screen.content
        self.render_config()
        return screen

    def open_config(self, *_):
        self.render_config()
        self.sm.current = "configuracion"

    def _campo(self, layout, titulo, clave, default="", numerico=False, multiline=False):
        layout.add_widget(etiqueta(titulo, dp(26), "13sp", TEXTO_SUAVE))
        entrada = _entrada(default, dp(104 if multiline else 48), numerico, multiline)
        self.config_inputs[clave] = entrada
        layout.add_widget(entrada)

    def render_config(self):
        layout = self.config_layout
        layout.clear_widgets()
        self.config_inputs = {}
        layout.add_widget(etiqueta("CONFIGURACION", dp(42), "22sp"))
        layout.add_widget(etiqueta("Personaliza tus datos y precios base.", dp(30), "14sp", TEXTO_SUAVE))

        marca = panel("Tu membrete", "Estos datos aparecen en tus cotizaciones.")
        self._campo(marca, "Nombre de empresa", "empresa", self.branding.get("empresa", ""))
        self._campo(marca, "Telefono", "telefono", self.branding.get("telefono", ""))
        self._campo(marca, "Correo", "email", self.branding.get("email", ""))
        self._campo(marca, "Elaborado por", "elaborado", self.branding.get("elaborado", ""))
        self._campo(marca, "Moneda", "moneda", self.branding.get("moneda", "MXN"))
        self._campo(marca, "Color del membrete (hex)", "color", self.branding.get("color", "#1F4E79"))
        self._campo(
            marca,
            "Notas y condiciones",
            "notas",
            self.branding.get("notas", "La cotizacion tiene una vigencia de 15 dias."),
            multiline=True,
        )
        marca.add_widget(boton("GUARDAR MEMBRETE", self.save_branding, color=VERDE))
        layout.add_widget(marca)

        catalogo = panel(
            "Tus conceptos",
            "Selecciona un tabulador o crea uno propio.",
        )
        for indice, concepto in enumerate(self.catalogo):
            catalogo.add_widget(boton(
                f"{indice + 1}. {concepto.nombre}  |  {concepto.unidad}",
                lambda *_args, i=indice: self.edit_concept(i),
                color=PANEL_SECUNDARIO,
            ))
        catalogo.add_widget(boton("＋   NUEVO CONCEPTO", self.new_concept))
        layout.add_widget(catalogo)

        if self.catalogo:
            indice = min(self.selected_concept_index, len(self.catalogo) - 1)
            self.selected_concept_index = indice
            concepto = self.catalogo[indice]
            editor = panel(f"Editar · {concepto.nombre}", "Define la unidad y el rendimiento de referencia.")
            self._campo(editor, "Identificador", "concepto_id", concepto.id)
            self._campo(editor, "Nombre del concepto", "concepto_nombre", concepto.nombre)
            self._campo(editor, "Unidad", "concepto_unidad", concepto.unidad)
            self._campo(editor, "Cantidad base", "concepto_base", concepto.cantidad_base, numerico=True)
            self._campo(editor, "Descripcion", "concepto_descripcion", concepto.descripcion)
            self._campo(
                editor,
                "Materiales\nnombre | unidad | cantidad | precio",
                "materiales",
                self._recursos_texto(concepto.materiales),
                multiline=True,
            )
            self._campo(
                editor,
                "Mano de obra\nnombre | unidad | cantidad | precio",
                "mano_obra",
                self._recursos_texto(concepto.mano_obra),
                multiline=True,
            )
            self._campo(
                editor,
                "Equipo\nnombre | unidad | cantidad | precio",
                "equipo",
                self._recursos_texto(concepto.equipo),
                multiline=True,
            )
            self._campo(
                editor,
                "Gastos extra\nnombre | unidad | cantidad | precio",
                "gastos_extra",
                self._recursos_texto(concepto.gastos_extra),
                multiline=True,
            )
            editor.add_widget(boton("GUARDAR CAMBIOS", self.save_concept, color=VERDE))
            if len(self.catalogo) > 1:
                editor.add_widget(boton("ELIMINAR CONCEPTO", self.delete_concept, color=(0.58, 0.16, 0.16, 1)))
            layout.add_widget(editor)

        layout.add_widget(boton("VOLVER", lambda *_: setattr(self.sm, "current", "inicio"), color=PANEL_SECUNDARIO))

    def edit_concept(self, indice):
        self.selected_concept_index = indice
        self.render_config()

    def new_concept(self, *_):
        self.catalogo.append(concepto_default(len(self.catalogo) + 1))
        self.selected_concept_index = len(self.catalogo) - 1
        self._guardar_catalogo()
        self.render_config()

    @staticmethod
    def _recursos_texto(recursos):
        return "\n".join(
            f"{recurso.nombre}|{recurso.unidad}|{recurso.cantidad:g}|{recurso.precio_unitario:g}"
            for recurso in recursos
        )

    def _parsear_recursos(self, clave):
        resultado = []
        for linea in self.config_inputs[clave].text.splitlines():
            linea = linea.strip()
            if not linea:
                continue
            partes = [parte.strip() for parte in linea.split("|")]
            if len(partes) != 4:
                raise ValueError(f"Cada linea de {clave.replace('_', ' ')} debe tener 4 campos.")
            resultado.append({
                "nombre": partes[0],
                "unidad": partes[1],
                "cantidad": float(partes[2]),
                "precio_unitario": float(partes[3]),
            })
        return resultado

    def save_branding(self, *_):
        try:
            self.branding = {
                clave: entrada.text.strip()
                for clave, entrada in self.config_inputs.items()
                if clave in ("empresa", "telefono", "email", "elaborado", "moneda", "color", "notas")
            }
            self._save_json(self.branding_path, self.branding)
            self._show_message("Membrete guardado.")
        except Exception as exc:
            self._show_message(str(exc))

    def save_concept(self, *_):
        try:
            concepto = Concepto(
                id=self.config_inputs["concepto_id"].text,
                nombre=self.config_inputs["concepto_nombre"].text,
                unidad=self.config_inputs["concepto_unidad"].text,
                cantidad_base=self.config_inputs["concepto_base"].text,
                descripcion=self.config_inputs["concepto_descripcion"].text,
                materiales=self._parsear_recursos("materiales"),
                mano_obra=self._parsear_recursos("mano_obra"),
                equipo=self._parsear_recursos("equipo"),
                gastos_extra=self._parsear_recursos("gastos_extra"),
            )
            ids = [item.id for item in self.catalogo]
            ids[self.selected_concept_index] = concepto.id
            if len(ids) != len(set(ids)):
                raise ValueError("Los identificadores de concepto no pueden repetirse.")
            self.catalogo[self.selected_concept_index] = concepto
            self._guardar_catalogo()
            self.render_config()
            self._show_message("Concepto y tabulador guardados.")
        except (TypeError, ValueError) as exc:
            self._show_message(str(exc))

    def delete_concept(self, *_):
        if len(self.catalogo) <= 1:
            self._show_message("Debe quedar al menos un concepto.")
            return
        del self.catalogo[self.selected_concept_index]
        self.selected_concept_index = max(0, self.selected_concept_index - 1)
        self._guardar_catalogo()
        self.render_config()

    def _work_screen(self):
        screen = self._page("trabajo")
        self.work_layout = screen.content
        return screen

    def open_work(self, *_):
        layout = self.work_layout
        layout.clear_widgets()
        self.work_inputs = {}
        layout.add_widget(etiqueta("NUEVA COTIZACION", dp(42), "22sp"))
        layout.add_widget(etiqueta("Completa los datos y agrega las cantidades.", dp(28), "14sp", TEXTO_SUAVE))

        campos = [
            ("cliente", "Cliente", ""),
            ("obra", "Nombre de la obra", ""),
            ("ubicacion", "Ubicacion", ""),
            ("folio", "Folio", datetime.now().strftime("%Y%m%d-001")),
            ("elaborado", "Elaborado por", self.branding.get("elaborado", "")),
        ]
        datos_cliente = panel("Datos del proyecto", "Identifica al cliente y el lugar de la obra.")
        for clave, titulo, valor in campos:
            datos_cliente.add_widget(etiqueta(titulo, dp(26), "13sp", TEXTO_SUAVE))
            entrada = _entrada(valor)
            self.work_inputs[clave] = entrada
            datos_cliente.add_widget(entrada)
        layout.add_widget(datos_cliente)

        layout.add_widget(etiqueta("CONCEPTOS Y CANTIDADES", dp(36), "14sp", ACENTO))
        layout.add_widget(etiqueta("Escribe la cantidad para cada partida que necesitas.", dp(28), "13sp", TEXTO_SUAVE))
        for concepto in self.catalogo:
            partida = panel(concepto.nombre, concepto.descripcion or f"Unidad de cobro: {concepto.unidad}")
            partida.add_widget(etiqueta(f"Cantidad ({concepto.unidad})", dp(25), "13sp", TEXTO_SUAVE))
            entrada = _entrada("0", numerico=True)
            self.work_inputs[f"cantidad:{concepto.id}"] = entrada
            partida.add_widget(entrada)
            layout.add_widget(partida)

        calculo = panel("Impuestos y utilidad", "Se aplican al subtotal de todas las partidas.")
        for clave, titulo, valor in [
            ("utilidad_porcentaje", "Utilidad (%)", "15"),
            ("iva_porcentaje", "IVA (%)", "16"),
        ]:
            calculo.add_widget(etiqueta(titulo, dp(26), "13sp", TEXTO_SUAVE))
            self.work_inputs[clave] = _entrada(valor, numerico=True)
            calculo.add_widget(self.work_inputs[clave])
        layout.add_widget(calculo)

        layout.add_widget(boton("REVISAR COTIZACION", self.calculate, color=VERDE, alto=dp(56)))
        layout.add_widget(boton("EDITAR TABULADORES", self.open_config, color=PANEL_SECUNDARIO))
        layout.add_widget(boton("VOLVER", lambda *_: setattr(self.sm, "current", "inicio"), color=PANEL_SECUNDARIO))
        self.sm.current = "trabajo"

    def calculate(self, *_):
        try:
            partidas = []
            for concepto in self.catalogo:
                cantidad = float(self.work_inputs[f"cantidad:{concepto.id}"].text or 0)
                if cantidad > 0:
                    partidas.append({"concepto_id": concepto.id, "cantidad": cantidad})
            presupuesto = PresupuestoArquitecto(
                cliente=self.work_inputs["cliente"].text,
                obra=self.work_inputs["obra"].text,
                ubicacion=self.work_inputs["ubicacion"].text,
                elaborado=self.work_inputs["elaborado"].text,
                folio=self.work_inputs["folio"].text,
                moneda=self.branding.get("moneda", "MXN"),
                empresa=self.branding.get("empresa", ""),
                telefono=self.branding.get("telefono", ""),
                email=self.branding.get("email", ""),
                color=self.branding.get("color", "#1F4E79"),
                notas=self.branding.get("notas", ""),
                utilidad_porcentaje=float(self.work_inputs["utilidad_porcentaje"].text),
                iva_porcentaje=float(self.work_inputs["iva_porcentaje"].text),
                conceptos=self.catalogo,
                partidas=partidas,
            )
            if not partidas:
                raise ValueError("Agrega al menos una partida con cantidad mayor a cero.")
            resultado = presupuesto.calcular()
            self.latest = {
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "presupuesto": presupuesto.to_dict(),
                "resultado": resultado,
            }
            self.render_quote()
            self.sm.current = "cotizacion"
        except (KeyError, TypeError, ValueError) as exc:
            self._show_message(str(exc))

    def _quote_screen(self):
        screen = self._page("cotizacion")
        self.quote_layout = screen.content
        return screen

    def render_quote(self):
        layout = self.quote_layout
        layout.clear_widgets()
        r = self.latest["resultado"]
        layout.add_widget(etiqueta("VISTA PREVIA", dp(34), "13sp", ACENTO))
        cabecera = panel(r["empresa"] or "PRESUPUESTO DE OBRA", f"Folio {r['folio'] or 'sin folio'}")
        cabecera.add_widget(etiqueta(f"Cliente  ·  {r['cliente']}", dp(30), "14sp"))
        cabecera.add_widget(etiqueta(f"Obra  ·  {r['obra']}", dp(30), "14sp"))
        cabecera.add_widget(etiqueta(f"Ubicacion  ·  {r['ubicacion'] or 'No indicada'}", dp(30), "14sp"))
        cabecera.add_widget(etiqueta(
            f"Elaborado por  ·  {r['elaborado'] or 'No indicado'}",
            dp(30),
            "14sp",
            TEXTO_SUAVE,
        ))
        if r["telefono"] or r["email"]:
            cabecera.add_widget(etiqueta(
                "  ·  ".join(valor for valor in (r["telefono"], r["email"]) if valor),
                dp(30),
                "13sp",
                TEXTO_SUAVE,
            ))
        layout.add_widget(cabecera)

        for indice, partida in enumerate(r["partidas"], 1):
            detalle = panel(f"{indice:02d}  {partida['partida']}", f"{partida['cantidad']:g} {partida['unidad']}")
            detalle.add_widget(etiqueta(
                f"Materiales  {self._money(partida['materiales'])}",
                dp(27),
                "13sp",
                TEXTO_SUAVE,
            ))
            detalle.add_widget(etiqueta(
                f"Mano de obra  {self._money(partida['mano_obra'])}",
                dp(27),
                "13sp",
                TEXTO_SUAVE,
            ))
            detalle.add_widget(etiqueta(
                f"Equipo y extras  {self._money(partida['equipo'] + partida['gastos_extra'])}",
                dp(27),
                "13sp",
                TEXTO_SUAVE,
            ))
            detalle.add_widget(etiqueta(
                f"Importe  {self._money(partida['costo_total'])}",
                dp(32),
                "15sp",
                (0.36, 0.88, 0.73, 1),
            ))
            layout.add_widget(detalle)

        resumen = panel("Resumen", "Importes calculados automáticamente.")
        for nombre, importe in [
            ("Subtotal", r["subtotal"]),
            (f"Utilidad · {r['utilidad_porcentaje']:g}%", r["utilidad"]),
            ("Base gravable", r["base_iva"]),
            (f"IVA · {r['iva_porcentaje']:g}%", r["iva"]),
        ]:
            resumen.add_widget(etiqueta(f"{nombre}   {self._money(importe)}", dp(32), "14sp"))
        resumen.add_widget(etiqueta(f"TOTAL   {self._money(r['total'])}", dp(52), "21sp", (0.36, 0.88, 0.73, 1)))
        layout.add_widget(resumen)
        if r["notas"]:
            layout.add_widget(etiqueta(r["notas"], dp(60), "13sp", TEXTO_SUAVE))
        layout.add_widget(boton("GUARDAR PRESUPUESTO", self.save_budget, color=VERDE, alto=dp(56)))
        layout.add_widget(boton("EDITAR PARTIDAS", lambda *_: self.open_work(), color=PANEL_SECUNDARIO))
        layout.add_widget(boton("INICIO", lambda *_: setattr(self.sm, "current", "inicio"), color=PANEL_SECUNDARIO))

    def _money(self, amount):
        moneda = self.latest["resultado"].get("moneda", "MXN") if self.latest else "MXN"
        return f"${amount:,.2f} {moneda}"

    def save_budget(self, *_):
        if not self.latest:
            return
        self.records.insert(0, self.latest)
        self.records = self.records[:100]
        self._save_json(self.records_path, self.records)
        self._show_message("Presupuesto guardado en este dispositivo.")

    def _history_screen(self):
        screen = self._page("historial")
        self.history_layout = screen.content
        return screen

    def show_history(self, *_):
        layout = self.history_layout
        layout.clear_widgets()
        layout.add_widget(etiqueta("TUS PRESUPUESTOS", dp(42), "22sp"))
        layout.add_widget(etiqueta("Guardados localmente en este dispositivo.", dp(30), "14sp", TEXTO_SUAVE))
        if not self.records:
            vacio = panel("Aun no hay presupuestos", "Crea una cotizacion para verla aqui.")
            layout.add_widget(vacio)
        for registro in self.records:
            r = registro["resultado"]
            ficha = panel(r["obra"], f"{r['cliente']}  ·  {registro['fecha']}")
            ficha.add_widget(etiqueta(
                f"${r['total']:,.2f} {r['moneda']}",
                dp(36),
                "18sp",
                (0.36, 0.88, 0.73, 1),
            ))
            layout.add_widget(ficha)
        layout.add_widget(boton("VOLVER", lambda *_: setattr(self.sm, "current", "inicio"), color=PANEL_SECUNDARIO))
        self.sm.current = "historial"

    def _show_message(self, mensaje):
        from kivy.uix.popup import Popup

        contenido = GridLayout(cols=1, padding=dp(12), spacing=dp(8))
        contenido.add_widget(Label(
            text=str(mensaje),
            color=(0.08, 0.1, 0.14, 1),
            halign="center",
            valign="middle",
            text_size=(dp(300), None),
        ))
        ventana = Popup(
            title="Presupuestos Arquitecto",
            content=contenido,
            size_hint=(0.85, None),
            height=dp(210),
        )
        contenido.add_widget(boton("Entendido", lambda *_: ventana.dismiss(), alto=dp(42)))
        ventana.open()


if __name__ == "__main__":
    PresupuestosApp().run()
