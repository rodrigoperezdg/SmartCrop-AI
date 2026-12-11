# Runtime de Microsoft

La revisión de empaquetado posterior a 2.0.1 fija Visual C++ Redistributable x64
14.52.37025.0. `RUNTIME_MICROSOFT_INVENTARIO.json` identifica el instalador
oficial y las doce DLL de su CAB x64 mediante SHA-256. Tanto el instalador como
las DLL tienen firma Authenticode válida de Microsoft Corporation.

Origen oficial https://aka.ms/vc14/vc_redist.x64.exe

`preparar_runtime_microsoft.py` descarga ese instalador, verifica su hash y firma,
extrae sus CAB sin ejecutarlo y verifica las firmas y hashes de las DLL. No
instala software ni acepta una licencia en nombre del usuario. Requiere Python,
Windows y 7-Zip. Si cambia el instalador del enlace, se detiene para revisión.

Los dos SPEC emplean `smartcrop_empaquetado.py` para sustituir todas las copias
de ese runtime por las verificadas. Se rechazan otras DLL tomadas de la
instalación de Codex. El paquete no incluye UCRT ni API sets procedentes de otra
aplicación; Windows 10/11, destino del MSIX, proporciona esos componentes.

La redistribución de estos archivos está sujeta a los términos de Microsoft,
no a AGPL. El desarrollador aceptó expresamente la licencia de Visual Studio
Community 2022 y se comprobó su instalación. Microsoft indica que las
aplicaciones creadas con herramientas v14 de Visual Studio 2017–2026 pueden usar
el último redistribuible v14 y que la redistribución exige una licencia válida
de Visual Studio. No deben sustituirse las DLL por copias de otra aplicación.

Documentación y términos oficiales

- https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/
- https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files
- https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution
- https://visualstudio.microsoft.com/license-terms/vs2022-ga-community/
- https://aka.ms/VCRedistLicense
- https://learn.microsoft.com/en-us/cpp/windows/universal-crt-deployment

`preparar_vcomp140.ps1` conserva el procedimiento histórico de 2.0.1 para
VCOMP140 14.44. No ejecutarlo después de la nueva preparación, que usa un conjunto
coherente 14.52. Las pruebas de 2.0.1 documentadas anteriormente corresponden a
los archivos históricos, no a esta revisión.
