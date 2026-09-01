#!/usr/bin/env python3

from __future__ import annotations

import argparse
import shutil
import tarfile
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterator


ArchiveFormat = str


def build_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos del gestor."""
    parser = argparse.ArgumentParser(description="Gestor de copias de seguridad.")
    parser.add_argument("origen", nargs="?", help="Directorio que se respaldará.")
    parser.add_argument("destino", nargs="?", help="Directorio donde se guardará la copia.")
    parser.add_argument("-f", "--formato", choices=("zip", "tar.gz"), help="Formato del archivo.")
    parser.add_argument("-d", "--dias", type=int, help="Días de conservación de copias antiguas.")
    return parser


def read_interactive_options() -> tuple[str, str, ArchiveFormat, int]:
    """Solicita los parámetros del respaldo mediante input()."""
    source = input("Directorio origen: ").strip()
    destination = input("Directorio destino [.]: ").strip() or "."
    format_value = input("Formato [zip/tar.gz, por defecto zip]: ").strip().lower() or "zip"
    days_value = input("Conservar copias durante días [7]: ").strip() or "7"
    return source, destination, format_value, int(days_value)


def archive_files(source: Path, archive: Path, archive_format: ArchiveFormat) -> None:
    """Comprime el directorio origen en el formato seleccionado."""
    if archive_format == "zip":
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zip_file:
            for path in source.rglob("*"):
                if path.is_file():
                    zip_file.write(path, path.relative_to(source.parent))
        return
    with tarfile.open(archive, "w:gz") as tar_file:
        tar_file.add(source, arcname=source.name)


def iter_backups(destination: Path, prefix: str, archive_format: ArchiveFormat) -> Iterator[Path]:
    """Itera sobre las copias del origen y formato indicados."""
    suffix = ".zip" if archive_format == "zip" else ".tar.gz"
    yield from destination.glob(f"backup_{prefix}_*{suffix}")


def rotate_backups(destination: Path, prefix: str, archive_format: ArchiveFormat, days: int) -> int:
    """Elimina copias cuyo tiempo de modificación supera la retención."""
    cutoff = datetime.now().timestamp() - timedelta(days=days).total_seconds()
    removed = 0
    for backup in iter_backups(destination, prefix, archive_format):
        try:
            if backup.stat().st_mtime < cutoff:
                backup.unlink()
                removed += 1
        except OSError as error:
            print(f"[AVISO] No se pudo eliminar {backup.name}: {error}")
    return removed


def create_backup(source_value: str, destination_value: str, archive_format: ArchiveFormat, days: int) -> bool:
    """Crea una copia fechada y aplica la rotación configurada."""
    source = Path(source_value).expanduser().resolve()
    destination = Path(destination_value).expanduser().resolve()
    if not source.is_dir():
        print(f"[ERROR] El directorio origen no existe o no es válido: {source}")
        return False
    if archive_format not in {"zip", "tar.gz"}:
        print("[ERROR] El formato debe ser zip o tar.gz.")
        return False
    if days < 0:
        print("[ERROR] Los días de retención no pueden ser negativos.")
        return False

    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    archive = destination / f"backup_{source.name}_{timestamp}.{archive_format}"
    try:
        destination.mkdir(parents=True, exist_ok=True)
        print(f"Creando copia: {archive}")
        archive_files(source, archive, archive_format)
        removed = rotate_backups(destination, source.name, archive_format, days)
        print(f"[OK] Copia creada correctamente: {archive}")
        print(f"[OK] Copias antiguas eliminadas: {removed}")
        return True
    except (PermissionError, OSError, shutil.Error) as error:
        print(f"[ERROR] No se pudo crear la copia. Comprueba permisos y espacio en disco: {error}")
    except Exception as error:
        print(f"[ERROR] Error inesperado durante el respaldo: {error}")
    return False


def main() -> None:
    """Ejecuta la interfaz CLI o el menú interactivo."""
    args = build_parser().parse_args()
    if not any((args.origen, args.destino, args.formato, args.dias is not None)):
        try:
            source, destination, archive_format, days = read_interactive_options()
        except (ValueError, EOFError, KeyboardInterrupt) as error:
            print(f"\n[ERROR] Entrada no válida o salida solicitada: {error}")
            return
    else:
        if not args.origen or not args.destino or not args.formato or args.dias is None:
            print("[ERROR] En modo CLI debes indicar origen, destino, formato y días.")
            return
        source, destination, archive_format, days = args.origen, args.destino, args.formato, args.dias
    create_backup(source, destination, archive_format, days)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"[ERROR] Error inesperado: {error}")
