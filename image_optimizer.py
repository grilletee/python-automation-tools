# pip install Pillow
#!/usr/bin/env python3
"""Comprime imágenes por lotes y permite convertirlas a WebP."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

try:
    from PIL import Image
except ImportError:
    Image = None  # type: ignore[assignment]

SUPPORTED = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def build_parser() -> argparse.ArgumentParser:
    """Crea el parser del optimizador."""
    parser = argparse.ArgumentParser(description="Optimiza imágenes por lotes.")
    parser.add_argument("ruta", nargs="?", help="Directorio de imágenes")
    parser.add_argument("--calidad", type=int, default=85, help="Calidad de salida entre 1 y 100")
    parser.add_argument("--webp", action="store_true", help="Convierte las imágenes a WebP")
    parser.add_argument("--salida", help="Directorio de salida; por defecto usa el directorio original")
    return parser


def ask(prompt: str, default: str = "") -> str:
    """Solicita un valor al usuario."""
    try:
        return input(prompt).strip() or default
    except (EOFError, KeyboardInterrupt):
        print("\nOperación cancelada.")
        return ""


def interactive_args() -> list[str]:
    """Recoge opciones para el modo interactivo."""
    source = ask("Directorio de imágenes: ")
    if not source:
        return []
    result = [source]
    quality = ask("Calidad [85]: ", "85")
    result.extend(("--calidad", quality))
    if ask("¿Convertir a WebP? [s/N]: ").lower() in ("s", "si", "sí"):
        result.append("--webp")
    output = ask("Directorio de salida (Enter para el original): ")
    if output:
        result.extend(("--salida", output))
    return result


def validate_directory(value: str) -> Optional[Path]:
    """Valida y devuelve un directorio."""
    try:
        path = Path(value).expanduser().resolve()
        if not path.is_dir():
            print(f"[ERROR] Directorio no válido: {path}")
            return None
        return path
    except OSError as error:
        print(f"[ERROR] No se pudo validar la ruta: {error}")
        return None


def optimize_image(source: Path, output_dir: Path, quality: int, to_webp: bool) -> bool:
    """Optimiza una imagen y guarda el resultado."""
    if Image is None:
        print("[ERROR] Falta Pillow. Instálalo con: pip install Pillow")
        return False
    destination = output_dir / (f"{source.stem}.webp" if to_webp else source.name)
    try:
        with Image.open(source) as image:
            if to_webp:
                image.convert("RGB").save(destination, "WEBP", quality=quality, method=6)
            elif source.suffix.lower() in {".jpg", ".jpeg"}:
                image.save(destination, quality=quality, optimize=True)
            elif source.suffix.lower() == ".png":
                image.save(destination, optimize=True)
            else:
                image.save(destination, optimize=True)
        print(f"[OK] {source.name} -> {destination.name}")
        return True
    except (OSError, ValueError) as error:
        print(f"[ERROR] No se pudo optimizar {source}: {error}")
        return False


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Ejecuta la optimización masiva."""
    parser = build_parser()
    raw = list(argv) if argv is not None else sys.argv[1:]
    if not raw:
        raw = interactive_args()
    if not raw:
        return 0
    args = parser.parse_args(raw)
    source = validate_directory(args.ruta)
    if source is None:
        return 1
    if not 1 <= args.calidad <= 100:
        print("[ERROR] La calidad debe estar entre 1 y 100.")
        return 1
    output_dir = Path(args.salida).expanduser().resolve() if args.salida else source
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        print(f"[ERROR] No se pudo crear la salida: {error}")
        return 1
    processed = 0
    for path in source.iterdir():
        if path.is_file() and path.suffix.lower() in SUPPORTED:
            processed += int(optimize_image(path, output_dir, args.calidad, args.webp))
    print(f"Imágenes procesadas correctamente: {processed}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"[ERROR] Error inesperado: {error}")
        raise SystemExit(1)
