# Análisis de ventas y tablero en Power BI para una cadena de artículos para bebés

> Proyecto de práctica con datos **ficticios** de "Pequeños Pasos", una cadena inventada de artículos para bebés con 7 tiendas y un canal online. No son datos de ninguna empresa real.

**Python (pandas)** · **SQL (DuckDB)** · **Power BI (DAX, Power Query)** · **Git**

![Tablero de ventas en Power BI](docs/img/tablero_resumen.png)

El recorrido completo, desde un archivo de ventas con errores de carga hasta un tablero que se actualiza solo: diagnóstico de calidad, limpieza automatizada, análisis de cuatro preguntas del gerente, modelo estrella con medidas DAX y una alerta diaria de quiebre de stock.

## El pedido

El gerente comercial necesita seguir las ventas de todos los locales y del online, y entender cuatro cosas:

1. Por qué Unicenter no llegó al objetivo en octubre.
2. Si valió la pena la promoción de 6 cuotas sin interés.
3. Cuánto crecieron de verdad, con inflación y un local nuevo de por medio.
4. Cómo viene el online contra las tiendas.

Hoy el reporte se arma a mano todos los meses. Quiere que se actualice solo y enterarse el mismo día de un quiebre de stock. El pedido completo está en [docs/pedido_gerente.md](docs/pedido_gerente.md) y los KPIs elegidos, en [docs/kpis.md](docs/kpis.md).

## Hallazgos

### 1. Unicenter quedó 14% abajo del objetivo de octubre por un quiebre de stock

![Ventas diarias de los dos cochecitos de Unicenter](docs/img/unicenter_quiebre.png)

Sus dos cochecitos más vendidos estuvieron en cero del 8 al 18 de octubre, y los clientes no se llevaron otros modelos: se perdieron entre $11 M y $16 M en ventas. No fue un problema de datos ni un objetivo exagerado, porque los demás locales cumplieron. En el año completo, Unicenter queda apenas 2,9% abajo del objetivo: el problema fue octubre.

### 2. La promoción de 6 cuotas perdió unos $16 M

![Costo de la promoción contra el margen que dejó](docs/img/cuotas_balance.png)

En julio se vendieron casi los mismos cochecitos que en un julio normal. Lo que cambió fue la forma de pago: 7 de cada 10 se pagaron en 6 cuotas, casi siempre por clientes que iban a comprar igual. Una comparación de diferencias en diferencias, contra las categorías sin promoción, da un efecto de menos de un punto en las unidades.

### 3. Crecieron 48% en pesos, pero las tiendas de siempre solo 2% en volumen

![Crecimiento en pesos, en unidades y en las mismas tiendas](docs/img/crecimiento_real.png)

Unos 31 puntos del crecimiento son suba de precios. Del crecimiento real en unidades, el 55% lo aporta el local nuevo de Haedo, el 31% el online y apenas el 14% las tiendas que ya existían.

### 4. La plataforma online concentra el 17% de las ventas, y crece más del doble que las tiendas

![Participación del online por mes](docs/img/online_participacion.png)

En volumen crece 27% contra 11% de las tiendas. En Hot Sale y CyberMonday vende casi el triple sin quitarles ventas a las tiendas, pero en los dos últimos eventos se quedó sin butacas justo en los días pico.

## Cómo se hizo

```mermaid
flowchart LR
    A["Archivo crudo<br/>162.353 filas"] --> B["Diagnóstico<br/>SQL"]
    B --> C["Decisiones<br/>documentadas"]
    C --> D["Limpieza<br/>Python"]
    D --> E["Análisis<br/>SQL"]
    D --> F["Modelo estrella<br/>Power BI"]
    F --> G["Tablero"]
    D --> H["Alerta de stock"]
```

1. **Diagnóstico** ([notebook](notebooks/02_diagnostico_calidad.ipynb)). SQL sobre el archivo crudo, leído todo como texto, para medir cada problema sin que la herramienta lo corrija sola.
2. **Decisiones** ([registro](docs/decisiones.md)). Qué hacer con cada problema, por qué y a cuántas filas afecta. Por ejemplo, las filas sin local se recuperan desde otras líneas del mismo ticket cuando es posible, en lugar de descartarlas todas.
3. **Limpieza** ([script](scripts/limpiar.py)). Aplica las decisiones y genera las ventas limpias, las filas descartadas con su motivo y un [reporte de calidad](datos_limpios/reporte_calidad.txt).
4. **Análisis** ([notebook](notebooks/01_preguntas_gerente.ipynb)). Hipótesis por pregunta, contrastadas con SQL. Primero se valida, después se compara, se descompone y recién al final se concluye.
5. **Power BI** ([proyecto](powerbi/)). Modelo estrella, medidas DAX y tablero. Los totales se validaron contra los resultados de SQL.
6. **Automatización** ([guía](docs/automatizacion.md)). Limpieza y alerta encadenadas en un proceso que se puede programar.

### Los datos y su calidad

Son unas 162.000 líneas de venta de enero de 2025 a noviembre de 2026, tal como salen del sistema. Vienen con maestros de productos, locales, promociones, objetivos mensuales y stock diario. Los originales están en `datos/` y no se modifican. El archivo de ventas trae errores de carga:

| Problema | Filas |
|----------|------:|
| Filas duplicadas | 1.305 |
| Local escrito de 22 formas distintas para 8 locales | 4.162 |
| Fechas en `dd/mm/aaaa` en lugar de `aaaa-mm-dd` | 9.557 |
| Importes con coma decimal | 3.984 |
| Filas sin local | 505 |
| Producto inexistente en el maestro (`P999`) | 60 |
| Cantidades atípicas (100 unidades) | 2 |

### El modelo en Power BI

Es un modelo estrella con tres tablas de hechos (ventas, stock diario y objetivos) y cuatro dimensiones (calendario, locales, productos y promociones), todas con relaciones de uno a varios en una sola dirección. Las medidas están agrupadas en carpetas por tema. Algunas decisiones que pesan en los números:

- **Comparación justa con el año anterior.** Las medidas del año anterior se cortan en la última fecha con ventas, así enero-noviembre se compara con enero-noviembre y no con el año completo.
- **Objetivo con el mismo corte.** Un mes sin ventas cargadas todavía no baja el cumplimiento.
- **Mismas tiendas.** El crecimiento se mide también solo con las tiendas abiertas antes de 2025, para separar el efecto del local nuevo.
- **Textos y colores desde medidas.** Los subtítulos de las tarjetas y los colores del formato condicional salen de medidas DAX. Así la regla de negocio queda en el modelo y no escondida en un gráfico.

El proyecto se guarda en formato PBIP, en archivos de texto. Eso permite ver en Git qué cambió en cada medida. La carpeta de los datos es un parámetro (`CarpetaProyecto`), así que el tablero funciona en otra computadora cambiando un solo valor.

## Automatización

`scripts/actualizar.bat` corre la limpieza y después la alerta de stock, y deja un registro de cada corrida en `logs/`. Si la limpieza falla, la alerta no corre y no se pisan los datos buenos. La alerta lista los productos en cero en cada local y deja un mensaje listo para mandar por mail o Teams.

La limpieza lee todos los `datos/ventas_*.csv` que encuentre, así que un mes nuevo se procesa dejando el archivo en la carpeta, sin cambiar código. Se probó con diciembre de 2026. La explicación completa, con cómo programarlo y cómo se haría en una empresa, está en [docs/automatizacion.md](docs/automatizacion.md).

## Cómo correrlo

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
scripts\actualizar.bat
```

El último paso genera las ventas limpias, el reporte de calidad y la alerta de stock en `datos_limpios/`. Para ver el tablero, se abre `powerbi/tablero_ventas.pbip` con Power BI Desktop. Si el proyecto está en otra carpeta, hay que cambiar el parámetro `CarpetaProyecto` en **Transformar datos → Editar parámetros**. Los gráficos de este README se regeneran con `python scripts/graficos_readme.py`.

## Estructura

```
datos/           originales (no se modifican)
datos_limpios/   generado por la limpieza (solo se publica el reporte de calidad)
notebooks/       diagnóstico de calidad y análisis de las preguntas
scripts/         limpieza, alerta de stock, actualización y gráficos
powerbi/         modelo y tablero en formato PBIP
docs/            pedido, KPIs, decisiones, automatización e imágenes
```

## Estado

- [x] Diagnóstico de calidad y limpieza automatizada
- [x] Las cuatro preguntas del gerente
- [x] Modelo estrella, medidas DAX y página de resumen
- [x] Alerta de quiebre de stock y proceso de actualización
- [ ] Páginas de productos y promociones, y de stock por local
- [ ] Informe de una página para el gerente
