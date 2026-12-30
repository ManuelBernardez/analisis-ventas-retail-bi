"""Gráficos de los hallazgos para el README.

Lee las ventas limpias y guarda cuatro imágenes en docs/img/. Los números salen de los datos,
así que si cambian los datos se vuelven a generar con:
    python scripts/graficos_readme.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "docs" / "img"

AZUL, NARANJA, GRIS, TEXTO, SUAVE = "#2A78D6", "#EB6834", "#A7B1BE", "#1F2A44", "#6B7685"
plt.rcParams.update({
    "font.family": "Segoe UI", "font.size": 10, "text.color": TEXTO,
    "axes.edgecolor": "#D5DBE3", "axes.labelcolor": SUAVE, "xtick.color": SUAVE, "ytick.color": SUAVE,
    "axes.spines.top": False, "axes.axisbelow": True, "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": "#EEF1F5", "figure.dpi": 150, "savefig.bbox": "tight", "savefig.facecolor": "white",
})


def miles(x: float, decimales: int = 0) -> str:
    """Formato argentino: punto para miles y coma para decimales."""
    return f"{x:,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def titulos(ax, titulo: str, subtitulo: str) -> None:
    ax.set_title(titulo, loc="left", fontsize=13, fontweight="bold", pad=24)
    ax.text(0, 1.02, subtitulo, transform=ax.transAxes, fontsize=9.5, color=SUAVE)


def leer() -> tuple[pd.DataFrame, pd.DataFrame]:
    ventas = pd.read_csv(RAIZ / "datos_limpios" / "ventas_limpias.csv", parse_dates=["fecha"])
    locales = pd.read_csv(RAIZ / "datos" / "locales.csv", sep=";", parse_dates=["apertura"])
    return ventas.merge(locales[["local_id", "nombre", "canal", "apertura"]], on="local_id"), locales


def unicenter(v: pd.DataFrame) -> None:
    """Cochecitos P001 y P002 vendidos por día en Unicenter, con el quiebre marcado."""
    sel = v[(v["nombre"] == "Unicenter") & v["producto_id"].isin(["P001", "P002"])
            & v["fecha"].between("2026-09-15", "2026-10-31")]
    dias = sel.groupby("fecha")["cantidad"].sum().reindex(pd.date_range("2026-09-15", "2026-10-31"), fill_value=0)

    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.axvspan(pd.Timestamp("2026-10-07 12:00"), pd.Timestamp("2026-10-18 12:00"), color=NARANJA, alpha=0.12, lw=0)
    ax.bar(dias.index, dias.values, color=AZUL, width=0.75)
    ax.text(pd.Timestamp("2026-10-13"), dias.max() * 0.92, "Sin stock\n8 al 18 de octubre", ha="center", color=NARANJA, fontweight="bold")
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    titulos(ax, "Unicenter: once días sin sus dos cochecitos más vendidos",
            "Unidades diarias de P001 y P002 en Unicenter, de mediados de septiembre a fin de octubre de 2026")
    fig.savefig(SALIDA / "unicenter_quiebre.png")
    plt.close(fig)


def crecimiento(v: pd.DataFrame) -> None:
    """Crecimiento enero-noviembre 2026 contra 2025: en pesos, en unidades y en las mismas tiendas."""
    v = v[v["fecha"].dt.month <= 11]
    def crec(d: pd.DataFrame, col: str) -> float:
        g = d.groupby(d["fecha"].dt.year)[col].sum()
        return g[2026] / g[2025] - 1
    mismas = v[(v["canal"] == "Tienda") & (v["apertura"] < "2025-01-01")]
    datos = {"En pesos": crec(v, "importe"), "En unidades": crec(v, "cantidad"), "Unidades, mismas tiendas": crec(mismas, "cantidad")}

    fig, ax = plt.subplots(figsize=(8, 3.2))
    nombres, valores = list(datos), list(datos.values())
    barras = ax.barh(nombres[::-1], valores[::-1], color=[GRIS, AZUL, AZUL][::-1], height=0.55)
    for b, val in zip(barras, valores[::-1]):
        ax.text(b.get_width() + 0.008, b.get_y() + b.get_height() / 2, f"+{miles(val * 100, 1)}%", va="center", fontweight="bold")
    ax.set_xlim(0, max(valores) * 1.18)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0%}"))
    ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
    titulos(ax, "Crecieron 48% en pesos, pero las tiendas de siempre solo 2%",
            "Enero a noviembre de 2026 contra el mismo período de 2025. La diferencia es inflación, el local nuevo y el online")
    fig.savefig(SALIDA / "crecimiento_real.png")
    plt.close(fig)


def online(v: pd.DataFrame) -> None:
    """Participación del online en las ventas, por mes."""
    mes = v["fecha"].dt.to_period("M")
    total = v.groupby(mes)["importe"].sum()
    onl = v[v["canal"] == "Online"].groupby(mes)["importe"].sum()
    part = (onl / total).dropna()

    fig, ax = plt.subplots(figsize=(8, 3.2))
    x = part.index.to_timestamp()
    ax.plot(x, part.values, color=NARANJA, lw=2.5, marker="o", ms=3.5)
    ax.fill_between(x, part.values, color=NARANJA, alpha=0.08)
    ultimo = part.iloc[-1]
    ax.annotate(f"{miles(ultimo * 100, 1)}%", (x[-1], ultimo), xytext=(6, 0), textcoords="offset points", va="center",
                color=NARANJA, fontweight="bold")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"{y:.0%}"))
    ax.set_ylim(0, part.max() * 1.25)
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%m/%y"))
    titulos(ax, "El online ya es la sexta parte de las ventas",
            "Participación del canal online en las ventas en pesos, por mes. Los picos son Hot Sale y CyberMonday")
    fig.savefig(SALIDA / "online_participacion.png")
    plt.close(fig)


def cuotas() -> None:
    """Balance de la promoción de 6 cuotas, con los montos calculados en el notebook de preguntas."""
    costo, margen_extra = 21.0, 5.3
    fig, ax = plt.subplots(figsize=(8, 2.6))
    barras = ax.barh(["Margen de las ventas extra", "Costo de financiar las cuotas"], [margen_extra, costo],
                     color=[AZUL, NARANJA], height=0.5)
    for b in barras:
        ax.text(b.get_width() + 0.3, b.get_y() + b.get_height() / 2, f"${miles(b.get_width(), 1)} M", va="center", fontweight="bold")
    ax.set_xlim(0, costo * 1.2)
    ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:.0f} M"))
    titulos(ax, "La promo de 6 cuotas costó más de lo que dejó: unos $16 M de pérdida",
            "Julio de 2026. Casi todas las compras en cuotas eran de clientes que iban a comprar igual")
    fig.savefig(SALIDA / "cuotas_balance.png")
    plt.close(fig)


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    ventas, _ = leer()
    unicenter(ventas)
    crecimiento(ventas)
    online(ventas)
    cuotas()
    print("Gráficos guardados en", SALIDA)


if __name__ == "__main__":
    main()
