# SmartCrop AI v2 · Validación previa a certificación

Revisión del 11 de diciembre de 2026. El estado de publicación se conserva en borrador mientras se completan las comprobaciones indicadas aquí.

## Paquete y código correspondiente

El MSIX 2.0.0.0 analizado tiene SHA-256 `E4D471E826DCADA40F9483CB7E67C38DA01CF21104DB18F6126E2E1F6005C19B`. El ejecutable contiene `main_store` y `smartcrop_acerca`. La compilación utilizó el código v2 de este repositorio y el entorno registrado en `requirements_v2_lock.txt`.

La revisión de empaquetado 2.0.0.1 incorpora los avisos adicionales de esta revisión. Conserva el ejecutable de 2.0.0.0. Para reconstruirla se usa `SmartCrop_Store.spec` y `build_store_msix.ps1`, con la plantilla actual. `BUILD_STORE_FROM_SOURCE.md` describe el procedimiento y las limitaciones de reproducibilidad binaria.

## Inventario y avisos

`LICENCIAS_V2_INVENTARIO.json` registra 49 distribuciones y 179 documentos recopilados en `LEGAL_TERCEROS/paquetes_v2`. La selección se obtuvo cruzando los módulos de `PYZ-00.toc` con los metadatos del entorno, más OpenCV y PyInstaller. Es una selección conservadora por distribución. No acredita que todos los módulos de cada distribución estén presentes ni cubre por sí sola todas las dependencias enlazadas estáticamente.

Se conservaron los avisos originales y los textos declarados por los paquetes. El aviso BSD de `nvidia-ml-py` se extrajo de la cabecera de `pynvml.py`, porque su distribución no incorpora un archivo de licencia separado. Se agregaron los documentos de procedencia y reconstrucción de Qt al empaquetado.

Los metadatos efectivamente encontrados en la compilación incluyen MarkupSafe 3.0.4, distinto de la copia histórica 3.0.3 de avisos anteriores. La recopilación v2 contiene los avisos de la versión 3.0.4.

## Ultralytics y AGPL

El código propio continúa bajo AGPL-3.0 y el paquete conserva la licencia de Ultralytics. La publicación de la rama v2 proporciona el código de la aplicación y las instrucciones disponibles. La disponibilidad del código de la aplicación no sustituye la obligación de proporcionar el código correspondiente de las dependencias cuando resulte exigible. La reconstrucción se documenta como funcional, sin identidad binaria garantizada.

Referencia del proveedor sobre licencias y código abierto. https://docs.ultralytics.com/help/FAQ/

## Qt, PySide6 y Shiboken6

Se encontraron seis bibliotecas Qt en la distribución, `Qt6Core`, `Qt6Gui`, `Qt6Network`, `Qt6OpenGL`, `Qt6Svg` y `Qt6Widgets`. Los tres archivos fuente de Qt 6.11.2, Qt SVG y Qt for Python se conservaron en `QT_SOURCES/` y sus hashes coinciden con `QT_SOURCE_CODE.md`.

La prueba histórica de bibliotecas modificadas se realizó fuera del MSIX. Sigue pendiente demostrar y documentar una vía para que el destinatario instale y ejecute bibliotecas modificadas con la distribución MSIX y revisar la suficiencia de los materiales de compilación y los términos aplicables. Este punto permanece abierto para certificación de licencias.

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

El paquete mantiene `_internal/shiboken6/VCOMP140.DLL`, versión 14.24.28127.4. La licencia y los derechos de redistribución aplicables al desarrollador siguen pendientes de confirmación. La firma de Microsoft y una prueba funcional no cierran ese punto.

## Actualización instalada

La versión oficial 1.0.1.0 se instaló desde Microsoft Store. La instalación directa del MSIX 2.0.0.0 sin firma fue rechazada con `0x800B0100`. Se autorizó una prueba con certificado temporal limitado al usuario actual. La copia de prueba se firmó correctamente y se agregó confianza en `CurrentUser/TrustedPeople`. Windows rechazó la actualización con `0x800B0109`, al requerir confianza de certificado raíz para el paquete. La confianza y la clave temporales se retiraron al terminar. La versión instalada sigue siendo 1.0.1.0 firmada por Store. No se completó una actualización instalada.

La comparación de manifiestos confirma que nombre, publisher, arquitectura y destino Windows.Desktop se conservan, y que la versión aumenta. Estos controles estructurales no sustituyen la prueba de instalación y ejecución de una actualización.

La firma de pruebas no es la firma de Microsoft Store. Una actualización distribuida por Store conserva una validación adicional pendiente hasta disponer de ese paquete firmado por Microsoft.

Referencia de Microsoft sobre firma y confianza de MSIX. https://learn.microsoft.com/en-us/windows/msix/package/signing-package-overview

## Estado

Pendientes de cierre antes de declarar completada la revisión de licencias de la publicación.

- Mecanismo e información de instalación de Qt modificado para la distribución MSIX.
- Condiciones específicas de los pesos NCNN y derechos aplicables a VCOMP140.DLL.
- Cobertura completa de dependencias nativas transitivas y materiales de fuentes correspondientes.
- Resultado y alcance de la prueba de actualización instalada.

La validación técnica de Partner Center se registra por separado de estos puntos.
