# Tablero de ventas para una cadena de artículos para bebés (datos ficticios)

> Proyecto de práctica con datos **ficticios** de "Pequeños Pasos", una cadena inventada de artículos para bebés con 7 tiendas y un canal online. No son datos de ninguna empresa real.

## Problema
<!-- Qué pidió el gerente, en 3 líneas. -->

## Datos
<!-- Origen (ficticio), tamaño, período y problemas de calidad encontrados. -->

Los archivos de datos no están en el repositorio. Para correr el proyecto, ponelos en `datos/` (separador `;`, UTF-8).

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
```

## Estructura
```
datos/           originales (no se versionan)
datos_limpios/   lo que genera el script de limpieza (no se versiona)
mi_solucion/     código: limpieza, consultas SQL, notebooks
powerbi/         archivo .pbix
informe/         informe de una página y capturas
docs/            diccionario de datos y bitácora de decisiones
```
