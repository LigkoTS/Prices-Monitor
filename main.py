import logging
from pathlib import Path

from dotenv import load_dotenv

from src.comparator import comparar_y_exportar
from src.notifier import enviar_alerta_telegram
from src.scraper import extraer_catalogo


def configurar_logs():
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler("logs/monitor.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def main():
    load_dotenv()
    configurar_logs()
    logging.info("Iniciando monitoreo de precios...")

    productos = extraer_catalogo(max_paginas=5, pausa=0.5)

    if not productos:
        logging.warning("No se extrajo ningún producto. Proceso detenido.")
        return

    resumen = comparar_y_exportar(productos)

    logging.info(
        "Proceso terminado (%d productos) | Bajaron: %d | Subieron: %d | Nuevos: %d",
        resumen["total"],
        resumen["bajaron"],
        resumen["subieron"],
        resumen["nuevos"],
    )
    logging.info("Reporte generado en: %s", resumen["archivo"])

    if resumen["bajaron"] > 0:
        enviar_alerta_telegram(resumen["productos_bajaron"])


if __name__ == "__main__":
    main()