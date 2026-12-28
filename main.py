
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from src.ui import styles
from src.ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("FileMaster")
    app.setStyle("Fusion")
    app.setWindowIcon(QIcon(str(styles.ASSETS / "app_icon.png")))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
