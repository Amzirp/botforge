import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor
from src.ui.main_window import MainWindow


def dark_palette() -> QPalette:
    p = QPalette()
    p.setColor(QPalette.ColorRole.Window, QColor("#21252b"))
    p.setColor(QPalette.ColorRole.WindowText, QColor("#abb2bf"))
    p.setColor(QPalette.ColorRole.Base, QColor("#282c34"))
    p.setColor(QPalette.ColorRole.AlternateBase, QColor("#21252b"))
    p.setColor(QPalette.ColorRole.Text, QColor("#abb2bf"))
    p.setColor(QPalette.ColorRole.Button, QColor("#3e4451"))
    p.setColor(QPalette.ColorRole.ButtonText, QColor("#abb2bf"))
    p.setColor(QPalette.ColorRole.Highlight, QColor("#61afef"))
    p.setColor(QPalette.ColorRole.HighlightedText, QColor("#21252b"))
    p.setColor(QPalette.ColorRole.PlaceholderText, QColor("#5c6370"))
    return p


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setPalette(dark_palette())
    app.setApplicationName("botforge")

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
