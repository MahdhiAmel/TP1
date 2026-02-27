from PyQt5 import QtWidgets, uic, QtGui, QtCore
from PyQt5.QtWidgets import QFileDialog
from PyQt5.QtGui import QPixmap
import cv2
import sys
import numpy as np
import matplotlib.pyplot as plt

qtcreator_file = "design.ui"
Ui_MainWindow, QtBaseClass = uic.loadUiType(qtcreator_file)


class DesignWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super(DesignWindow, self).__init__()
        self.setupUi(self)

        self.image = None
        self.gray_image = None

        self.pushButton.clicked.connect(self.get_image)
        self.pushButton_1.clicked.connect(self.showRedChannel)
        self.pushButton_2.clicked.connect(self.showGreenChannel)
        self.pushButton_3.clicked.connect(self.showBlueChannel)
        self.pushButton_4.clicked.connect(self.show_HistColor)
        self.pushButton_5.clicked.connect(self.show_UpdatedImgGray)
        self.pushButton_6.clicked.connect(self.show_HistGray)

    def convert_cv_qt(self, cv_image):
        if cv_image is None:
            return QPixmap()

        if len(cv_image.shape) == 2:
            h, w = cv_image.shape
            bytes_per_line = w
            qt_image = QtGui.QImage(
                cv_image.data,
                w,
                h,
                bytes_per_line,
                QtGui.QImage.Format_Grayscale8
            ).copy()
        else:
            rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_image.shape
            bytes_per_line = ch * w
            qt_image = QtGui.QImage(
                rgb_image.data,
                w,
                h,
                bytes_per_line,
                QtGui.QImage.Format_RGB888
            ).copy()

        return QPixmap.fromImage(qt_image)

    def makeFigure(self, widget_name, pixmap):
        label = self.findChild(QtWidgets.QLabel, widget_name)
        if label is not None:
            scaled_pixmap = pixmap.scaled(
                label.width(),
                label.height(),
                QtCore.Qt.IgnoreAspectRatio,
                QtCore.Qt.SmoothTransformation
            )
            label.setPixmap(scaled_pixmap)

    def get_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Choisir une image",
            "",
            "Images (*.png *.jpg *.jpeg)"
        )

        if file_path:
            self.image = cv2.imread(file_path)
            self.makeFigure("OriginalImg", self.convert_cv_qt(self.image))
            self.showDimensions()

    def showDimensions(self):
        if self.image is not None:
            h, w, ch = self.image.shape
            self.Dimensions.setText(f"Hauteur: {h}\nLargeur: {w}\nCanaux: {ch}")

    def showRedChannel(self):
        if self.image is not None:
            r = self.image[:, :, 2]
            img = cv2.merge([np.zeros_like(r), np.zeros_like(r), r])
            self.makeFigure("RedChannel", self.convert_cv_qt(img))

    def showGreenChannel(self):
        if self.image is not None:
            g = self.image[:, :, 1]
            img = cv2.merge([np.zeros_like(g), g, np.zeros_like(g)])
            self.makeFigure("GreenChannel", self.convert_cv_qt(img))

    def showBlueChannel(self):
        if self.image is not None:
            b = self.image[:, :, 0]
            img = cv2.merge([b, np.zeros_like(b), np.zeros_like(b)])
            self.makeFigure("BlueChannel", self.convert_cv_qt(img))

    def show_HistColor(self):
        if self.image is not None:
            plt.figure(figsize=(8, 4))
            for i, col in enumerate(('b', 'g', 'r')):
                hist = cv2.calcHist([self.image], [i], None, [256], [0, 256])
                plt.plot(hist, color=col)

            plt.tight_layout(pad=0)
            plt.savefig("Color_Histogram.png", bbox_inches='tight')
            plt.close()

            self.makeFigure("ColorHist", QPixmap("Color_Histogram.png"))

    def getContrast(self):
        try:
            return float(self.Contrast.text())
        except:
            return 1.0

    def getBrightness(self):
        try:
            return float(self.Brightness.text())
        except:
            return 0.0

    def show_UpdatedImgGray(self):
        if self.image is not None:
            alpha = self.getContrast()
            beta = self.getBrightness()
            gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
            self.gray_image = cv2.convertScaleAbs(gray, alpha=alpha, beta=beta)
            self.makeFigure("GrayImg", self.convert_cv_qt(self.gray_image))

    def calc_HistGray(self):
        if self.gray_image is not None:
            return cv2.calcHist([self.gray_image], [0], None, [256], [0, 256])
        return None

    def show_HistGray(self):
        hist = self.calc_HistGray()
        if hist is not None:
            plt.figure()
            plt.plot(hist)
            plt.savefig("Gray_Histogram.png")
            plt.close()

            self.makeFigure("GrayHist", QPixmap("Gray_Histogram.png"))


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = DesignWindow()
    window.show()
    sys.exit(app.exec_())