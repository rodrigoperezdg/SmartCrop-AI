import ast
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
import pillow_avif  # Registra el formato utilizado por la aplicación.

from smartcrop_exportacion import guardar_sin_sobrescribir


class NombresExportados(unittest.TestCase):
    def test_respeta_archivos_existentes_y_huecos_en_la_numeracion(self):
        with TemporaryDirectory() as carpeta:
            raiz = Path(carpeta)
            (raiz / 'foto.jpg').write_bytes(b'original intacto')
            (raiz / 'foto_3.jpg').write_bytes(b'tercero intacto')
            imagen = Image.new('RGB', (32, 24), 'red')
            rutas = [guardar_sin_sobrescribir(imagen, raiz, 'foto', 'jpg') for _ in range(2)]
            self.assertEqual([Path(p).name for p in rutas], ['foto_2.jpg', 'foto_4.jpg'])
            self.assertEqual((raiz / 'foto.jpg').read_bytes(), b'original intacto')
            self.assertEqual((raiz / 'foto_3.jpg').read_bytes(), b'tercero intacto')

    def test_reserva_exclusiva_entre_exportaciones_simultaneas(self):
        with TemporaryDirectory() as carpeta:
            def guardar(_):
                return guardar_sin_sobrescribir(Image.new('RGB', (32, 24)), carpeta, 'foto', 'png')
            with ThreadPoolExecutor(max_workers=4) as pool:
                rutas = list(pool.map(guardar, range(8)))
            self.assertEqual(len(set(rutas)), 8)
            for ruta in rutas:
                with Image.open(ruta) as imagen:
                    self.assertEqual((imagen.format, imagen.size), ('PNG', (32, 24)))

    def test_error_de_guardado_retira_solo_su_archivo_parcial(self):
        class ImagenFallida:
            def save(self, archivo, *args, **kwargs):
                archivo.write(b'parcial')
                raise OSError('fallo de escritura simulado')
        with TemporaryDirectory() as carpeta:
            original = Path(carpeta) / 'foto.png'
            original.write_bytes(b'conservar')
            with self.assertRaisesRegex(OSError, 'simulado'):
                guardar_sin_sobrescribir(ImagenFallida(), carpeta, 'foto', 'png')
            self.assertEqual(list(Path(carpeta).iterdir()), [original])
            self.assertEqual(original.read_bytes(), b'conservar')

    def test_ambas_entradas_conservan_los_cuatro_formatos_y_las_reexportaciones(self):
        # Ejecuta la función real de cada entrada sin abrir su interfaz global.
        for entrada in ('main.py', 'main_store.py'):
            modulo = ast.parse(Path(entrada).read_text('utf-8-sig'))
            funcion = next(n for n in modulo.body if isinstance(n, ast.FunctionDef) and n.name == 'procesar_exportacion')
            for formato, escala in (('jpg', 0), ('png', 0), ('jpg', 4), ('png', 4)):
                with self.subTest(entrada=entrada, formato=formato, escala=escala), TemporaryDirectory() as carpeta:
                    raiz = Path(carpeta)
                    destino = raiz / 'salida'
                    destino.mkdir()
                    archivos = []
                    for i, extension in enumerate(('jpg', 'png', 'webp', 'avif')):
                        ruta = raiz / ('foto.' + extension)
                        Image.new('RGB', (64, 48), (30 * i, 50, 80)).save(ruta)
                        archivos.append(str(ruta))
                    entorno = dict(Image=Image, os=os, guardar_sin_sobrescribir=guardar_sin_sobrescribir,
                                   TemporaryDirectory=TemporaryDirectory, mejorar_con_esrgan=lambda im, *args: im,
                                   obtener_crop_actual=lambda _, im, *args: (0, 0, *im.size),
                                   prefijos_salida={a: 'pref_' for a in archivos},
                                   sufijos_salida={a: '_suf' for a in archivos})
                    exec(compile(ast.Module(body=[funcion], type_ignores=[]), entrada, 'exec'), entorno)
                    procesar = entorno['procesar_exportacion']
                    rutas = [procesar(a, 80, 60, escala, str(destino), formato) for a in archivos]
                    anteriores = {p: Path(p).read_bytes() for p in rutas}
                    rutas += [procesar(a, 80, 60, escala, str(destino), formato) for a in archivos]
                    self.assertEqual(len(set(rutas)), 8)
                    for p, contenido in anteriores.items():
                        self.assertEqual(Path(p).read_bytes(), contenido)
                    for p in rutas:
                        marca = 'pref_foto_suf_smartcrop' + ('_AI' if escala else '')
                        self.assertTrue(Path(p).name.startswith(marca))
                        with Image.open(p) as im:
                            self.assertEqual(im.size, (80, 60))
                            self.assertEqual(im.format, 'JPEG' if formato == 'jpg' else 'PNG')


if __name__ == '__main__':
    unittest.main()
