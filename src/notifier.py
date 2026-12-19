import html
import logging
import os

import requests

logger = logging.getLogger(__name__)


def enviar_alerta_telegram(productos_bajaron: list[dict]) -> None:
    """Envía un mensaje por Telegram con los productos que bajaron de precio."""
    if not productos_bajaron:
        return

    token = os.getenv("TELEGRAM_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        logger.warning("Faltan TELEGRAM_TOKEN o TELEGRAM_CHAT_ID en .env. Alerta omitida.")
        return

    lineas = ["<b>📉 Alerta de bajada de precios</b>\n"]
    for p in productos_bajaron[:10]:
        titulo = html.escape(str(p["titulo"]))
        url_producto = html.escape(str(p["url"]))
        precio_anterior = float(p["precio_anterior"])
        precio_actual = float(p["precio"])
        diferencia = abs(float(p["diferencia"]))
        porcentaje = (diferencia / precio_anterior) * 100 if precio_anterior > 0 else 0.0

        lineas.append(
            f"• <b>{titulo}</b>\n"
            f"  Antes: £{precio_anterior:.2f} → Ahora: £{precio_actual:.2f}\n"
            f"  Descuento: <b>-{porcentaje:.1f}%</b> (-£{diferencia:.2f})\n"
            f"  {url_producto}"
        )

    if len(productos_bajaron) > 10:
        lineas.append(f"\n...y {len(productos_bajaron) - 10} productos más en el Excel.")

    url_api = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": "\n".join(lineas),
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }

    try:
        resp = requests.post(url_api, json=payload, timeout=10)
        resp.raise_for_status()
        logger.info("Alerta de Telegram enviada (%d bajadas).", len(productos_bajaron))
    except requests.RequestException as e:
        logger.error("No se pudo enviar la alerta por Telegram: %s", e)