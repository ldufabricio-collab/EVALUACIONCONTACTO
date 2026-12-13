"""Punto de entrada del programa.

Uso:
    python main.py              # modo normal (guarda en datos/bienestar.json)
    python main.py --demo       # datos de ejemplo en memoria (no guarda nada)
    python main.py --recorrido  # recorrido automático de todas las funciones
"""

import sys

from bienestar_digital.interfaz_cli import main

if __name__ == "__main__":
    sys.exit(main())
