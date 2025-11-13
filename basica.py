import os

# Nombre base del proyecto
nombre_proyecto = "mi_proyecto_flask"

# Carpetas que se van a crear
carpetas = [
    f"{nombre_proyecto}",
    f"{nombre_proyecto}/templates",
    f"{nombre_proyecto}/static",
    f"{nombre_proyecto}/static/css",
    f"{nombre_proyecto}/static/js",
    f"{nombre_proyecto}/static/images",
]

# Archivos base vacíos
archivos = [
    f"{nombre_proyecto}/app.py",
    f"{nombre_proyecto}/requirements.txt",
    f"{nombre_proyecto}/.env",
    f"{nombre_proyecto}/templates/index.html",
    f"{nombre_proyecto}/static/css/estilo.css",
    f"{nombre_proyecto}/static/js/script.js",
]

# Crear carpetas
for carpeta in carpetas:
    os.makedirs(carpeta, exist_ok=True)

# Crear archivos vacíos
for archivo in archivos:
    open(archivo, "w").close()

print(f"\n✅ Estructura básica Flask creada en la carpeta '{nombre_proyecto}'")
print(f"📁 Contiene templates, static (css, js, images) y archivos base listos para editar.")
