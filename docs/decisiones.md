# Registro de decisiones

Las decisiones que cambian los datos o los resultados, con el motivo y el impacto. 

Los números salen del diagnóstico del archivo crudo (`notebooks/02_diagnostico_calidad.ipynb`). Las cantidades exactas de cada corrida quedan en el `reporte_calidad.txt` que genera el script.

---

## D1. Orden de las reglas de limpieza

**Decisión.** Primero se eliminan los duplicados exactos sobre el archivo tal como viene. Después se convierten los tipos, se normaliza el local y se aplican los descartes.

**Por qué.** Un duplicado exacto es lo único que se puede afirmar sin interpretar nada: la misma línea cargada dos veces. Si primero se normaliza, dos filas que solo diferían en `Unicenter` y `UNICENTER` pasarían a ser iguales y se borraría una, cuando en el original eran distintas. En estos datos no cambia el resultado: se verificó que normalizar el local o la fecha antes no agrega duplicados (son 1.305 en los dos casos). Igual se deja este orden, porque es el que no depende de esa casualidad.

**Impacto.** Todos los conteos posteriores se calculan sin duplicados, así que dan un poco menos que en el diagnóstico.

## D2. Duplicados exactos: se eliminan

**Decisión.** Se deja una fila de cada par idéntico. Son 1.305 copias.

**Por qué.** En un ticket, el mismo producto aparece en dos líneas solo cuando una es la venta y la otra su devolución: nunca hay dos líneas de venta iguales. Una fila repetida en todas sus columnas es entonces un error de carga, y dejarla duplicaría esa venta.

## D3. Fechas: los dos formatos se convierten a fecha

**Decisión.** `aaaa-mm-dd` y `dd/mm/aaaa` se convierten a un único tipo fecha. Si alguna fila no se puede convertir, el script falla en lugar de seguir.

**Por qué.** El formato con barras es día/mes/año: la primera parte supera 12 en miles de filas y la segunda nunca. Fallar ante una fecha desconocida es preferible a descartarla en silencio. Si un mes nuevo trae un tercer formato, hay que enterarse.

## D4. Importes con coma decimal: se corrigen

**Decisión.** En `importe` se reemplaza la coma por punto antes de convertir a número.

**Por qué.** Es un error de formato, no del dato: el valor es correcto. Se verificó que en todas las filas `importe = precio_unitario × cantidad × (1 − descuento_pct / 100)`, así que después de convertir esa igualdad queda como control del script.

## D5. Local: se normaliza y se reemplaza por `local_id`

**Decisión.** Se recortan los espacios, se colapsan los espacios internos dobles y se pasa a mayúsculas. Después, cada variante se mapea al `local_id` del maestro, incluidos los alias (`DOT` → DOT Baires, `ONLINE` → Tienda Online). Si aparece un nombre que no está en el mapeo, el script lo informa en el reporte.

**Por qué.** El nombre escrito a mano es la fuente del problema. El `local_id` es la clave que usan el stock, los objetivos y el modelo de Power BI.

## D6. Filas sin local: se recuperan por ticket y, si no se puede, se descartan

**Decisión.** Si otra línea del mismo `ticket_id` tiene local, se toma ese. Las que no tienen de dónde sacarlo se descartan y se reportan.

**Por qué.** Se verificó que un `ticket_id` nunca aparece en dos locales distintos, así que el local de las otras líneas del ticket es el correcto, no una suposición. Así se recuperan unas 330 de las 505 filas sin local (65%). Las 176 restantes son tickets de una sola línea y no hay forma de asignarlas sin inventar. Suman unos $70 millones de $22.944 millones (0,3%).

**Diferencia con la referencia.** La solución de la guía descarta todas. Con esta decisión, los conteos finales van a dar algo distinto a los valores de control, y está bien que así sea.

## D7. Producto `P999`: se descarta y se informa

**Decisión.** Las 59 filas (después de sacar duplicados) se excluyen de las ventas limpias y se listan en el reporte para pedirle a sistemas que lo revise.

**Por qué.** No parece un código de prueba. Aparece en los 8 locales, durante todo el período, con cantidades normales y precios que varían como los de cualquier producto. Lo más probable es un producto real que falta en el maestro. Sin categoría ni costo no se puede analizar, y el impacto es mínimo: unos $9 millones (0,04%). Si sistemas lo da de alta, alcanza con agregarlo al maestro y volver a correr el script.

## D8. Cantidades atípicas: se descartan desde 50 unidades

**Decisión.** Se descartan las líneas con cantidad absoluta de 50 o más. Las de 4 a 49 no se descartan, pero el reporte las cuenta como "a revisar".

**Por qué.** Hoy hay 2 líneas con cantidad 100 (100 mamaderas y 100 puertas de seguridad en un solo ticket) y nada entre 4 y 99. Cualquier límite en ese rango separaría igual, así que el umbral se piensa para los meses que vengan. Con 50, un error de tipeo evidente se descarta solo. Con el aviso a partir de 4, una compra grande pero posible no se pierde y queda a la vista. Se usa el valor absoluto para que también aplique a una devolución mal cargada.

## D9. Devoluciones: se conservan y se marcan

**Decisión.** Las líneas con cantidad negativa se conservan con `es_devolucion = True`. Restan en las ventas netas en la fecha de la devolución, y no cuentan para tickets, ticket promedio ni unidades por ticket.

**Por qué.** Todas tienen importe negativo, así que son devoluciones reales y no errores. Se cargan en el mismo ticket que la venta original, entre 1 y 20 días después, y un tercio cae en un mes distinto al de la venta. Tomar la fecha de la propia línea es lo que refleja la caja: la plata sale cuando se devuelve. Por la misma razón, un ticket puede tener líneas con fechas distintas, así que nada debe asumir "una fecha por ticket".

## D10. Promo vacía: significa "sin promoción"

**Decisión.** `promo_id` vacío se deja vacío. No es un error ni se descarta.

**Por qué.** El 96% de las ventas no tiene promoción. Rellenarlo con un valor inventado complicaría la relación con `promociones` en el modelo.
