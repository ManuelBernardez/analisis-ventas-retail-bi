# El pedido del gerente comercial

> Caso ficticio de práctica: "Pequeños Pasos", cadena de artículos para bebés con 7 tiendas y canal online.

"Necesito un tablero para seguir las ventas de todos los locales y del online. Y quiero entender cuatro cosas:"

1. Unicenter no llegó al objetivo en octubre. ¿Qué pasó?
2. En julio lanzamos 6 cuotas sin interés en cochecitos. ¿Valió la pena? Financiar 6 cuotas nos cuesta un 8% del importe.
3. ¿Cuánto crecimos de verdad? Con la inflación y el local nuevo de Haedo, no sé cuánto es crecimiento real.
4. ¿Cómo viene el online comparado con las tiendas?

"Además, hoy el reporte lo arma una persona a mano todos los meses. Quiero que se actualice solo cuando llega el archivo del mes nuevo. Y quiero enterarme el mismo día cuando un cochecito o una butaca se queda sin stock en un local."

## Traducción a requerimientos

| Pedido | Tipo | Entregable |
|--------|------|------------|
| Seguir las ventas de locales y online | Tablero | Tablero de Power BI |
| Preguntas 1 a 4 | Análisis | Informe de una página |
| Que se actualice solo con el mes nuevo | Automatización | Script de limpieza que lee todos los `ventas_*.csv` |
| Enterarse el mismo día de un quiebre de stock | Automatización | Alerta de stock |

## Indicadores y datos por pregunta

Definiciones de cada KPI en [kpis.md](kpis.md). Consultas que prueban cada hipótesis en `notebooks/01_preguntas_gerente.ipynb`.

| Pregunta | Indicador(es) | Datos necesarios | Hipótesis iniciales |
|----------|---------------|------------------|---------------------|
| 1. Unicenter en octubre | Cumplimiento de objetivo %; ventas = tickets × ticket promedio; ventas por categoría y producto; días sin stock | ventas, objetivos (por local y mes), productos, stock | Quiebre de stock de cochecitos en octubre. Objetivo de octubre alto, posiblemente por el Día de la Madre. |
| 2. 6 cuotas en cochecitos | Unidades extra contra una línea de base; % de ventas en 6 cuotas; costo financiero (8%); margen extra | ventas (cuotas, importe, costo), productos, promociones | Muchas ventas pasaron a 6 cuotas. Falta saber si hubo clientes nuevos o si solo cambió la forma de pago. |
| 3. Crecimiento real | Crecimiento en pesos contra unidades; crecimiento mismas tiendas; precios constantes | ventas, locales (fecha de apertura) | El crecimiento en pesos está inflado por la inflación y por Oeste Shopping. |
| 4. Online contra tiendas | Participación online %; crecimiento interanual por canal; ticket promedio y unidades por ticket; mix de categorías; ventas en días de promo online | ventas, locales (canal), productos, promociones | El online gana participación, sobre todo en Hot Sale y CyberMonday. |
