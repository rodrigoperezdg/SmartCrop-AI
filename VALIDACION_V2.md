# Actualización de pruebas del 12/12/2026

La corrección de colisiones de nombres y la reconstrucción de la 2.0.2 se
registran en `PRUEBAS_ACTUALIZACION_2_0_2.json`. Se conservaron ocho salidas de
dos exportaciones del lote JPEG/PNG/WebP/AVIF y un archivo previo, verificados
por SHA-256 desde la app instalada. El código publicado de ambas entradas usa
creación exclusiva del archivo y numeración `_2`, `_3`, etc.

Las secciones anteriores a esta fecha conservan resultados históricos del
paquete previo, que no incorporaba esta corrección. El nuevo MSIX tiene SHA-256
`1d9a1e97a015e48e4c3968a8bd5a97fdae82d23bf4720451774e0a6aa8e47bf5`.
La certificación sigue separada de estas pruebas locales y de los pendientes
externos de licencias.

## Registro previo

# Estado actual de licencias

La revisión de empaquetado **2.0.2** sucede a los resultados 2.0.1 registrados
más abajo. Consultar `LICENCIAS_REVISION_2.md`, `FUENTES_TERCEROS.md` y
`RUNTIME_MICROSOFT.md`. El estado de envío continúa bloqueado por las
condiciones pendientes de Intel OpenMP y Real-ESRGAN. Los hashes y pruebas
históricos no se extrapolan a esta revisión. La candidata tiene auditoría
de 132 binarios y comparación de 14.201 archivos sin discrepancias. Se detectó
además una colisión de nombres de exportación, documentada en la revisión.

## Registro previo

# SmartCrop AI v2 · Validación previa a certificación

Revisión del 11 de diciembre de 2026. El estado de publicación se conserva en borrador mientras se completan las comprobaciones indicadas aquí.

## Paquete y código correspondiente

El MSIX 2.0.0.0 analizado tiene SHA-256 `E4D471E826DCADA40F9483CB7E67C38DA01CF21104DB18F6126E2E1F6005C19B`. El ejecutable contiene `main_store` y `smartcrop_acerca`. La compilación utilizó el código v2 de este repositorio y el entorno registrado en `requirements_v2_lock.txt`.

La revisión 2.0.1.0 incorpora los avisos adicionales de esta revisión y actualiza el número de versión visible a 2.0.1. La revisión intermedia 2.0.0.1 fue rechazada por Store, que exige que el cuarto componente sea cero. Para reconstruirla se usa `SmartCrop_Store.spec` y `build_store_msix.ps1`, con la plantilla actual. `BUILD_STORE_FROM_SOURCE.md` describe el procedimiento y las limitaciones de reproducibilidad binaria.

## Inventario y avisos

`LICENCIAS_V2_INVENTARIO.json` registra 49 distribuciones de Python y el runtime CPython, con 180 documentos recopilados en `LEGAL_TERCEROS/paquetes_v2`. La selección se obtuvo cruzando los módulos de `PYZ-00.toc` con los metadatos del entorno, más OpenCV y PyInstaller. Es una selección conservadora por distribución. No acredita que todos los módulos de cada distribución estén presentes ni cubre por sí sola todas las dependencias enlazadas estáticamente.

Se conservaron los avisos originales y los textos declarados por los paquetes. El aviso BSD de `nvidia-ml-py` se extrajo de la cabecera de `pynvml.py`, porque su distribución no incorpora un archivo de licencia separado. Se agregaron los documentos de procedencia y reconstrucción de Qt al empaquetado.

Los metadatos efectivamente encontrados en la compilación incluyen MarkupSafe 3.0.4, distinto de la copia histórica 3.0.3 de avisos anteriores. La recopilación v2 contiene los avisos de la versión 3.0.4.

## Ultralytics y AGPL

El código propio continúa bajo AGPL-3.0 y el paquete conserva la licencia de Ultralytics. La publicación de la rama v2 proporciona el código de la aplicación y las instrucciones disponibles. La disponibilidad del código de la aplicación no sustituye la obligación de proporcionar el código correspondiente de las dependencias cuando resulte exigible. La reconstrucción se documenta como funcional, sin identidad binaria garantizada.

Referencia del proveedor sobre licencias y código abierto. https://docs.ultralytics.com/help/FAQ/

## Qt, PySide6 y Shiboken6

Se encontraron seis bibliotecas Qt en la distribución, `Qt6Core`, `Qt6Gui`, `Qt6Network`, `Qt6OpenGL`, `Qt6Svg` y `Qt6Widgets`. Los tres archivos fuente de Qt 6.11.2, Qt SVG y Qt for Python se conservaron en `QT_SOURCES/` y sus hashes coinciden con `QT_SOURCE_CODE.md`.

La prueba instalada del 11/12/2026 confirmó una vía de reconstrucción y firma propia del paquete completo. Windows actualizó la v1 oficial a un MSIX 2.0.1.0 que contenía Qt Base recompilado y `Qt6Core.dll` con el marcador `smartcrop_qt_lgpl_test_marker`. La DLL instalada tuvo SHA-256 `078E92FD47B7B16F7678ABFD8AE485D47E7D3B3190CFB89AC6827C703E36EE6D` y el proceso de SmartCrop cargó ese módulo y abrió una ventana que respondía. El archivo marcador de LocalState se conservó. Se restauraron la v1 oficial y los datos, y se retiró el certificado temporal con su clave.

`QT_MSIX_REPLACEMENT.md` documenta la vía comprobada, que requiere privilegios de administrador para establecer la confianza del certificado local. `QT_SOURCES/smartcrop-qt-marker.patch` conserva la modificación probada. La evaluación de suficiencia de materiales, términos de la tienda y obligaciones completas de la licencia se mantiene diferenciada de esta prueba técnica.

Qt exige facilitar las fuentes correspondientes y la información de instalación que corresponda, y advierte sobre posibles conflictos con tiendas de aplicaciones. https://www.qt.io/development/open-source-lgpl-obligations

## Real-ESRGAN

Los archivos efectivos de 2.0.0.0 conservan los hashes documentados del ZIP oficial de 2022.

| Archivo | SHA-256 |
| --- | --- |
| `realesrgan-ncnn-vulkan.exe` | `07e49f7cbb4ede01ae4dd4c399d3a7e5846e3d2085c3128eff881e55cb7b1a0c` |
| `realesrgan-x4plus.bin` | `713ee713b0353afaa27976f0563a64a5043bd70b9bd8936c2e26e25ebcdbcddf` |
| `realesrgan-x4plus.param` | `35330ececcea33b6c397a72548e788d5d53becee4734c50b7fada36e89f10a86` |

El repositorio del ejecutable declara MIT y el proyecto original declara BSD-3-Clause. La procedencia está comprobada. No se localizó una declaración específica del titular sobre los pesos NCNN que permita cerrar el pendiente de redistribución de modelos registrado en revisiones anteriores. La ausencia de una licencia separada no se registró como prohibición ni como autorización adicional.

Referencias del titular. https://github.com/xinntao/Real-ESRGAN-ncnn-vulkan/blob/master/LICENSE · https://github.com/xinntao/Real-ESRGAN/blob/master/LICENSE · https://github.com/xinntao/Real-ESRGAN/issues/677

## Runtime de Microsoft

La revisión 2.0.1.0 usa `VCOMP140.DLL` 14.44.35211.0 desde `Visual Studio 2022/BuildTools/VC/Redist/MSVC/14.44.35112/x64/Microsoft.VC143.OpenMP`. Las copias de la raíz de `_internal` y de `shiboken6` tienen SHA-256 `55ABA23CDCD6484FBB06F4155B8CA75ADFCE7A881F10AFD0C49457165E677164`. El origen tiene firma válida. `preparar_vcomp140.ps1` verifica versión, firma y hash y prepara las ubicaciones de la distribución. Se completó una exportación 96×96 a 384×384 mediante el ejecutable compilado de Real-ESRGAN utilizando esta carpeta.

El usuario autorizó aceptar los términos de Visual Studio Community 2022 para SmartCrop de código abierto y su instalación se completó. La instancia Community 2022 registrada tiene versión de instalación 17.14.37930.15. La base documental de redistribución de los archivos sin modificar de VC/Redist es la lista de Microsoft y sus términos, para un usuario debidamente licenciado de Visual Studio. El archivo preparado procede de ese árbol redistribuible.

Referencias de Microsoft. https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution · https://visualstudio.microsoft.com/license-terms/vs2022-ga-community/

## Actualización instalada

La versión oficial 1.0.1.0 se instaló desde Microsoft Store. La instalación directa del MSIX sin firma fue rechazada con `0x800B0100`. Una primera prueba con confianza limitada al usuario fue rechazada con `0x800B0109` y se retiró ese certificado.

Tras autorización expresa se realizó una segunda prueba con un certificado de código temporal confiado en `LocalMachine/TrustedPeople`. Windows actualizó la instalación oficial 1.0.1.0 a la copia de pruebas 2.0.0.1. El archivo marcador de `LocalState` conservó su contenido. La activación mediante `shell:AppsFolder` abrió una ventana de SmartCrop que respondió durante la comprobación de arranque. No se realizó en esa prueba una exportación interactiva completa.

La prueba finalizó con retirada de la confianza y de la clave del certificado temporal, reinstalación de la versión oficial 1.0.1.0 desde Store y restauración de la copia de datos. Los cinco resultados de instalación, conservación del marcador, apertura de ventana, limpieza de confianza y restauración de Store fueron satisfactorios. Una segunda prueba instalada verificó 1.0.1.0 → 2.0.1.0 con Qt modificado, el marcador de datos y la carga del módulo modificado. La restauración del contenido del marcador también se verificó después de reinstalar Store.

La comparación de manifiestos confirma que nombre, publisher, arquitectura y destino Windows.Desktop se conservan, y que la versión aumenta.

La firma de pruebas no es la firma de Microsoft Store. Una actualización distribuida por Store conserva una validación adicional pendiente hasta disponer de ese paquete firmado por Microsoft.

Referencia de Microsoft sobre firma y confianza de MSIX. https://learn.microsoft.com/en-us/windows/msix/package/signing-package-overview

## Estado

Pendientes de cierre antes de declarar completada la revisión de licencias de la publicación.

- Evaluación conjunta de suficiencia de materiales de fuentes, instalación y términos de la tienda. La vía técnica de MSIX modificado está comprobada y documentada.
- Aclaración del alcance de la licencia de los pesos NCNN. La procedencia y los avisos están comprobados. El fundamento de redistribución del runtime de Microsoft se registra arriba.
- Cobertura completa de dependencias nativas transitivas y materiales de fuentes correspondientes.
- Repetición de la comprobación con el paquete final firmado por Microsoft Store. La actualización con firma temporal está probada con el alcance descrito arriba.

La validación técnica de Partner Center se registra por separado de estos puntos.
