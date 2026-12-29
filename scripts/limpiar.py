"""Limpieza de las ventas de Pequeños Pasos.

Lee todos los archivos datos/ventas_*.csv, aplica las reglas de docs/decisiones.md
y genera:
  - datos_limpios/ventas_limpias.csv   ventas listas para analizar y para Power BI
  - datos_limpios/filas_descartadas.csv las filas que no pasaron, con el motivo
  - datos_limpios/reporte_calidad.txt  cuántas filas afectó cada regla

Uso, desde la raíz del proyecto:
    python scripts/limpiar.py
    python scripts/limpiar.py --datos otra/carpeta --salida otra/salida

Si encuentra algo que no sabe tratar (un formato de fecha nuevo, una columna que
falta, un valor no numérico), termina con error y no genera archivos a medias.
"""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent

COLUMNAS_CRUDO = [
    "ticket_id", "fecha", "local", "producto_id", "cantidad", "precio_unitario",
    "descuento_pct", "importe", "costo_unitario", "medio_pago", "cuotas", "promo_id",
]
COLUMNAS_SALIDA = [
    "ticket_id", "fecha", "local_id", "producto_id", "cantidad", "precio_unitario",
    "descuento_pct", "importe", "costo_unitario", "costo_total", "medio_pago",
    "cuotas", "promo_id", "es_devolucion",
]

# D5: alias que no se resuelven normalizando mayúsculas y espacios.
ALIAS_LOCALES = {"DOT": "DOT BAIRES", "ONLINE": "TIENDA ONLINE"}

# D8: umbrales de cantidad (en valor absoluto).
CANTIDAD_DESCARTE = 50
CANTIDAD_REVISION = 4

# D4: diferencia máxima aceptada entre el importe y precio × cantidad × (1 − descuento).
TOLERANCIA_IMPORTE = 1.0

log = logging.getLogger("limpiar")


class ErrorDeDatos(Exception):
    """Un problema que el script no sabe resolver solo: hay que revisarlo a mano."""


# --------------------------------------------------------------------------- lectura

def leer_ventas(carpeta: Path, reporte: dict) -> pd.DataFrame:
    """Lee todos los ventas_*.csv como texto, sin convertir nada."""
    archivos = sorted(carpeta.glob("ventas_*.csv"))
    if not archivos:
        raise ErrorDeDatos(f"No hay archivos ventas_*.csv en {carpeta}")

    partes = []
    for archivo in archivos:
        df = pd.read_csv(archivo, sep=";", dtype=str, encoding="utf-8")
        if list(df.columns) != COLUMNAS_CRUDO:
            raise ErrorDeDatos(f"{archivo.name}: columnas inesperadas {list(df.columns)}")
        reporte["archivos"].append((archivo.name, len(df)))
        partes.append(df)

    ventas = pd.concat(partes, ignore_index=True)
    reporte["filas_leidas"] = len(ventas)
    return ventas


def leer_maestro(carpeta: Path, nombre: str) -> pd.DataFrame:
    return pd.read_csv(carpeta / nombre, sep=";", dtype=str, encoding="utf-8")


# --------------------------------------------------------------------------- reglas

def quitar_duplicados(df: pd.DataFrame, reporte: dict) -> pd.DataFrame:
    """D1 y D2: duplicados exactos, sobre los datos tal como vienen."""
    sin_dup = df.drop_duplicates()
    reporte["duplicados"] = len(df) - len(sin_dup)
    return sin_dup.reset_index(drop=True)


def convertir_fechas(df: pd.DataFrame, reporte: dict) -> pd.DataFrame:
    """D3: aaaa-mm-dd y dd/mm/aaaa a un solo tipo fecha. Un formato desconocido es error."""
    iso = pd.to_datetime(df["fecha"], format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(df["fecha"], format="%d/%m/%Y", errors="coerce")
    fecha = iso.fillna(dmy)

    no_convertidas = df.loc[fecha.isna(), "fecha"]
    if len(no_convertidas):
        ejemplos = no_convertidas.drop_duplicates().head(5).tolist()
        raise ErrorDeDatos(f"{len(no_convertidas)} fechas con formato desconocido, por ejemplo {ejemplos}")

    reporte["fechas_dmy"] = int((iso.isna() & dmy.notna()).sum())
    return df.assign(fecha=fecha)


def convertir_numeros(df: pd.DataFrame, reporte: dict) -> pd.DataFrame:
    """D4: coma decimal en el importe y conversión de las columnas numéricas."""
    con_coma = df["importe"].str.contains(",", regex=False)
    reporte["importes_con_coma"] = int(con_coma.sum())
    df = df.assign(importe=df["importe"].str.replace(",", ".", regex=False))

    tipos = {"cantidad": "int64", "cuotas": "int64", "precio_unitario": "float64",
             "descuento_pct": "float64", "importe": "float64", "costo_unitario": "float64"}
    convertidas = {}
    for columna, tipo in tipos.items():
        valores = pd.to_numeric(df[columna], errors="coerce")
        malos = df.loc[valores.isna(), columna]
        if len(malos):
            raise ErrorDeDatos(f"{columna}: {len(malos)} valores no numéricos, por ejemplo {malos.head(5).tolist()}")
        convertidas[columna] = valores.astype(tipo)
    return df.assign(**convertidas)


def asignar_local_id(df: pd.DataFrame, locales: pd.DataFrame, reporte: dict) -> pd.DataFrame:
    """D5: normaliza el nombre escrito a mano y lo reemplaza por el local_id del maestro."""
    def normalizar(nombres: pd.Series) -> pd.Series:
        return nombres.str.strip().str.replace(r"\s+", " ", regex=True).str.upper()

    mapa = dict(zip(normalizar(locales["nombre"]), locales["local_id"]))
    for alias, nombre in ALIAS_LOCALES.items():
        mapa[alias] = mapa[nombre]

    clave = normalizar(df["local"])
    local_id = clave.map(mapa)

    nombres_oficiales = set(locales["nombre"])
    reporte["locales_corregidos"] = int((local_id.notna() & ~df["local"].isin(nombres_oficiales)).sum())
    desconocidos = df.loc[clave.notna() & local_id.isna(), "local"]
    reporte["locales_desconocidos"] = desconocidos.value_counts().to_dict()
    return df.assign(local_id=local_id)


def recuperar_local_por_ticket(df: pd.DataFrame, reporte: dict) -> pd.DataFrame:
    """D6: completa el local desde otra línea del mismo ticket, solo si el ticket tiene un único local."""
    con_local = df.dropna(subset=["local_id"]).groupby("ticket_id")["local_id"]
    cantidad_locales = con_local.nunique()
    local_del_ticket = con_local.first()[cantidad_locales == 1]
    reporte["tickets_con_varios_locales"] = int((cantidad_locales > 1).sum())

    faltante = df["local_id"].isna()
    recuperado = df.loc[faltante, "ticket_id"].map(local_del_ticket)
    reporte["locales_recuperados"] = int(recuperado.notna().sum())

    df = df.copy()
    df.loc[faltante, "local_id"] = recuperado
    return df


def separar_descartes(df: pd.DataFrame, productos: pd.DataFrame, reporte: dict):
    """D6, D7 y D8. Cada regla se cuenta sobre lo que dejó la anterior, así no hay filas contadas dos veces."""
    reglas = [
        ("sin_local", "Sin local (ni en otras líneas del ticket)",
         lambda d: d["local_id"].isna()),
        ("producto_inexistente", "Producto que no está en el maestro",
         lambda d: ~d["producto_id"].isin(productos["producto_id"])),
        ("cantidad_atipica", f"Cantidad de {CANTIDAD_DESCARTE} o más unidades",
         lambda d: d["cantidad"].abs() >= CANTIDAD_DESCARTE),
    ]
    descartes = []
    for clave, motivo, condicion in reglas:
        mascara = condicion(df)
        reporte[clave] = int(mascara.sum())
        descartes.append(df[mascara].assign(motivo=motivo))
        df = df[~mascara]

    descartadas = pd.concat(descartes, ignore_index=True)
    reporte["productos_inexistentes"] = (
        descartadas.loc[descartadas["motivo"].str.startswith("Producto"), "producto_id"].value_counts().to_dict()
    )
    revisar = df["cantidad"].abs().between(CANTIDAD_REVISION, CANTIDAD_DESCARTE - 1)
    reporte["cantidad_a_revisar"] = int(revisar.sum())
    return df.reset_index(drop=True), descartadas


def agregar_columnas(df: pd.DataFrame, reporte: dict) -> pd.DataFrame:
    """D9: costo total y marca de devolución. El costo es negativo en las devoluciones, igual que el importe."""
    df = df.assign(
        costo_total=(df["costo_unitario"] * df["cantidad"]).round(2),
        es_devolucion=df["cantidad"] < 0,
    )
    reporte["devoluciones"] = int(df["es_devolucion"].sum())
    return df


# --------------------------------------------------------------------------- controles

def controlar(df: pd.DataFrame, reporte: dict) -> None:
    """Lo que tiene que ser cierto en el resultado. Si falla algo estructural, es error."""
    obligatorias = [c for c in COLUMNAS_SALIDA if c != "promo_id"]
    nulos = df[obligatorias].isna().sum()
    if nulos.any():
        raise ErrorDeDatos(f"Quedaron vacíos en columnas obligatorias: {nulos[nulos > 0].to_dict()}")

    esperado = df["precio_unitario"] * df["cantidad"] * (1 - df["descuento_pct"] / 100)
    reporte["importe_no_cuadra"] = int(((df["importe"] - esperado).abs() > TOLERANCIA_IMPORTE).sum())


# --------------------------------------------------------------------------- salida

def escribir_csv(df: pd.DataFrame, destino: Path) -> None:
    """Escribe primero a un archivo temporal y después lo reemplaza: nadie lee un archivo a medio escribir."""
    temporal = destino.with_suffix(".tmp")
    df.to_csv(temporal, index=False, encoding="utf-8", date_format="%Y-%m-%d")
    temporal.replace(destino)


def armar_reporte(r: dict, limpias: pd.DataFrame) -> str:
    def n(x):
        return f"{x:,}".replace(",", ".")

    lineas = [
        "REPORTE DE CALIDAD · VENTAS",
        f"Generado: {datetime.now():%Y-%m-%d %H:%M}",
        "",
        "Archivos leídos",
        *[f"  {nombre:<28}{n(filas):>10}" for nombre, filas in r["archivos"]],
        "",
        f"{'Filas leídas':<52}{n(r['filas_leidas']):>10}",
        "",
        "Correcciones",
        f"  {'Duplicados exactos eliminados (D2)':<50}{n(r['duplicados']):>10}",
        f"  {'Fechas dd/mm/aaaa convertidas (D3)':<50}{n(r['fechas_dmy']):>10}",
        f"  {'Importes con coma decimal corregidos (D4)':<50}{n(r['importes_con_coma']):>10}",
        f"  {'Nombres de local corregidos (D5)':<50}{n(r['locales_corregidos']):>10}",
        f"  {'Locales recuperados desde el ticket (D6)':<50}{n(r['locales_recuperados']):>10}",
        "",
        "Descartes (detalle en filas_descartadas.csv)",
        f"  {'Sin local (D6)':<50}{n(r['sin_local']):>10}",
        f"  {'Producto inexistente (D7)':<50}{n(r['producto_inexistente']):>10}",
        f"  {f'Cantidad de {CANTIDAD_DESCARTE} o más (D8)':<50}{n(r['cantidad_atipica']):>10}",
        "",
        "Conservadas y marcadas",
        f"  {'Devoluciones (D9)':<50}{n(r['devoluciones']):>10}",
        "",
        f"{'Filas finales':<52}{n(len(limpias)):>10}",
        "",
        "Para revisar",
        f"  {f'Cantidades entre {CANTIDAD_REVISION} y {CANTIDAD_DESCARTE - 1} (no se descartan)':<50}{n(r['cantidad_a_revisar']):>10}",
        f"  {'Importe que no cuadra con precio × cantidad':<50}{n(r['importe_no_cuadra']):>10}",
        f"  {'Tickets con más de un local':<50}{n(r['tickets_con_varios_locales']):>10}",
    ]
    if r["productos_inexistentes"]:
        detalle = ", ".join(f"{k} ({v})" for k, v in r["productos_inexistentes"].items())
        lineas.append(f"  Productos que no están en el maestro: {detalle}")
    if r["locales_desconocidos"]:
        detalle = ", ".join(f"'{k}' ({v})" for k, v in r["locales_desconocidos"].items())
        lineas.append(f"  ATENCIÓN, nombres de local sin mapear: {detalle}")

    por_mes = (limpias.groupby(limpias["fecha"].dt.to_period("M"))
               .agg(filas=("importe", "size"), ventas_netas=("importe", "sum")))
    lineas += ["", "Ventas netas por mes (control)", f"  {'Mes':<10}{'Filas':>10}{'Ventas netas':>22}"]
    lineas += [f"  {str(f.Index):<10}{n(f.filas):>10}{n(round(f.ventas_netas)):>22}" for f in por_mes.itertuples()]
    return "\n".join(lineas) + "\n"


# --------------------------------------------------------------------------- principal

def limpiar(carpeta_datos: Path, carpeta_salida: Path) -> dict:
    reporte = {"archivos": []}

    crudo = leer_ventas(carpeta_datos, reporte)
    locales = leer_maestro(carpeta_datos, "locales.csv")
    productos = leer_maestro(carpeta_datos, "productos.csv")

    df = quitar_duplicados(crudo, reporte)
    df = convertir_fechas(df, reporte)
    df = convertir_numeros(df, reporte)
    df = asignar_local_id(df, locales, reporte)
    df = recuperar_local_por_ticket(df, reporte)
    df, descartadas = separar_descartes(df, productos, reporte)
    df = agregar_columnas(df, reporte)
    controlar(df, reporte)

    limpias = df[COLUMNAS_SALIDA].sort_values(["fecha", "ticket_id", "producto_id"]).reset_index(drop=True)

    carpeta_salida.mkdir(parents=True, exist_ok=True)
    escribir_csv(limpias, carpeta_salida / "ventas_limpias.csv")
    escribir_csv(descartadas, carpeta_salida / "filas_descartadas.csv")
    texto = armar_reporte(reporte, limpias)
    (carpeta_salida / "reporte_calidad.txt").write_text(texto, encoding="utf-8")

    reporte["filas_finales"] = len(limpias)
    return reporte


def main() -> int:
    parser = argparse.ArgumentParser(description="Limpia las ventas de Pequeños Pasos.")
    parser.add_argument("--datos", type=Path, default=RAIZ / "datos", help="carpeta con ventas_*.csv y maestros")
    parser.add_argument("--salida", type=Path, default=RAIZ / "datos_limpios", help="carpeta de salida")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        r = limpiar(args.datos, args.salida)
    except ErrorDeDatos as e:
        log.error("La limpieza se detuvo: %s", e)
        return 1

    log.info("Listo: %s filas leídas, %s finales. Reporte en %s",
             r["filas_leidas"], r["filas_finales"], args.salida / "reporte_calidad.txt")
    if r["locales_desconocidos"]:
        log.warning("Hay nombres de local sin mapear: revisar el reporte.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
