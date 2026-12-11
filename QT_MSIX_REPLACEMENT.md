# SmartCrop AI · Reconstrucción de MSIX con Qt modificado

Este procedimiento describe una vía de instalación mediante reconstrucción del paquete completo, firma propia y confianza local del certificado. Se necesita una cuenta con permiso para administrar certificados del equipo. El resultado es una instalación local firmada por el usuario.

## Preparar los componentes

1. Obtener las fuentes de SmartCrop AI de la rama v2 y las fuentes de Qt de `QT_SOURCES/`. Verificar los SHA-256 de `QT_SOURCE_CODE.md`.
2. Compilar SmartCrop según `BUILD_STORE_FROM_SOURCE.md`.
3. Recompilar Qt siguiendo `QT_REBUILD_AND_REPLACEMENT.md`. Para reproducir la modificación de prueba se proporciona `QT_SOURCES/smartcrop-qt-marker.patch`.
4. Crear una copia de la distribución PyInstaller en una carpeta de trabajo. Sustituir las DLL Qt Base y `qwindows.dll` por componentes compatibles de la compilación modificada, según la guía de reconstrucción. Conservar Qt SVG compatible y comprobar el conjunto de dependencias.
5. Generar un nuevo MSIX con `build_store_msix.ps1`, usando esa carpeta como `AppDir`. Mantener la identidad y el Publisher del manifiesto y elegir una versión mayor que la instalada. El paquete para Microsoft Store usa cero en el cuarto componente de versión.

## Firmar e instalar una copia local

En PowerShell elevado, crear un certificado propio cuyo Subject coincida con el Publisher del manifiesto. Los siguientes comandos usan el Subject reservado para SmartCrop AI y una copia local llamada `SmartCrop_modificado.msix`. `signtool.exe` se obtiene del Windows SDK.

```powershell
$cert = New-SelfSignedCertificate -Type CodeSigningCert -Subject 'CN=67244E36-ACAE-4A70-9471-D2D67FACCA7B' -CertStoreLocation Cert:\LocalMachine\My -NotAfter (Get-Date).AddDays(7) -FriendlyName 'SmartCrop modificado local'
Export-Certificate -Cert $cert -FilePath .\SmartCrop_modificado.cer
Import-Certificate -FilePath .\SmartCrop_modificado.cer -CertStoreLocation Cert:\LocalMachine\TrustedPeople
signtool.exe sign /sm /s My /sha1 $cert.Thumbprint /fd SHA256 .\SmartCrop_modificado.msix
Add-AppxPackage -Path .\SmartCrop_modificado.msix
```

Confiar en el certificado habilita la instalación de paquetes firmados con su clave. Guardar la clave bajo control del usuario. La confianza debe mantenerse mientras se utilice la instalación local. Para una prueba temporal, restaurar la aplicación oficial y retirar después la confianza y el certificado con su clave.

La aplicación puede abrirse desde el menú Inicio o mediante su identificador de aplicación.

```powershell
$paquete = Get-AppxPackage 'eskimal.SmartCropAI'
Start-Process explorer.exe -ArgumentList ('shell:AppsFolder\' + $paquete.PackageFamilyName + '!App')
```

## Alcance de la verificación

`VALIDACION_V2.md` registra los paquetes y bibliotecas probados. La prueba compara el archivo de Qt instalado con la biblioteca modificada conocida y observa el módulo cargado por el proceso. El código fuente y las herramientas permiten preparar otras modificaciones compatibles, que requieren sus propias pruebas.

Esta vía resuelve una comprobación técnica de instalación local. La evaluación completa de LGPL incluye también fuentes, opciones de compilación, avisos, condiciones de distribución y términos de la tienda.

Documentación de firma y confianza de Microsoft. https://learn.microsoft.com/en-us/windows/msix/package/signing-package-overview
