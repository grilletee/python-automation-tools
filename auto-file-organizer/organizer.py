import os
import tkinter as tk
from tkinter import filedialog, messagebox

def organizar_carpeta():
    # 1. Configuración de la interfaz 
    root = tk.Tk()
    root.withdraw() # Ocultamos la ventana principal
    
    # Pedimos al usuario que seleccione la carpeta
    ruta_objetivo = filedialog.askdirectory(title="Selecciona la carpeta a organizar")

    if not ruta_objetivo:
        return # El usuario canceló la selección

    # 2. Diccionario de extensiones 
    extensiones = {
        # Imágenes
        ".jpg": "Imagenes", ".jpeg": "Imagenes", ".png": "Imagenes", 
        ".gif": "Imagenes", ".svg": "Imagenes", ".webp": "Imagenes", ".bmp": "Imagenes",
        
        # Documentos
        ".pdf": "Documentos", ".docx": "Documentos", ".doc": "Documentos", 
        ".txt": "Documentos", ".odt": "Documentos",
        
        # Hojas de Cálculo y Datos
        ".xlsx": "HojasCalculo", ".xls": "HojasCalculo", ".csv": "HojasCalculo",
        ".json": "Datos", ".xml": "Datos",
        
        # Presentaciones
        ".pptx": "Presentaciones", ".ppt": "Presentaciones",
        
        # Audio y Video
        ".mp3": "Audio", ".wav": "Audio", ".flac": "Audio",
        ".mp4": "Video", ".mov": "Video", ".avi": "Video", ".mkv": "Video",
        
        # Archivos comprimidos y Ejecutables
        ".zip": "Comprimidos", ".rar": "Comprimidos", ".7z": "Comprimidos", ".tar": "Comprimidos",
        ".exe": "Ejecutables", ".msi": "Ejecutables", ".iso": "ImagenesDisco",
        
        # Código 
        ".py": "Codigo", ".js": "Codigo", ".html": "Codigo", ".css": "Codigo", 
        ".java": "Codigo", ".cs": "Codigo", ".cpp": "Codigo", ".ts": "Codigo", 
        ".sql": "BaseDatos"
    }

    conteo = 0
    errores = 0

    # 3. Procesamiento 
    try:
        print(f" Organizando: {ruta_objetivo}")
        archivos = os.listdir(ruta_objetivo)
        
        for archivo in archivos:
            ruta_original = os.path.join(ruta_objetivo, archivo)

            # Verificamos que sea un archivo y no una carpeta
            if os.path.isfile(ruta_original):
                _, ext = os.path.splitext(archivo)
                
                # Buscamos la carpeta destino según la extensión (en minúsculas)
                nombre_carpeta = extensiones.get(ext.lower())

                if nombre_carpeta:
                    ruta_dir_destino = os.path.join(ruta_objetivo, nombre_carpeta)
                    
                    # Creamos la carpeta si no existe
                    if not os.path.exists(ruta_dir_destino):
                        os.makedirs(ruta_dir_destino)

                    ruta_final = os.path.join(ruta_dir_destino, archivo)

                    # Verificación de seguridad para no sobrescribir
                    if not os.path.exists(ruta_final):
                        os.rename(ruta_original, ruta_final)
                        conteo += 1
                        print(f" Movido: {archivo} -> {nombre_carpeta}")
                    else:
                        print(f" OMITIDO: {archivo} ya existe en {nombre_carpeta}")
                        errores += 1

        mensaje = f"¡Éxito! Se han organizado {conteo} archivos."
        if errores > 0:
            mensaje += f"\n(Se omitieron {errores} archivos porque ya existían)."
            
        messagebox.showinfo("Finalizado", mensaje)

    except Exception as e:
        messagebox.showerror("Error", f"Ocurrió un error inesperado: {e}")

if __name__ == "__main__":
    organizar_carpeta()