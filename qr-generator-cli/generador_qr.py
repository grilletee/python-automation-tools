import qrcode
import sys
import os
from datetime import datetime

# Colores para la terminal 
GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"

def generar_qr(data, nombre_archivo=None):
    print(f"{GREEN}  Procesando datos...{RESET}")
    
    # Crear carpeta de salida si no existe
    carpeta_salida = "qrcodes_output"
    if not os.path.exists(carpeta_salida):
        os.makedirs(carpeta_salida)

    # Configuración de alta calidad
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H, # Soporta 30% de daño
        box_size=10,
        border=4,
    )
    
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    
    # Nombre automático con fecha si no se pone uno
    if not nombre_archivo:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"qr_{timestamp}.png"
    
    # Asegurar extensión
    if not nombre_archivo.endswith('.png'):
        nombre_archivo += '.png'

    ruta_completa = os.path.join(carpeta_salida, nombre_archivo)
    
    try:
        img.save(ruta_completa)
        print(f"{GREEN} Éxito! QR guardado en: {ruta_completa}{RESET}")
        # Intentar abrir la imagen automáticamente 
        if sys.platform == "win32":
            os.startfile(ruta_completa)
        else:
            # Opción para Mac/Linux
            import subprocess
            opener = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.call([opener, ruta_completa])
            
    except Exception as e:
        print(f"{RED} Error guardando el archivo: {e}{RESET}")

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear') # Limpiar consola
    print("========================================")
    print("    PYTHON QR GENERATOR CLI Tool      ")
    print("========================================\n")
    
    # Modo Argumentos 
    if len(sys.argv) > 1:
        texto = sys.argv[1]
        generar_qr(texto)
    else:
        # Modo Interactivo
        texto = input(" Introduce la URL o texto para el QR: ")
        if texto:
            nombre = input(" Nombre del archivo (Enter para automático): ")
            generar_qr(texto, nombre)
        else:
            print(f"{RED}⚠️  No introdujiste texto. Saliendo...{RESET}")