
import os
from datetime import datetime

from PySide6.QtCore import Qt, QThread, Signal, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QFileDialog,
    QComboBox,
    QDoubleSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QProgressBar,
    QMessageBox,
    QFrame,
)

from src.ui import styles


class FileSearchWorker(QThread):
    progress = Signal(int)
    result = Signal(dict)
    finished_search = Signal(int)
    error = Signal(str)

    def __init__(
        self,
        folder,
        keyword,
        extension,
        min_size,
        sort_order,
    ):
        super().__init__()

        self.folder = folder
        self.keyword = keyword.lower()
        self.extension = extension.lower().strip()
        self.min_size = min_size
        self.sort_order = sort_order
        self.cancelled = False

    def run(self):
        found_files = []
        scanned = 0

        try:
            for root, dirs, files in os.walk(self.folder):
                if self.cancelled:
                    break

                for filename in files:
                    if self.cancelled:
                        break

                    scanned += 1
                    path = os.path.join(root, filename)

                    try:
                        if self.keyword and self.keyword not in filename.lower():
                            continue

                        if self.extension:
                            extension = self.extension

                            if not extension.startswith("."):
                                extension = "." + extension

                            if not filename.lower().endswith(extension):
                                continue

                        size = os.path.getsize(path)

                        if size < self.min_size:
                            continue

                        modified = os.path.getmtime(path)

                        file_data = {
                            "name": filename,
                            "path": path,
                            "size": size,
                            "modified": modified,
                        }

                        found_files.append(file_data)

                    except OSError:
                        continue

                if scanned % 100 == 0:
                    self.progress.emit(min(scanned % 1000, 99))

            if self.sort_order == "Boyut":
                found_files.sort(
                    key=lambda item: item["size"],
                    reverse=True,
                )

            elif self.sort_order == "Tarih":
                found_files.sort(
                    key=lambda item: item["modified"],
                    reverse=True,
                )

            else:
                found_files.sort(
                    key=lambda item: item["name"].lower()
                )

            for item in found_files:
                self.result.emit(item)

            self.finished_search.emit(len(found_files))

        except Exception as error:
            self.error.emit(str(error))

    def cancel(self):
        self.cancelled = True


class SearchPage(QWidget):
    def __init__(self):
        super().__init__()

        self.worker = None

        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(28, 24, 28, 24)
        main_layout.setSpacing(18)

        title = QLabel("Dosya Arama")
        title.setObjectName("pageTitle")

        description = QLabel(
            "Bilgisayarındaki dosyaları gelişmiş filtrelerle bul."
        )
        description.setObjectName("pageDescription")

        main_layout.addWidget(title)
        main_layout.addWidget(description)

        # Folder selection
        folder_card = QFrame()
        folder_card.setObjectName("searchCard")

        folder_layout = QVBoxLayout(folder_card)
        folder_layout.setContentsMargins(18, 18, 18, 18)
        folder_layout.setSpacing(10)

        folder_label = QLabel("Aranacak Klasör")
        folder_label.setObjectName("sectionTitle")

        folder_row = QHBoxLayout()

        self.folder_input = QLineEdit()
        self.folder_input.setPlaceholderText(
            "Arama yapılacak klasörü seçin..."
        )

        self.folder_button = QPushButton("Klasör Seç")
        self.folder_button.clicked.connect(self.select_folder)

        folder_row.addWidget(self.folder_input)
        folder_row.addWidget(self.folder_button)

        folder_layout.addWidget(folder_label)
        folder_layout.addLayout(folder_row)

        main_layout.addWidget(folder_card)

        # Search filters
        filter_card = QFrame()
        filter_card.setObjectName("searchCard")

        filter_layout = QVBoxLayout(filter_card)
        filter_layout.setContentsMargins(18, 18, 18, 18)
        filter_layout.setSpacing(14)

        filter_title = QLabel("Arama Filtreleri")
        filter_title.setObjectName("sectionTitle")

        filter_layout.addWidget(filter_title)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(12)

        keyword_layout = QVBoxLayout()

        keyword_label = QLabel("Dosya Adı")
        self.keyword_input = QLineEdit()
        self.keyword_input.setPlaceholderText("Örn: document")

        keyword_layout.addWidget(keyword_label)
        keyword_layout.addWidget(self.keyword_input)

        # Extension filter
        extension_layout = QVBoxLayout()

        extension_label = QLabel("Dosya Uzantısı")

        self.extension_input = QComboBox()
        self.extension_input.setEditable(True)

        self.extension_input.addItems([
            "Tümü",
            "pdf",
            "jpg",
            "jpeg",
            "png",
            "gif",
            "bmp",
            "webp",
            "mp4",
            "mkv",
            "avi",
            "mov",
            "mp3",
            "wav",
            "flac",
            "docx",
            "doc",
            "xlsx",
            "xls",
            "csv",
            "pptx",
            "ppt",
            "exe",
            "msi",
            "zip",
            "rar",
            "7z",
            "txt",
            "py",
            "html",
            "css",
            "js",
            "json",
            "xml",
        ])

        self.extension_input.setCurrentIndex(0)
        self.extension_input.setCurrentText("Tümü")

        extension_layout.addWidget(extension_label)
        extension_layout.addWidget(self.extension_input)

        size_layout = QVBoxLayout()

        size_label = QLabel("Minimum Boyut (MB)")

        self.size_input = QDoubleSpinBox()
        self.size_input.setRange(0, 100000)
        self.size_input.setDecimals(1)
        self.size_input.setSuffix(" MB")

        size_layout.addWidget(size_label)
        size_layout.addWidget(self.size_input)

        sort_layout = QVBoxLayout()

        sort_label = QLabel("Sıralama")

        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "İsim",
            "Boyut",
            "Tarih",
        ])

        sort_layout.addWidget(sort_label)
        sort_layout.addWidget(self.sort_combo)

        filter_row.addLayout(keyword_layout, 2)
        filter_row.addLayout(extension_layout, 1)
        filter_row.addLayout(size_layout, 1)
        filter_row.addLayout(sort_layout, 1)

        filter_layout.addLayout(filter_row)

        main_layout.addWidget(filter_card)

        # Search buttons
        button_layout = QHBoxLayout()

        self.search_button = QPushButton("Aramayı Başlat")
        self.search_button.setObjectName("primaryButton")
        self.search_button.clicked.connect(self.start_search)

        self.cancel_button = QPushButton("Durdur")
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self.cancel_search)

        button_layout.addWidget(self.search_button)
        button_layout.addWidget(self.cancel_button)
        button_layout.addStretch()

        main_layout.addLayout(button_layout)

        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setVisible(False)

        self.status_label = QLabel(
            "Arama yapmak için bir klasör seçin."
        )
        self.status_label.setObjectName("pageDescription")

        main_layout.addWidget(self.progress_bar)
        main_layout.addWidget(self.status_label)

        # Results
        results_card = QFrame()
        results_card.setObjectName("searchCard")

        results_layout = QVBoxLayout(results_card)
        results_layout.setContentsMargins(18, 18, 18, 18)
        results_layout.setSpacing(12)

        results_header = QHBoxLayout()

        results_title = QLabel("Arama Sonuçları")
        results_title.setObjectName("sectionTitle")

        self.result_count = QLabel("0 dosya")
        self.result_count.setObjectName("pageDescription")

        results_header.addWidget(results_title)
        results_header.addStretch()
        results_header.addWidget(self.result_count)

        results_layout.addLayout(results_header)

        self.results_table = QTableWidget()
        self.results_table.setColumnCount(4)

        self.results_table.setHorizontalHeaderLabels([
            "Dosya Adı",
            "Konum",
            "Boyut",
            "Değiştirilme Tarihi",
        ])

        self.results_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.results_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.results_table.setAlternatingRowColors(True)
        self.results_table.setSortingEnabled(False)

        header = self.results_table.horizontalHeader()

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch,
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        self.results_table.doubleClicked.connect(
            self.open_selected_file
        )

        results_layout.addWidget(self.results_table)

        action_layout = QHBoxLayout()

        self.open_file_button = QPushButton("Dosyayı Aç")
        self.open_file_button.clicked.connect(
            self.open_selected_file
        )

        self.open_folder_button = QPushButton("Klasörü Aç")
        self.open_folder_button.clicked.connect(
            self.open_selected_folder
        )

        action_layout.addWidget(self.open_file_button)
        action_layout.addWidget(self.open_folder_button)
        action_layout.addStretch()

        results_layout.addLayout(action_layout)

        main_layout.addWidget(results_card, 1)

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Aranacak Klasörü Seç",
            os.path.expanduser("~"),
        )

        if folder:
            self.folder_input.setText(folder)

    def start_search(self):
        folder = self.folder_input.text().strip()

        if not folder or not os.path.isdir(folder):
            QMessageBox.warning(
                self,
                "Geçersiz Klasör",
                "Lütfen geçerli bir klasör seçin.",
            )
            return

        if self.worker and self.worker.isRunning():
            return

        extension = self.extension_input.currentText().strip()

        if extension.lower() in ("tümü", "tumü", "all"):
            extension = ""

        min_size = self.size_input.value() * 1024 * 1024

        self.results_table.setRowCount(0)
        self.result_count.setText("0 dosya")

        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)

        self.status_label.setText("Dosyalar aranıyor...")

        self.search_button.setEnabled(False)
        self.cancel_button.setEnabled(True)

        self.worker = FileSearchWorker(
            folder,
            self.keyword_input.text(),
            extension,
            min_size,
            self.sort_combo.currentText(),
        )

        self.worker.result.connect(self.add_result)
        self.worker.finished_search.connect(
            self.search_finished
        )
        self.worker.error.connect(self.search_error)

        self.worker.start()

    def add_result(self, file_data):
        row = self.results_table.rowCount()
        self.results_table.insertRow(row)

        name_item = QTableWidgetItem(file_data["name"])
        path_item = QTableWidgetItem(file_data["path"])

        size_mb = file_data["size"] / (1024 * 1024)

        if size_mb >= 1:
            size_text = f"{size_mb:.2f} MB"
        else:
            size_text = f"{file_data['size'] / 1024:.2f} KB"

        size_item = QTableWidgetItem(size_text)

        date_text = datetime.fromtimestamp(
            file_data["modified"]
        ).strftime("%d.%m.%Y %H:%M")

        date_item = QTableWidgetItem(date_text)

        name_item.setData(
            Qt.ItemDataRole.UserRole,
            file_data["path"],
        )

        self.results_table.setItem(row, 0, name_item)
        self.results_table.setItem(row, 1, path_item)
        self.results_table.setItem(row, 2, size_item)
        self.results_table.setItem(row, 3, date_item)

        self.result_count.setText(f"{row + 1} dosya")

    def search_finished(self, count):
        self.progress_bar.setVisible(False)

        self.search_button.setEnabled(True)
        self.cancel_button.setEnabled(False)

        if self.worker and self.worker.cancelled:
            self.status_label.setText(
                f"Arama durduruldu. {count} dosya bulundu."
            )
        else:
            self.status_label.setText(
                f"Arama tamamlandı. {count} dosya bulundu."
            )

        self.worker = None

    def search_error(self, message):
        self.progress_bar.setVisible(False)

        self.search_button.setEnabled(True)
        self.cancel_button.setEnabled(False)

        self.status_label.setText(
            "Arama sırasında hata oluştu."
        )

        QMessageBox.warning(
            self,
            "Arama Hatası",
            message,
        )

    def cancel_search(self):
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.status_label.setText(
                "Arama durduruluyor..."
            )

    def get_selected_path(self):
        row = self.results_table.currentRow()

        if row < 0:
            return None

        item = self.results_table.item(row, 0)

        if item is None:
            return None

        return item.data(Qt.ItemDataRole.UserRole)

    def open_selected_file(self):
        path = self.get_selected_path()

        if not path:
            QMessageBox.information(
                self,
                "Dosya Seçilmedi",
                "Lütfen listeden bir dosya seçin.",
            )
            return

        QDesktopServices.openUrl(
            QUrl.fromLocalFile(path)
        )

    def open_selected_folder(self):
        path = self.get_selected_path()

        if not path:
            QMessageBox.information(
                self,
                "Dosya Seçilmedi",
                "Lütfen listeden bir dosya seçin.",
            )
            return

        folder = os.path.dirname(path)

        QDesktopServices.openUrl(
            QUrl.fromLocalFile(folder)
        )

    def set_theme(self, theme):
        styles.clear_local_styles(self)

