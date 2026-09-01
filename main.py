#!/usr/bin/env python3
"""Menú central para las utilidades de automatización."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import NoReturn

TOOLS: tuple[tuple[str, str, str], ...] = (
    ("Generador de códigos QR", "qr-generator-cli/generador_qr.py", "qrcode"),
    ("Organizador de archivos", "auto-file-organizer/organizer.py", "tkinter"),
    ("Buscador de archivos duplicados", "duplicate-file-finder/duplicados.py", "duplicados"),
    ("Renombrador masivo", "bulk_renamer.py", "bulk_renamer"),
    ("Monitor y organizador de descargas", "folder_monitor.py", "folder_monitor"),
    ("Optimizador de imágenes", "image_optimizer.py", "image_optimizer"),
    ("Generador de contraseñas seguras", "password_generator.py", "password_generator"),
    ("Navaja suiza para PDFs", "pdf_toolkit.py", "pdf_toolkit"),
    ("Descargador universal de vídeo y audio", "video_downloader.py", "yt_dlp"),
    ("Gestor de copias de seguridad", "backup_manager.py", "backup_manager"),
)


def show_menu() -> None:
    """Muestra las herramientas disponibles."""
    print("\n" + "=" * 52)
    print("        PYTHON AUTOMATION TOOLS")
    print("=" * 52)
    for index, (name, _, _) in enumerate(TOOLS, start=1):
        print(f"{index}. {name}")
    print("0. Salir")
    print("=" * 52)


def read_choice() -> int | None:
    """Lee y valida la opción seleccionada."""
    try:
        value = input("Selecciona una opción: ").strip()
        choice = int(value)
        if 0 <= choice <= len(TOOLS):
            return choice
        print("[ERROR] Selecciona un número del menú.")
    except ValueError:
        print("[ERROR] Introduce un número válido.")
    except (EOFError, KeyboardInterrupt):
        print("\nSalida solicitada.")
        return 0
    return None


def run_tool(script: str) -> None:
    """Ejecuta una herramienta y espera antes de volver al menú."""
    path = Path(__file__).resolve().parent / script
    if not path.is_file():
        print(f"[ERROR] No se encontró la herramienta: {path}")
        return
    print(f"\nIniciando: {path.stem}\n")
    try:
        result = subprocess.run([sys.executable, str(path)], check=False)
        if result.returncode != 0:
            print(f"[AVISO] La herramienta terminó con código {result.returncode}.")
    except OSError as error:
        print(f"[ERROR] No se pudo iniciar la herramienta: {error}")
    try:
        input("\nPulsa Enter para volver al menú...")
    except (EOFError, KeyboardInterrupt):
        print()


def main() -> None:
    """Mantiene activo el menú central hasta elegir salir."""
    while True:
        show_menu()
        choice = read_choice()
        if choice is None:
            continue
        if choice == 0:
            print("Hasta pronto.")
            return
        run_tool(TOOLS[choice - 1][1])


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"[ERROR] Error inesperado en el menú: {error}")
