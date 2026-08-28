# Python Automation Tools

Colección de herramientas Python para automatizar tareas cotidianas, organizar archivos y mejorar la productividad desde la terminal.

## Índice

- [Herramientas incluidas](#herramientas-incluidas)
- [Requisitos](#requisitos)
- [Instalación y configuración](#instalación-y-configuración)
- [Menú central](#menú-central)
- [Uso directo](#uso-directo)
- [Dependencias](#dependencias)
- [Seguridad](#seguridad)

## Herramientas incluidas

1. **Generador QR** — Crea códigos QR a partir de texto o URLs y los exporta como PNG.
2. **Organizador de archivos** — Clasifica archivos automáticamente en carpetas según su extensión.
3. **Buscador de archivos duplicados** — Detecta duplicados mediante SHA-256 y permite eliminarlos o moverlos a cuarentena.
4. **Renombrador masivo** — Añade prefijos y sufijos, reemplaza texto, usa expresiones regulares y cambia extensiones.
5. **Monitor y organizador de descargas** — Clasifica archivos nuevos y gestiona colisiones de nombres sin sobrescribir.
6. **Optimizador de imágenes** — Comprime imágenes por lotes y permite convertirlas a WebP.
7. **Generador de contraseñas seguras** — Crea contraseñas con `secrets`, calcula su entropía y ofrece copia al portapapeles.
8. **Navaja suiza para PDFs** — Une, divide y extrae texto de documentos PDF.

Todas las herramientas ofrecen una interfaz de línea de comandos con `argparse` y un modo interactivo como alternativa.

## Requisitos

- Python 3.10 o superior recomendado.
- `pip` disponible en el sistema.
- Tkinter para el organizador gráfico, normalmente incluido con Python.

## Instalación y configuración

Clona el repositorio y entra en la carpeta del proyecto:

```bash
git clone <https://github.com/grilletee/python-automation-tools>
cd python-automation-tools
```

Crea un entorno virtual:

**Windows**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux y macOS**
```bash
python3 -m venv venv
source venv/bin/activate
```

Instala las dependencias principales:

```bash
pip install Pillow pyperclip pypdf
```

El generador QR requiere además:

```bash
pip install qrcode
```

## Menú central

El archivo `main.py` ofrece un punto de entrada único para todas las utilidades:

```bash
python main.py
```

El menú permanece activo hasta seleccionar Salir. Al elegir una herramienta, se inicia su propio flujo interactivo. También es posible ejecutar cada script directamente.

## Uso directo

**Generador de contraseñas**
```bash
python password_generator.py --longitud 24 --copiar
```

**Renombrador masivo**
```bash
python bulk_renamer.py ./fotos --prefijo vacaciones_ --dry-run
```

**Monitor de descargas**
```bash
python folder_monitor.py ./Descargas --watch
```

**Optimizador de imágenes**
```bash
python image_optimizer.py ./imagenes --webp --calidad 85
```

**Buscador de duplicados**
```bash
python duplicate-file-finder/duplicados.py ./Documentos --accion cuarentena --cuarentena ./Cuarentena
```

**Toolkit de PDFs**

Unir varios documentos:
```bash
python pdf_toolkit.py unir documento1.pdf documento2.pdf combinado.pdf
```

Dividir un documento por páginas:
```bash
python pdf_toolkit.py dividir documento.pdf paginas/
```

Extraer texto:
```bash
python pdf_toolkit.py texto documento.pdf contenido.txt
```

**Generador QR**
```bash
python qr-generator-cli/generador_qr.py "[https://ejemplo.com](https://ejemplo.com)"
```

## Dependencias

| Paquete | Uso |
| --- | --- |
| `qrcode` | Generación de códigos QR |
| `Pillow` | Compresión y conversión de imágenes |
| `pyperclip` | Copia de contraseñas al portapapeles |
| `pypdf` | Manipulación y lectura de archivos PDF |

El resto del proyecto utiliza exclusivamente la biblioteca estándar de Python.

## Seguridad

- Las contraseñas se generan mediante `secrets`, diseñado para valores criptográficamente seguros.
- El renombrador muestra una previsualización y solicita confirmación antes de aplicar cambios.
- El buscador de duplicados conserva el archivo más antiguo como original.
- La cuarentena evita sobrescribir archivos existentes.
- Los scripts capturan errores habituales de rutas, permisos y archivos dañados.