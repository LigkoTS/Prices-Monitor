from src.scraper import extraer_pagina


def main():
    print("Extrayendo productos...")
    try:
        productos = extraer_pagina()
    except Exception as e:
        print(f"Error al extraer datos: {e}")
        return

    print(f"Se extrajeron {len(productos)} productos.\n")
    for p in productos[:5]:
        print(f"- {p['titulo']} | £{p['precio']:.2f} | {p['disponibilidad']}")


if __name__ == "__main__":
    main()