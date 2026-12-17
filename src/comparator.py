from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")
HISTORIAL_CSV = DATA_DIR / "ultimo_catalogo.csv"
REPORTE_XLSX = DATA_DIR / "reporte_precios.xlsx"


def comparar_y_exportar(productos: list[dict]) -> dict:
    """Compara los precios actuales contra el último snapshot y genera un Excel."""
    DATA_DIR.mkdir(exist_ok=True)
    df_actual = pd.DataFrame(productos)

    if not HISTORIAL_CSV.exists():
        df_actual["precio_anterior"] = pd.NA
        df_actual["diferencia"] = 0.0
        df_actual["estado"] = "NUEVO"
        df_resultado = df_actual
    else:
        df_anterior = pd.read_csv(HISTORIAL_CSV)[["url", "precio"]].rename(
            columns={"precio": "precio_anterior"}
        )
        df_resultado = df_actual.merge(df_anterior, on="url", how="left")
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

    return {
        "total": len(df_resultado),
        "bajaron": int((df_resultado["estado"] == "BAJO").sum()),
        "subieron": int((df_resultado["estado"] == "SUBIO").sum()),
        "nuevos": int((df_resultado["estado"] == "NUEVO").sum()),
        "archivo": str(REPORTE_XLSX),
    }