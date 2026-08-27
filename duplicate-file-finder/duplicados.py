#!/usr/bin/env python3
"""Busca y gestiona archivos duplicados desde la terminal."""

from __future__ import annotations

import argparse
import hashlib
import logging
import os
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterator, Optional, Sequence

CHUNK_SIZE: int = 1024 * 1024
DEFAULT_LOG: str = "duplicados.log"


@dataclass(frozen=True)
class DuplicateGroup:
    """Representa un grupo de archivos con el mismo contenido."""

    original: Path
    duplicates: tuple[Path, ...]
    size: int

    @property
    def reclaimable_bytes(self) -> int:
        """Calcula los bytes recuperables del grupo."""
        return self.size * len(self.duplicates)


class DuplicateFileManager:
    """Escanea, resume y gestiona archivos duplicados mediante SHA-256."""

    def __init__(self, root: Path, log_path: Path = Path(DEFAULT_LOG)) -> None:
        """Inicializa el gestor de archivos."""
        self.root: Path = root
        self.log_path: Path = log_path
        self.logger: logging.Logger = logging.getLogger("duplicados")

    def validate_root(self) -> None:
        """Comprueba que la ruta raíz sea válida y accesible."""
        if not self.root.exists():
            raise ValueError(f"La ruta no existe: {self.root}")
        if not self.root.is_dir():
            raise ValueError(f"La ruta no es un directorio: {self.root}")
        if not os.access(self.root, os.R_OK):
            raise PermissionError(f"No hay permisos de lectura para: {self.root}")

    def iter_files(self) -> Iterator[Path]:
        """Recorre y devuelve los archivos legibles del directorio."""
        for path in self.root.rglob("*"):
            try:
                if path.is_file() and not path.is_symlink() and os.access(path, os.R_OK):
                    yield path
            except OSError as error:
                self.logger.warning("No se pudo inspeccionar %s: %s", path, error)

    @staticmethod
    def file_hash(path: Path) -> str:
        """Calcula el SHA-256 de un archivo por bloques."""
        digest = hashlib.sha256()
        with path.open("rb") as file_handle:
            while chunk := file_handle.read(CHUNK_SIZE):
                digest.update(chunk)
        return digest.hexdigest()

    def find_duplicates(self) -> list[DuplicateGroup]:
        """Busca archivos duplicados agrupándolos por tamaño y hash."""
        by_size: dict[int, list[Path]] = {}
        for path in self.iter_files():
            try:
                by_size.setdefault(path.stat().st_size, []).append(path)
            except OSError as error:
                self.logger.warning("No se pudo leer el tamaño de %s: %s", path, error)

        groups: list[DuplicateGroup] = []
        candidates = [paths for paths in by_size.values() if len(paths) > 1]
        total_candidates = sum(len(paths) for paths in candidates)
        processed = 0
        self.logger.info("Analizando %d archivos candidatos...", total_candidates)

        for paths in candidates:
            by_hash: dict[str, list[Path]] = {}
            for path in paths:
                try:
                    by_hash.setdefault(self.file_hash(path), []).append(path)
                    processed += 1
                    self.logger.info("Progreso: %d/%d", processed, total_candidates)
                except OSError as error:
                    self.logger.warning("No se pudo calcular el hash de %s: %s", path, error)
            for same_hash in by_hash.values():
                if len(same_hash) > 1:
                    ordered = sorted(same_hash, key=lambda item: (item.stat().st_mtime_ns, str(item)))
                    groups.append(DuplicateGroup(ordered[0], tuple(ordered[1:]), ordered[0].stat().st_size))
        return groups

    @staticmethod
    def format_size(size: int) -> str:
        """Convierte una cantidad de bytes a un formato legible."""
        value = float(size)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if value < 1024 or unit == "TB":
                return f"{value:.2f} {unit}"
            value /= 1024
        return f"{size} B"

    def write_log(self, action: str, source: Path, destination: Optional[Path] = None) -> None:
        """Añade una operación al archivo de log."""
        try:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().isoformat(timespec="seconds")
            detail = f" -> {destination}" if destination else ""
            with self.log_path.open("a", encoding="utf-8") as log_file:
                log_file.write(f"[{timestamp}] {action}: {source}{detail}\n")
        except OSError as error:
            self.logger.error("No se pudo escribir el log %s: %s", self.log_path, error)

    def quarantine(self, path: Path, quarantine_dir: Path) -> Path:
        """Mueve un duplicado a cuarentena sin sobrescribir archivos."""
        quarantine_dir.mkdir(parents=True, exist_ok=True)
        destination = quarantine_dir / path.name
        counter = 1
        while destination.exists():
            destination = quarantine_dir / f"{path.stem}_{counter}{path.suffix}"
            counter += 1
        shutil.move(str(path), str(destination))
        self.write_log("MOVIDO A CUARENTENA", path, destination)
        return destination

    def remove(self, path: Path) -> None:
        """Elimina un duplicado y registra la operación."""
        path.unlink()
        self.write_log("ELIMINADO", path)


def create_parser() -> argparse.ArgumentParser:
    """Crea el parser de argumentos del modo CLI."""
    parser = argparse.ArgumentParser(description="Busca y gestiona archivos duplicados.")
    parser.add_argument("ruta", nargs="?", help="Directorio que se analizará")
    parser.add_argument("--accion", choices=("eliminar", "cuarentena", "ninguna"), default=None)
    parser.add_argument("--cuarentena", default=None, help="Directorio destino de cuarentena")
    parser.add_argument("--log", default=DEFAULT_LOG, help="Ruta del archivo de registro")
    return parser


def ask_nonempty(prompt: str) -> str:
    """Solicita una entrada de texto válida y permite reintentos."""
    while True:
        try:
            value = input(prompt).strip()
            if value:
                return value
            print("⚠️ La entrada no puede estar vacía.")
        except (EOFError, KeyboardInterrupt):
            print("\nOperación cancelada por el usuario.")
            return ""


def interactive_options() -> tuple[Optional[str], Optional[str], str, str]:
    """Recoge la configuración del modo interactivo."""
    root = ask_nonempty("Directorio a escanear: ")
    if not root:
        return None, None, DEFAULT_LOG, DEFAULT_LOG
    print("\nAcción: 1) No hacer nada  2) Eliminar  3) Mover a cuarentena")
    choices = {"1": "ninguna", "2": "eliminar", "3": "cuarentena"}
    while True:
        choice = ask_nonempty("Selecciona una opción [1-3]: ")
        if choice in choices:
            break
        print("⚠️ Opción no válida.")
    quarantine = ask_nonempty("Carpeta de cuarentena: ") if choices[choice] == "cuarentena" else ""
    log = input(f"Archivo de log [{DEFAULT_LOG}]: ").strip() or DEFAULT_LOG
    return root, choices[choice], quarantine, log


def run(args: argparse.Namespace) -> int:
    """Ejecuta el escaneo y la acción elegida por el usuario."""
    root_value = args.ruta
    action = args.accion
    quarantine_value = args.cuarentena
    log_value = args.log
    if not root_value:
        root_value, action, quarantine_value, log_value = interactive_options()
    if not root_value or not action:
        return 0

    manager = DuplicateFileManager(Path(root_value).expanduser().resolve(), Path(log_value).expanduser())
    try:
        manager.validate_root()
        groups = manager.find_duplicates()
        duplicate_count = sum(len(group.duplicates) for group in groups)
        reclaimable = sum(group.reclaimable_bytes for group in groups)
        print(f"\n[OK] Grupos duplicados: {len(groups)}")
        print(f"[OK] Archivos duplicados: {duplicate_count}")
        print(f"[ESPACIO] Recuperable: {manager.format_size(reclaimable)}")
        for group in groups:
            print(f"\nOriginal (más antiguo): {group.original}")
            for duplicate in group.duplicates:
                print(f"  Duplicado: {duplicate}")

        if action == "ninguna" or not groups:
            return 0
        if action == "cuarentena":
            quarantine_dir = Path(quarantine_value or "cuarentena").expanduser().resolve()
            if quarantine_dir == manager.root or manager.root in quarantine_dir.parents:
                print("[ERROR] La cuarentena no puede estar dentro del directorio escaneado.")
                return 1
        confirmation = input("\n¿Confirmas la operación? [s/N]: ").strip().lower()
        if confirmation not in ("s", "si", "sí", "y", "yes"):
            print("Operación cancelada. No se modificó ningún archivo.")
            return 0
        for group in groups:
            for duplicate in group.duplicates:
                try:
                    if action == "eliminar":
                        manager.remove(duplicate)
                        print(f"[ELIMINADO] {duplicate}")
                    else:
                        destination = manager.quarantine(duplicate, quarantine_dir)
                        print(f"[CUARENTENA] {duplicate} -> {destination}")
                except OSError as error:
                    print(f"[ERROR] No se pudo gestionar {duplicate}: {error}")
        print(f"\nRegistro guardado en: {manager.log_path}")
        return 0
    except (ValueError, PermissionError, OSError) as error:
        print(f"[ERROR] {error}")
        return 1
    except Exception as error:
        print(f"[ERROR] Error inesperado controlado: {error}")
        return 1


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Inicia la aplicación."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    return run(create_parser().parse_args(argv))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nOperación cancelada por el usuario.")
        sys.exit(0)
