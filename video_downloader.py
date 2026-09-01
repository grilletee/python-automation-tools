#!/usr/bin/env python3
# Dependencia: pip install yt-dlp

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

try:
    import yt_dlp
except ImportError:
    yt_dlp = None  # type: ignore[assignment]


def build_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos de la herramienta."""
    parser = argparse.ArgumentParser(description="Descargador universal de vídeo y audio.")
    parser.add_argument("url", nargs="?", help="URL del vídeo o contenido multimedia.")
    parser.add_argument("-m", "--modo", choices=("video", "audio"), help="Modo de descarga.")
    parser.add_argument("-d", "--destino", default=".", help="Carpeta de destino (por defecto: actual).")
    return parser


def read_interactive_options() -> tuple[str, str, str]:
    """Solicita URL, modo y destino mediante el menú interactivo."""
    url = input("URL del vídeo o audio: ").strip()
    print("1. Vídeo\n2. Audio MP3")
    mode_value = input("Selecciona el modo [1]: ").strip() or "1"
    mode = "video" if mode_value == "1" else "audio" if mode_value == "2" else ""
    destination = input("Carpeta de destino [.]: ").strip() or "."
    return url, mode, destination


def progress_hook(status: dict[str, Any]) -> None:
    """Muestra el progreso de la descarga en la terminal."""
    if status.get("status") == "downloading":
        percent = status.get("_percent_str", "?")
        speed = status.get("_speed_str", "?")
        eta = status.get("_eta_str", "?")
        print(f"\rDescargando: {percent} | Velocidad: {speed} | Restante: {eta}", end="", flush=True)
    elif status.get("status") == "finished":
        print("\nProcesando archivo descargado...")


def download_media(url: str, mode: str, destination: str) -> bool:
    """Descarga vídeo o extrae audio MP3 usando la API de yt-dlp."""
    if yt_dlp is None:
        print("[ERROR] Falta la dependencia yt-dlp. Instálala con: pip install yt-dlp")
        return False
    if not url:
        print("[ERROR] Debes indicar una URL válida.")
        return False
    if mode not in {"video", "audio"}:
        print("[ERROR] El modo debe ser vídeo o audio.")
        return False

    output_path = Path(destination).expanduser()
    try:
        output_path.mkdir(parents=True, exist_ok=True)
        options: dict[str, Any] = {
            "outtmpl": str(output_path / "%(title)s.%(ext)s"),
            "progress_hooks": [progress_hook],
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
        }
        if mode == "video":
            options.update({
                "format": "bestvideo+bestaudio/best",
                "merge_output_format": "mp4",
            })
        else:
            options.update({
                "format": "bestaudio/best",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
            })
        with yt_dlp.YoutubeDL(options) as downloader:
            downloader.download([url])
        print("[OK] Descarga completada.")
        return True
    except yt_dlp.utils.DownloadError as error:
        print(f"[ERROR] No se pudo descargar el contenido: {error}")
    except (OSError, PermissionError) as error:
        print(f"[ERROR] No se pudo utilizar la carpeta de destino: {error}")
    except Exception as error:
        print(f"[ERROR] Ocurrió un error inesperado: {error}")
    return False


def main() -> None:
    """Ejecuta la interfaz CLI o el menú interactivo."""
    parser = build_parser()
    args = parser.parse_args()
    if args.url is None and args.modo is None:
        try:
            url, mode, destination = read_interactive_options()
        except (EOFError, KeyboardInterrupt):
            print("\nSalida solicitada.")
            return
    else:
        url = args.url or ""
        mode = args.modo or ""
        destination = args.destino
    download_media(url, mode, destination)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"[ERROR] Error inesperado: {error}")
