# Diccionario de datos

Todos los archivos usan `;` como separador y codificación UTF-8.
La columna "Observado en los datos" se completa al explorar: formatos raros, nulos, valores fuera de rango, etc.

## ventas_*.csv
Una fila por línea de ticket, tal como sale del sistema.

| Columna | Significado | Tipo esperado | Observado en los datos |
|---------|-------------|---------------|------------------------|
| ticket_id | Identificador del ticket. Un ticket puede tener varias líneas. | | |
| fecha | Fecha de la venta. | | |
| local | Nombre del local, escrito como lo cargaron. | | |
| producto_id | Código del producto (une con productos.csv). | | |
| cantidad | Unidades. Negativa si es una devolución. | | |
| precio_unitario | Precio de lista del día, en pesos. | | |
| descuento_pct | Descuento aplicado, en porcentaje. | | |
| importe | Precio × cantidad × (1 − descuento). Negativo en devoluciones. | | |
| costo_unitario | Costo del producto ese día, en pesos. | | |
| medio_pago | Crédito, Débito, Efectivo o Transferencia. | | |
| cuotas | Cantidad de cuotas sin interés (1 si es en un pago). | | |
| promo_id | Promoción aplicada, si hubo (une con promociones.csv). | | |

## productos.csv
<!-- Completar: columnas, significado, clave primaria. -->

## locales.csv
<!-- Completar. -->

## promociones.csv
<!-- Completar. -->

## objetivos_mensuales.csv
<!-- Completar. -->

## stock_diario.csv
<!-- Completar. -->
