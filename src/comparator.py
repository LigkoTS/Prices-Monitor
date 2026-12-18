from pathlib import Path
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

DATA_DIR = Path("data")
HISTORIAL_CSV = DATA_DIR / "ultimo_catalogo.csv"
REPORTE_XLSX = DATA_DIR / "reporte_precios.xlsx"


def _aplicar_estilos_excel(ws) -> None:
    """Aplica formato visual profesional a una hoja de openpyxl."""
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    estilos_estado = {
        "BAJO": (
            PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"),
            Font(color="006100", bold=True),
        ),
        "SUBIO": (
            PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"),
            Font(color="9C0006", bold=True),
        ),
        "NUEVO": (
            PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid"),
            Font(color="1F4E78", bold=True),
        ),
    }

    # Estilo de encabezados
    headers = {}
    for col_idx, cell in enumerate(ws[1], start=1):
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        headers[cell.value] = col_idx

    # Congelar fila de encabezados y activar filtros
    ws.freeze_panes = "A2"
    if ws.max_column > 0:
        ws.auto_filter.ref = ws.dimensions

    col_estado = headers.get("estado")
    cols_numericas = [
        headers[c] for c in ("precio", "precio_anterior", "diferencia") if c in headers
    ]

    # Formato de filas de datos
    for row in range(2, ws.max_row + 1):
        for col_idx in cols_numericas:
            cell = ws.cell(row=row, column=col_idx)
            if isinstance(cell.value, (int, float)):
                cell.number_format = "#,##0.00"

        if col_estado:
            cell_estado = ws.cell(row=row, column=col_estado)
            cell_estado.alignment = Alignment(horizontal="center")
            if cell_estado.value in estilos_estado:
                fill, font = estilos_estado[cell_estado.value]
                cell_estado.fill = fill
                cell_estado.font = font

    # Ajuste automático del ancho de columnas (tope 50 para no estirar URLs)
    for col_idx in range(1, ws.max_column + 1):
        letra = get_column_letter(col_idx)
        max_len = 0
        for row in range(1, ws.max_row + 1):
            valor = ws.cell(row=row, column=col_idx).value
            if valor is not None:
                max_len = max(max_len, len(str(valor)))
        ws.column_dimensions[letra].width = min(max(max_len + 3, 12), 50)


def comparar_y_exportar(productos: list[dict]) -> dict:
    """Compara los precios actuales contra el último snapshot y genera un Excel formateado."""
    DATA_DIR.mkdir(exist_ok=True)
    df_actual = pd.DataFrame(productos)

    df_anterior = pd.DataFrame()
    if HISTORIAL_CSV.exists():
        try:
            df_anterior = pd.read_csv(HISTORIAL_CSV)
        except pd.errors.EmptyDataError:
            df_anterior = pd.DataFrame()

    if df_anterior.empty or not {"url", "precio"}.issubset(df_anterior.columns):
        df_resultado = df_actual.copy()
        df_resultado["precio_anterior"] = pd.NA
        df_resultado["diferencia"] = 0.0
        df_resultado["estado"] = "NUEVO"
    else:
        df_prev = df_anterior[["url", "precio"]].rename(
            columns={"precio": "precio_anterior"}
        )
        df_resultado = df_actual.merge(df_prev, on="url", how="left")
        df_resultado["diferencia"] = (
            df_resultado["precio"] - df_resultado["precio_anterior"]
        ).round(2)

        def clasificar(fila):
            if pd.isna(fila["precio_anterior"]):
                return "NUEVO"
            if fila["diferencia"] < 0:
                return "BAJO"
            if fila["diferencia"] > 0:
                return "SUBIO"
            return "SIN CAMBIO"

        df_resultado["estado"] = df_resultado.apply(clasificar, axis=1)

    # Guarda el snapshot limpio para la próxima ejecución
    df_actual.to_csv(HISTORIAL_CSV, index=False, encoding="utf-8-sig")

    # Filtra solo los productos con novedades para la primera hoja
    df_cambios = df_resultado[df_resultado["estado"].isin(["BAJO", "SUBIO", "NUEVO"])]

    with pd.ExcelWriter(REPORTE_XLSX, engine="openpyxl") as writer:
        df_cambios.to_excel(writer, sheet_name="Cambios", index=False)
        df_resultado.to_excel(writer, sheet_name="Catalogo_Completo", index=False)

        for ws in writer.sheets.values():
            _aplicar_estilos_excel(ws)

    return {
        "total": len(df_resultado),
        "bajaron": int((df_resultado["estado"] == "BAJO").sum()),
        "subieron": int((df_resultado["estado"] == "SUBIO").sum()),
        "nuevos": int((df_resultado["estado"] == "NUEVO").sum()),
        "archivo": str(REPORTE_XLSX),
    }