#!/usr/bin/env python3
"""Organiza archivos por extensión y puede vigilar una carpeta."""

from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path
from typing import Optional, Sequence

CATEGORIES: dict[str, set[str]] = {
    "Imagenes": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"},
    "PDFs": {".pdf"},
    "Videos": {".mp4", ".mov", ".avi", ".mkv", ".webm"},
    "Audio": {".mp3", ".wav", ".flac", ".ogg"},
    "Ejecutables": {".exe", ".msi", ".bat", ".cmd", ".sh"},
    "Comprimidos": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Documentos": {".doc", ".docx", ".txt", ".odt", ".rtf"},
    "HojasCalculo": {".xls", ".xlsx", ".csv"},
}


def build_parser() -> argparse.ArgumentParser:
    """Crea el parser del organizador."""
    parser = argparse.ArgumentParser(description="Organiza archivos por extensión.")
    parser.add_argument("origen", nargs="?", help="Carpeta que se vigilará")
    parser.add_argument("--watch", action="store_true", help="Mantiene el proceso vigilando")
    parser.add_argument("--intervalo", type=float, default=2.0, help="Segundos entre revisiones")
    return parser


def classify(path: Path) -> str:
    """Devuelve la categoría de un archivo."""
    suffix = path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if suffix in extensions:
            return category
    return "Otros"


def unique_destination(destination: Path) -> Path:
    """Genera una ruta libre para evitar sobrescrituras."""
    if not destination.exists():
        return destination
    counter = 1
    while True:
        candidate = destination.with_name(f"{destination.stem}({counter}){destination.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def organize_once(source: Path) -> int:
    """Organiza los archivos actuales de una carpeta."""
    moved = 0
    try:
        entries = list(source.iterdir())
    except OSError as error:
        print(f"[ERROR] No se pudo leer {source}: {error}")
        return 0
    for path in entries:
        try:
            if not path.is_file() or path.is_symlink():
                continue
            target_dir = source / classify(path)
            target_dir.mkdir(exist_ok=True)
            target = unique_destination(target_dir / path.name)
            shutil.move(str(path), str(target))
            print(f"[MOVIDO] {path.name} -> {target.relative_to(source)}")
            moved += 1
        except OSError as error:
            print(f"[ERROR] No se pudo mover {path}: {error}")
    return moved


def ask(prompt: str) -> str:
    """Solicita una respuesta y controla la cancelación."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nOperación cancelada.")
        return ""


def interactive_args() -> list[str]:
    """Recoge opciones para el modo interactivo."""
    source = ask("Carpeta de origen: ")
    if not source:
        return []
    result = [source]
    if ask("¿Activar modo monitor? [s/N]: ").lower() in ("s", "si", "sí"):
        result.append("--watch")
    return result


def validate_source(value: str) -> Optional[Path]:
    """Valida la carpeta de origen."""
    try:
        source = Path(value).expanduser().resolve()
        if not source.is_dir():
            print(f"[ERROR] Carpeta no válida: {source}")
            return None
        return source
    except OSError as error:
        print(f"[ERROR] No se pudo validar la carpeta: {error}")
        return None


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Ejecuta la organización puntual o continua."""
    parser = build_parser()
    raw = list(argv) if argv is not None else sys.argv[1:]
    if not raw:
        raw = interactive_args()
    if not raw:
        return 0
    args = parser.parse_args(raw)
    source = validate_source(args.origen)
    if source is None:
        return 1
    if not args.watch:
        organize_once(source)
        return 0
    print(f"Vigilando {source}. Pulsa Ctrl+C para salir.")
    try:
        while True:
            organize_once(source)
            time.sleep(max(args.intervalo, 0.1))
    except KeyboardInterrupt:
        print("\nMonitor detenido.")
    except Exception as error:
        print(f"[ERROR] El monitor se detuvo: {error}")
        return 1
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"[ERROR] Error inesperado: {error}")
        raise SystemExit(1)
