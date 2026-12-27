# KPIs del tablero

## Criterios de selección

Un KPI no es cualquier número calculable: tiene que ayudar a tomar una decisión. Los de este tablero se eligieron con cuatro criterios.

1. **Se parte de la decisión, no de los datos.** Qué necesita decidir el gerente (dónde actuar, qué promo repetir, si el negocio crece) y qué número lo ayuda en cada caso.
2. **Pocos.** Seis en la portada. Con veinte, ninguno se destaca.
3. **Siempre con comparación.** "$1.000 millones" no dice si es bueno o malo. Cada KPI va acompañado del año anterior (AA) o del objetivo.
4. **Definición exacta.** Queda escrito qué entra y qué no. Con los mismos datos y definiciones distintas, dos personas llegan a números distintos.

También se buscó que no fueran todos del mismo tipo: hay de **resultado** (cuánto se vendió), de **rentabilidad** (cuánto se ganó), de **comportamiento** (cómo compra el cliente) y de **operación** (qué hace perder ventas).

## Portada

| KPI | Fórmula | Se compara con | Responde a |
|-----|---------|----------------|------------|
| Ventas netas | Suma de `importe`, con las devoluciones restando | AA y objetivo | Cómo vamos |
| Cumplimiento de objetivo % | Ventas netas / objetivo | 100% | Pregunta 1 |
| Crecimiento en unidades % | (Unidades − unidades AA) / unidades AA | Crecimiento en pesos | Pregunta 3 |
| Ticket promedio | Ventas netas sin devoluciones / tickets sin devoluciones | AA y el otro canal | Preguntas 1 y 4 |
| Margen bruto % | (Ventas netas − costo) / ventas netas | AA | Pregunta 2 |
| Participación online % | Ventas netas online / ventas netas totales | AA | Pregunta 4 |

## Apoyo (páginas de detalle)

| KPI | Fórmula | Para qué |
|-----|---------|----------|
| Crecimiento mismas tiendas % | Crecimiento de ventas solo con los locales abiertos en los dos períodos | Separar el efecto del local nuevo (pregunta 3) |
| Crecimiento en pesos % | (Ventas − ventas AA) / ventas AA | Ponerlo al lado del de unidades: la distancia es el efecto de los precios |
| Unidades por ticket | Unidades sin devoluciones / tickets sin devoluciones | Comportamiento sin efecto de la inflación |
| % de ventas en 6 cuotas | Ventas en 6 cuotas / ventas netas | Uso de la promo (pregunta 2) |
| Costo financiero | 8% × ventas en 6 cuotas | Costo de la promo (pregunta 2) |
| Días sin stock | Días con `stock_unidades = 0`, por producto y local | Ventas perdidas por falta de mercadería (pregunta 1 y alerta) |

## Definiciones

- **Las ventas netas descuentan las devoluciones.** Es lo que efectivamente quedó en caja.
- **Los tickets no incluyen devoluciones.** Una devolución no es una compra; si se contara, el ticket promedio bajaría sin motivo real.
- **Los años se comparan de enero a noviembre**, porque 2026 todavía no tiene diciembre.
- **El margen bruto no descuenta el costo financiero de las cuotas.** Ese costo se muestra aparte, para que se vea el efecto de la promo.

## Lo que quedó afuera

- **Cantidad de filas o líneas de venta.** No le dice nada al negocio: una línea puede ser una mamadera o tres cochecitos.
- **Ventas en pesos sin comparación.** Con inflación, siempre "crecen".
- **Cantidad de productos en catálogo.** Cambia poco y no responde ninguna de las preguntas.
