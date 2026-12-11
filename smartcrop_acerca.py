# SmartCrop AI — AGPL-3.0
from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QTextBrowser,
    QToolButton,
    QVBoxLayout,
)

MENSAJE_SECRETO = (
    "«Las grandes soluciones empiezan con una pequeña pregunta.»\n\n"
    "Desarrollado por Eskimal, con muchas líneas de código, paciencia, "
    "errores, soluciones y un poco de ayuda de ChatGPT."
)


def mostrar_licencias(padre, recursos):
    dialogo = QDialog(padre)
    dialogo.setWindowTitle("Licencias de SmartCrop AI")
    dialogo.resize(720, 520)
    layout = QVBoxLayout(dialogo)
    pestanas = QTabWidget()
    for titulo, nombre in (
        ("SmartCrop AI · AGPL-3.0", "LICENSE"),
        ("Avisos de terceros", "THIRD_PARTY_NOTICES.md"),
        ("GNU LGPL v3", "LICENSE-LGPL-3.0.txt"),
        ("GNU GPL v3", "LICENSE-GPL-3.0.txt"),
        ("Fuentes de terceros", "FUENTES_TERCEROS.md"),
        ("Sustitución de Qt en MSIX", "QT_MSIX_REPLACEMENT.md"),
    ):
        texto = QTextBrowser()
        try:
            contenido = (recursos / nombre).read_text(encoding="utf-8-sig")
        except OSError:
            contenido = "El documento también está disponible en el repositorio de SmartCrop AI."
        texto.setPlainText(contenido)
        pestanas.addTab(texto, titulo)
    layout.addWidget(pestanas)
    agregar_cierre(dialogo, layout)
    dialogo.exec()


def mostrar_secreto(padre, ruta_ilustracion):
    titulo = "Un pequeño secreto de SmartCrop AI"
    ilustracion = QPixmap(str(ruta_ilustracion))
    if ilustracion.isNull():
        QMessageBox.information(padre, titulo, MENSAJE_SECRETO)
        return

    dialogo = QDialog(padre)
    dialogo.setWindowTitle(titulo)
    layout = QVBoxLayout(dialogo)
    area = padre.screen().availableGeometry()
    limite = QSize(min(ilustracion.width(), int(area.width() * 0.9)),
                   min(ilustracion.height(), int(area.height() * 0.78)))
    imagen = QLabel()
    imagen.setAlignment(Qt.AlignCenter)
    imagen.setAccessibleName("Ilustración de Eskimal y ChatGPT durante el desarrollo")
    imagen.setAccessibleDescription(MENSAJE_SECRETO)
    imagen.setPixmap(ilustracion.scaled(limite, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    layout.addWidget(imagen)
    agregar_cierre(dialogo, layout)
    dialogo.exec()


def agregar_cierre(dialogo, layout):
    botones = QDialogButtonBox(QDialogButtonBox.Close)
    botones.button(QDialogButtonBox.Close).setText("Cerrar")
    botones.rejected.connect(dialogo.reject)
    layout.addWidget(botones)


def mostrar_acerca_de(padre, logo, ruta_ilustracion, carpeta_licencias):
    dialogo = QDialog(padre)
    dialogo.setWindowTitle("Acerca de SmartCrop AI")
    dialogo.setMinimumWidth(340)
    layout = QVBoxLayout(dialogo)

    boton_logo = QToolButton()
    boton_logo.setIcon(QIcon(logo))
    boton_logo.setIconSize(QSize(88, 88))
    boton_logo.setAutoRaise(True)
    boton_logo.setAccessibleName("Logo de SmartCrop AI")
    layout.addWidget(boton_logo, alignment=Qt.AlignHCenter)

    informacion = QLabel(
        "<h2>SmartCrop AI</h2>"
        "<p>Versión 2.0.2<br>Desarrollo: Rodrigo Pérez (Eskimal)</p>"
        "<p>Licencia del código: GNU AGPL-3.0</p>"
        "<p>Incluye Qt, PySide6 y Shiboken6 bajo GNU LGPL v3.<br>"
        '<a href="https://github.com/rodrigoperezdg/SmartCrop-AI/blob/v2/QT_SOURCE_CODE.md">Fuentes de Qt y sustitución de bibliotecas</a></p>'
        '<p><a href="https://github.com/rodrigoperezdg/SmartCrop-AI">Ver repositorio en GitHub</a></p>'
    )
    informacion.setAlignment(Qt.AlignCenter)
    informacion.setTextInteractionFlags(Qt.TextBrowserInteraction)
    informacion.setOpenExternalLinks(True)
    layout.addWidget(informacion)

    licencias = QPushButton("Ver licencia y avisos de terceros")
    licencias.clicked.connect(lambda: mostrar_licencias(dialogo, Path(carpeta_licencias)))
    layout.addWidget(licencias, alignment=Qt.AlignHCenter)

    clics = 0

    def contar_clic():
        nonlocal clics
        clics += 1
        if clics == 5:
            clics = 0
            mostrar_secreto(dialogo, ruta_ilustracion)

    boton_logo.clicked.connect(contar_clic)
    agregar_cierre(dialogo, layout)
    dialogo.exec()
