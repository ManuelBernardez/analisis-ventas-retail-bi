"""Alerta de quiebre de stock de cochecitos y butacas.

Revisa el stock de un día y lista los productos con stock menor o igual al umbral,
en cada local, con cuántos de los últimos 7 días estuvieron en cero.

Genera, en la carpeta de salida:
  - alerta_stock_AAAA-MM-DD.csv   el detalle, para revisar o cargar en otro sistema
  - ultimo_mensaje_alerta.txt     un texto listo para pegar en un mail o en Teams
                                  (o para que lo lea un flujo de Power Automate)

Uso, desde la raíz del proyecto:
    python scripts/alerta_stock.py                      último día con datos, umbral 0
    python scripts/alerta_stock.py --fecha 2026-10-14
    python scripts/alerta_stock.py --umbral 2           avisa también con stock bajo
"""

import argparse
import logging
import sys
from datetime import date
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DIAS_HISTORIA = 7
SIN_ALERTAS = "Sin alertas"

log = logging.getLogger("alerta_stock")


def leer(carpeta: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    stock = pd.read_csv(carpeta / "stock_diario.csv", sep=";", parse_dates=["fecha"])
    productos = pd.read_csv(carpeta / "productos.csv", sep=";", dtype=str)
    locales = pd.read_csv(carpeta / "locales.csv", sep=";", dtype=str)
    return stock, productos, locales


def armar_alerta(stock: pd.DataFrame, productos: pd.DataFrame, locales: pd.DataFrame,
                 fecha: pd.Timestamp, umbral: int) -> pd.DataFrame:
    """Productos con stock <= umbral en la fecha, con su historia de los últimos 7 días."""
    del_dia = stock[stock["fecha"] == fecha]
    if del_dia.empty:
        raise ValueError(f"No hay stock registrado para {fecha:%d/%m/%Y}")

    alerta = del_dia[del_dia["stock_unidades"] <= umbral]

    # Cuántos de los últimos 7 días (incluido el de hoy) estuvo en cero cada local-producto.
    ventana = stock[(stock["fecha"] > fecha - pd.Timedelta(days=DIAS_HISTORIA)) & (stock["fecha"] <= fecha)]
    dias_en_cero = (ventana[ventana["stock_unidades"] == 0]
                    .groupby(["local_id", "producto_id"]).size().rename("dias_en_cero_ult_7"))

    return (alerta
            .merge(dias_en_cero, on=["local_id", "producto_id"], how="left")
            .fillna({"dias_en_cero_ult_7": 0})
            .merge(locales[["local_id", "nombre"]].rename(columns={"nombre": "local"}), on="local_id")
            .merge(productos[["producto_id", "nombre", "categoria"]].rename(columns={"nombre": "producto"}), on="producto_id")
            .astype({"dias_en_cero_ult_7": int})
            .sort_values(["dias_en_cero_ult_7", "local", "producto"], ascending=[False, True, True])
            [["fecha", "local_id", "local", "producto_id", "producto", "categoria", "stock_unidades", "dias_en_cero_ult_7"]])


def armar_mensaje(alerta: pd.DataFrame, fecha: pd.Timestamp, umbral: int) -> str:
    """Texto corto para mail o Teams. La primera línea dice si hay alertas o no."""
    if alerta.empty:
        return f"{SIN_ALERTAS} de stock al {fecha:%d/%m/%Y}.\n"

    condicion = "sin stock" if umbral == 0 else f"con stock de {umbral} o menos"
    lineas = [f"ALERTA DE STOCK al {fecha:%d/%m/%Y}: {len(alerta)} producto(s) {condicion}.", ""]
    for local, grupo in alerta.groupby("local", sort=False):
        lineas.append(f"{local}:")
        for f in grupo.itertuples():
            lineas.append(f"  - {f.producto} ({f.producto_id}): stock {f.stock_unidades}, "
                          f"{f.dias_en_cero_ult_7} de los últimos {DIAS_HISTORIA} días en cero")
        lineas.append("")
    return "\n".join(lineas)


def main() -> int:
    parser = argparse.ArgumentParser(description="Alerta de quiebre de stock.")
    parser.add_argument("--fecha", type=date.fromisoformat, help="AAAA-MM-DD (por defecto, el último día con datos)")
    parser.add_argument("--umbral", type=int, default=0, help="avisa con stock menor o igual a este valor (0 por defecto)")
    parser.add_argument("--datos", type=Path, default=RAIZ / "datos")
    parser.add_argument("--salida", type=Path, default=RAIZ / "datos_limpios")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        stock, productos, locales = leer(args.datos)
        fecha = pd.Timestamp(args.fecha) if args.fecha else stock["fecha"].max()
        alerta = armar_alerta(stock, productos, locales, fecha, args.umbral)
    except (FileNotFoundError, ValueError) as e:
        log.error("La alerta no se pudo generar: %s", e)
        return 1

    args.salida.mkdir(parents=True, exist_ok=True)
    alerta.to_csv(args.salida / f"alerta_stock_{fecha:%Y-%m-%d}.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
    mensaje = armar_mensaje(alerta, fecha, args.umbral)
    (args.salida / "ultimo_mensaje_alerta.txt").write_text(mensaje, encoding="utf-8")

    print(mensaje)
    log.info("%s alerta(s) al %s. Mensaje en %s", len(alerta), f"{fecha:%d/%m/%Y}", args.salida / "ultimo_mensaje_alerta.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
