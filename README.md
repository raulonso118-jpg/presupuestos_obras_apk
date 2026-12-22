# Presupuestos de Obra

Prototipo Android/Kivy con dos modalidades:

- **Maestro:** cantidades orientativas, mano de obra, costo de peones y ganancia neta.
- **Arquitecto Pro:** lo anterior, más cliente/obra, utilidad e IVA desglosados.

El cálculo es local y funciona sin conexión. Los presupuestos se guardan en el dispositivo. Las sugerencias de pago al peón y cobro por m² cuentan los valores más usados en esa instalación; no son predicciones de una IA entrenada. Las fórmulas de materiales son las del prototipo y deben validarse para cada sistema constructivo y precios locales.

## Probar

```sh
python -m unittest discover -s tests -v
buildozer android debug
```

El workflow de GitHub Actions compila un APK de depuración al subir cambios a una rama `feature/**` o al ejecutarlo manualmente. El APK de depuración no es una versión firmada para distribución.

La integración de licencias y Mercado Pago requiere desplegar el backend de `servidor/` y configurar credenciales; no forma parte del flujo sin conexión de este prototipo.

## Modelo Arquitecto

La versión Arquitecto trabaja con partidas independientes en lugar de un cálculo fijo de barda.

- Un **concepto** contiene materiales, mano de obra, equipo y gastos extra.
- Una **partida** selecciona un concepto y agrega la cantidad ejecutada.
- Cada recurso conserva unidad, cantidad por unidad base y precio unitario.
- El presupuesto calcula subtotal, utilidad, base gravable, IVA y total.
- Los conceptos y presupuestos pueden serializarse como JSON para plantillas y almacenamiento.

Ejecutar las pruebas del dominio:

```sh
python -m unittest discover -s tests -v
```

## Flujo Arquitecto

La aplicacion Android puede iniciar directamente en el flujo Arquitecto:

1. Configurar el membrete y los datos de la empresa.
2. Crear o editar conceptos reutilizables.
3. Registrar materiales, mano de obra, equipo y gastos extra por concepto.
4. Agregar cantidades a las partidas del presupuesto.
5. Revisar la cotizacion con subtotal, utilidad, IVA y total.
6. Guardar hasta 100 presupuestos en el dispositivo.

El catalogo y el membrete se almacenan localmente en el directorio de datos de la app.

La interfaz móvil usa paneles redondeados, una jerarquía visual más clara y el icono simplificado con las iniciales PO y un símbolo de suma.
