# Fuentes correspondientes de terceros

Revisión del 11 de diciembre de 2026. Los archivos se ofrecen sin modificaciones
en este mismo repositorio público, junto con el código de SmartCrop y sus
instrucciones de compilación. Cada archivo conserva sus licencias y scripts de
construcción originales. No se impone una licencia de SmartCrop a componentes de terceros.

| Componente | Versión | Material publicado | Licencia |
| --- | --- | --- | --- |
| Ultralytics | 8.4.157 | `FUENTES_TERCEROS/ultralytics-8.4.157.tar.gz` | AGPL-3.0 |
| Ultralytics THOP | 2.2.5 | `FUENTES_TERCEROS/ultralytics_thop-2.2.5.tar.gz` | AGPL-3.0 |
| Ultralytics Platform | 0.1.104 | `FUENTES_TERCEROS/ultralytics_platform-0.1.104.tar.gz` | AGPL-3.0-only |
| certifi | 2026.10.23 | `FUENTES_TERCEROS/certifi-2026.10.23.tar.gz` | MPL-2.0 |
| Qt Base | 6.11.2 | `QT_SOURCES/qtbase-everywhere-src-6.11.2.tar.xz` | LGPL-3.0 y licencias de terceros |
| Qt SVG | 6.11.2 | `QT_SOURCES/qtsvg-everywhere-src-6.11.2.tar.xz` | LGPL-3.0 y licencias de terceros |
| Qt Image Formats | 6.11.2 | `QT_SOURCES/qtimageformats-everywhere-src-6.11.2.tar.xz` | LGPL-3.0 y licencias de terceros |
| PySide6 y Shiboken6 | 6.11.2 | `QT_SOURCES/pyside-setup-everywhere-src-6.11.2.tar.xz` | LGPL-3.0 y licencias de terceros |

Descarga directa de la carpeta de fuentes:
https://github.com/rodrigoperezdg/SmartCrop-AI/tree/v2/FUENTES_TERCEROS

Fuentes Qt:
https://github.com/rodrigoperezdg/SmartCrop-AI/tree/v2/QT_SOURCES

`FUENTES_TERCEROS/SHA256_ORIGEN.json` conserva las URL originales de PyPI y los
SHA-256 verificados contra sus metadatos. `VERIFICACION_INSTALADOS.json` registra
la coincidencia byte a byte de los 279 archivos Python/PEM instalados de esos
cuatro paquetes con sus fuentes. Los archivos adicionales del sdist incluyen
los sistemas de construcción, pruebas, documentación y licencias originales.

Para reconstruir estos paquetes puros de Python, extraer sus sdist y ejecutar
`python -m pip wheel --no-deps <carpeta_extraida>` con el sistema de construcción
declarado en cada `pyproject.toml`. Para la aplicación completa, consultar
`BUILD_STORE_FROM_SOURCE.md` y `requirements_v2_lock.txt`. No se alteraron las
fuentes de estos cuatro componentes.

Para modificar y sustituir Qt, consultar `QT_REBUILD_AND_REPLACEMENT.md` y
`QT_MSIX_REPLACEMENT.md`. Incluyen el parche de prueba y el procedimiento para
instalar un paquete reconstruido con firma propia. Las fuentes Qt publicadas
incluyen también las bibliotecas de terceros integradas en esos módulos.

Estos materiales no resuelven la autorización pendiente de los pesos
Real-ESRGAN ni las condiciones de Intel OpenMP. El estado concreto de la
revisión se mantiene en `LICENCIAS_REVISION_2.md`.
