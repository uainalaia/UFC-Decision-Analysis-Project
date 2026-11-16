# MMA Decision Lab para Windows

La edición de escritorio 1.0.0 conserva el motor analítico y las ocho vistas de la aplicación. Su autor visible es **Omar**. El instalador incluye Python y las dependencias de ejecución, el archivo de datos local fijado, el modelo histórico ya preparado, los recursos visuales y la guía PDF en español.

## Instalación y uso

1. Ejecuta `MMA-Decision-Lab-1.0.0-Windows-x64-Setup.exe`.
2. Selecciona el idioma y la carpeta de instalación. Se instala para el usuario actual, sin exigir permisos de administrador.
3. Si Microsoft WebView2 no está instalado, el asistente informa de ello y utiliza el instalador oficial de Microsoft. Solamente este paso necesita Internet.
4. Abre **MMA Decision Lab** desde el escritorio o el menú Inicio.
5. En **Ayuda**, abre la guía visual en español o **Acerca de** para consultar la autoría y la versión.
6. Utiliza las ocho vistas y los botones de exportación de la misma forma que en la versión local. Las descargas utilizan los controles de archivos de Windows.
7. Cierra la ventana para detener su proceso de análisis local.

Requisitos: Windows 10 22H2 o Windows 11, arquitectura x64 y Microsoft WebView2. No se necesita instalar Python. Los cálculos funcionan sin conexión después de instalar el componente de ventana.

La instalación y los datos del usuario se separan: los recursos de trabajo se preparan en la carpeta de datos locales de **MMA Decision Lab**, por versión. El desinstalador retira los archivos que instaló y conserva esos datos de trabajo. Los registros de errores permanecen localmente en la subcarpeta `logs`.

Para perfiles de prueba o una ubicación personalizada, la variable `MMA_DECISION_LAB_DATA_DIR` permite elegir una carpeta de datos distinta sin modificar el perfil de Windows.

## Firma

La firma de autor **Omar** aparece en la aplicación y en los metadatos del instalador. Una firma Authenticode autentica los archivos con un certificado de firma de código. Un certificado **autofirmado** permite comprobar la firma frente a ese certificado, pero no acredita públicamente la identidad del editor y Windows puede advertir que no es de confianza. No se instala un certificado raíz de confianza ni se desactivan protecciones de Windows.

Para que Windows reconozca públicamente al editor se necesita un certificado emitido por una autoridad reconocida o un servicio equivalente de firma. La edición de escritorio no promete eliminar las advertencias de SmartScreen.

## Reconstrucción

Desde el entorno del proyecto, instala las herramientas enumeradas en `desktop/build-requirements.txt`. El proyecto usa PyInstaller para el runtime y pywebview/WebView2 para la ventana. El compilador Inno Setup puede suministrarse con `--compiler`.

```powershell
.venv/Scripts/python.exe desktop/build.py --compiler RUTA_AL_COMPILADOR_ISCC
```

Para firmar, proporciona el identificador de un certificado de firma de código del almacén personal de Windows. Las claves privadas nunca se copian al instalador:

```powershell
.venv/Scripts/python.exe desktop/build.py --certificate-thumbprint IDENTIFICADOR_DEL_CERTIFICADO
```

El bootstrapper de WebView2 se obtiene de Microsoft y se valida con Authenticode antes de la compilación. Debe estar en `tmp/desktop_build_tools/vendor/MicrosoftEdgeWebview2Setup.exe`. El proceso de compilación incorpora únicamente recursos permitidos y genera un manifiesto SHA-256 con rutas relativas. Las claves, certificados, entornos de desarrollo y archivos locales del asistente se excluyen.

Los resultados binarios de `output/desktop/` son una entrega local y están excluidos de Git. Contienen la copia local del archivo de investigación: conserva los avisos y las licencias de terceros que acompañan al paquete al compartirlo. La creación del instalador no publica archivos en GitHub.

## Referencias de implementación

- [PyInstaller: información de ejecución y recursos](https://pyinstaller.org/en/stable/runtime-information.html).
- [pywebview: API de ventanas y menús](https://pywebview.flowrl.com/api/).
- [Microsoft: distribución de WebView2](https://learn.microsoft.com/microsoft-edge/webview2/concepts/distribution).
- [Inno Setup: instalación para el usuario actual](https://jrsoftware.org/ishelp/topic_setup_privilegesrequired.htm).
