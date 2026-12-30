# Cómo funciona la automatización

Todos los meses llega un archivo de ventas nuevo. Sin automatización, alguien tiene que limpiarlo, revisar qué productos quedaron sin stock y avisar a los locales. La automatización encadena esos pasos y deja un registro de cada corrida, para que no dependan de que alguien se acuerde.

## La cadena completa

```mermaid
flowchart LR
    A["datos/ventas_*.csv<br/>(llega un mes nuevo)"] --> B["scripts/actualizar.bat"]
    B --> C["limpiar.py"]
    C -->|"OK (código 0)"| D["alerta_stock.py"]
    C -->|"error (código 1)"| X["se corta y queda<br/>anotado en el log"]
    C --> E["datos_limpios/ventas_limpias.csv<br/>+ reporte_calidad.txt"]
    D --> F["alerta_stock_AAAA-MM-DD.csv<br/>+ ultimo_mensaje_alerta.txt"]
    E --> G["Power BI<br/>(Actualizar)"]
    F -.-> H["Power Automate<br/>(mail o Teams, opcional)"]
    B --> L["logs/actualizacion.log"]
```

Son tres piezas, cada una con una sola responsabilidad:

| Pieza | Qué hace | Por qué está separada |
|---|---|---|
| `limpiar.py` | Lee todos los `ventas_*.csv`, los limpia y escribe `ventas_limpias.csv` y el reporte de calidad | Se puede correr y probar sola. Es la parte con más reglas de negocio |
| `alerta_stock.py` | Busca productos con stock en cero en el último día y arma un mensaje | Se puede correr para cualquier fecha (`--fecha`) o con otro umbral (`--umbral`) sin tocar la limpieza |
| `actualizar.bat` | Ejecuta las dos en orden, anota todo en el log y se corta si algo falla | Es lo único que necesita conocer el programador de tareas |

## Las ideas que hacen que funcione sin nadie mirando

**Códigos de salida.** Cada script termina devolviendo un número: 0 si salió bien y 1 si falló (`sys.exit(main())`). El `.bat` lo lee con `if errorlevel 1`. Gracias a eso la alerta no corre sobre datos que no se pudieron limpiar. Cualquier orquestador, del más simple al más grande, se basa en esta convención.

**Fallar fuerte con lo estructural y avisar lo de negocio.** Si cambia el formato de las fechas, la limpieza se detiene: es mejor no actualizar que mostrar números incorrectos. Si aparece una cantidad rara, la carga sigue y el caso queda en el reporte de calidad para que alguien lo revise.

**Escritura atómica.** El CSV limpio se escribe primero en un `.tmp` y recién al final reemplaza al anterior. Si el proceso se corta a la mitad, Power BI sigue leyendo el archivo de la corrida anterior, completo.

**Se puede correr dos veces.** Correrlo de nuevo con los mismos archivos da el mismo resultado. A esto se le llama idempotencia. Importa porque las tareas programadas a veces se reintentan solas.

**Rutas relativas.** El `.bat` arranca con `cd /d "%~dp0.."`, que significa "andá a la carpeta de arriba de donde estoy". Los scripts calculan la raíz con `Path(__file__)`. Así funciona desde cualquier carpeta y en cualquier computadora. En Power BI cumple la misma función el parámetro `CarpetaProyecto`.

**Un log por corrida.** `logs/actualizacion.log` guarda inicio, fin y cualquier error. Cuando algo falla a las 7 de la mañana, es lo primero que se mira.

## Probarlo a mano

Desde la raíz del proyecto:

```bash
scripts\actualizar.bat
```

```bash
.venv\Scripts\python.exe scripts\alerta_stock.py --fecha 2026-10-14
```

La segunda línea reproduce el caso Unicenter: P001 y P002 sin stock, 7 de los últimos 7 días en cero.

Para simular la llegada de diciembre, se copia `datos/llega_despues/ventas_2026_12.csv` a `datos/`, se corre el `.bat` y, en Power BI, se toca **Inicio → Actualizar**. El encabezado del tablero tendría que pasar a decir "Datos al 31/12/2026".

## Programarlo en Windows

1. Abrir el **Programador de tareas** (buscarlo en el menú Inicio).
2. **Crear tarea básica** → nombre: `Pequeños Pasos - actualización`.
3. Desencadenador: **Diariamente**, 7:00.
4. Acción: **Iniciar un programa** → elegir `scripts\actualizar.bat` con su ruta completa.
5. Al terminar, en las propiedades de la tarea, conviene marcar **Ejecutar tanto si el usuario inició sesión como si no**.

Lo mismo se hace en una sola línea desde una consola:

```bash
schtasks /create /tn "PequenosPasos\Actualizacion" /sc daily /st 07:00 /tr "\"F:\VisualStudioCode\Proyectos\Práctica BI y Automatizaciones - Pequeños Pasos\scripts\actualizar.bat\""
```

Hay un límite: Power BI Desktop no se actualiza solo. Lee los CSV nuevos recién cuando alguien toca **Actualizar**. La actualización automática del tablero es trabajo del servicio de Power BI (ver abajo).

## Cómo se hace en una empresa

La lógica es la misma; lo que cambia es quién dispara cada paso y dónde corre.

| En este proyecto | En una empresa con Microsoft | Otras opciones comunes |
|---|---|---|
| Programador de tareas de Windows | Power Automate, o un trabajo del Agente SQL Server | Airflow, cron en Linux |
| `limpiar.py` | Dataflows de Power Query, o un pipeline de Data Factory o Fabric | dbt, SSIS, Python en un servidor |
| CSV en una carpeta | Una base de datos (SQL Server) o un *lakehouse* | PostgreSQL, BigQuery, Snowflake |
| Tocar **Actualizar** en Desktop | Actualización programada en el servicio de Power BI, con una puerta de enlace (*gateway*) para llegar a datos internos | — |
| `ultimo_mensaje_alerta.txt` | Un flujo de Power Automate que manda el mensaje por Teams o por mail | Alertas de datos del servicio de Power BI |

Un flujo de Power Automate para la alerta se arma así:

1. **Desencadenador:** "Cuando se crea o modifica un archivo" en la carpeta de OneDrive o SharePoint donde se guarda `ultimo_mensaje_alerta.txt`.
2. **Acción:** "Obtener contenido del archivo".
3. **Condición:** si el texto empieza con `ALERTA`.
4. **Si se cumple:** "Publicar mensaje en un chat o canal" de Teams, o "Enviar un correo electrónico", con el contenido del archivo.

Por eso la primera línea del mensaje dice siempre "ALERTA DE STOCK…" o "Sin alertas…": el flujo decide mirando solo esa línea.

## Cómo leer una automatización, propia o hecha con IA

Antes de confiar en una automatización, conviene responder estas preguntas. Si alguna no tiene respuesta clara, ahí está el riesgo.

1. **¿Qué la dispara?** Un horario, un archivo nuevo, un clic.
2. **¿Qué lee y qué escribe?** Rutas, archivos, tablas. ¿Pisa algo que no debería?
3. **¿Qué pasa si falla a la mitad?** ¿Quedan archivos a medias? ¿Sigue el paso siguiente igual?
4. **¿Cómo me entero de que falló?** Un log, un mail o un código de salida que alguien mira.
5. **¿Se puede correr dos veces sin romper nada?**
6. **¿Depende de mi computadora?** Rutas absolutas, programas instalados, la sesión abierta.
7. **¿Tiene contraseñas o claves escritas en el código?** No deberían estar ahí.
8. **¿Cómo la pruebo sin tocar los datos reales?** En este proyecto, con `--datos` y `--salida` apuntando a una copia.

## Preguntas que pueden hacer en la entrevista

- *¿Cómo automatizarías la carga mensual?* Hay que hablar de la cadena completa: el disparador, la limpieza con validaciones, el registro y el aviso cuando algo falla. Recién después se nombra la herramienta.
- *¿Qué pasa si el archivo viene mal?* La carga se detiene antes de pisar los datos buenos, el error queda anotado y avisa.
- *¿Power Automate o un script?* Power Automate conviene para conectar servicios de Microsoft (Teams, Outlook, SharePoint) sin código. Un script conviene cuando la transformación tiene reglas complejas. Lo habitual es combinarlos.
