#!/usr/bin/env python3
# Dependencia necesaria: pip install pypdf
"""Navaja suiza para unir, dividir y extraer texto de archivos PDF."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    PdfReader = None  # type: ignore[assignment,misc]
    PdfWriter = None  # type: ignore[assignment,misc]


class PdfToolkit:
    """Agrupa las operaciones habituales sobre archivos PDF."""

    @staticmethod
    def merge(files: list[Path], output: Path) -> int:
        """Une varios PDF en un único archivo."""
        if PdfReader is None or PdfWriter is None:
            raise RuntimeError("Falta pypdf. Instálalo con: pip install pypdf")
        writer = PdfWriter()
        pages = 0
        for path in files:
            reader = PdfReader(str(path))
            for page in reader.pages:
                writer.add_page(page)
                pages += 1
        with output.open("wb") as handle:
            writer.write(handle)
        return pages

    @staticmethod
    def split(source: Path, output_dir: Path) -> int:
        """Guarda cada página de un PDF en un archivo separado."""
        if PdfReader is None or PdfWriter is None:
            raise RuntimeError("Falta pypdf. Instálalo con: pip install pypdf")
        reader = PdfReader(str(source))
        output_dir.mkdir(parents=True, exist_ok=True)
        for index, page in enumerate(reader.pages, start=1):
            writer = PdfWriter()
            writer.add_page(page)
            with (output_dir / f"{source.stem}_pagina_{index}.pdf").open("wb") as handle:
                writer.write(handle)
        return len(reader.pages)

    @staticmethod
    def extract_text(source: Path, output: Path) -> int:
        """Extrae el texto de todas las páginas de un PDF."""
        if PdfReader is None:
            raise RuntimeError("Falta pypdf. Instálalo con: pip install pypdf")
        reader = PdfReader(str(source))
        with output.open("w", encoding="utf-8") as handle:
            for index, page in enumerate(reader.pages, start=1):
                handle.write(f"--- Página {index} ---\n")
                handle.write(page.extract_text() or "")
                handle.write("\n\n")
        return len(reader.pages)


def build_parser() -> argparse.ArgumentParser:
    """Crea el parser de operaciones PDF."""
    parser = argparse.ArgumentParser(description="Herramientas para archivos PDF.")
    subparsers = parser.add_subparsers(dest="operacion")
    merge = subparsers.add_parser("unir", help="Une varios PDF")
    merge.add_argument("entrada", nargs="+", help="PDF de entrada o carpeta")
    merge.add_argument("salida", help="PDF final")
    split = subparsers.add_parser("dividir", help="Divide un PDF por páginas")
    split.add_argument("entrada")
    split.add_argument("salida")
    extract = subparsers.add_parser("texto", help="Extrae texto de un PDF")
    extract.add_argument("entrada")
    extract.add_argument("salida")
    return parser


def ask(prompt: str) -> str:
    """Solicita una respuesta y controla la cancelación."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nOperación cancelada.")
        return ""


def interactive_args() -> list[str]:
    """Recoge la operación PDF en modo interactivo."""
    operation = ask("Operación (unir/dividir/texto): ").lower()
    if operation not in ("unir", "dividir", "texto"):
        print("[ERROR] Operación no válida.")
        return []
    if operation == "unir":
        inputs = ask("PDFs o carpeta, separados por comas: ")
        output = ask("PDF de salida: ")
        return [operation, *[item.strip() for item in inputs.split(",") if item.strip()], output]
    return [operation, ask("PDF de entrada: "), ask("Ruta de salida: ")]


def resolve_merge_inputs(values: list[str]) -> list[Path]:
    """Resuelve archivos PDF y carpetas recibidos para unir."""
    files: list[Path] = []
    for value in values:
        path = Path(value).expanduser().resolve()
        if path.is_dir():
            files.extend(sorted(item for item in path.glob("*.pdf") if item.is_file()))
        elif path.is_file() and path.suffix.lower() == ".pdf":
            files.append(path)
        else:
            raise ValueError(f"Entrada PDF no válida: {path}")
    if not files:
        raise ValueError("No se encontraron archivos PDF para unir.")
    return files


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Ejecuta una operación sobre archivos PDF."""
    parser = build_parser()
    raw = list(argv) if argv is not None else sys.argv[1:]
    if not raw:
        raw = interactive_args()
    if not raw:
        return 0
    args = parser.parse_args(raw)
    try:
        if args.operacion == "unir":
            files = resolve_merge_inputs(args.entrada)
            output = Path(args.salida).expanduser().resolve()
            if output in files:
                raise ValueError("El archivo de salida no puede ser uno de los archivos de entrada.")
            output.parent.mkdir(parents=True, exist_ok=True)
            pages = PdfToolkit.merge(files, output)
            print(f"[OK] Se unieron {len(files)} PDF y {pages} páginas en {output}")
        elif args.operacion == "dividir":
            source = Path(args.entrada).expanduser().resolve()
            pages = PdfToolkit.split(source, Path(args.salida).expanduser().resolve())
            print(f"[OK] Se generaron {pages} archivos de página.")
        elif args.operacion == "texto":
            source = Path(args.entrada).expanduser().resolve()
            output = Path(args.salida).expanduser().resolve()
            output.parent.mkdir(parents=True, exist_ok=True)
            pages = PdfToolkit.extract_text(source, output)
            print(f"[OK] Texto extraído de {pages} páginas en {output}")
        else:
            parser.print_help()
        return 0
    except (OSError, ValueError, RuntimeError, IndexError) as error:
        print(f"[ERROR] {error}")
        return 1
    except Exception as error:
        print(f"[ERROR] PDF no válido o dañado: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
