# Tablero de ventas para una cadena de artículos para bebés (datos ficticios)

> Proyecto de práctica con datos **ficticios** de "Pequeños Pasos", una cadena inventada de artículos para bebés con 7 tiendas y un canal online. No son datos de ninguna empresa real.

## Problema
<!-- Qué pidió el gerente, en 3 líneas. -->

Pedido completo y requerimientos: [docs/pedido_gerente.md](docs/pedido_gerente.md).

## Datos
<!-- Origen (ficticio), tamaño, período y problemas de calidad encontrados. -->

Los archivos originales están en `datos/` (separador `;`, UTF-8) y no se modifican: todo lo derivado lo genera el script de limpieza.

## Proceso
<!-- Limpieza en Python, SQL en DuckDB, modelo estrella y DAX en Power BI. -->

## Hallazgos
<!-- Tres hallazgos, con un número cada uno. -->

## Automatización
<!-- Cómo se procesa un mes nuevo y cómo funciona la alerta de stock. -->

## Capturas
<!-- Las 3 páginas del tablero. -->

## Cómo correrlo
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/limpiar.py
```

El script lee todos los `datos/ventas_*.csv`, así que un mes nuevo se procesa con solo dejar el archivo en `datos/`. Genera `datos_limpios/ventas_limpias.csv`, `filas_descartadas.csv` y `reporte_calidad.txt`.

## Estructura
```
datos/           originales (no se modifican)
datos_limpios/   generado por el script de limpieza (solo se publica el reporte de calidad)
notebooks/       exploración y análisis
scripts/         procesos repetibles: limpieza
docs/            pedido del gerente, KPIs, diccionario de datos y registro de decisiones
```

Las carpetas se suman a medida que avanza el proyecto: `powerbi/` (archivo .pbix) e `informe/` (informe de una página y capturas).
