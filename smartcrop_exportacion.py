"""Guardado de resultados sin reemplazar fotografías exportadas.

SPDX-License-Identifier: AGPL-3.0-only
"""
from itertools import count
from pathlib import Path


def guardar_sin_sobrescribir(imagen, carpeta, nombre, extension):
    """Reserva el nombre de forma exclusiva, incluso entre exportaciones simultáneas."""
    for numero in count(1):
        sufijo = "" if numero == 1 else f"_{numero}"
        salida = Path(carpeta) / f"{nombre}{sufijo}.{extension}"
        try:
            archivo = salida.open("xb")
        except FileExistsError:
            continue
        try:
            with archivo:
                if extension == "jpg":
                    imagen.save(archivo, "JPEG", quality=95, subsampling=0)
                else:
                    imagen.save(archivo, "PNG", compress_level=6)
        except BaseException:
            # Sólo se elimina el archivo que acabamos de crear nosotros.
            salida.unlink(missing_ok=True)
            raise
        return str(salida)
