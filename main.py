from src.scraper import extraer_pagina
from src.comparator import comparar_y_exportar


def main():
    print("Extrayendo productos...")
    try:
        productos = extraer_pagina()
    except Exception as e:
        print(f"Error al extraer datos: {e}")
        return

    resumen = comparar_y_exportar(productos)

    print(f"\nProceso terminado ({resumen['total']} productos analizados):")
    print(f"  - Bajaron de precio: {resumen['bajaron']}")
    print(f"  - Subieron de precio: {resumen['subieron']}")
    print(f"  - Nuevos: {resumen['nuevos']}")
    print(f"  - Reporte generado en: {resumen['archivo']}")


if __name__ == "__main__":
    main()