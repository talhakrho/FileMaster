
import os

from PySide6.QtCore import QThread, Signal, Qt, QUrl, QSettings
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QFileDialog,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QProgressBar,
    QMessageBox,
)

from src.ui import styles


class LargeFileScanner(QThread):
    results_ready = Signal(list)
    progress_changed = Signal(int)
    scan_done = Signal()

    def __init__(self, scan_path):
        super().__init__()
        self.scan_path = scan_path

    def run(self):
        large_files = []
        scanned_files = 0

        for root, directories, files in os.walk(
            self.scan_path,
            topdown=True,
            followlinks=False
        ):
            directories[:] = [
                directory
                for directory in directories
                if not os.path.islink(os.path.join(root, directory))
            ]

            for filename in files:
                file_path = os.path.join(root, filename)

                try:
                    if os.path.islink(file_path):
                        continue

                    file_size = os.path.getsize(file_path)

                    large_files.append({
                        "name": filename,
                        "path": file_path,
                        "size": file_size,
                    })

                    scanned_files += 1

                    if scanned_files % 100 == 0:
                        self.progress_changed.emit(scanned_files)

                except (PermissionError, OSError):
                    continue

        large_files.sort(
            key=lambda file: file["size"],
            reverse=True
        )

        self.results_ready.emit(large_files[:500])
        self.scan_done.emit()


class LargeFilesPage(QWidget):
    def __init__(self):
        super().__init__()

        self.worker = None
        self.default_scan_folder = self.get_default_scan_folder()

        self.setup_ui()
        self.path_input.setText(self.default_scan_folder)
        self.set_theme("light")

    @staticmethod
    def get_default_scan_folder():
        settings = QSettings("FileMaster", "FileMaster")
        folder = settings.value(
            "default_scan_folder",
            os.path.expanduser("~"),
            type=str
        )

        if not folder or not os.path.isdir(folder):
            return os.path.expanduser("~")

        return folder

    def showEvent(self, event):
        super().showEvent(event)

        current_default = self.get_default_scan_folder()
        current_path = self.path_input.text().strip()

        if not current_path or current_path == self.default_scan_folder:
            self.path_input.setText(current_default)

        self.default_scan_folder = current_default

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(14)

        self.title_label = QLabel("Büyük Dosyalar")
        self.title_label.setObjectName("pageTitle")

        self.description_label = QLabel(
            "Seçtiğin klasördeki en büyük dosyaları bul."
        )
        self.description_label.setObjectName("pageDescription")

        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.description_label)

        path_layout = QHBoxLayout()

        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText(
            "Taranacak klasörün yolunu seç..."
        )

        self.browse_button = QPushButton("Gözat")
        self.browse_button.clicked.connect(self.select_folder)

        self.scan_button = QPushButton("Taramayı Başlat")
        self.scan_button.clicked.connect(self.start_scan)

        path_layout.addWidget(self.path_input)
        path_layout.addWidget(self.browse_button)
        path_layout.addWidget(self.scan_button)

        main_layout.addLayout(path_layout)

        self.status_label = QLabel("Henüz tarama yapılmadı.")
        self.status_label.setObjectName("statusLabel")

        main_layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.hide()

        main_layout.addWidget(self.progress_bar)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels([
            "Dosya Adı",
            "Boyut",
            "Dosya Konumu",
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        self.table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        self.table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.cellDoubleClicked.connect(self.open_file)

        main_layout.addWidget(self.table)

    def set_theme(self, theme):
        styles.clear_local_styles(self)

    def select_folder(self):
        start_folder = self.path_input.text().strip()

        if not os.path.isdir(start_folder):
            start_folder = self.get_default_scan_folder()

        folder = QFileDialog.getExistingDirectory(
            self,
            "Taranacak Klasörü Seç",
            start_folder
        )

        if folder:
            self.path_input.setText(folder)

    def start_scan(self):
        scan_path = self.path_input.text().strip()

        if not scan_path or not os.path.isdir(scan_path):
            QMessageBox.warning(
                self,
                "Geçersiz Klasör",
                "Lütfen geçerli bir klasör seç."
            )
            return

        if self.worker and self.worker.isRunning():
            return

        self.table.setRowCount(0)
        self.scan_button.setEnabled(False)
        self.browse_button.setEnabled(False)

        self.status_label.setText("Dosyalar taranıyor...")
        self.progress_bar.show()
        self.progress_bar.setRange(0, 0)

        self.worker = LargeFileScanner(scan_path)
        self.worker.progress_changed.connect(self.update_progress)
        self.worker.results_ready.connect(self.display_results)
        self.worker.scan_done.connect(self.finish_scan)
        self.worker.start()

    def update_progress(self, scanned_files):
        self.status_label.setText(
            f"Taranan dosya sayısı: {scanned_files:,}"
        )

    def display_results(self, files):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)

        for file_data in files:
            row = self.table.rowCount()
            self.table.insertRow(row)

            name_item = QTableWidgetItem(file_data["name"])
            size_item = QTableWidgetItem(
                self.format_size(file_data["size"])
            )
            path_item = QTableWidgetItem(file_data["path"])

            size_item.setData(
                Qt.ItemDataRole.UserRole,
                file_data["size"]
            )

            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, size_item)
            self.table.setItem(row, 2, path_item)

        self.table.setSortingEnabled(True)

        self.status_label.setText(
            f"Tarama tamamlandı. En büyük {len(files)} dosya listelendi."
        )

    def finish_scan(self):
        self.progress_bar.hide()
        self.scan_button.setEnabled(True)
        self.browse_button.setEnabled(True)

    def open_file(self, row, column):
        path_item = self.table.item(row, 2)

        if path_item:
            file_path = path_item.text()

            if os.path.isfile(file_path):
                QDesktopServices.openUrl(
                    QUrl.fromLocalFile(file_path)
                )

    @staticmethod
    def format_size(size):
        units = ["B", "KB", "MB", "GB", "TB"]

        for unit in units:
            if size < 1024:
                return f"{size:.2f} {unit}"

            size /= 1024

        return f"{size:.2f} PB"
