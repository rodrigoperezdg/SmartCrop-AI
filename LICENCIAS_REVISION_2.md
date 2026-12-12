# Revisión adicional de licencias

11 de diciembre de 2026. Esta revisión sucede al MSIX 2.0.1.0. La validación
técnica de Microsoft no sustituye las condiciones de los titulares.

## Correcciones preparadas

- Fuentes exactas de Ultralytics, THOP, Platform y certifi publicadas junto al
  proyecto, con hashes de PyPI y comparación de los 279 archivos instalados.
- Fuentes Qt Image Formats 6.11.2 añadidas. Los plugins `qicns`, `qtga`, `qtiff`,
  `qwbmp` y `qwebp` pertenecen a este módulo, no a Qt Base. SHA-256 del archivo
  oficial verificado contra Qt
  `cecd8900f34b6550076309bc94f62f828008b633a4239e0a08c86788f41001f8`.
- Avisos originales de 84 entradas de atribución de Qt Base, SVG, Image Formats
  y PySide, junto con sus textos de licencia, conservados en
  `LEGAL_TERCEROS/Qt_6.11.2_fuentes`. Es una recopilación amplia de los módulos
  fuente; no significa que las 84 entradas estén enlazadas en el ejecutable.
- Aviso visible de Qt/PySide/Shiboken bajo LGPL v3 en Acerca de. El diálogo de
  licencias permite consultar LGPL, GPL, fuentes y sustitución de Qt en MSIX.
- Avisos originales de OpenSSL 3.5.7, Expat 2.8.2 y zlib 1.3.2 añadidos a los
  de CPython, cuya licencia agregada no contenía estos tres textos completos.
- Runtime Microsoft fijado al redistribuible oficial 14.52.37025.0, con hashes y
  firmas verificados. Los SPEC reemplazan las copias recogidas de otros entornos.
- Retirada del empaquetado de pi-heif/libheif/libde265, que no se importaban y
  no formaban parte de los formatos aceptados por la interfaz. Se conservan
  JPEG, PNG, WebP y AVIF. El inventario histórico de 2.0.1 conserva sus avisos.
- Retirada de Tcl/Tk, la biblioteca OpenGL por software de Mesa y el backend
  FFmpeg de video, que SmartCrop no usa. Se conservan los widgets Qt, los
  complementos de imágenes y el procesamiento de imágenes de OpenCV.
- Retirada de los stubs Intel OpenMP, sin consumidores en la tabla de imports
  nativos. La biblioteca Intel OpenMP real sigue siendo necesaria para Torch.

## Pendiente concreto de Intel OpenMP

PyTorch 2.14.0 incluye `torch/lib/libiomp5md.dll` y, antes de esta revisión,
`libiompstubs5md.dll`. Ambos coinciden byte a byte con la rueda oficial
`intel-openmp` 2026.1.2 de PyPI, SHA-256
`c5fd1bfb8306f7a21abc7494c700ca117bf4abbde841e48b263904ac50b1d694`.

| Archivo | SHA-256 |
| --- | --- |
| libiomp5md.dll | de6d18b2dec5811f7932950282a4c8218c5f287db04ff320dcbaa74733d6fcce |
| libiompstubs5md.dll | c477314c1b489c75455b9738452760cd275a254822762079e001e27f79eb25cb |

El archivo `LEGAL_TERCEROS/Intel_OpenMP_2026.1.2/LICENSE.txt` se conserva sin
modificar desde la rueda oficial. Es la licencia Intel Developer Tools de
agosto de 2024; no es la licencia BSD de PyTorch. Sus secciones 1.I y 2.1.D
condicionan la redistribución a la designación de los archivos como
Redistributables y a condiciones propias, incluida una prohibición contractual
de ingeniería inversa para sus ejecutables. La sección 3.1 también establece
restricciones respecto del software de licencia recíproca.

No se localizó en esa rueda una lista `redist.txt` que cierre la designación de
estas DLL. Tampoco se declaró demostrada la compatibilidad contractual de esa
distribución con la aplicación AGPL. Copiar el EULA no resuelve estos puntos.

Antes de certificar, obtener un fundamento verificable para su redistribución y
sus términos de usuario compatibles, o sustituir ese runtime mediante una
compilación de PyTorch compatible y validada. No basta renombrar una DLL LLVM
genérica, porque `torch_cpu.dll` importa también funciones de compatibilidad
Microsoft `_vcomp_*` que aquella no exporta.

Fuente primaria del paquete y sus metadatos
https://pypi.org/project/intel-openmp/2026.1.2/

No se solicitó ni registró una aceptación expresa del usuario del contrato
Intel. El 12/12/2026 el desarrollador autorizó publicar la consulta preparada,
que quedó enviada en https://github.com/pytorch/pytorch/issues/201968#issuecomment-7644063083.
`CONSULTA_INTEL_OPENMP_BORRADOR.md` conserva el texto publicado. La consulta
no constituye por sí misma una autorización de redistribución.

## Otros pendientes separados

- La consulta ya enviada sobre los pesos NCNN de Real-ESRGAN continúa aparte.
- Los avisos históricos de NCNN, WebP y cabeceras del ejecutable Real-ESRGAN
  permanecen incluidos. No hay una correspondencia concluyente entre el árbol
  `v0.2.0` y todas las opciones de enlace estático del ejecutable 20220424.
- La prueba anterior de sustitución de Qt y actualización 1.0.1.0 → 2.0.1.0
  sigue documentada. Cualquier prueba del nuevo conjunto de archivos debe
  identificarse por su propio hash y versión.

**Estado de envío** bloqueado por los puntos de redistribución pendientes.
El borrador anterior y las pruebas anteriores no se consideran automáticamente
validados para una compilación nueva.

## Resultado técnico de la candidata

Se generó localmente `SmartCropAI_2.0.2.0_Candidata.msix`, 371.199.056 bytes,
SHA-256 `18e84902311b68d9bad6c60676b9a657751eac4e425960da0038db8367779793`.
Se compararon sus 14.201 archivos de payload contra la distribución de prueba,
con decodificación de nombres URI de MSIX, sin diferencias. Se clasificaron
los 132 archivos EXE/DLL/PYD y se verificó su procedencia sin errores en
`BINARIOS_V2_INVENTARIO.json`. La preparación de las doce DLL Microsoft se
repitió desde la descarga oficial y verificó hashes y firmas.

La aplicación abrió los cuatro formatos JPEG, PNG, WebP y AVIF. Acerca de mostró
2.0.2 y el aviso LGPL; el diálogo de licencias mostró sus textos y pestañas.
El MSIX permanece local. No se reemplazó el borrador 2.0.1.0 de Partner Center.

La copia completa de MPL 2.0 se ofrece adicionalmente en el repositorio, en
`LEGAL_TERCEROS/certifi_MPL_2.0`, junto a la licencia original de certifi. Esta
copia adicional se recopiló después del MSIX candidato identificado arriba.
El MSIX ya contiene el aviso MPL de certifi con su enlace al texto oficial.

## Incidencia funcional encontrada en la prueba

Al exportar `entrada.jpg`, `entrada.png`, `entrada.webp` y `entrada.avif`, el
cuadro de resultado informó cuatro exportaciones, pero todas usaron el nombre
`entrada_smartcrop.jpg`, conservando una sola salida. Es una colisión de nombres
existente en el algoritmo de exportación, ajena a las correcciones de licencias.
No se modificó ese algoritmo durante esta revisión ni se declaró aprobada la
conservación de cuatro salidas. Corregirla y verificarla antes de cerrar la
validación funcional de la actualización. `PRUEBAS_LICENCIAS_REVISION_2.json`
registra el alcance y los resultados concretos.

## Repetición instalada de 2.0.2

El lanzador elevado no llegó a iniciar el script de la nueva prueba. Se canceló
ese lanzador sin ejecutar la actualización. Se comprobó después que la app
seguía en 1.0.1.0 con firma Store y sin certificados temporales de prueba en el
almacén personal del usuario. No se atribuye a 2.0.2 una prueba instalada
aprobada a partir de los resultados históricos de 2.0.1.

## Corrección de nombres del 12/12/2026

Se corrigieron ambas entradas, `main.py` y `main_store.py`, mediante el módulo
compartido `smartcrop_exportacion.py`. Los nombres existentes se conservan;
una colisión genera `_2`, `_3`, etc., antes de la extensión. La reserva se hace
con creación exclusiva del archivo, para evitar sobrescrituras incluso entre
exportaciones simultáneas. Se conservan prefijos, sufijos y la marca de IA.
Un fallo de escritura retira únicamente el archivo parcial recién creado.

`tests/test_exportacion_nombres.py` verificó la función de exportación real de
ambas entradas con JPEG, PNG, WebP y AVIF como entradas, JPG/PNG como salidas,
reexportaciones, archivos preexistentes, numeración con huecos, ocho escrituras
simultáneas y retirada del parcial ante un error simulado. Las cuatro pruebas
pasaron. Las pruebas históricas anteriores corresponden a la candidata previa;
la reconstrucción y la nueva prueba instalada se registrarán por separado.

## Resultado cerrado de la actualización con corrección de nombres

La prueba del 12/12/2026 **sí se completó**, a diferencia del intento histórico
anterior. Se actualizó la instalación oficial 1.0.1.0 a una copia temporalmente
firmada de la nueva 2.0.2.0. El marcador de LocalState conservó su contenido;
la ventana abrió y respondió; el ejecutable instalado coincidió con el auditado.

Desde esa instalación se importaron JPEG, PNG, WebP y AVIF con el mismo nombre
base y se exportaron dos veces. Se conservaron ocho salidas nuevas 1920×880,
con numeración `_2` a `_9`, más el archivo previamente existente. Los hashes de
los cinco archivos presentes después de la primera tanda quedaron intactos
tras la segunda. Queda corregida la incidencia de colisiones descrita arriba.

Se restauró la versión oficial 1.0.1.0 con firma Store y la copia de datos;
se verificaron por hash los cuatro archivos originales respaldados. Se retiró
el marcador y se eliminaron la confianza y la clave del certificado temporal.
Una comprobación independiente final encontró cero certificados temporales en
los almacenes personal y TrustedPeople de usuario y equipo.

Artefacto probado `SmartCropAI_2.0.2.0_Store.msix`, 371.179.146 bytes, SHA-256
`1d9a1e97a015e48e4c3968a8bd5a97fdae82d23bf4720451774e0a6aa8e47bf5`.
Su ejecutable tiene SHA-256
`b29215e89a78a7dcb7ab6442389e7bed67461bbb3d1ea8eb88d8b5ce0bcf00e3`.
Los 14.201 archivos de payload coincidieron con la distribución compilada, y
la auditoría de 132 binarios terminó sin errores de procedencia. El código
compilado de main_store y del nuevo módulo de exportación coincidió con el
código publicado en el commit `b8aea41540f432bfaf77b4d5c0e54302063865fa`.

`PRUEBAS_ACTUALIZACION_2_0_2.json` conserva los resultados y sus límites;
`BINARIOS_V2_NOMBRES_INVENTARIO.json` identifica los binarios de este paquete.
La prueba empleó una firma temporal autorizada. No sustituye una futura prueba
del paquete firmado y entregado por Microsoft Store, ni cierra las consultas
externas pendientes de Intel OpenMP y Real-ESRGAN. No se envió a certificación.
