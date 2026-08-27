#!/usr/bin/env python3
# Dependencia opcional para copiar al portapapeles: pip install pyperclip
"""Genera contraseñas seguras y estima su fuerza."""

from __future__ import annotations

import argparse
import math
import secrets
import string
import sys
from typing import Optional, Sequence

try:
    import pyperclip
except ImportError:
    pyperclip = None  # type: ignore[assignment]


class PasswordGenerator:
    """Genera contraseñas y calcula una estimación sencilla de entropía."""

    @staticmethod
    def generate(length: int, uppercase: bool, numbers: bool, symbols: bool) -> str:
        """Genera una contraseña usando secrets y los conjuntos seleccionados."""
        alphabet = string.ascii_lowercase
        if uppercase:
            alphabet += string.ascii_uppercase
        if numbers:
            alphabet += string.digits
        if symbols:
            alphabet += "!@#$%^&*()-_=+[]{};:,.?/"
        if not alphabet or length < 1:
            raise ValueError("La longitud debe ser mayor que cero.")
        return "".join(secrets.choice(alphabet) for _ in range(length))

    @staticmethod
    def entropy(password: str, uppercase: bool, numbers: bool, symbols: bool) -> float:
        """Calcula una estimación de entropía en bits."""
        alphabet_size = len(string.ascii_lowercase)
        alphabet_size += len(string.ascii_uppercase) if uppercase else 0
        alphabet_size += len(string.digits) if numbers else 0
        alphabet_size += 29 if symbols else 0
        return len(password) * math.log2(alphabet_size)

    @staticmethod
    def strength(bits: float) -> str:
        """Clasifica la entropía estimada de la contraseña."""
        if bits < 28:
            return "Muy débil"
        if bits < 50:
            return "Débil"
        if bits < 80:
            return "Fuerte"
        return "Muy fuerte"


def build_parser() -> argparse.ArgumentParser:
    """Crea el parser del generador."""
    parser = argparse.ArgumentParser(description="Generador de contraseñas seguras.")
    parser.add_argument("--longitud", type=int, default=16, help="Longitud de la contraseña")
    parser.add_argument("--sin-mayusculas", action="store_true", help="No usa mayúsculas")
    parser.add_argument("--sin-numeros", action="store_true", help="No usa números")
    parser.add_argument("--sin-simbolos", action="store_true", help="No usa símbolos")
    parser.add_argument("--copiar", action="store_true", help="Copia la contraseña al portapapeles")
    return parser


def ask(prompt: str, default: str = "") -> str:
    """Solicita una respuesta sin interrumpir abruptamente el programa."""
    try:
        return input(prompt).strip() or default
    except (EOFError, KeyboardInterrupt):
        print("\nOperación cancelada.")
        return ""


def interactive_args() -> list[str]:
    """Recoge las opciones del modo interactivo."""
    length = ask("Longitud [16]: ", "16")
    result = ["--longitud", length]
    for flag, prompt in (("--sin-mayusculas", "¿Excluir mayúsculas? [s/N]: "), ("--sin-numeros", "¿Excluir números? [s/N]: "), ("--sin-simbolos", "¿Excluir símbolos? [s/N]: "), ("--copiar", "¿Copiar al portapapeles? [s/N]: ")):
        if ask(prompt).lower() in ("s", "si", "sí"):
            result.append(flag)
    return result


def copy_password(password: str) -> None:
    """Copia la contraseña si pyperclip está disponible."""
    if pyperclip is None:
        print("[AVISO] Para copiar instala la dependencia: pip install pyperclip")
        return
    try:
        pyperclip.copy(password)
        print("[OK] Contraseña copiada al portapapeles.")
    except Exception as error:
        print(f"[AVISO] No se pudo acceder al portapapeles: {error}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Genera y muestra una contraseña segura."""
    parser = build_parser()
    raw = list(argv) if argv is not None else sys.argv[1:]
    if not raw:
        raw = interactive_args()
    if not raw:
        return 0
    args = parser.parse_args(raw)
    try:
        password = PasswordGenerator.generate(args.longitud, not args.sin_mayusculas, not args.sin_numeros, not args.sin_simbolos)
        entropy = PasswordGenerator.entropy(password, not args.sin_mayusculas, not args.sin_numeros, not args.sin_simbolos)
        print(f"Contraseña: {password}")
        print(f"Entropía estimada: {entropy:.1f} bits ({PasswordGenerator.strength(entropy)})")
        if args.copiar:
            copy_password(password)
        return 0
    except (ValueError, TypeError) as error:
        print(f"[ERROR] {error}")
        return 1
    except Exception as error:
        print(f"[ERROR] No se pudo generar la contraseña: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
