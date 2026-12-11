
# SmartCrop AI
# Copyright (C) 2026 Rodrigo Perez
#
# SPDX-License-Identifier: AGPL-3.0-only
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License
# as published by the Free Software Foundation, version 3.
#
# This program is distributed WITHOUT ANY WARRANTY; without even
# the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
# PURPOSE. See the GNU Affero General Public License for details.
#
# You should have received a copy of the GNU Affero General Public
# License along with this program. If not, see
# https://www.gnu.org/licenses/agpl-3.0.html.

import sys
import sys
import os
import subprocess
from tempfile import TemporaryDirectory
import winsound
import time

try:
    import pillow_avif  # Registra soporte AVIF en Pillow (requiere pillow-avif-plugin)
    AVIF_DISPONIBLE = True
except ImportError:
    AVIF_DISPONIBLE = False

from PIL import Image
import cv2
from ultralytics import YOLO
from smartcrop_acerca import mostrar_acerca_de

from PySide6.QtWidgets import (
    QMenu,
    QSizePolicy,
    QToolButton,
    QSplashScreen,
    QProgressBar,
    QApplication,
    QWidget,
    QPushButton,
    QLabel,
    QFileDialog,
    QScrollArea,
    QGridLayout,
    QComboBox,
    QMessageBox,
    QVBoxLayout,
    QHBoxLayout,
    QDialog,
    QProgressDialog,
    QCheckBox,
    QSlider,
    QLineEdit,
    QGroupBox
)

from PySide6.QtGui import (
    QPixmap,
    QPalette,
    QDesktopServices,
    QColor,
    QPainter,
    QPen,
    QIcon,
    QImage
)

from PySide6.QtCore import (
    Qt,
    QPoint,
    QTimer,
    QThread,
    Signal,
    QSettings,
    QUrl
)


# ============================================================
# APLICACIÓN
# ============================================================

# Identificador de aplicacion para Windows
import ctypes

ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
    "eskimal.SmartCropAI"
)

app = QApplication(sys.argv)

ventana = QWidget()
configuracion = QSettings("SmartCrop AI", "SmartCrop AI")
ruta_logo = (
    os.path.join(sys._MEIPASS, "SmartCrop_Master.png")
    if getattr(sys, "frozen", False)
    else os.path.join(os.path.dirname(__file__), "Assets", "SmartCrop_Master.png")
)
logo = QPixmap(ruta_logo)
if not logo.isNull():
    app.setWindowIcon(QIcon(logo))
    intro = QSplashScreen(logo.scaled(280, 280, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    intro.showMessage("Iniciando SmartCrop AI…", Qt.AlignBottom | Qt.AlignHCenter, Qt.white)
    intro.show()
    app.processEvents()
else:
    intro = None

ventana.setWindowTitle(
    "SmartCrop AI"
)

ventana.resize(
    1200,
    800
)


# ============================================================
# REAL-ESRGAN / RECURSOS
# ============================================================

if getattr(sys, "frozen", False):

    CARPETA_APP = os.path.dirname(
        os.path.abspath(
            sys.executable
        )
    )

    CARPETA_RECURSOS = os.path.join(
        CARPETA_APP,
        "_internal"
    )

else:

    CARPETA_APP = os.path.dirname(
        os.path.abspath(__file__)
    )

    CARPETA_RECURSOS = CARPETA_APP


# ------------------------------------------------------------
# Real-ESRGAN
# ------------------------------------------------------------

RUTA_ESRGAN = os.path.join(
    CARPETA_RECURSOS,
    "realesrgan-ncnn-vulkan.exe"
)

CARPETA_MODELOS = os.path.join(
    CARPETA_RECURSOS,
    "models"
)


# ------------------------------------------------------------
# Fallback:
# por si Real-ESRGAN está al lado del EXE
# ------------------------------------------------------------

if not os.path.isfile(
    RUTA_ESRGAN
):

    ruta_alternativa = os.path.join(
        CARPETA_APP,
        "realesrgan-ncnn-vulkan.exe"
    )

    modelos_alternativos = os.path.join(
        CARPETA_APP,
        "models"
    )

    if os.path.isfile(
        ruta_alternativa
    ):

        RUTA_ESRGAN = (
            ruta_alternativa
        )

        CARPETA_MODELOS = (
            modelos_alternativos
        )


def es_real_esrgan_disponible():

    return (
        os.path.isfile(
            RUTA_ESRGAN
        )
        and
        os.path.isdir(
            CARPETA_MODELOS
        )
    )


# ============================================================
# MODELO YOLO
# ============================================================

print(
    "Cargando modelo YOLO..."
)

ruta_yolo = os.path.join(
    CARPETA_RECURSOS,
    "yolo11n.pt"
)

# Fallback para desarrollo o builds
# donde el modelo quede al lado del EXE.

if not os.path.isfile(
    ruta_yolo
):

    ruta_yolo_alternativa = os.path.join(
        CARPETA_APP,
        "yolo11n.pt"
    )

    if os.path.isfile(
        ruta_yolo_alternativa
    ):

        ruta_yolo = (
            ruta_yolo_alternativa
        )


modelo_yolo = YOLO(
    ruta_yolo
)

print(
    "Modelo YOLO cargado."
)


detector_caras = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)


# ============================================================
# VARIABLES
# ============================================================

archivos_seleccionados = []
fotos_para_exportar = set()
exportacion_activa = False
importacion_activa = False

analisis_cache = {}

# Seguimiento opcional de carpeta
carpeta_monitoreada = ""
archivos_vistos_carpeta = set()
archivos_pendientes_estabilidad = {}

ajustes_manuales = {}

fotos_mejorar_ia = {}

prefijos_salida = {}

sufijos_salida = {}

tamano_miniatura = 520


# ============================================================
# INTERFAZ PRINCIPAL
# ============================================================

layout_principal = QVBoxLayout(
    ventana
)


titulo = QLabel(
    "SmartCrop AI"
)

titulo.setAlignment(
    Qt.AlignCenter
)

titulo.setStyleSheet("""
    QLabel {
        font-size: 24px;
        font-weight: bold;
        padding: 10px;
    }
""")

cabecera = QHBoxLayout()
marca = QLabel()
marca.setPixmap(logo.scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation))
cabecera.addWidget(marca)
cabecera.addWidget(titulo, 1)
boton_tema = QPushButton("Modo noche")
boton_tema.setCheckable(True)
cabecera.addWidget(boton_tema)
boton_actualizaciones = QPushButton("Actualizaciones")
cabecera.addWidget(boton_actualizaciones)
boton_acerca = QPushButton("Acerca de")
cabecera.addWidget(boton_acerca)
layout_principal.addLayout(cabecera)


# ============================================================
# CONTROLES PRINCIPALES
# ============================================================

layout_controles = QHBoxLayout()


# ------------------------------------------------------------
# SELECCIONAR
# ------------------------------------------------------------

boton_seleccionar = QPushButton(
    "Seleccionar fotos"
)

boton_seleccionar.setMinimumHeight(
    40
)

layout_controles.addWidget(
    boton_seleccionar
)


# ------------------------------------------------------------
# CARPETA SINCRONIZADA
# ------------------------------------------------------------

boton_carpeta = QPushButton("Vigilar carpeta…")
boton_carpeta.setMinimumHeight(40)
layout_controles.addWidget(boton_carpeta)

boton_detener_carpeta = QPushButton("Detener vigilancia")
boton_detener_carpeta.setMinimumHeight(40)
boton_detener_carpeta.setEnabled(False)
layout_controles.addWidget(boton_detener_carpeta)

boton_limpiar = QPushButton("Limpiar todo")
boton_limpiar.setMinimumHeight(40)
layout_controles.addWidget(boton_limpiar)


# ------------------------------------------------------------
# FORMATO
# ------------------------------------------------------------

formato = QComboBox()

formato.setMinimumHeight(
    40
)

formato.addItem(
    "1920 × 880",
    (1920, 880)
)

formato.addItem(
    "1920 × 1080",
    (1920, 1080)
)

formato.addItem(
    "1080 × 1350",
    (1080, 1350)
)

formato.addItem(
    "1080 × 1920",
    (1080, 1920)
)

layout_controles.addWidget(
    formato
)


# ------------------------------------------------------------
# FORMATO DE ARCHIVO
# ------------------------------------------------------------

formato_salida = QComboBox()

formato_salida.setMinimumHeight(
    40
)

formato_salida.addItem(
    "JPG",
    "jpg"
)

formato_salida.addItem(
    "PNG",
    "png"
)

layout_controles.addWidget(
    formato_salida
)


# ------------------------------------------------------------
# REAL-ESRGAN
# ------------------------------------------------------------

mejora_ia = QComboBox()

mejora_ia.setMinimumHeight(
    40
)

mejora_ia.addItem(
    "IA: Desactivada",
    0
)

mejora_ia.addItem(
    "IA: Real-ESRGAN",
    4
)

layout_controles.addWidget(
    mejora_ia
)


# ------------------------------------------------------------
# IA TODAS
# ------------------------------------------------------------

boton_ia_todas = QPushButton(
    "✨ IA: Seleccionar todas"
)

boton_ia_todas.setMinimumHeight(
    40
)

layout_controles.addWidget(
    boton_ia_todas
)


# ------------------------------------------------------------
# EXPORTAR
# ------------------------------------------------------------

boton_exportar = QPushButton(
    "Exportar todas"
)

boton_exportar.setMinimumHeight(
    40
)

boton_exportar.setMinimumWidth(
    150
)

boton_exportar.setStyleSheet("""
    QPushButton {
        background-color: #22a447;
        color: white;
        font-size: 15px;
        font-weight: bold;
        border: none;
        border-radius: 6px;
        padding: 8px 18px;
    }

    QPushButton:hover {
        background-color: #1d8f3d;
    }

    QPushButton:pressed {
        background-color: #176f30;
    }

    QPushButton:disabled {
        background-color: #777777;
        color: #dddddd;
    }
""")

layout_controles.addWidget(boton_exportar)
boton_exportar_seleccion = QPushButton("Exportar seleccionadas")
boton_exportar_seleccion.setEnabled(False)
layout_controles.addWidget(boton_exportar_seleccion)


layout_principal.addLayout(
    layout_controles
)


# ============================================================
# NOMBRES DE SALIDA
# ============================================================

grupo_nombres = QGroupBox(
    "Nombre de salida"
)

layout_nombres = QHBoxLayout(
    grupo_nombres
)


label_prefijo = QLabel(
    "Prefijo:"
)

layout_nombres.addWidget(
    label_prefijo
)


prefijo_global = QLineEdit()

prefijo_global.setPlaceholderText(
    "Ej: MUNDIAL_"
)

prefijo_global.setMinimumHeight(
    32
)

layout_nombres.addWidget(
    prefijo_global
)


label_sufijo = QLabel(
    "Sufijo:"
)

layout_nombres.addWidget(
    label_sufijo
)


sufijo_global = QLineEdit()

sufijo_global.setPlaceholderText(
    "Ej: _FINAL"
)

sufijo_global.setMinimumHeight(
    32
)

layout_nombres.addWidget(
    sufijo_global
)


boton_aplicar_nombres = QPushButton(
    "Aplicar a todas"
)

boton_aplicar_nombres.setMinimumHeight(
    32
)

layout_nombres.addWidget(
    boton_aplicar_nombres
)


layout_principal.addWidget(
    grupo_nombres
)


# ============================================================
# TAMAÑO DE MINIATURAS
# ============================================================

fila_miniaturas = QHBoxLayout()


label_miniaturas = QLabel(
    "Tamaño de miniaturas:"
)

fila_miniaturas.addWidget(
    label_miniaturas
)


boton_menos = QPushButton(
    "−"
)

boton_menos.setFixedWidth(
    35
)

fila_miniaturas.addWidget(
    boton_menos
)


slider_miniaturas = QSlider(
    Qt.Horizontal
)

slider_miniaturas.setMinimum(
    250
)

slider_miniaturas.setMaximum(
    700
)

slider_miniaturas.setValue(
    tamano_miniatura
)

slider_miniaturas.setSingleStep(
    25
)

slider_miniaturas.setPageStep(
    50
)

fila_miniaturas.addWidget(
    slider_miniaturas
)


boton_mas = QPushButton(
    "+"
)

boton_mas.setFixedWidth(
    35
)

fila_miniaturas.addWidget(
    boton_mas
)


label_tamano_miniaturas = QLabel(
    f"{tamano_miniatura}px"
)

label_tamano_miniaturas.setMinimumWidth(
    60
)

fila_miniaturas.addWidget(
    label_tamano_miniaturas
)


mostrar_caras = QCheckBox("Mostrar caras detectadas")
fila_miniaturas.addWidget(mostrar_caras)
layout_principal.addLayout(fila_miniaturas)


# ============================================================
# ÁREA DE FOTOS
# ============================================================

class Galeria(QScrollArea):
    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        if self.widget() is not None:
            QTimer.singleShot(0, acomodar_tarjetas)


scroll = Galeria()

scroll.setWidgetResizable(
    True
)

contenedor = QWidget()

grid = QGridLayout(
    contenedor
)

grid.setSpacing(20)
grid.setAlignment(Qt.AlignTop | Qt.AlignLeft)

scroll.setWidget(
    contenedor
)

layout_principal.addWidget(
    scroll
)


# ============================================================
# PILLOW → QPIXMAP
# ============================================================

def pillow_a_pixmap(
    imagen
):

    imagen = imagen.convert(
        "RGB"
    )

    datos = imagen.tobytes(
        "raw",
        "RGB"
    )

    qimage = QImage(
        datos,
        imagen.width,
        imagen.height,
        imagen.width * 3,
        QImage.Format_RGB888
    )

    return QPixmap.fromImage(
        qimage.copy()
    )


# ============================================================
# ANALIZAR RESOLUCIÓN
# ============================================================

def obtener_estado_resolucion(
    archivo,
    ancho_salida,
    alto_salida
):

    try:

        with Image.open(
            archivo
        ) as imagen:

            ancho_original = imagen.width
            alto_original = imagen.height

    except Exception:

        return {
            "estado": "verde",
            "icono": "🟢",
            "titulo": "Resolución no disponible",
            "tooltip": (
                "No se pudo determinar "
                "la resolución original."
            ),
            "ancho_original": 0,
            "alto_original": 0
        }


    porcentaje_ancho = (
        ancho_original /
        ancho_salida
        if ancho_salida > 0
        else 1
    )


    porcentaje_alto = (
        alto_original /
        alto_salida
        if alto_salida > 0
        else 1
    )


    porcentaje_minimo = min(
        porcentaje_ancho,
        porcentaje_alto
    )


    if (
        ancho_original >= ancho_salida
        and
        alto_original >= alto_salida
    ):

        estado = "verde"

        icono = "🟢"

        titulo = (
            "Resolución suficiente"
        )

        recomendacion = (
            "No necesita escalado por resolución."
        )


    elif porcentaje_minimo < 0.80:

        estado = "rojo"

        icono = "🔴"

        titulo = (
            "Resolución baja"
        )

        recomendacion = (
            "Se recomienda considerar "
            "Real-ESRGAN."
        )


    else:

        estado = "amarillo"

        icono = "🟡"

        titulo = (
            "Resolución justa"
        )

        recomendacion = (
            "La imagen puede exportarse, "
            "pero puede beneficiarse de "
            "Real-ESRGAN."
        )


    tooltip = (
        f"{icono} {titulo}\n\n"
        f"Original: "
        f"{ancho_original} × {alto_original}\n"
        f"Salida: "
        f"{ancho_salida} × {alto_salida}\n\n"
        f"{recomendacion}"
    )


    return {
        "estado": estado,
        "icono": icono,
        "titulo": titulo,
        "tooltip": tooltip,
        "ancho_original": ancho_original,
        "alto_original": alto_original,
        "porcentaje_ancho": porcentaje_ancho,
        "porcentaje_alto": porcentaje_alto,
        "porcentaje_minimo": porcentaje_minimo
    }


# ============================================================
# COMPROBAR RESOLUCIÓN
# ============================================================

def imagen_es_mas_chica_que_formato(
    archivo,
    ancho_salida,
    alto_salida
):

    estado = obtener_estado_resolucion(
        archivo,
        ancho_salida,
        alto_salida
    )

    return (
        estado["estado"] != "verde"
    )


# ============================================================
# ANÁLISIS IA
# ============================================================

def analizar_foto(
    archivo
):

    if archivo in analisis_cache:

        return analisis_cache[
            archivo
        ]


    print()
    print(
        "Analizando con IA:"
    )

    print(
        archivo
    )


    try:
        imagen_pil = Image.open(archivo).convert("RGB")
        import numpy as np
        imagen_cv = cv2.cvtColor(
            np.array(imagen_pil),
            cv2.COLOR_RGB2BGR
        )
    except Exception:
        imagen_cv = None

    caras = []


    # --------------------------------------------------------
    # CARAS
    # --------------------------------------------------------

    if imagen_cv is not None:

        gris = cv2.cvtColor(
            imagen_cv,
            cv2.COLOR_BGR2GRAY
        )

        detecciones_caras = (
            detector_caras.detectMultiScale(
                gris,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(50, 50)
            )
        )

        for x, y, ancho, alto in (
            detecciones_caras
        ):

            caras.append({
                "bbox": (
                    x,
                    y,
                    x + ancho,
                    y + alto
                ),
                "centro": (
                    x + ancho // 2,
                    y + alto // 2
                )
            })


    # --------------------------------------------------------
    # YOLO
    # --------------------------------------------------------

    resultados = modelo_yolo(
        archivo,
        verbose=False
    )

    objetos = []


    for resultado in resultados:

        if resultado.boxes is None:

            continue


        for box in resultado.boxes:

            x1, y1, x2, y2 = (
                box.xyxy[0]
                .cpu()
                .numpy()
            )

            confianza = float(
                box.conf[0]
                .cpu()
                .numpy()
            )

            clase = int(
                box.cls[0]
                .cpu()
                .numpy()
            )

            nombre = (
                modelo_yolo.names[
                    clase
                ]
            )


            objetos.append({
                "nombre": nombre,
                "confianza": confianza,
                "bbox": (
                    int(x1),
                    int(y1),
                    int(x2),
                    int(y2)
                ),
                "centro": (
                    int(
                        (x1 + x2) / 2
                    ),
                    int(
                        (y1 + y2) / 2
                    )
                )
            })


    # --------------------------------------------------------
    # PERSONAS
    # --------------------------------------------------------

    personas = [
        o
        for o in objetos
        if (
            o["nombre"] == "person"
            and
            o["confianza"] >= 0.40
        )
    ]


    grupo = None


    # --------------------------------------------------------
    # GRUPO
    # --------------------------------------------------------

    if personas:

        x1 = min(
            p["bbox"][0]
            for p in personas
        )

        y1 = min(
            p["bbox"][1]
            for p in personas
        )

        x2 = max(
            p["bbox"][2]
            for p in personas
        )

        y2 = max(
            p["bbox"][3]
            for p in personas
        )


        ancho = max(
            1,
            x2 - x1
        )

        alto = max(
            1,
            y2 - y1
        )


        margen_x = max(
            20,
            int(
                ancho * 0.08
            )
        )


        margen_arriba = max(
            35,
            int(
                alto * 0.18
            )
        )


        margen_abajo = max(
            20,
            int(
                alto * 0.08
            )
        )


        grupo = (
            x1 - margen_x,
            y1 - margen_arriba,
            x2 + margen_x,
            y2 + margen_abajo
        )


    # --------------------------------------------------------
    # PUNTO DE INTERÉS
    # --------------------------------------------------------

    punto = None


    if personas:

        promedio_x = int(
            sum(
                p["centro"][0]
                for p in personas
            )
            /
            len(personas)
        )


        promedio_y = int(
            sum(
                p["centro"][1]
                for p in personas
            )
            /
            len(personas)
        )


        if caras:

            promedio_cara_y = int(
                sum(
                    c["centro"][1]
                    for c in caras
                )
                /
                len(caras)
            )


            promedio_y = int(
                (
                    promedio_y
                    +
                    promedio_cara_y * 2
                )
                /
                3
            )


        punto = (
            promedio_x,
            promedio_y
        )


    else:

        objetos_validos = [
            o
            for o in objetos
            if o["confianza"] >= 0.45
        ]


        if objetos_validos:

            principal = max(
                objetos_validos,
                key=lambda x:
                x["confianza"]
            )

            punto = principal[
                "centro"
            ]


        elif caras:

            punto = (
                int(
                    sum(
                        c["centro"][0]
                        for c in caras
                    )
                    /
                    len(caras)
                ),
                int(
                    sum(
                        c["centro"][1]
                        for c in caras
                    )
                    /
                    len(caras)
                )
            )


    analisis = {
        "personas": personas,
        "caras": caras,
        "objetos": objetos,
        "grupo": grupo,
        "punto": punto
    }


    analisis_cache[
        archivo
    ] = analisis


    print(
        "  Personas:",
        len(personas)
    )

    print(
        "  Caras:",
        len(caras)
    )


    return analisis


# ============================================================
# CROP DE GRUPO
# ============================================================

def calcular_crop_grupo(
    ancho_original,
    alto_original,
    ancho_salida,
    alto_salida,
    grupo
):

    x1, y1, x2, y2 = grupo


    x1 = max(
        0,
        x1
    )

    y1 = max(
        0,
        y1
    )

    x2 = min(
        ancho_original,
        x2
    )

    y2 = min(
        alto_original,
        y2
    )


    ancho_grupo = max(
        1,
        x2 - x1
    )

    alto_grupo = max(
        1,
        y2 - y1
    )


    ratio = (
        ancho_salida /
        alto_salida
    )


    ratio_grupo = (
        ancho_grupo /
        alto_grupo
    )


    if ratio_grupo > ratio:

        crop_ancho = ancho_grupo

        crop_alto = int(
            crop_ancho /
            ratio
        )

    else:

        crop_alto = alto_grupo

        crop_ancho = int(
            crop_alto *
            ratio
        )


    if crop_ancho > ancho_original:

        crop_ancho = (
            ancho_original
        )

        crop_alto = int(
            crop_ancho /
            ratio
        )


    if crop_alto > alto_original:

        crop_alto = (
            alto_original
        )

        crop_ancho = int(
            crop_alto *
            ratio
        )


    centro_x = (
        x1 + x2
    ) / 2

    centro_y = (
        y1 + y2
    ) / 2


    izquierda = int(
        centro_x -
        crop_ancho / 2
    )

    arriba = int(
        centro_y -
        crop_alto / 2
    )


    izquierda = max(
        0,
        min(
            izquierda,
            ancho_original -
            crop_ancho
        )
    )


    arriba = max(
        0,
        min(
            arriba,
            alto_original -
            crop_alto
        )
    )


    return (
        izquierda,
        arriba,
        izquierda +
        crop_ancho,
        arriba +
        crop_alto
    )


# ============================================================
# CROP NORMAL
# ============================================================

def calcular_crop_normal(
    imagen,
    ancho_salida,
    alto_salida,
    centro=None
):

    ancho_original = (
        imagen.width
    )

    alto_original = (
        imagen.height
    )


    ratio_original = (
        ancho_original /
        alto_original
    )

    ratio_salida = (
        ancho_salida /
        alto_salida
    )


    if ratio_original > ratio_salida:

        crop_ancho = int(
            alto_original *
            ratio_salida
        )


        if centro:

            izquierda = int(
                centro[0]
                -
                crop_ancho / 2
            )

        else:

            izquierda = int(
                (
                    ancho_original -
                    crop_ancho
                ) / 2
            )


        izquierda = max(
            0,
            min(
                izquierda,
                ancho_original -
                crop_ancho
            )
        )


        arriba = 0

        derecha = (
            izquierda +
            crop_ancho
        )

        abajo = (
            alto_original
        )


    else:

        crop_alto = int(
            ancho_original /
            ratio_salida
        )


        if centro:

            arriba = int(
                centro[1]
                -
                crop_alto / 2
            )

        else:

            arriba = int(
                (
                    alto_original -
                    crop_alto
                ) / 2
            )


        arriba = max(
            0,
            min(
                arriba,
                alto_original -
                crop_alto
            )
        )


        izquierda = 0

        derecha = (
            ancho_original
        )

        abajo = (
            arriba +
            crop_alto
        )


    return (
        izquierda,
        arriba,
        derecha,
        abajo
    )


# ============================================================
# CROP AUTOMÁTICO
# ============================================================

def obtener_crop_automatico(
    archivo,
    imagen,
    ancho_salida,
    alto_salida
):

    analisis = analizar_foto(
        archivo
    )


    grupo = analisis[
        "grupo"
    ]


    if grupo:

        return calcular_crop_grupo(
            imagen.width,
            imagen.height,
            ancho_salida,
            alto_salida,
            grupo
        )


    return calcular_crop_normal(
        imagen,
        ancho_salida,
        alto_salida,
        analisis["punto"]
    )


# ============================================================
# CROP ACTUAL
# ============================================================

def obtener_crop_actual(
    archivo,
    imagen,
    ancho_salida,
    alto_salida
):

    crop_automatico = (
        obtener_crop_automatico(
            archivo,
            imagen,
            ancho_salida,
            alto_salida
        )
    )


    ajustes = ajustes_manuales.get(
        archivo
    )


    if not ajustes:

        return crop_automatico


    x1, y1, x2, y2 = (
        crop_automatico
    )


    ancho_crop = (
        x2 - x1
    )

    alto_crop = (
        y2 - y1
    )


    zoom = ajustes[
        "zoom"
    ]


    nuevo_ancho = int(
        ancho_crop /
        zoom
    )

    nuevo_alto = int(
        alto_crop /
        zoom
    )


    nuevo_ancho = max(
        10,
        min(
            nuevo_ancho,
            imagen.width
        )
    )

    nuevo_alto = max(
        10,
        min(
            nuevo_alto,
            imagen.height
        )
    )


    centro_x = (
        x1 + x2
    ) / 2

    centro_y = (
        y1 + y2
    ) / 2


    centro_x += (
        ajustes["x"] *
        imagen.width
    )

    centro_y += (
        ajustes["y"] *
        imagen.height
    )


    izquierda = int(
        centro_x -
        nuevo_ancho / 2
    )

    arriba = int(
        centro_y -
        nuevo_alto / 2
    )


    izquierda = max(
        0,
        min(
            izquierda,
            imagen.width -
            nuevo_ancho
        )
    )


    arriba = max(
        0,
        min(
            arriba,
            imagen.height -
            nuevo_alto
        )
    )


    return (
        izquierda,
        arriba,
        izquierda +
        nuevo_ancho,
        arriba +
        nuevo_alto
    )


# ============================================================
# PREVIEW
# ============================================================

def dibujar_caras(pixmap, archivo, crop):
    if not mostrar_caras.isChecked() or pixmap.isNull():
        return
    izquierda, arriba, derecha, abajo = crop
    escala_x = pixmap.width() / (derecha - izquierda)
    escala_y = pixmap.height() / (abajo - arriba)
    pintor = QPainter(pixmap)
    pintor.setPen(QPen(QColor("#38ee72"), 2, Qt.DotLine))
    for cara in analisis_cache.get(archivo, {}).get("caras", []):
        x1, y1, x2, y2 = cara["bbox"]
        pintor.drawRect(
            round((x1 - izquierda) * escala_x),
            round((y1 - arriba) * escala_y),
            round((x2 - x1) * escala_x),
            round((y2 - y1) * escala_y),
        )
    pintor.end()


def generar_preview(
    archivo,
    ancho_salida,
    alto_salida
):

    imagen = Image.open(
        archivo
    ).convert(
        "RGB"
    )


    crop = obtener_crop_actual(
        archivo,
        imagen,
        ancho_salida,
        alto_salida
    )


    resultado = imagen.crop(
        crop
    )


    resultado = resultado.resize(
        (
            ancho_salida,
            alto_salida
        ),
        Image.Resampling.LANCZOS
    )


    return resultado, crop


# ============================================================
# REAL-ESRGAN
# ============================================================

def mejorar_con_esrgan(
    imagen,
    escala,
    carpeta_temporal
):

    if escala == 0:

        return imagen


    if not es_real_esrgan_disponible():

        raise RuntimeError(
            "No se encontró Real-ESRGAN.\n\n"
            f"Ruta buscada:\n"
            f"{RUTA_ESRGAN}\n\n"
            f"Modelos buscados en:\n"
            f"{CARPETA_MODELOS}"
        )


    entrada = os.path.join(
        carpeta_temporal,
        "smartcrop_esrgan_input.png"
    )


    salida = os.path.join(
        carpeta_temporal,
        "smartcrop_esrgan_output.png"
    )


    # Limitar la imagen intermedia: Real-ESRGAN genera 4x por lado
    # (16x pixeles). Esto evita resultados gigantes que Pillow bloquea
    # y reduce considerablemente el consumo de RAM/VRAM.
    max_pixeles_salida_ia = 64_000_000
    pixeles_estimados = imagen.width * imagen.height * 16

    if pixeles_estimados > max_pixeles_salida_ia:
        import math
        factor = math.sqrt(max_pixeles_salida_ia / pixeles_estimados)
        nuevo_ancho = max(1, int(imagen.width * factor))
        nuevo_alto = max(1, int(imagen.height * factor))
        imagen = imagen.resize(
            (nuevo_ancho, nuevo_alto),
            Image.Resampling.LANCZOS
        )

    imagen.save(
        entrada,
        "PNG"
    )


    comando = [
        RUTA_ESRGAN,

        "-i",
        entrada,

        "-o",
        salida,

        "-n",
        "realesrgan-x4plus",

        # El modelo realesrgan-x4plus trabaja de forma estable a su escala
        # nativa 4×. SmartCrop hace luego el resize final con LANCZOS.
        "-s",
        "4",

        "-t",
        "256",

        "-f",
        "png"
    ]


    print()
    print(
        "Ejecutando Real-ESRGAN:"
    )

    print(
        " ".join(comando)
    )

    print(
        "Ejecutable:",
        RUTA_ESRGAN
    )

    print(
        "Modelos:",
        CARPETA_MODELOS
    )


    opciones_subprocess = {}

    if sys.platform == "win32":

        opciones_subprocess["creationflags"] = (
            subprocess.CREATE_NO_WINDOW
        )


    resultado = subprocess.run(
        comando,
        cwd=os.path.dirname(
            RUTA_ESRGAN
        ),
        capture_output=True,
        text=True,
        **opciones_subprocess
    )


    if resultado.returncode != 0:

        print(
            resultado.stdout
        )

        print(
            resultado.stderr
        )

        raise RuntimeError(
            "Real-ESRGAN terminó con un error.\n\n"
            +
            resultado.stderr[-1500:]
        )


    if not os.path.isfile(
        salida
    ):

        raise RuntimeError(
            "Real-ESRGAN no generó "
            "el archivo de salida."
        )


    with Image.open(salida) as resultado_imagen:
        return resultado_imagen.convert("RGB")


# ============================================================
# PROCESAR EXPORTACIÓN
# ============================================================

def procesar_exportacion(
    archivo,
    ancho,
    alto,
    escala_esrgan,
    carpeta_destino,
    extension_salida
):

    imagen = Image.open(
        archivo
    ).convert(
        "RGB"
    )


    crop = obtener_crop_actual(
        archivo,
        imagen,
        ancho,
        alto
    )


    resultado = imagen.crop(
        crop
    )


    # --------------------------------------------------------
    # IA
    # --------------------------------------------------------

    if escala_esrgan > 0:

        with TemporaryDirectory(prefix="smartcrop-esrgan-") as carpeta_temporal:
            resultado = mejorar_con_esrgan(resultado, escala_esrgan, carpeta_temporal)


    # --------------------------------------------------------
    # Resize final
    # --------------------------------------------------------

    resultado = resultado.resize(
        (
            ancho,
            alto
        ),
        Image.Resampling.LANCZOS
    )


    # --------------------------------------------------------
    # NOMBRE
    # --------------------------------------------------------

    nombre = os.path.splitext(
        os.path.basename(
            archivo
        )
    )[0]


    prefijo = prefijos_salida.get(
        archivo,
        ""
    )


    sufijo = sufijos_salida.get(
        archivo,
        ""
    )


    sufijo_automatico = "_smartcrop"


    if escala_esrgan > 0:

        sufijo_automatico += "_AI"


    nombre_final = (
        prefijo
        +
        nombre
        +
        sufijo
        +
        sufijo_automatico
    )


    salida = os.path.join(
        carpeta_destino,
        nombre_final +
        "." +
        extension_salida
    )


    # --------------------------------------------------------
    # GUARDAR JPG
    # --------------------------------------------------------

    if extension_salida == "jpg":

        resultado.save(
            salida,
            "JPEG",
            quality=95,
            subsampling=0
        )


    # --------------------------------------------------------
    # GUARDAR PNG
    # --------------------------------------------------------

    else:

        resultado.save(
            salida,
            "PNG",
            compress_level=6
        )


    return salida


# ============================================================
# EDITOR GRANDE
# ============================================================

class EditorGrande(QDialog):

    def __init__(
        self,
        archivo,
        ancho_salida,
        alto_salida,
        padre=None
    ):

        super().__init__(
            padre
        )


        self.archivo = archivo

        self.ancho_salida = (
            ancho_salida
        )

        self.alto_salida = (
            alto_salida
        )


        self.setWindowTitle(
            "SmartCrop AI — Editor"
        )

        self.resize(
            1200,
            800
        )


        self.imagen = Image.open(
            archivo
        ).convert(
            "RGB"
        )


        obtener_crop_automatico(
            archivo,
            self.imagen,
            ancho_salida,
            alto_salida
        )


        ajustes = ajustes_manuales.get(
            archivo,
            {
                "x": 0,
                "y": 0,
                "zoom": 1.0
            }
        )


        self.offset_x = (
            ajustes["x"]
        )

        self.offset_y = (
            ajustes["y"]
        )

        self.zoom = (
            ajustes["zoom"]
        )


        self.arrastrando = False

        self.ultimo_mouse = QPoint()


        self.crear_interfaz()

        self.actualizar()


    def crear_interfaz(
        self
    ):

        layout = QVBoxLayout(
            self
        )


        self.preview = QLabel()

        self.preview.setAlignment(
            Qt.AlignCenter
        )

        self.preview.setMinimumSize(
            800,
            550
        )

        self.preview.setStyleSheet("""
            QLabel {
                background: #111111;
            }
        """)


        self.preview.mousePressEvent = (
            self.mouse_press
        )

        self.preview.mouseMoveEvent = (
            self.mouse_move
        )

        self.preview.mouseReleaseEvent = (
            self.mouse_release
        )

        self.preview.wheelEvent = (
            self.mouse_wheel
        )


        layout.addWidget(
            self.preview
        )


        instrucciones = QLabel(
            "🖐 Arrastrá para mover  •  "
            "🔍 Rueda para zoom"
        )


        instrucciones.setAlignment(
            Qt.AlignCenter
        )


        layout.addWidget(
            instrucciones
        )


        botones = QHBoxLayout()


        boton_auto = QPushButton(
            "↺ Automático"
        )

        boton_auto.setMinimumHeight(
            40
        )

        boton_auto.clicked.connect(
            self.restaurar_automatico
        )

        botones.addWidget(
            boton_auto
        )


        boton_listo = QPushButton(
            "✓ LISTO"
        )

        boton_listo.setMinimumHeight(
            40
        )

        boton_listo.clicked.connect(
            self.accept
        )

        botones.addWidget(
            boton_listo
        )


        layout.addLayout(
            botones
        )


    def mouse_press(
        self,
        evento
    ):

        if evento.button() != (
            Qt.LeftButton
        ):

            return


        self.arrastrando = True

        self.ultimo_mouse = (
            evento.position()
            .toPoint()
        )


        self.preview.setCursor(
            Qt.ClosedHandCursor
        )


    def mouse_move(
        self,
        evento
    ):

        if not self.arrastrando:

            return


        actual = (
            evento.position()
            .toPoint()
        )


        delta = (
            actual -
            self.ultimo_mouse
        )


        ancho_preview = max(
            1,
            self.preview.width()
        )

        alto_preview = max(
            1,
            self.preview.height()
        )


        self.offset_x -= (
            delta.x() /
            ancho_preview
        )

        self.offset_y -= (
            delta.y() /
            alto_preview
        )


        self.offset_x = max(
            -0.5,
            min(
                0.5,
                self.offset_x
            )
        )

        self.offset_y = max(
            -0.5,
            min(
                0.5,
                self.offset_y
            )
        )


        self.ultimo_mouse = actual

        self.guardar_ajustes()

        self.actualizar()


    def mouse_release(
        self,
        evento
    ):

        if evento.button() != (
            Qt.LeftButton
        ):

            return


        self.arrastrando = False

        self.preview.setCursor(
            Qt.OpenHandCursor
        )


    def mouse_wheel(
        self,
        evento
    ):

        delta = (
            evento.angleDelta().y()
        )


        if delta > 0:

            self.zoom *= 1.08

        else:

            self.zoom /= 1.08


        self.zoom = max(
            1.0,
            min(
                3.0,
                self.zoom
            )
        )


        self.guardar_ajustes()

        self.actualizar()


    def guardar_ajustes(
        self
    ):

        ajustes_manuales[
            self.archivo
        ] = {
            "x": self.offset_x,
            "y": self.offset_y,
            "zoom": self.zoom
        }


    def restaurar_automatico(
        self
    ):

        self.offset_x = 0

        self.offset_y = 0

        self.zoom = 1.0


        if self.archivo in (
            ajustes_manuales
        ):

            del ajustes_manuales[
                self.archivo
            ]


        self.actualizar()


    def actualizar(
        self
    ):

        crop = obtener_crop_actual(
            self.archivo,
            self.imagen,
            self.ancho_salida,
            self.alto_salida
        )


        resultado = self.imagen.crop(
            crop
        )


        resultado = resultado.resize(
            (
                self.ancho_salida,
                self.alto_salida
            ),
            Image.Resampling.LANCZOS
        )


        pixmap = pillow_a_pixmap(
            resultado
        )


        pixmap = pixmap.scaled(
            self.preview.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )


        dibujar_caras(pixmap, self.archivo, crop)
        self.preview.setPixmap(
            pixmap
        )


        self.preview.setCursor(
            Qt.OpenHandCursor
        )


# ============================================================
# PREVIEW INTERACTIVO
# ============================================================

class PreviewInteractivo(
    QLabel
):

    def __init__(
        self,
        tarjeta
    ):

        super().__init__()

        self.tarjeta = tarjeta

        self.arrastrando = False

        self.ultimo_mouse = QPoint()


        self.setAlignment(
            Qt.AlignCenter
        )

        self.setMouseTracking(
            True
        )

        self.setCursor(
            Qt.OpenHandCursor
        )


        self.setStyleSheet("""
            QLabel {
                background: #202020;
                border-radius: 6px;
            }

            QLabel:hover {
                background: #181818;
            }
        """)


    def mousePressEvent(
        self,
        evento
    ):

        if evento.button() != (
            Qt.LeftButton
        ):

            return


        self.arrastrando = True

        self.ultimo_mouse = (
            evento.position()
            .toPoint()
        )


        self.setCursor(
            Qt.ClosedHandCursor
        )


    def mouseMoveEvent(
        self,
        evento
    ):

        if not self.arrastrando:

            return


        actual = (
            evento.position()
            .toPoint()
        )


        delta = (
            actual -
            self.ultimo_mouse
        )


        ancho = max(
            1,
            self.width()
        )

        alto = max(
            1,
            self.height()
        )


        self.tarjeta.offset_x -= (
            delta.x() /
            ancho
        )

        self.tarjeta.offset_y -= (
            delta.y() /
            alto
        )


        self.tarjeta.offset_x = max(
            -0.5,
            min(
                0.5,
                self.tarjeta.offset_x
            )
        )


        self.tarjeta.offset_y = max(
            -0.5,
            min(
                0.5,
                self.tarjeta.offset_y
            )
        )


        self.tarjeta.guardar_ajustes()

        self.ultimo_mouse = actual

        self.tarjeta.actualizar_preview()


    def mouseReleaseEvent(
        self,
        evento
    ):

        if evento.button() != (
            Qt.LeftButton
        ):

            return


        self.arrastrando = False

        self.setCursor(
            Qt.OpenHandCursor
        )


    def wheelEvent(
        self,
        evento
    ):

        delta = (
            evento.angleDelta().y()
        )


        if delta > 0:

            self.tarjeta.zoom *= 1.08

        else:

            self.tarjeta.zoom /= 1.08


        self.tarjeta.zoom = max(
            1.0,
            min(
                3.0,
                self.tarjeta.zoom
            )
        )


        self.tarjeta.guardar_ajustes()

        self.tarjeta.actualizar_preview()


        evento.accept()


    def mouseDoubleClickEvent(
        self,
        evento
    ):

        if evento.button() != (
            Qt.LeftButton
        ):

            return


        self.tarjeta.abrir_editor()

        evento.accept()


# ============================================================
# TARJETA DE FOTO
# ============================================================

class FotoEditor(
    QWidget
):

    def __init__(
        self,
        archivo,
        ancho,
        alto,
        padre=None
    ):

        super().__init__(
            padre
        )


        self.archivo = archivo

        self.ancho = ancho

        self.alto = alto


        ajustes = ajustes_manuales.get(
            archivo,
            {
                "x": 0,
                "y": 0,
                "zoom": 1.0
            }
        )


        self.offset_x = (
            ajustes["x"]
        )

        self.offset_y = (
            ajustes["y"]
        )

        self.zoom = (
            ajustes["zoom"]
        )


        self.crear_interfaz()

        self.actualizar_preview()


    def crear_interfaz(
        self
    ):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)
        self.setFixedWidth(tamano_miniatura + 16)

        fila_acciones = QHBoxLayout()
        seleccionar = QCheckBox("Seleccionar para exportar")
        seleccionar.setChecked(self.archivo in fotos_para_exportar)
        seleccionar.toggled.connect(self.seleccionar_para_exportar)
        fila_acciones.addWidget(seleccionar, 1)
        quitar = QToolButton()
        quitar.setText("×")
        quitar.setToolTip("Quitar foto del lote")
        quitar.setAccessibleName("Quitar foto del lote")
        quitar.clicked.connect(lambda: quitar_foto(self.archivo))
        fila_acciones.addWidget(quitar)
        layout.addLayout(fila_acciones)


        # ----------------------------------------------------
        # PREVIEW
        # ----------------------------------------------------

        self.preview = (
            PreviewInteractivo(
                self
            )
        )


        layout.addWidget(
            self.preview
        )


        # ----------------------------------------------------
        # NOMBRE + RESOLUCIÓN
        # ----------------------------------------------------

        fila_info = QHBoxLayout()


        nombre = QLabel(
            os.path.basename(
                self.archivo
            )
        )


        nombre.setAlignment(
            Qt.AlignCenter
        )

        nombre.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        nombre.setToolTip(nombre.text())
        nombre.setText(nombre.fontMetrics().elidedText(
            nombre.text(), Qt.ElideMiddle, tamano_miniatura - 56
        ))


        fila_info.addWidget(
            nombre,
            1
        )


        estado_resolucion = (
            obtener_estado_resolucion(
                self.archivo,
                self.ancho,
                self.alto
            )
        )


        indicador = QLabel(
            estado_resolucion[
                "icono"
            ]
        )


        indicador.setAlignment(
            Qt.AlignCenter
        )


        indicador.setStyleSheet("""
            QLabel {
                font-size: 22px;
                padding: 2px 5px;
            }
        """)


        indicador.setToolTip(
            estado_resolucion[
                "tooltip"
            ]
        )


        fila_info.addWidget(
            indicador
        )


        layout.addLayout(
            fila_info
        )


        # ----------------------------------------------------
        # NOMBRE INDIVIDUAL
        # ----------------------------------------------------

        fila_nombre = QHBoxLayout()


        self.campo_prefijo = QLineEdit()
        self.campo_prefijo.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)

        self.campo_prefijo.setPlaceholderText(
            "Prefijo"
        )

        self.campo_prefijo.setText(
            prefijos_salida.get(
                self.archivo,
                ""
            )
        )


        self.campo_prefijo.textChanged.connect(
            self.cambio_prefijo
        )


        fila_nombre.addWidget(
            self.campo_prefijo
        )


        self.campo_sufijo = QLineEdit()
        self.campo_sufijo.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)

        self.campo_sufijo.setPlaceholderText(
            "Sufijo"
        )

        self.campo_sufijo.setText(
            sufijos_salida.get(
                self.archivo,
                ""
            )
        )


        self.campo_sufijo.textChanged.connect(
            self.cambio_sufijo
        )


        fila_nombre.addWidget(
            self.campo_sufijo
        )


        layout.addLayout(
            fila_nombre
        )


        # ----------------------------------------------------
        # CONTROLES
        # ----------------------------------------------------

        botones = QHBoxLayout()


        boton_auto = QPushButton(
            "↺ Automático"
        )


        boton_auto.clicked.connect(
            self.restaurar_automatico
        )


        botones.addWidget(
            boton_auto
        )


        boton_editor = QPushButton(
            "⛶ Editor"
        )


        boton_editor.clicked.connect(
            self.abrir_editor
        )


        botones.addWidget(
            boton_editor
        )


        layout.addLayout(
            botones
        )


        # ----------------------------------------------------
        # CHECKBOX IA
        # ----------------------------------------------------

        self.checkbox_ia = QCheckBox(
            "✨ Mejorar con IA"
        )


        self.checkbox_ia.setChecked(
            fotos_mejorar_ia.get(
                self.archivo,
                False
            )
        )


        self.checkbox_ia.toggled.connect(
            self.cambio_ia
        )


        layout.addWidget(
            self.checkbox_ia
        )


    # ========================================================
    # PREFIJO
    # ========================================================

    def seleccionar_para_exportar(self, seleccionada):
        if seleccionada:
            fotos_para_exportar.add(self.archivo)
        else:
            fotos_para_exportar.discard(self.archivo)
        actualizar_seleccion_exportacion()

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        exportar_foto = menu.addAction("Exportar esta foto…")
        if menu.exec(event.globalPos()) == exportar_foto:
            exportar([self.archivo])
        event.accept()

    def cambio_prefijo(
        self,
        texto
    ):

        prefijos_salida[
            self.archivo
        ] = texto


    # ========================================================
    # SUFIJO
    # ========================================================

    def cambio_sufijo(
        self,
        texto
    ):

        sufijos_salida[
            self.archivo
        ] = texto


    # ========================================================
    # CHECKBOX IA
    # ========================================================

    def cambio_ia(
        self,
        marcado
    ):

        fotos_mejorar_ia[
            self.archivo
        ] = marcado

        actualizar_texto_boton_ia_todas()


    # ========================================================
    # GUARDAR AJUSTES
    # ========================================================

    def guardar_ajustes(
        self
    ):

        if (
            abs(self.offset_x)
            < 0.00001
            and
            abs(self.offset_y)
            < 0.00001
            and
            abs(self.zoom - 1.0)
            < 0.00001
        ):

            if self.archivo in (
                ajustes_manuales
            ):

                del ajustes_manuales[
                    self.archivo
                ]

            return


        ajustes_manuales[
            self.archivo
        ] = {
            "x": self.offset_x,
            "y": self.offset_y,
            "zoom": self.zoom
        }


    # ========================================================
    # PREVIEW
    # ========================================================

    def actualizar_preview(
        self
    ):

        try:

            resultado, crop = generar_preview(
                self.archivo,
                self.ancho,
                self.alto
            )


            pixmap = pillow_a_pixmap(
                resultado
            )


            ancho_preview = max(
                200,
                tamano_miniatura
            )

            alto_preview = int(
                ancho_preview * 0.58
            )


            pixmap = pixmap.scaled(
                ancho_preview,
                alto_preview,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )


            dibujar_caras(pixmap, self.archivo, crop)
            self.preview.setFixedSize(
                ancho_preview,
                alto_preview
            )


            self.preview.setPixmap(
                pixmap
            )


        except Exception as error:

            print(
                "ERROR preview:"
            )

            print(
                error
            )


    # ========================================================
    # EDITOR GRANDE
    # ========================================================

    def abrir_editor(
        self
    ):

        editor = EditorGrande(
            self.archivo,
            self.ancho,
            self.alto,
            ventana
        )


        editor.exec()


        ajustes = ajustes_manuales.get(
            self.archivo,
            {
                "x": 0,
                "y": 0,
                "zoom": 1.0
            }
        )


        self.offset_x = (
            ajustes["x"]
        )

        self.offset_y = (
            ajustes["y"]
        )

        self.zoom = (
            ajustes["zoom"]
        )


        self.actualizar_preview()


    # ========================================================
    # AUTOMÁTICO
    # ========================================================

    def restaurar_automatico(
        self
    ):

        self.offset_x = 0

        self.offset_y = 0

        self.zoom = 1.0


        if self.archivo in (
            ajustes_manuales
        ):

            del ajustes_manuales[
                self.archivo
            ]


        self.actualizar_preview()


# ============================================================
# ACTUALIZAR BOTÓN IA
# ============================================================

def actualizar_texto_boton_ia_todas():

    if not archivos_seleccionados:

        boton_ia_todas.setText(
            "✨ IA: Seleccionar todas"
        )

        return


    todas_seleccionadas = all(
        fotos_mejorar_ia.get(
            archivo,
            False
        )
        for archivo in archivos_seleccionados
    )


    if todas_seleccionadas:

        boton_ia_todas.setText(
            "✨ IA: Deseleccionar todas"
        )

    else:

        boton_ia_todas.setText(
            "✨ IA: Seleccionar todas"
        )


# ============================================================
# ALTERNAR IA TODAS
# ============================================================

def alternar_ia_todas():

    if not archivos_seleccionados:

        return


    todas_seleccionadas = all(
        fotos_mejorar_ia.get(
            archivo,
            False
        )
        for archivo in archivos_seleccionados
    )


    nuevo_estado = (
        not todas_seleccionadas
    )


    for archivo in archivos_seleccionados:

        fotos_mejorar_ia[
            archivo
        ] = nuevo_estado


    for i in range(
        grid.count()
    ):

        item = grid.itemAt(
            i
        )

        widget = item.widget()


        if isinstance(
            widget,
            FotoEditor
        ):

            widget.checkbox_ia.blockSignals(
                True
            )

            widget.checkbox_ia.setChecked(
                nuevo_estado
            )

            widget.checkbox_ia.blockSignals(
                False
            )


    actualizar_texto_boton_ia_todas()


# ============================================================
# MOSTRAR FOTOS
# ============================================================

def tarjetas_del_lote():
    return [grid.itemAt(i).widget() for i in range(grid.count())]


def acomodar_tarjetas():
    tarjetas = tarjetas_del_lote()
    margenes = grid.contentsMargins()
    disponible = scroll.viewport().width() - margenes.left() - margenes.right()
    ancho_celda = tamano_miniatura + 16 + grid.horizontalSpacing()
    columnas = max(1, (disponible + grid.horizontalSpacing()) // ancho_celda)
    for tarjeta in tarjetas:
        grid.removeWidget(tarjeta)
    for indice, tarjeta in enumerate(tarjetas):
        fila, columna = divmod(indice, columnas)
        grid.addWidget(tarjeta, fila, columna, Qt.AlignTop | Qt.AlignLeft)


def mostrar_fotos(reconstruir=True):
    global importacion_activa
    if reconstruir:
        while grid.count():
            tarjeta = grid.takeAt(0).widget()
            tarjeta.hide()
            tarjeta.deleteLater()

    existentes = {tarjeta.archivo for tarjeta in tarjetas_del_lote()}
    nuevas = [archivo for archivo in archivos_seleccionados if archivo not in existentes]
    if not nuevas:
        actualizar_estado_lote()
        return

    ancho, alto = formato.currentData()
    progreso = QProgressDialog("Preparando imágenes…", "", 0, len(nuevas), ventana)
    progreso.setCancelButton(None)
    progreso.setWindowTitle("SmartCrop AI — Importando")
    progreso.setWindowModality(Qt.WindowModal)
    progreso.setMinimumDuration(0)
    importacion_activa = True
    progreso.show()
    try:
        for numero, archivo in enumerate(nuevas):
            progreso.setLabelText(f"Analizando {numero + 1} de {len(nuevas)}:\n{os.path.basename(archivo)}")
            QApplication.processEvents()
            try:
                analizar_foto(archivo)
                tarjeta = FotoEditor(archivo, ancho, alto)
            except Exception as error:
                print(f"Error preparando {archivo}: {error}")
                descartar_foto(archivo)
            else:
                grid.addWidget(tarjeta, grid.count(), 0)
            progreso.setValue(numero + 1)
    finally:
        progreso.close()
        progreso.deleteLater()
        importacion_activa = False
        acomodar_tarjetas()
        actualizar_estado_lote()


def actualizar_seleccion_exportacion():
    cantidad = len(fotos_para_exportar)
    boton_exportar_seleccion.setEnabled(cantidad > 0)
    boton_exportar_seleccion.setText(
        f"Exportar seleccionadas ({cantidad})" if cantidad else "Exportar seleccionadas"
    )


def actualizar_estado_lote():
    cantidad = len(archivos_seleccionados)
    titulo.setText(f"SmartCrop AI — {cantidad} fotos" if cantidad else "SmartCrop AI — Seleccioná fotos para comenzar")
    actualizar_seleccion_exportacion()
    actualizar_texto_boton_ia_todas()


def descartar_foto(archivo):
    archivos_seleccionados.remove(archivo)
    fotos_para_exportar.discard(archivo)
    for datos in (analisis_cache, ajustes_manuales, fotos_mejorar_ia, prefijos_salida, sufijos_salida):
        datos.pop(archivo, None)


def quitar_foto(archivo):
    if carpeta_monitoreada and clave_archivo(os.path.dirname(archivo)) == clave_archivo(carpeta_monitoreada):
        archivos_vistos_carpeta.add(clave_archivo(archivo))
    descartar_foto(archivo)
    for tarjeta in tarjetas_del_lote():
        if tarjeta.archivo == archivo:
            grid.removeWidget(tarjeta)
            tarjeta.hide()
            tarjeta.deleteLater()
            break
    acomodar_tarjetas()
    actualizar_estado_lote()


def clave_archivo(ruta):
    return os.path.normcase(os.path.abspath(ruta))


def agregar_fotos(rutas):
    conocidas = {clave_archivo(ruta) for ruta in archivos_seleccionados}
    for ruta in rutas:
        clave = clave_archivo(ruta)
        if clave not in conocidas:
            conocidas.add(clave)
            archivos_seleccionados.append(os.path.abspath(ruta))
    mostrar_fotos(reconstruir=False)


# ============================================================
# LIMPIAR LOTE ACTUAL
# ============================================================

def limpiar_todo():
    archivos_seleccionados.clear()
    fotos_para_exportar.clear()
    analisis_cache.clear()
    ajustes_manuales.clear()
    fotos_mejorar_ia.clear()
    prefijos_salida.clear()
    sufijos_salida.clear()
    prefijo_global.clear()
    sufijo_global.clear()
    while grid.count():
        item = grid.takeAt(0)
        widget = item.widget()
        if widget:
            widget.hide()
            widget.deleteLater()
    actualizar_estado_lote()


# ============================================================
# SELECCIONAR FOTOS
# ============================================================

def seleccionar_fotos():



    archivos, _ = (
        QFileDialog.getOpenFileNames(
            ventana,
            "Seleccionar fotos",
            "",
            "Imágenes (*.jpg *.jpeg *.png *.webp *.avif)"
        )
    )


    if not archivos:

        return

    if not AVIF_DISPONIBLE and any(a.lower().endswith(".avif") for a in archivos):
        QMessageBox.warning(
            ventana, "Soporte AVIF no instalado",
            "Para importar AVIF instalá la dependencia con:\n\npip install pillow-avif-plugin\n\nLuego reiniciá SmartCrop AI. En el EXE también hay que incluir el plugin al compilar."
        )
        archivos = [a for a in archivos if not a.lower().endswith(".avif")]
        if not archivos:
            return


    agregar_fotos(archivos)


# ============================================================
# VIGILANCIA AUTOMÁTICA DE CARPETA
# ============================================================

EXTENSIONES_IMAGEN = (".jpg", ".jpeg", ".png", ".webp", ".avif")


def elegir_carpeta_vigilada():
    global carpeta_monitoreada, archivos_vistos_carpeta
    carpeta = QFileDialog.getExistingDirectory(
        ventana, "Elegir carpeta para sincronizar", carpeta_monitoreada or ""
    )
    if not carpeta:
        return
    carpeta_monitoreada = os.path.abspath(carpeta)
    archivos_vistos_carpeta = {clave_archivo(ruta) for ruta in archivos_seleccionados}
    archivos_pendientes_estabilidad.clear()
    boton_carpeta.setText("Carpeta: " + os.path.basename(carpeta_monitoreada))
    boton_detener_carpeta.setEnabled(True)
    # Detecta también imágenes que ya existían en la carpeta al seleccionarla.
    escanear_carpeta_vigilada()


def detener_vigilancia_carpeta():
    global carpeta_monitoreada
    carpeta_monitoreada = ""
    archivos_pendientes_estabilidad.clear()
    boton_carpeta.setText("Vigilar carpeta…")
    boton_detener_carpeta.setEnabled(False)


def escanear_carpeta_vigilada():
    if exportacion_activa or importacion_activa:
        return
    if not carpeta_monitoreada or not os.path.isdir(carpeta_monitoreada):
        return
    try:
        rutas = [
            os.path.join(carpeta_monitoreada, nombre)
            for nombre in os.listdir(carpeta_monitoreada)
            if nombre.lower().endswith(EXTENSIONES_IMAGEN)
            and os.path.isfile(os.path.join(carpeta_monitoreada, nombre))
        ]
    except OSError:
        return

    ahora = time.time()
    nuevos_listos = []
    claves_cargadas = {clave_archivo(ruta) for ruta in archivos_seleccionados}
    for ruta in rutas:
        clave = clave_archivo(ruta)
        if clave in archivos_vistos_carpeta or clave in claves_cargadas:
            continue
        try:
            tamano = os.path.getsize(ruta)
            anterior = archivos_pendientes_estabilidad.get(ruta)
            if anterior and anterior[0] == tamano and ahora - anterior[1] >= 1.5:
                # Tamaño estable: probablemente terminó de copiarse/guardarse.
                nuevos_listos.append(ruta)
                archivos_vistos_carpeta.add(clave)
                archivos_pendientes_estabilidad.pop(ruta, None)
            else:
                archivos_pendientes_estabilidad[ruta] = (tamano, ahora)
        except OSError:
            continue

    if nuevos_listos:
        agregar_fotos(nuevos_listos)


# Escaneo periódico para detectar archivos nuevos sin bloquear el programa.
timer_carpeta = QTimer(ventana)
timer_carpeta.setInterval(2000)
timer_carpeta.timeout.connect(escanear_carpeta_vigilada)
timer_carpeta.start()


# ============================================================
# CAMBIAR FORMATO
# ============================================================

def cambiar_formato():

    if not archivos_seleccionados:

        return


    ajustes_manuales.clear()


    mostrar_fotos()


# ============================================================
# CAMBIAR TAMAÑO MINIATURAS
# ============================================================

def cambiar_tamano_miniaturas(
    valor
):

    global tamano_miniatura

    tamano_miniatura = valor


    label_tamano_miniaturas.setText(
        f"{valor}px"
    )


    if not archivos_seleccionados:

        return


    mostrar_fotos()


# ============================================================
# APLICAR NOMBRES A TODAS
# ============================================================

def aplicar_nombres_a_todas():

    prefijo = (
        prefijo_global.text()
    )

    sufijo = (
        sufijo_global.text()
    )


    for archivo in archivos_seleccionados:

        prefijos_salida[
            archivo
        ] = prefijo

        sufijos_salida[
            archivo
        ] = sufijo


    # --------------------------------------------------------
    # Actualizar campos visualmente
    # --------------------------------------------------------

    for i in range(
        grid.count()
    ):

        item = grid.itemAt(
            i
        )

        widget = item.widget()


        if isinstance(
            widget,
            FotoEditor
        ):

            archivo = (
                widget.archivo
            )


            widget.campo_prefijo.blockSignals(
                True
            )

            widget.campo_prefijo.setText(
                prefijos_salida.get(
                    archivo,
                    ""
                )
            )

            widget.campo_prefijo.blockSignals(
                False
            )


            widget.campo_sufijo.blockSignals(
                True
            )

            widget.campo_sufijo.setText(
                sufijos_salida.get(
                    archivo,
                    ""
                )
            )

            widget.campo_sufijo.blockSignals(
                False
            )


# ============================================================
# EXPORTAR
# ============================================================

class ProgresoExportacion(QDialog):
    def __init__(self, tarea, cantidad):
        super().__init__(ventana)
        self.tarea = tarea
        self.cancelacion_pedida = False
        self.setWindowTitle("SmartCrop AI — Exportando")
        self.setWindowModality(Qt.WindowModal)
        self.setMinimumWidth(380)
        layout = QVBoxLayout(self)
        self.etiqueta = QLabel("Preparando exportación…")
        self.etiqueta.setWordWrap(True)
        layout.addWidget(self.etiqueta)
        self.barra = QProgressBar()
        self.barra.setRange(0, cantidad)
        self.barra.setValue(0)
        layout.addWidget(self.barra)
        self.cancelar = QPushButton("Cancelar")
        self.cancelar.clicked.connect(self.reject)
        layout.addWidget(self.cancelar)

    def reject(self):
        self.cancelacion_pedida = True
        self.tarea.requestInterruption()
        self.cancelar.setEnabled(False)
        self.etiqueta.setText("Cancelando después de la imagen en curso…")

    def actualizar(self, indice, texto):
        self.barra.setValue(indice)
        if not self.cancelacion_pedida:
            self.etiqueta.setText(texto)


class Exportacion(QThread):
    progreso = Signal(int, str)

    def __init__(self, trabajos, ancho, alto, carpeta, extension):
        super().__init__(ventana)
        self.trabajos = trabajos
        self.ancho = ancho
        self.alto = alto
        self.carpeta = carpeta
        self.extension = extension
        self.cantidad = 0
        self.cantidad_ia = 0
        self.errores = []

    def run(self):
        for indice, (archivo, escala) in enumerate(self.trabajos):
            if self.isInterruptionRequested():
                break
            accion = "Mejorando con IA" if escala else "Exportando"
            self.progreso.emit(indice, f"{accion}: {os.path.basename(archivo)}")
            try:
                procesar_exportacion(
                    archivo, self.ancho, self.alto, escala, self.carpeta, self.extension
                )
            except Exception as error:
                self.errores.append(f"{os.path.basename(archivo)}: {error}")
            else:
                self.cantidad += 1
                self.cantidad_ia += bool(escala)


def exportar(archivos=None):
    global exportacion_activa
    if exportacion_activa or importacion_activa:
        return
    if archivos is None:
        archivos = archivos_seleccionados
    if not archivos:
        QMessageBox.warning(ventana, "SmartCrop", "Primero seleccioná algunas fotos.")
        return

    ancho, alto = formato.currentData()
    escala = mejora_ia.currentData()
    extension = formato_salida.currentData()
    trabajos = [(archivo, escala if fotos_mejorar_ia.get(archivo) else 0) for archivo in archivos]
    if any(escala_foto for _, escala_foto in trabajos) and not es_real_esrgan_disponible():
        QMessageBox.warning(
            ventana, "Real-ESRGAN no encontrado",
            f"No se encontró Real-ESRGAN o sus modelos.\n\n{RUTA_ESRGAN}\n{CARPETA_MODELOS}"
        )
        return

    carpeta = QFileDialog.getExistingDirectory(ventana, "Elegir carpeta de destino")
    if not carpeta:
        return

    exportacion_activa = True
    tarea = Exportacion(trabajos, ancho, alto, carpeta, extension)
    progreso = ProgresoExportacion(tarea, len(trabajos))

    def finalizar():
        global exportacion_activa
        cancelada = progreso.cancelacion_pedida and tarea.cantidad + len(tarea.errores) < len(trabajos)
        progreso.accept()
        progreso.deleteLater()
        exportacion_activa = False
        resumen = f"Se exportaron {tarea.cantidad} de {len(trabajos)} imágenes ({extension.upper()})."
        if tarea.cantidad_ia:
            resumen += f"\nMejoradas con IA: {tarea.cantidad_ia}."
        if cancelada:
            resumen += "\nLa exportación se canceló."
        if tarea.errores:
            QMessageBox.warning(ventana, "SmartCrop", resumen + "\n\n" + "\n".join(tarea.errores))
        else:
            if tarea.cantidad and not cancelada:
                winsound.MessageBeep(winsound.MB_ICONASTERISK)
            QMessageBox.information(ventana, "SmartCrop", resumen)
        tarea.deleteLater()

    # Qt entrega estas señales en el hilo de la interfaz.
    tarea.progreso.connect(progreso.actualizar)
    tarea.finished.connect(finalizar, Qt.QueuedConnection)
    app.aboutToQuit.connect(tarea.wait)
    progreso.show()
    tarea.start()


def exportar_seleccionadas():
    exportar([archivo for archivo in archivos_seleccionados if archivo in fotos_para_exportar])


def aplicar_tema(oscuro):
    app.setPalette(paleta_clara)
    if oscuro:
        paleta = QPalette(paleta_clara)
        colores = {
            QPalette.Window: "#20252d", QPalette.WindowText: "#f0f3f8",
            QPalette.Base: "#171b22", QPalette.AlternateBase: "#262d36",
            QPalette.Text: "#f0f3f8", QPalette.Button: "#303844",
            QPalette.ButtonText: "#f0f3f8", QPalette.Highlight: "#2775bc",
            QPalette.HighlightedText: "#ffffff", QPalette.PlaceholderText: "#b2bac7",
            QPalette.ToolTipBase: "#303844", QPalette.ToolTipText: "#f0f3f8",
        }
        for rol, color in colores.items():
            paleta.setColor(rol, QColor(color))
        for rol in (QPalette.Text, QPalette.ButtonText, QPalette.WindowText):
            paleta.setColor(QPalette.Disabled, rol, QColor("#87909d"))
        app.setPalette(paleta)
    boton_tema.setText("Modo día" if oscuro else "Modo noche")
    configuracion.setValue("tema_oscuro", oscuro)


def actualizar_marcas_caras():
    for tarjeta in tarjetas_del_lote():
        tarjeta.actualizar_preview()


def abrir_actualizaciones():
    if not QDesktopServices.openUrl(QUrl("ms-windows-store://downloadsandupdates")):
        QMessageBox.warning(ventana, "Actualizaciones", "No se pudo abrir Microsoft Store.")


def acerca_de():
    carpeta_logo = os.path.dirname(ruta_logo)
    carpeta_licencias = (
        os.path.join(CARPETA_RECURSOS, "licenses")
        if getattr(sys, "frozen", False)
        else CARPETA_RECURSOS
    )
    mostrar_acerca_de(
        ventana, logo, os.path.join(carpeta_logo, "SmartCrop_Secreto.png"), carpeta_licencias
    )


# ============================================================
# CONEXIONES
# ============================================================

boton_seleccionar.clicked.connect(
    seleccionar_fotos
)

boton_carpeta.clicked.connect(elegir_carpeta_vigilada)
boton_detener_carpeta.clicked.connect(detener_vigilancia_carpeta)
boton_limpiar.clicked.connect(limpiar_todo)

formato.currentIndexChanged.connect(
    cambiar_formato
)

boton_ia_todas.clicked.connect(
    alternar_ia_todas
)

boton_exportar.clicked.connect(
    lambda: exportar()
)

boton_aplicar_nombres.clicked.connect(
    aplicar_nombres_a_todas
)

slider_miniaturas.valueChanged.connect(
    cambiar_tamano_miniaturas
)

boton_menos.clicked.connect(
    lambda: slider_miniaturas.setValue(
        max(
            slider_miniaturas.minimum(),
            slider_miniaturas.value() - 50
        )
    )
)

boton_mas.clicked.connect(
    lambda: slider_miniaturas.setValue(
        min(
            slider_miniaturas.maximum(),
            slider_miniaturas.value() + 50
        )
    )
)


# ============================================================
# INICIAR
# ============================================================

app.setStyle("Fusion")
paleta_clara = app.style().standardPalette()
boton_tema.toggled.connect(aplicar_tema)
boton_tema.setChecked(configuracion.value("tema_oscuro", False, type=bool))
boton_acerca.clicked.connect(acerca_de)
boton_actualizaciones.clicked.connect(abrir_actualizaciones)
mostrar_caras.toggled.connect(actualizar_marcas_caras)
boton_exportar_seleccion.clicked.connect(exportar_seleccionadas)
actualizar_estado_lote()

ventana.show()
if intro is not None:
    intro.finish(ventana)

sys.exit(
    app.exec()
)


