"""Reglas comunes de los dos SPEC; no se importa en la aplicación."""
from pathlib import Path
import hashlib
import json


def preparar_binarios(analysis):
    raiz = Path(SPECPATH) if 'SPECPATH' in globals() else Path(__file__).resolve().parent
    inventario = json.loads((raiz / 'RUNTIME_MICROSOFT_INVENTARIO.json').read_text('utf-8'))
    runtime = raiz / 'redist' / 'microsoft_v14_x64'
    oficiales = {x['archivo'].lower(): x for x in inventario['dlls']}
    for nombre, registro in oficiales.items():
        ruta = runtime / nombre
        if not ruta.is_file() or hashlib.sha256(ruta.read_bytes()).hexdigest() != registro['sha256']:
            raise RuntimeError(f'Runtime oficial ausente o distinto: {nombre}. Ejecutar preparar_runtime_microsoft.py')

    # SmartCrop sólo utiliza imágenes y widgets Qt. Estas bibliotecas opcionales
    # no participan en ninguna de sus rutas de importación o exportación.
    excluir = {'opengl32sw.dll', 'opencv_videoio_ffmpeg4120_64.dll',
               'tcl90.dll', 'tcl9tk90.dll', 'libtommath.dll',
               'libiompstubs5md.dll'}
    resultado = []
    for destino, origen, tipo in analysis.binaries:
        nombre = Path(destino).name.lower()
        if nombre in excluir or nombre.startswith(('api-ms-win-', 'ext-ms-win-')) or nombre == 'ucrtbase.dll':
            continue  # UCRT y API sets pertenecen a Windows 10/11, destino mínimo del MSIX.
        if nombre in oficiales:
            origen = str(runtime / nombre)
        elif 'windowsapps\\openai.' in str(origen).lower():
            raise RuntimeError(f'Binario ajeno al proyecto detectado: {destino}')
        resultado.append((destino, origen, tipo))
    existentes = {destino.lower() for destino, _, _ in resultado}
    for nombre in oficiales:
        if nombre not in existentes:
            resultado.append((nombre, str(runtime / nombre), 'BINARY'))
    analysis.binaries = resultado
