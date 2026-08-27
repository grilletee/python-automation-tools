#!/usr/bin/env python3
"""Renombra archivos por lotes con una previsualización segura."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Optional, Sequence


def build_parser() -> argparse.ArgumentParser:
    """Crea el parser del renombrador."""
    parser = argparse.ArgumentParser(description="Renombrador masivo de archivos.")
    parser.add_argument("ruta", nargs="?", help="Directorio que contiene los archivos")
    parser.add_argument("--prefijo", default="", help="Texto que se añadirá al inicio")
    parser.add_argument("--sufijo", default="", help="Texto que se añadirá antes de la extensión")
    parser.add_argument("--buscar", default="", help="Texto o regex que se buscará")
    parser.add_argument("--reemplazar", default="", help="Texto de reemplazo")
    parser.add_argument("--regex", action="store_true", help="Trata buscar como expresión regular")
    parser.add_argument("--extension", help="Nueva extensión, por ejemplo .bak")
    parser.add_argument("--recursivo", action="store_true", help="Incluye subcarpetas")
    parser.add_argument("--dry-run", action="store_true", help="Solo muestra los cambios")
    return parser


def ask(prompt: str, default: str = "") -> str:
    """Solicita un valor al usuario."""
    try:
        value = input(prompt).strip()
        return value or default
    except (EOFError, KeyboardInterrupt):
        print("\nOperación cancelada.")
        return ""


def interactive_args() -> list[str]:
    """Recoge la configuración del modo interactivo."""
    ruta = ask("Directorio: ")
    if not ruta:
        return []
    result = [ruta, "--dry-run"]
    for flag, prompt in (("--prefijo", "Prefijo: "), ("--sufijo", "Sufijo: "), ("--buscar", "Buscar: "), ("--reemplazar", "Reemplazar: "), ("--extension", "Nueva extensión: ")):
        value = ask(prompt)
        if value:
            result.extend((flag, value))
    if ask("¿Buscar como regex? [s/N]: ").lower() in ("s", "si", "sí"):
        result.append("--regex")
    if ask("¿Incluir subcarpetas? [s/N]: ").lower() in ("s", "si", "sí"):
        result.append("--recursivo")
    return result


def validate_directory(value: str) -> Optional[Path]:
    """Valida y devuelve un directorio."""
    try:
        path = Path(value).expanduser().resolve()
        if not path.is_dir():
            print(f"[ERROR] No es un directorio válido: {path}")
            return None
        if not path.stat().st_mode:
            print(f"[ERROR] No se puede acceder al directorio: {path}")
            return None
        return path
    except OSError as error:
        print(f"[ERROR] No se pudo validar la ruta: {error}")
        return None


def make_name(path: Path, args: argparse.Namespace) -> str:
    """Construye el nuevo nombre de un archivo."""
    stem = path.stem
    if args.buscar:
        stem = re.sub(args.buscar, args.reemplazar, stem) if args.regex else stem.replace(args.buscar, args.reemplazar)
    stem = f"{args.prefijo}{stem}{args.sufijo}"
    suffix = args.extension or path.suffix
    if suffix and not suffix.startswith("."):
        suffix = f".{suffix}"
    return f"{stem}{suffix}"


def collect_changes(root: Path, args: argparse.Namespace) -> list[tuple[Path, Path]]:
    """Calcula los cambios de nombre sin modificar archivos."""
    iterator = root.rglob("*") if args.recursivo else root.glob("*")
    changes: list[tuple[Path, Path]] = []
    for path in iterator:
        try:
            if not path.is_file():
                continue
            new_path = path.with_name(make_name(path, args))
            if new_path != path:
                changes.append((path, new_path))
        except OSError as error:
            print(f"[ERROR] No se pudo procesar {path}: {error}")
    return changes


def apply_changes(changes: list[tuple[Path, Path]]) -> None:
    """Aplica los cambios evitando colisiones."""
    planned_sources = {source for source, _ in changes}
    for source, destination in changes:
        try:
            if destination.exists() and destination not in planned_sources:
                print(f"[OMITIDO] Ya existe: {destination}")
                continue
            source.rename(destination)
            print(f"[RENOMBRADO] {source.name} -> {destination.name}")
        except OSError as error:
            print(f"[ERROR] No se pudo renombrar {source}: {error}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Ejecuta el renombrador masivo."""
    parser = build_parser()
    raw = list(argv) if argv is not None else sys.argv[1:]
    if not raw:
        raw = interactive_args()
    if not raw:
        return 0
    args = parser.parse_args(raw)
    root = validate_directory(args.ruta)
    if root is None:
        return 1
    changes = collect_changes(root, args)
    if not changes:
        print("No hay archivos para renombrar.")
        return 0
    print("\nPrevisualización:")
    for source, destination in changes:
        print(f"  {source} -> {destination.name}")
    confirmation = ask("\n¿Aplicar estos cambios? [s/N]: ")
    if confirmation.lower() not in ("s", "si", "sí", "y", "yes"):
        print("Operación cancelada.")
        return 0
    apply_changes(changes)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"[ERROR] Error inesperado: {error}")
        raise SystemExit(1)
