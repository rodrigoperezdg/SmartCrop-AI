"""Inventario de los archivos nativos reales y su procedencia de compilación."""
import argparse
import ast
import hashlib
import importlib.metadata as metadata
import json
from pathlib import Path
import re

import pefile


def auditar(app, toc, salida):
    raiz = Path(__file__).resolve().parent
    registros = ast.literal_eval(toc.read_text('utf-8'))[0]
    origenes = {dst.replace('\\', '/').lower(): Path(src) for dst, src, _ in registros}
    propietarios = {}
    for dist in metadata.distributions():
        for f in dist.files or []:
            if str(f).lower().endswith(('.dll', '.pyd', '.exe')):
                propietarios[str(Path(dist.locate_file(f)).resolve()).lower()] = (dist.metadata['Name'], dist.version)
    inventario = json.loads((raiz / 'LICENCIAS_V2_INVENTARIO.json').read_text('utf-8'))
    conocidos = {re.sub('[-_.]+', '-', d['nombre']).lower() for d in inventario}
    microsoft = json.loads((raiz / 'RUNTIME_MICROSOFT_INVENTARIO.json').read_text('utf-8'))
    dlls_ms = {x['archivo']: x['sha256'] for x in microsoft['dlls']}
    prohibidos = {'opengl32sw.dll', 'opencv_videoio_ffmpeg4120_64.dll', 'tcl90.dll',
                  'tcl9tk90.dll', 'libtommath.dll', 'libiompstubs5md.dll', 'ucrtbase.dll'}
    filas, errores = [], []
    for archivo in sorted(app.rglob('*')):
        if archivo.suffix.lower() not in ('.exe', '.dll', '.pyd'):
            continue
        relativo = archivo.relative_to(app).as_posix()
        clave = relativo.removeprefix('_internal/').lower()
        origen = origenes.get(clave)
        sha = hashlib.sha256(archivo.read_bytes()).hexdigest()
        nombre = archivo.name.lower()
        if nombre in prohibidos or nombre.startswith(('api-ms-win-', 'ext-ms-win-', 'libheif', 'libde265', '_pi_heif')):
            errores.append(f'Componente retirado presente: {relativo}')
        if nombre in dlls_ms:
            propietario, version, procedencia = 'Microsoft Visual C++', microsoft['version'], 'redistribuible oficial x64 verificado'
            if sha != dlls_ms[nombre]:
                errores.append(f'Runtime Microsoft diferente: {relativo}')
        elif relativo == 'SmartCrop.exe':
            propietario, version, procedencia = 'SmartCrop / PyInstaller', '2.0.2 / ' + metadata.version('pyinstaller'), 'fuentes del proyecto y bootloader PyInstaller'
        elif nombre == 'realesrgan-ncnn-vulkan.exe':
            propietario, version, procedencia = 'Real-ESRGAN NCNN Vulkan', '20220424', 'distribucion oficial verificada; cierre de enlace estatico pendiente'
        elif origen and str(origen.resolve()).lower() in propietarios:
            propietario, version = propietarios[str(origen.resolve()).lower()]
            procedencia = 'wheel instalado con RECORD'
            if re.sub('[-_.]+', '-', propietario).lower() not in conocidos:
                errores.append(f'Paquete sin avisos inventariados: {propietario}')
        elif origen and 'pythoncore-3.14-64' in str(origen).lower():
            propietario, version, procedencia = 'CPython', '3.14.7', 'distribucion oficial Python'
        else:
            propietario, version, procedencia = 'SIN CLASIFICAR', '', ''
            errores.append(f'Origen sin clasificar: {relativo}')
        if origen and 'windowsapps\\openai.' in str(origen).lower():
            errores.append(f'DLL recogida de Codex: {relativo}')
        if origen and relativo != 'SmartCrop.exe' and hashlib.sha256(origen.read_bytes()).hexdigest() != sha:
            errores.append(f'Binario distinto de su origen: {relativo}')
        pe = pefile.PE(str(archivo), fast_load=True)
        pe.parse_data_directories(directories=[1, 13])
        imports = sorted({e.dll.decode(errors='replace') for e in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []) + getattr(pe, 'DIRECTORY_ENTRY_DELAY_IMPORT', [])})
        pe.close()
        filas.append({'archivo': relativo, 'sha256': sha, 'propietario': propietario,
                      'version': version, 'procedencia': procedencia, 'imports': imports})
    resultado = {'version_candidata': '2.0.2.0', 'binarios': filas, 'errores': errores,
                 'alcance': 'Procedencia y avisos inventariados. No prueba por si sola todos los terminos de redistribucion ni las dependencias estaticas.',
                 'bloqueos_licencia': ['Intel OpenMP: designacion y condiciones de redistribucion',
                                      'Real-ESRGAN: pesos NCNN y correspondencia completa del enlace estatico']}
    salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'binarios': len(filas), 'errores': errores}, ensure_ascii=False))
    if errores:
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app-dir', type=Path, default=Path('dist_v2_store/SmartCrop'))
    parser.add_argument('--toc', type=Path, default=Path('build_v2_store/SmartCrop_Store/COLLECT-00.toc'))
    parser.add_argument('--output', type=Path, default=Path('BINARIOS_V2_INVENTARIO.json'))
    args = parser.parse_args()
    auditar(args.app_dir, args.toc, args.output)
