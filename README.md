
# Prices-Monitor

Herramienta en Python para monitorear precios y disponibilidad en catálogos web, detectar cambios respecto a la ejecución anterior, generar un reporte en Excel con formato condicional y enviar alertas por Telegram cuando un producto baja de precio.

Utiliza `books.toscrape.com` como fuente de ejemplo, con los selectores aislados en `src/scraper.py` para adaptarlo fácilmente a cualquier otra tienda.

## Qué hace

- Recorre múltiples páginas del catálogo con pausas configurables y reintentos automáticos ante errores de red.
- Guarda un snapshot local (`data/ultimo_catalogo.csv`) para comparar ejecuciones sucesivas.
- Clasifica cada producto como `BAJO`, `SUBIO`, `NUEVO` o `SIN CAMBIO`.
- Exporta `data/reporte_precios.xlsx` con dos hojas (`Cambios` y `Catalogo_Completo`), filtros activos y resaltado por estado.
- Envía alertas por Telegram cuando hay bajadas de precio usando variables de entorno.
- Registra el historial de ejecuciones y errores en `logs/monitor.log`.

## Resultados

### Reporte en Excel

![Reporte de cambios en Excel](docs/reporte-excel.png)

### Alerta en Telegram

![Alerta de bajada de precio en Telegram](docs/alerta-telegram.jpg)

## Estructura

- `main.py`: punto de entrada, argumentos por terminal y configuración de logs.
- `src/scraper.py`: extracción paginada, limpieza de precios y sesión HTTP con reintentos.
- `src/comparator.py`: comparación contra el historial y generación del reporte Excel.
- `src/notifier.py`: envío de notificaciones mediante la API de Telegram.

## Configuración y uso

1. Clona el repositorio y crea el entorno virtual:

   ```bash
   git clone git@github.com:LigkoTS/Prices-Monitor.git
   cd Prices-Monitor
   python -m venv venv
   ```

Activa el entorno virtual e instala las dependencias:

Bash

# Windows (PowerShell)

.\venv\Scripts\Activate.ps1

# Linux / macOS

source venv/bin/activate

pip install -r requirements.txt
Configura las alertas de Telegram creando un archivo .env en la raíz (puedes tomar .env.example como referencia):

Fragmento de código
TELEGRAM_TOKEN=tu_token_de_botfather
TELEGRAM_CHAT_ID=tu_chat_id
Ejecuta el monitor:

Bash

# Ejecución estándar (5 páginas)

python main.py

# Opciones personalizadas por terminal

python main.py --paginas 3 --pausa 1.0 --sin-telegram
