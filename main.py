import sys
import tempfile

import numpy as np
import matplotlib.pyplot as plt
import random

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QLabel,
    QFileDialog, QProgressDialog, QToolBar,
    QComboBox, QPushButton
)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt



# ---------------- COLORMAPS ---------------- #

COLORMAPS = [
    "inferno", "plasma", "magma", "viridis",
    "turbo", "twilight", "cubehelix", "gnuplot2"
]

FRACTAL_TYPES = ["nova", "Ikeda", "Mandelbrot", "Lyapunov"]


# ---------------- FRACTALS ---------------- #

def nova_fractal(size=1000):
    iterations = random.randint(10, 20)

    x = np.linspace(-2, 2, size)
    y = np.linspace(-2, 2, size)
    X, Y = np.meshgrid(x, y)
    Z = X + 1j * Y

    c = complex(random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5))
    img = np.zeros(Z.shape)

    for _ in range(iterations):
        Z = Z - (Z**3 - 1) / (3 * Z**2 + 1e-6) + c
        img += np.exp(-np.abs(Z**3 - 1))

    return img


def ikeda_fractal(size=1000):
    iterations = random.randint(80, 150)

    x = np.linspace(-3, 3, size)
    y = np.linspace(-3, 3, size)
    X, Y = np.meshgrid(x, y)
    Z = X + 1j * Y

    u = random.uniform(0.7, 0.99)
    a = random.uniform(4, 7)
    b = random.uniform(0.2, 0.6)

    img = np.zeros(Z.shape)

    for _ in range(iterations):
        t = b - a / (1 + np.abs(Z)**2)
        Z = 1 + u * Z * np.exp(1j * t)
        img += np.abs(Z)

    return img


def mandelbrot_fractal(size=1000):
    iterations = random.randint(80, 150)

    zoom = random.uniform(0.6, 1.8)
    cx = random.uniform(-0.8, 0.2)
    cy = random.uniform(-0.5, 0.5)

    x = np.linspace(cx - zoom, cx + zoom, size)
    y = np.linspace(cy - zoom, cy + zoom, size)
    C = x[:, None] + 1j * y[None, :]
    Z = np.zeros_like(C)

    img = np.zeros(C.shape)
    mask = np.ones(C.shape, dtype=bool)

    for i in range(iterations):
        Z[mask] = Z[mask] * Z[mask] + C[mask]
        escaped = np.abs(Z) > 4
        newly_escaped = escaped & mask
        img[newly_escaped] = i
        mask[newly_escaped] = False

    return img


def lyapunov_fractal(size=1000):
    iterations = random.randint(80, 150)

    a_min, a_max = random.uniform(2.5, 3.2), random.uniform(3.6, 4.0)
    b_min, b_max = random.uniform(2.5, 3.2), random.uniform(3.6, 4.0)

    A, B = np.meshgrid(
        np.linspace(a_min, a_max, size),
        np.linspace(b_min, b_max, size)
    )

    seq_len = random.randint(5, 12)
    seq = "".join(random.choice("AB") for _ in range(seq_len))

    X = random.uniform(0.2, 0.8)
    lyap = np.zeros(A.shape)

    for i in range(iterations):
        r = np.where(seq[i % len(seq)] == "A", A, B)
        X = r * X * (1 - X)
        lyap += np.log(np.abs(r * (1 - 2 * X)) + 1e-6)

    return lyap / iterations


# ---------------- RENDER ---------------- #

def render_fractal_to_png(fractal_type, cmap):
    if fractal_type == "nova":
        img = nova_fractal()
    elif fractal_type == "Ikeda":
        img = ikeda_fractal()
    elif fractal_type == "Mandelbrot":
        img = mandelbrot_fractal()
    elif fractal_type == "Lyapunov":
        img = lyapunov_fractal()
    else:
        raise ValueError("Unknown fractal type")

    temp_file = tempfile.NamedTemporaryFile(suffix=".png", delete=False)

    plt.figure(figsize=(15, 15))
    plt.imshow(img, cmap=cmap)
    plt.axis("off")
    plt.savefig(temp_file.name, dpi=100, bbox_inches="tight", pad_inches=0)
    plt.close()

    return temp_file.name


# ---------------- UI ---------------- #

class FractalApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Fractal Generator")
        self.setFixedSize(1010, 1040)

        self.current_fractal = "nova"
        self.current_cmap = "inferno"
        self.current_image_path = None

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.setCentralWidget(self.image_label)

        toolbar = QToolBar()
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        btn_gen = QPushButton("Сгенерировать")
        btn_gen.clicked.connect(self.generate)
        toolbar.addWidget(btn_gen)

        toolbar.addSeparator()

        self.fractal_box = QComboBox()
        self.fractal_box.addItems(FRACTAL_TYPES)
        self.fractal_box.currentTextChanged.connect(
            lambda x: setattr(self, "current_fractal", x)
        )
        toolbar.addWidget(self.fractal_box)

        toolbar.addSeparator()

        self.cmap_box = QComboBox()
        self.cmap_box.addItems(COLORMAPS)
        self.cmap_box.currentTextChanged.connect(
            lambda x: setattr(self, "current_cmap", x)
        )
        toolbar.addWidget(self.cmap_box)

        toolbar.addSeparator()

        self.save_button = QPushButton("Сохранить PNG")
        self.save_button.setEnabled(False)
        self.save_button.clicked.connect(self.save_image)
        toolbar.addWidget(self.save_button)

    def generate(self):
        progress = QProgressDialog("Генерация...", None, 0, 0, self)
        progress.setWindowModality(Qt.WindowModal)
        progress.show()
        QApplication.processEvents()

        self.current_image_path = render_fractal_to_png(
            self.current_fractal, self.current_cmap
        )

        pixmap = QPixmap(self.current_image_path).scaled(
            1000, 1000, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )

        self.image_label.setPixmap(pixmap)
        self.save_button.setEnabled(True)
        progress.close()

    def save_image(self):
        filename, _ = QFileDialog.getSaveFileName(
            self, "Сохранить", "fractal.png", "PNG Files (*.png)"
        )
        if filename:
            QPixmap(self.current_image_path).save(filename, "PNG")


# ---------------- RUN ---------------- #

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FractalApp()
    window.show()
    sys.exit(app.exec())
