"""Descarga y extrae el redistribuible fijado; no instala ni acepta una licencia.

La redistribución exige una licencia válida de Visual Studio. Ver
RUNTIME_MICROSOFT.md. Requiere Windows, Python y 7-Zip.
"""
from pathlib import Path
import hashlib
import json
import struct
import subprocess
import tempfile
import urllib.request


def preparar():
    raiz = Path(__file__).resolve().parent
    inventario = json.loads((raiz / 'RUNTIME_MICROSOFT_INVENTARIO.json').read_text('utf-8'))
    zip7 = Path(r'C:\Program Files\7-Zip\7z.exe')
    if not zip7.is_file():
        raise RuntimeError('Se requiere 7-Zip en C:\\Program Files\\7-Zip')
    with tempfile.TemporaryDirectory(prefix='smartcrop_redist_') as temporal:
        trabajo = Path(temporal)
        instalador = trabajo / 'vc_redist.x64.exe'
        with urllib.request.urlopen(inventario['url'], timeout=120) as respuesta:
            datos = respuesta.read()
        if hashlib.sha256(datos).hexdigest() != inventario['sha256_instalador']:
            raise RuntimeError('Microsoft cambió el instalador del enlace. Revisar la nueva versión antes de actualizar el inventario.')
        instalador.write_bytes(datos)
        comprobar_firma(instalador)
        # Burn contiene dos CAB MSCF: interfaz y paquetes MSI/CAB. Se extraen
        # los contenedores de datos, sin ejecutar el instalador.
        contenedores = []
        inicio = 0
        while (inicio := datos.find(b'MSCF', inicio)) >= 0:
            longitud = struct.unpack_from('<I', datos, inicio + 8)[0]
            if 36 < longitud <= len(datos) - inicio:
                archivo = trabajo / f'contenedor{len(contenedores)}.cab'
                archivo.write_bytes(datos[inicio:inicio + longitud])
                contenedores.append(archivo)
            inicio += 4
        if len(contenedores) != 2:
            raise RuntimeError('Estructura del redistribuible inesperada')
        def extraer(archivo, destino):
            subprocess.run([str(zip7), 'x', str(archivo), f'-o{destino}', '-y'],
                           check=True, stdout=subprocess.DEVNULL)
        carga = trabajo / 'carga'
        extraer(contenedores[1], carga)
        crt = trabajo / 'crt'
        extraer(carga / 'a4', crt)
        destino = raiz / 'redist' / 'microsoft_v14_x64'
        destino.mkdir(parents=True, exist_ok=True)
        for registro in inventario['dlls']:
            origen = crt / (registro['archivo'] + '_amd64')
            if hashlib.sha256(origen.read_bytes()).hexdigest() != registro['sha256']:
                raise RuntimeError(f"DLL inesperada: {registro['archivo']}")
            comprobar_firma(origen)
            (destino / registro['archivo']).write_bytes(origen.read_bytes())
    print(f'Runtime Microsoft {inventario["version"]}: {len(inventario["dlls"])} DLL verificadas, sin instalación.')


def comprobar_firma(ruta):
    literal = str(ruta).replace("'", "''")
    comando = ("Import-Module (Join-Path $PSHOME 'Modules\\Microsoft.PowerShell.Security\\Microsoft.PowerShell.Security.psd1') -ErrorAction Stop; "
               f"$s=Get-AuthenticodeSignature -LiteralPath '{literal}'; "
               "if($s.Status -ne 'Valid' -or $s.SignerCertificate.Subject -notmatch 'O=Microsoft Corporation') { exit 1 }")
    subprocess.run(['powershell.exe', '-NoProfile', '-Command', comando], check=True)


if __name__ == '__main__':
    preparar()
