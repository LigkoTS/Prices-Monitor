import logging
import re
import time
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

logger = logging.getLogger(__name__)


def limpiar_precio(texto_precio: str) -> float:
    """Convierte un texto como '£51.77' en el float 51.77."""
    coincidencia = re.search(r"(\d+(?:\.\d+)?)", texto_precio)
    if not coincidencia:
        raise ValueError(f"No se pudo interpretar el precio: {texto_precio}")
    return float(coincidencia.group(1))


def extraer_pagina(url: str = BASE_URL) -> tuple[list[dict], str | None]:
    """Extrae productos de una página y devuelve también la URL de la página siguiente."""
    respuesta = requests.get(url, headers=HEADERS, timeout=15)
    respuesta.raise_for_status()
    respuesta.encoding = "utf-8"

    soup = BeautifulSoup(respuesta.text, "html.parser")
    tarjetas = soup.select("article.product_pod")
    fecha_extraccion = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    productos = []
    for tarjeta in tarjetas:
        enlace = tarjeta.select_one("h3 a")
        precio_el = tarjeta.select_one("p.price_color")
        stock_el = tarjeta.select_one("p.instock.availability")

        if not (enlace and precio_el and stock_el):
            continue

        productos.append(
            {
                "titulo": enlace.get("title", "").strip(),
                "precio": limpiar_precio(precio_el.text),
                "disponibilidad": stock_el.text.strip(),
                "url": urljoin(url, enlace.get("href", "")),
                "fecha": fecha_extraccion,
            }
        )

    boton_siguiente = soup.select_one("li.next a")
    siguiente_url = (
        urljoin(url, boton_siguiente["href"]) if boton_siguiente else None
    )

    return productos, siguiente_url


def extraer_catalogo(max_paginas: int = 5, pausa: float = 0.5) -> list[dict]:
    """Recorre múltiples páginas del catálogo respetando una pausa entre requests."""
    todos_los_productos = []
    url_actual = BASE_URL
    pagina = 1

    while url_actual and pagina <= max_paginas:
        logger.info("Extrayendo página %d: %s", pagina, url_actual)
        try:
            productos, siguiente_url = extraer_pagina(url_actual)
            todos_los_productos.extend(productos)
            logger.info("Página %d completada (%d productos).", pagina, len(productos))
        except requests.RequestException as e:
            logger.error("Error de red en página %d (%s): %s", pagina, url_actual, e)
            break

        url_actual = siguiente_url
        pagina += 1

        if url_actual and pagina <= max_paginas:
            time.sleep(pausa)

    return todos_los_productos