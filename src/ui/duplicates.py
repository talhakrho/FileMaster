
import os
import hashlib
from collections import defaultdict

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
    QMenu,
)

from src.ui import styles


class DuplicateScanner(QThread):
    results_ready = Signal(list)
    progress_changed = Signal(int)
    scan_error = Signal(str)
    scan_done = Signal()

    def __init__(self, scan_path):
        super().__init__()
        self.scan_path = scan_path

    @staticmethod
    def calculate_hash(file_path):
        file_hash = hashlib.sha256()

        with open(file_path, "rb") as file:
            while True:
                chunk = file.read(1024 * 1024)

                if not chunk:
                    break

                file_hash.update(chunk)

        return file_hash.hexdigest()

    def run(self):
        try:
            size_groups = defaultdict(list)
            scanned_files = 0

            for root, directories, filenames in os.walk(
                self.scan_path,
                topdown=True,
                followlinks=False
            ):
                directories[:] = [
                    directory
                    for directory in directories
                    if not os.path.islink(
                        os.path.join(root, directory)
                    )
                ]

                for filename in filenames:
                    file_path = os.path.join(root, filename)

                    try:
                        if os.path.islink(file_path):
                            continue

                        file_size = os.path.getsize(file_path)
                        size_groups[file_size].append(file_path)

                        scanned_files += 1

                        if scanned_files % 50 == 0:
                            self.progress_changed.emit(scanned_files)

                    except (PermissionError, OSError):
                        continue

            duplicate_groups = []

            for file_size, paths in size_groups.items():
                if len(paths) < 2:
                    continue

                hash_groups = defaultdict(list)

                for file_path in paths:
                    try:
                        file_hash = self.calculate_hash(file_path)
                        hash_groups[file_hash].append(file_path)

                    except (PermissionError, OSError):
                        continue

                for file_hash, matching_paths in hash_groups.items():
                    if len(matching_paths) > 1:
                        duplicate_groups.append({
                            "hash": file_hash,
                            "size": file_size,
                            "paths": matching_paths,
                        })

            duplicate_groups.sort(
                key=lambda group: group["size"],
                reverse=True
            )

            self.results_ready.emit(duplicate_groups)

        except Exception as error:
            self.scan_error.emit(str(error))

        finally:
            self.scan_done.emit()


class DuplicatesPage(QWidget):
    def __init__(self):
        super().__init__()

        self.worker = None
        self.duplicate_groups = []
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
        main_layout.setContentsMargins(28, 25, 28, 25)
        main_layout.setSpacing(16)

        self.title_label = QLabel("Yinelenen Dosyalar")
        self.title_label.setObjectName("pageTitle")

        self.description_label = QLabel(
            "Aynı içeriğe sahip dosyaları tespit ederek "
            "depolama alanını analiz et."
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

        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(12)

        self.group_label = QLabel("Yinelenen grup: 0")
        self.files_label = QLabel("Yinelenen dosya: 0")
        self.space_label = QLabel("Potansiyel alan: 0 B")

        self.group_label.setObjectName("summaryCard")
        self.files_label.setObjectName("summaryCard")
        self.space_label.setObjectName("summaryCard")

        for label in (
            self.group_label,
            self.files_label,
            self.space_label
        ):
            label.setMinimumHeight(48)
            label.setAlignment(Qt.AlignmentFlag.AlignVCenter)
            summary_layout.addWidget(label)

        main_layout.addLayout(summary_layout)

        self.status_label = QLabel("Henüz tarama yapılmadı.")
        self.status_label.setObjectName("statusLabel")

        main_layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.hide()

        main_layout.addWidget(self.progress_bar)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "Grup",
            "Dosya Adı",
            "Boyut",
            "Dosya Konumu",
        ])

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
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

        self.table.cellDoubleClicked.connect(
            self.open_selected_file
        )

        self.table.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu
        )
        self.table.customContextMenuRequested.connect(
            self.show_context_menu
        )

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
        self.duplicate_groups = []

        self.group_label.setText("Yinelenen grup: 0")
        self.files_label.setText("Yinelenen dosya: 0")
        self.space_label.setText("Potansiyel alan: 0 B")

        self.scan_button.setEnabled(False)
        self.browse_button.setEnabled(False)

        self.status_label.setText(
            "Dosyalar taranıyor ve içerikleri karşılaştırılıyor..."
        )

        self.progress_bar.show()
        self.progress_bar.setRange(0, 0)

        self.worker = DuplicateScanner(scan_path)

        self.worker.progress_changed.connect(
            self.update_progress
        )
        self.worker.results_ready.connect(
            self.display_results
        )
        self.worker.scan_error.connect(
            self.show_scan_error
        )
        self.worker.scan_done.connect(
            self.finish_scan
        )

        self.worker.start()

    def update_progress(self, scanned_files):
        self.status_label.setText(
            f"İncelenen dosya sayısı: {scanned_files:,}"
        )

    def display_results(self, groups):
        self.duplicate_groups = groups

        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)

        total_files = 0
        potential_space = 0

        for group_index, group in enumerate(groups, start=1):
            paths = group["paths"]
            total_files += len(paths)

            potential_space += group["size"] * (len(paths) - 1)

            for file_path in paths:
                row = self.table.rowCount()
                self.table.insertRow(row)

                filename = os.path.basename(file_path)

                values = [
                    f"Grup {group_index}",
                    filename,
                    self.format_size(group["size"]),
                    file_path,
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(value)
                    self.table.setItem(row, column, item)

        self.group_label.setText(
            f"Yinelenen grup: {len(groups)}"
        )
        self.files_label.setText(
            f"Yinelenen dosya: {total_files}"
        )
        self.space_label.setText(
            f"Potansiyel alan: {self.format_size(potential_space)}"
        )

        self.table.setSortingEnabled(True)

        if groups:
            self.status_label.setText(
                "Tarama tamamlandı. Yinelenen dosyalar bulundu."
            )
        else:
            self.status_label.setText(
                "Tarama tamamlandı. Yinelenen dosya bulunamadı."
            )

    def show_scan_error(self, message):
        QMessageBox.warning(
            self,
            "Tarama Hatası",
            message
        )

    def finish_scan(self):
        self.progress_bar.hide()
        self.scan_button.setEnabled(True)
        self.browse_button.setEnabled(True)

    def get_selected_path(self):
        row = self.table.currentRow()

        if row < 0:
            return None

        item = self.table.item(row, 3)

        if item:
            return item.text()

        return None

    def open_selected_file(self, row=None, column=None):
        path = self.get_selected_path()

        if path and os.path.isfile(path):
            QDesktopServices.openUrl(
                QUrl.fromLocalFile(path)
            )

    def open_file_location(self):
        path = self.get_selected_path()

        if path and os.path.exists(path):
            QDesktopServices.openUrl(
                QUrl.fromLocalFile(os.path.dirname(path))
            )

    def show_context_menu(self, position):
        row = self.table.rowAt(position.y())

        if row < 0:
            return

        self.table.selectRow(row)

        menu = QMenu(self)
        menu.addAction("Dosyayı Aç", self.open_selected_file)
        menu.addAction("Dosya Konumunu Aç", self.open_file_location)

        menu.exec(
            self.table.viewport().mapToGlobal(position)
        )

    @staticmethod
    def format_size(size):
        units = ["B", "KB", "MB", "GB", "TB"]

        for unit in units:
            if size < 1024:
                return f"{size:.2f} {unit}"

            size /= 1024

        return f"{size:.2f} PB"
