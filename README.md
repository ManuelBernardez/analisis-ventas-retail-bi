# Tablero de ventas para una cadena de artículos para bebés

> Proyecto de práctica con datos **ficticios** de "Pequeños Pasos", una cadena inventada de artículos para bebés con 7 tiendas y un canal online. No son datos de ninguna empresa real.

**Herramientas:** Python (pandas), SQL (DuckDB), Power BI y Git.

## Problema

El gerente comercial necesita seguir las ventas de todos los locales y del online, y entender cuatro cosas: por qué Unicenter no llegó al objetivo en octubre, si valió la pena la promoción de 6 cuotas sin interés, cuánto crecieron de verdad con inflación y un local nuevo, y cómo viene el online contra las tiendas. Hoy el reporte se arma a mano todos los meses: quiere que se actualice solo y enterarse el mismo día de un quiebre de stock.

Pedido completo, requerimientos e indicadores por pregunta: [docs/pedido_gerente.md](docs/pedido_gerente.md). Definición de los KPIs: [docs/kpis.md](docs/kpis.md).

## Datos

Unas 162.000 líneas de venta de enero 2025 a noviembre 2026, tal como salen del sistema, más maestros de productos, locales, promociones, objetivos mensuales y stock diario. Los originales están en `datos/` (separador `;`, UTF-8) y no se modifican.

El archivo de ventas trae errores de carga, que se midieron antes de limpiar ([diagnóstico](notebooks/02_diagnostico_calidad.ipynb)):

| Problema | Filas |
|----------|------:|
| Filas duplicadas | 1.305 |
| Local escrito de 22 formas distintas para 8 locales | 4.162 |
| Fechas en `dd/mm/aaaa` en lugar de `aaaa-mm-dd` | 9.557 |
| Importes con coma decimal | 3.984 |
| Filas sin local | 505 |
| Producto inexistente en el maestro (`P999`) | 60 |
| Cantidades atípicas (100 unidades) | 2 |

## Proceso

1. **Diagnóstico** ([notebook](notebooks/02_diagnostico_calidad.ipynb)). SQL sobre el archivo crudo, leído todo como texto, para medir cada problema sin que la herramienta lo corrija sola.
2. **Decisiones** ([registro](docs/decisiones.md)). Qué hacer con cada problema, por qué y a cuántas filas afecta. Por ejemplo, las filas sin local se recuperan desde otras líneas del mismo ticket cuando es posible, en lugar de descartarlas todas.
3. **Limpieza** ([script](scripts/limpiar.py)). Aplica las decisiones y genera las ventas limpias, las filas descartadas con su motivo y un [reporte de calidad](datos_limpios/reporte_calidad.txt).
4. **Análisis** ([notebook](notebooks/01_preguntas_gerente.ipynb)). Hipótesis por pregunta, contrastadas con SQL: primero se valida, después se compara, se descompone y recién al final se concluye.
5. **Power BI.** Modelo estrella, medidas DAX y tablero. _En curso._

## Estado

- [x] Diagnóstico de calidad del archivo de ventas
- [x] Limpieza automatizada en Python, con reporte de calidad
- [x] Pregunta 1: caída de Unicenter en octubre
- [x] Pregunta 2: promoción de 6 cuotas sin interés
- [x] Pregunta 3: crecimiento real
- [x] Pregunta 4: online contra tiendas
- [ ] Modelo estrella y tablero en Power BI
- [ ] Alerta de quiebre de stock
- [ ] Informe para el gerente

## Hallazgos

**Unicenter quedó 14% debajo del objetivo de octubre por un quiebre de stock de sus dos cochecitos más vendidos.** Estuvieron en cero del 8 al 18 de octubre, y los clientes no se llevaron otros modelos: se perdieron entre $11 M y $16 M en ventas. No fue un problema de datos ni un objetivo exagerado, porque los demás locales cumplieron.

**La promoción de 6 cuotas sin interés en cochecitos perdió unos $16 M.** En julio se vendieron casi los mismos cochecitos que en un julio normal. Lo que cambió fue la forma de pago: 7 de cada 10 se pagaron en 6 cuotas, casi siempre clientes que iban a comprar igual. La financiación costó $21 M, y el margen de las pocas ventas extra no llegó a $5,3 M.

**Las ventas crecieron 48% en pesos, pero solo 13% en volumen, y las tiendas de siempre apenas 2%.** Unos 31 puntos del crecimiento son suba de precios. Del crecimiento real, el 55% lo aporta el local nuevo de Haedo y el 31% el online.

**El online ya es el 17% de las ventas y crece más del doble que las tiendas en volumen** (27% contra 11%). En Hot Sale y CyberMonday vende casi el triple sin quitarles ventas a las tiendas. Pero en los dos últimos eventos se quedó sin butacas justo en los días pico.

## Automatización

El script de limpieza lee todos los `datos/ventas_*.csv` que encuentre, así que un mes nuevo se procesa dejando el archivo en la carpeta, sin cambiar código. Se probó con diciembre de 2026.

Si encuentra algo que no sabe tratar, como un formato de fecha nuevo, se detiene con un error y no genera archivos a medias. Lo que conviene revisar sin frenar la carga, como cantidades inusuales o nombres de local nuevos, queda en el reporte.

Después de la limpieza corre una alerta de quiebre de stock (`scripts/alerta_stock.py`). Lista los productos en cero en cada local y deja un mensaje listo para mandar por mail o Teams. `scripts/actualizar.bat` encadena los dos pasos y deja un registro de cada corrida, y se puede programar con el Programador de tareas de Windows. El detalle está en [docs/automatizacion.md](docs/automatizacion.md).

## Cómo correrlo

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/limpiar.py
```

Genera `datos_limpios/ventas_limpias.csv`, `filas_descartadas.csv` y `reporte_calidad.txt`. Después, los notebooks se pueden correr desde VS Code o Jupyter.

## Estructura

```
datos/           originales (no se modifican)
datos_limpios/   generado por el script de limpieza (solo se publica el reporte de calidad)
notebooks/       diagnóstico de calidad y análisis
scripts/         procesos repetibles: limpieza
docs/            pedido del gerente, KPIs, diccionario de datos y registro de decisiones
```

Las carpetas se suman a medida que avanza el proyecto: `powerbi/` (archivo .pbix) e `informe/` (informe de una página y capturas).
