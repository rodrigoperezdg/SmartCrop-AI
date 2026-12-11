# Reconstrucción de la candidata 2.0.2

Requiere Python 3.14.7 x64, los recursos del proyecto y 7-Zip. La redistribución
del runtime exige una licencia válida de Visual Studio; ver
`RUNTIME_MICROSOFT.md`. Los archivos de fuentes adicionales están en
`FUENTES_TERCEROS/` y `QT_SOURCES/`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements_v2_lock.txt
.\.venv\Scripts\python.exe preparar_runtime_microsoft.py
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --distpath dist_v2_store --workpath build_v2_store SmartCrop_Store.spec
.\.venv\Scripts\python.exe auditar_binarios_v2.py
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build_store_msix.ps1 -AppDir .\dist_v2_store\SmartCrop -TemplateDir .\MSIX_Template -AssetsDir .\Assets -OutputDir C:\SmartCrop_Test\MSIX_v2_Revision2 -OutputName SmartCropAI_2.0.2.0_Candidata.msix
```

No ejecutar `preparar_vcomp140.ps1` después de este flujo. Los nuevos SPEC fijan
todas las DLL del runtime 14.52, incluso las copias en subcarpetas. El inventario
histórico del entorno puede conservar herramientas no utilizadas por la app,
como pi-heif; los SPEC excluyen su empaquetado explícitamente.

La auditoría comprueba la procedencia de cada DLL/PYD/EXE y rechaza archivos
retirados o copias tomadas de Codex. No certifica por sí sola las condiciones
legales de las dependencias. **El envío sigue bloqueado** por los puntos
concretos de `LICENCIAS_REVISION_2.md`. No se debe publicar la candidata como
paquete listo hasta resolverlos.

## Instrucciones y resultados históricos

# SmartCrop AI — Compilación desde el código fuente (Windows / Microsoft Store)

**Estado:** empaquetado MSIX sin firma validado con la nueva plantilla pública; reconstrucción independiente con entorno virtual nuevo y pruebas funcionales completadas el 6 de noviembre de 2026. **Pendientes:** validación en otra máquina limpia, instalación/ejecución del MSIX reconstruido y revisión de licencias. No se garantiza que el resultado sea idéntico, byte por byte, al MSIX certificado `1.0.1.0`. Este documento **no acredita cumplimiento de LGPL, AGPL ni de otras licencias**.

## 1. Alcance y entorno conocido

- Repositorio: <https://github.com/rodrigoperezdg/SmartCrop-AI>.
- Windows x64; compilación original con Python **3.14.0**; reconstrucción de prueba con Python **3.14.7**; PyInstaller **6.22.3**.
- Compilación de la aplicación Store: `main_store.py` y `SmartCrop_Store.spec`.
- Paquete Store de referencia: `SmartCropAI_1.0.1.0_Store.msix`, identidad `eskimal.SmartCropAI`, arquitectura `x64`, mínimo Windows `10.0.19041.0`.
- Windows SDK observado: `10.0.26100.0`, con `makeappx.exe` x64.
- Visual Studio Build Tools 2022 utilizado en pruebas de Qt.

Las versiones fijadas de bibliotecas Python están en `requirements.txt`: PySide6 6.11.2, ultralytics 8.4.157, opencv-python 4.12.0.88, numpy 2.2.6, Pillow 12.3.0, pillow-avif-plugin 1.6.0, torch 2.14.0, torchvision 0.29.0, lap 0.5.14 y pi-heif 1.4.0. **La instalación desde `requirements.txt` se validó en un entorno virtual nuevo con Python 3.14.7 el 6 de noviembre de 2026**. La presencia de un paquete en `requirements.txt` no implica que esté instalado en cualquier intérprete Python utilizado.

## 2. Obtener el código y preparar dependencias

En PowerShell, desde una carpeta de trabajo:

```powershell
 git clone https://github.com/rodrigoperezdg/SmartCrop-AI.git
 cd SmartCrop-AI
 py -3.14 -m venv .venv
 .\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

El archivo `.spec` requiere además recursos que **no se instalan con pip**:

- `yolo11n.pt` en la raíz del repositorio.
- `models/realesrgan-x4plus.bin` y `models/realesrgan-x4plus.param`.
- `realesrgan-ncnn-vulkan.exe` en la raíz, preparado mediante `preparar_realesrgan.ps1` y verificación de sus hashes.
- `Assets/SmartCrop_Master.png`, `Assets/SmartCrop.ico` y los avisos/licencias incluidos en `SmartCrop_Store.spec`.

Ejecutar `preparar_realesrgan.ps1` **solo después de revisar el script y sus orígenes**. Si alguno de estos archivos no está disponible, la compilación debe detenerse: no se deben inventar pesos, modelos ni sustituir binarios sin verificar.

## 3. Compilar la aplicación con PyInstaller

Desde la raíz del repositorio, utilizando el mismo intérprete del entorno:

```powershell
 .\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean SmartCrop_Store.spec
```

La salida esperada es `dist\SmartCrop\SmartCrop.exe` y `dist\SmartCrop\_internal\`. El archivo `.spec` incluye `collect_all('torch')`, `collect_all('torchvision')` y `collect_all('pi_heif')` y empaqueta recursos, avisos y Real-ESRGAN. **Revisar los avisos de PyInstaller sobre imports faltantes y comprobar el funcionamiento antes de empaquetar**.

### Reconstrucción independiente efectuada el 6 de noviembre de 2026

Desde `C:\SmartCrop_Test\SmartCrop_GitHub` (copia de trabajo con código y recursos ya presentes), se creó un entorno virtual nuevo mediante `py -3.14 -m venv .venv`. Se verificó que utilizaba **Python 3.14.7 x64** y que `sys.prefix != sys.base_prefix`. Se instalaron las dependencias con `pip install -r requirements.txt` y `pip check` devolvió `No broken requirements found.`

La primera compilación independiente se ejecutó con:

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --distpath dist_rebuild_clean --workpath build_rebuild_clean SmartCrop_Store.spec
```

PyInstaller 6.22.3 informó `Build complete!` y generó `dist_rebuild_clean\SmartCrop\SmartCrop.exe`. Durante el proceso, Ultralytics detectó la ausencia de `lap>=0.5.12` y **lo instaló automáticamente**, en versión **0.5.14**; después se añadió `lap==0.5.14` a `requirements.txt`. Se comprobó con `pip show lap` (licencia declarada BSD-2-Clause) y con `pip install --dry-run -r requirements.txt`, que mostró las dependencias satisfechas. **No se repitió la compilación tras agregar `lap` al archivo de requisitos.**

Se ejecutó el nuevo `SmartCrop.exe` y se probaron satisfactoriamente la apertura de la aplicación, importación de imágenes, visualización y ajuste de recortes, exportación y mejora de imagen con **Real-ESRGAN**. No se registraron errores en esas pruebas manuales.

**Alcance:** esta prueba valida una compilación y funcionamiento básicos con un entorno Python nuevo, **no** una reconstrucción desde un clon en otra máquina, ni una coincidencia binaria con el paquete certificado, ni el funcionamiento de un MSIX reconstruido e instalado. Los recursos externos ya estaban disponibles en la carpeta de trabajo; el proceso de preparación de Real-ESRGAN no se repitió en esta prueba.


### Particularidad de VCOMP140.DLL

En la distribución tradicional se observó `dist\SmartCrop\_internal\VCOMP140.DLL` versión `14.44.35211.0`, SHA-256 `55ABA23CDCD6484FBB06F4155B8CA75ADFCE7A881F10AFD0C49457165E677164`, preparada mediante `preparar_vcomp140.ps1` desde Build Tools. En el contenido final de referencia para Microsoft Store se observó **otra versión y ubicación**: `_internal\shiboken6\VCOMP140.DLL`, versión `14.24.28127.4`, SHA-256 `2407D7152D585A8ECC701454B2903DB3B1ABACA31B4288AE4FBF905F06D5A0F1`, con firma válida.

**No sustituir automáticamente una por otra.** Verificar cuál requiere la compilación concreta y las condiciones de redistribución de Microsoft. El script `preparar_vcomp140.ps1` existente usa rutas absolutas locales; no es un paso universal reproducible.

## 4. Preparar la estructura MSIX

El paquete certificado de referencia se preparó con esta estructura:

```text
Package_Final/
  AppxManifest.xml
  SmartCrop.exe
  _internal/
  Assets/
```

El manifiesto de referencia declara:

- `Identity Name="eskimal.SmartCropAI"`, `Publisher="CN=67244E36-ACAE-4A70-9471-D2D67FACCA7B"`, `Version="1.0.1.0"`, `ProcessorArchitecture="x64"`.
- `Windows.Desktop`, mínimo `10.0.19041.0`.
- `EntryPoint="Windows.FullTrustApplication"`, `RuntimeBehavior="packagedClassicApp"`, `TrustLevel="mediumIL"` y `runFullTrust`.
- Recursos `es-AR` y `en-US`.
- Archivos gráficos del manifiesto dentro de `Assets/`.

El manifiesto de referencia está disponible en `MSIX_Template/AppxManifest.xml`, copiado desde `Package_Final` y comparado mediante SHA-256: `9606C76D517AF33A02EAF82774094EEC4D672C08C551FEF7FBB804AE0D03DF65` (ambas copias coinciden). Los recursos gráficos se mantienen en `Assets/` del repositorio, **sin duplicarlos** dentro de `MSIX_Template/`. Se compararon los ocho archivos de `Assets/` con los del paquete final y todos coincidieron por hash.

La identidad y el editor del manifiesto corresponden al paquete de referencia de SmartCrop AI. Una reconstrucción independiente **no debe presentarse como una actualización oficial ni distribuirse con esa identidad sin la autorización y el proceso de firma correspondientes**.

## 5. Empaquetar un MSIX nuevo, sin firmar

El script `build_store_msix.ps1` **no compila Python**: toma una distribución PyInstaller ya generada, el manifiesto de `TemplateDir` y los recursos de `AssetsDir`, valida entradas y genera un MSIX nuevo **sin firma** mediante MakeAppx. Si se omite `AssetsDir`, busca `Assets/` dentro de `TemplateDir` (compatibilidad anterior) o en la carpeta hermana de `MSIX_Template/`.

Ejemplo con los archivos del repositorio (usar una carpeta de salida nueva):

```powershell
 powershell.exe -NoProfile -ExecutionPolicy Bypass -File '.\build_store_msix.ps1' -AppDir '.\dist\SmartCrop' -TemplateDir '.\MSIX_Template' -AssetsDir '.\Assets' -OutputDir 'C:\SmartCrop_Test\MSIX_Rebuild_Prueba'
```

El script copia `AppxManifest.xml` de `TemplateDir`, `Assets/` de `AssetsDir` y `SmartCrop.exe` y `_internal/` de `AppDir`. No altera `Package_Final` ni el MSIX certificado. El paquete resultante puede conservar la identidad y versión del manifiesto de referencia: **no instalarlo junto con la versión publicada, ni distribuirlo como actualización**, sin revisar identidad, versión, firma y titularidad.

### Prueba efectuada el 6 de noviembre de 2026

Se ejecutó el script actualizado con `-AppDir '.\dist_store_taskbar\SmartCrop'`, `-TemplateDir '.\MSIX_Template'`, `-AssetsDir '.\Assets'` y `-OutputDir 'C:\SmartCrop_Test\MSIX_Rebuild_NuevaPlantilla'`. **No se recompiló la aplicación**: se reutilizó la compilación PyInstaller previamente comprobada. MakeAppx informó `Package creation succeeded` y generó `SmartCropAI_Rebuild_Unsigned.msix`.

SHA-256 del MSIX de prueba: `18C5E411E0CBCE2AE8E46E4C50CA01E16ECB63864C7FE93D6780564DE7EDCB9E`.

Se inspeccionó el contenido mediante `tar -tf` y se verificó la presencia de `AppxManifest.xml`, `SmartCrop.exe`, `_internal/PySide6/Qt6Core.dll`, `_internal/yolo11n.pt` y `_internal/realesrgan-ncnn-vulkan.exe`. **Esta prueba valida el empaquetado y la presencia de esos archivos, no la instalación del MSIX, su ejecución como aplicación instalada ni una reconstrucción limpia desde fuentes.**

La salida sin firma sirve para inspección técnica; **no está lista para instalarse o publicarse en Microsoft Store**. La firma, la versión, la reserva de identidad y el flujo de envío a Partner Center requieren un procedimiento independiente.

## 6. Verificaciones necesarias

1. **Realizado en la reconstrucción independiente:** `SmartCrop.exe` abrió y permitió importar, visualizar/ajustar recortes, exportar y usar la mejora IA con Real-ESRGAN. Falta una prueba equivalente en otra máquina y en el MSIX instalado.
2. Inspeccionar la presencia y licencias de modelos, Real-ESRGAN, Qt, PySide6, Shiboken6 y dependencias transitivas.
3. Comparar el inventario de DLL y plugins Qt de la nueva compilación con `QT_LGPL_COMPLIANCE.md` y `QT_SOURCE_CODE.md`.
4. Inspeccionar `AppxManifest.xml` y los recursos gráficos; validar el paquete con herramientas de Windows SDK.
5. Probar el paquete en un entorno aislado con la firma y el mecanismo de instalación adecuados.
6. Registrar versiones, hashes y comandos reales del build; la compilación independiente ya quedó documentada, pero faltan hashes comparativos y validación en otra máquina. No declarar reproducibilidad completa.

## 7. Código fuente de Qt, modificaciones y obligaciones de licencia

Las fuentes oficiales verificadas para **Qt Base 6.11.2**, **Qt SVG 6.11.2** y **Qt for Python/PySide6/Shiboken6 6.11.2**, con hashes, están en `QT_SOURCE_CODE.md`. `QT_LGPL_COMPLIANCE.md` registra una prueba funcional de reemplazo de `Qt6Core.dll` **realmente modificada** en una copia independiente de la distribución PyInstaller utilizada como base de Store, fuera de la instalación MSIX; también documenta el entorno MSVC/CMake/Ninja y las limitaciones de esa prueba.

**La prueba de reemplazo en una copia PyInstaller fuera de MSIX no demuestra que el MSIX instalado permita reemplazar y ejecutar bibliotecas Qt modificadas.** Los archivos de instalación MSIX están sujetos a integridad y restricciones de modificación. Quedan pendientes el mecanismo verificable para usar bibliotecas LGPL modificadas con la distribución Store, la oferta del código fuente correspondiente y materiales de compilación necesarios, los avisos y licencias de cada módulo/plugin, y una revisión legal apropiada. **No considerar este documento autorización para publicar.**

También queda pendiente la revisión de **AGPL-3.0 y Ultralytics**, así como de las condiciones aplicables al código propio, los pesos/modelos, Real-ESRGAN y demás componentes. La certificación técnica de Microsoft Store no sustituye esa revisión.

## 8. Referencias del repositorio

- `README.md`
- `requirements.txt`
- `SmartCrop_Store.spec`
- `MSIX_Template/AppxManifest.xml`
- `Assets/`
- `build_store_msix.ps1`
- `preparar_realesrgan.ps1`
- `preparar_vcomp140.ps1`
- `QT_LGPL_COMPLIANCE.md`
- `QT_SOURCE_CODE.md`
- `THIRD_PARTY_NOTICES.md`

## 9. Trazabilidad del código fuente y reconstrucción (06/11/2026)

- Código principal Store: `main_store.py`, incorporado en el commit `382eec6` (05/11/2026), sin modificaciones posteriores verificadas al 06/11/2026.
- SHA-256 de `main_store.py`: `761591FE2B0B88AC9DF94766DDD78A9252D94043B4992669C2322335FB55ED4A`.
- SHA-256 del `SmartCrop_Store.spec` actual: `F5FE1144D8D236E779231D378541F176E3F9FB42C00325A060B3364DB9719C72`.
- El `.spec` fue adaptado para utilizar rutas relativas de recursos gráficos.
- Reconstrucción independiente validada con Python 3.14.7 y PyInstaller 6.22.3.
- El MSIX certificado contiene Python 3.14.0.
- Las seis DLL principales de Qt coinciden por SHA-256 entre ambas distribuciones.
- Los ejecutables reconstruido y certificado presentan hashes diferentes.

**Limitación:** estos datos identifican el código fuente disponible y las diferencias conocidas entre compilaciones. No demuestran que el MSIX certificado se haya generado exactamente desde el commit `382eec6`, ni acreditan reproducibilidad binaria o cumplimiento de licencias.

## Reconstrucción de la revisión 2.0.1

El entorno exacto usado para esta revisión está registrado en `requirements_v2_lock.txt`. Con Python 3.14.7 x64 y los recursos indicados anteriormente se puede ejecutar lo siguiente desde la raíz del repositorio.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements_v2_lock.txt
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --distpath dist_v2_store --workpath build_v2_store SmartCrop_Store.spec
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\preparar_vcomp140.ps1 -DestinationDirectory .\dist_v2_store\SmartCrop\_internal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build_store_msix.ps1 -AppDir .\dist_v2_store\SmartCrop -TemplateDir .\MSIX_Template -AssetsDir .\Assets -OutputDir C:\SmartCrop_Test\MSIX_v2_Reconstruido -OutputName SmartCropAI_2.0.1.0_Store.msix
```

Preparar antes `realesrgan-ncnn-vulkan.exe` mediante `preparar_realesrgan.ps1`. El empaquetado produce un MSIX sin firma. `VALIDACION_V2.md` registra los resultados de pruebas, el inventario y los pendientes concretos. Esta receta usa el entorno registrado y el flujo de compilación existente. No se verificó de nuevo una instalación de dependencias desde cero después de esta revisión.
