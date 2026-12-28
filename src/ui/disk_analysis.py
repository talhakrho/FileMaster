
import os
from collections import defaultdict

from PySide6.QtCore import QThread, Signal, Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QProgressBar,
    QFrame,
    QGridLayout,
    QScrollArea,
)

from src.ui import styles


def format_size(size):
    size = float(size)

    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024

    return f"{size:.1f} PB"


class DiskAnalysisWorker(QThread):
    results_ready = Signal(dict)
    progress_changed = Signal(int)
    status_changed = Signal(str)
    scan_error = Signal(str)

    def __init__(self, root_path):
        super().__init__()
        self.root_path = root_path

    def run(self):
        try:
            folder_sizes = defaultdict(int)
            category_sizes = defaultdict(int)
            category_counts = defaultdict(int)

            file_count = 0
            total_size = 0

            categories = {
                "images": {
                    ".jpg", ".jpeg", ".png", ".gif", ".bmp",
                    ".webp", ".svg", ".tiff", ".ico"
                },
                "videos": {
                    ".mp4", ".mkv", ".avi", ".mov", ".wmv",
                    ".flv", ".webm", ".m4v"
                },
                "audio": {
                    ".mp3", ".wav", ".flac", ".aac", ".ogg",
                    ".wma", ".m4a"
                },
                "documents": {
                    ".pdf", ".doc", ".docx", ".xls", ".xlsx",
                    ".ppt", ".pptx", ".txt", ".rtf", ".odt",
                    ".csv"
                },
                "archives": {
                    ".zip", ".rar", ".7z", ".tar", ".gz",
                    ".bz2"
                },
                "applications": {
                    ".exe", ".msi", ".apk", ".app", ".bat",
                    ".cmd"
                },
            }

            root_path = os.path.abspath(self.root_path)
            folder_sizes[root_path] = 0

            self.status_changed.emit("Klasörler taranıyor...")

            for current_root, dirs, files in os.walk(
                root_path,
                topdown=True,
                followlinks=False
            ):
                dirs[:] = [
                    directory
                    for directory in dirs
                    if not os.path.islink(
                        os.path.join(current_root, directory)
                    )
                ]

                current_root = os.path.abspath(current_root)
                folder_sizes[current_root] += 0

                for filename in files:
                    file_path = os.path.join(current_root, filename)

                    try:
                        if os.path.islink(file_path):
                            continue

                        file_size = os.path.getsize(file_path)
                        extension = os.path.splitext(filename)[1].lower()

                        file_count += 1
                        total_size += file_size

                        folder_path = current_root

                        while True:
                            folder_sizes[folder_path] += file_size

                            if folder_path == root_path:
                                break

                            parent_path = os.path.dirname(folder_path)

                            if parent_path == folder_path:
                                break

                            folder_path = parent_path

                        category = "other"

                        for category_name, extensions in categories.items():
                            if extension in extensions:
                                category = category_name
                                break

                        category_sizes[category] += file_size
                        category_counts[category] += 1

                    except (PermissionError, FileNotFoundError, OSError):
                        continue

                    if file_count % 200 == 0:
                        self.status_changed.emit(
                            f"{file_count:,} dosya incelendi..."
                        )

            folder_results = []

            for folder_path, size in folder_sizes.items():
                if folder_path == root_path:
                    continue

                folder_results.append({
                    "name": os.path.basename(folder_path) or folder_path,
                    "path": folder_path,
                    "size": size,
                })

            folder_results.sort(
                key=lambda item: item["size"],
                reverse=True
            )

            results = {
                "root_path": root_path,
                "total_size": total_size,
                "file_count": file_count,
                "folder_count": len(folder_sizes),
                "category_sizes": dict(category_sizes),
                "category_counts": dict(category_counts),
                "folders": folder_results[:100],
            }

            self.results_ready.emit(results)

        except Exception as error:
            self.scan_error.emit(str(error))


class DiskAnalysisPage(QWidget):
    def __init__(self):
        super().__init__()

        self.selected_path = os.path.expanduser("~")
        self.worker = None

        self.setup_ui()
        self.set_theme("light")

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(28, 24, 28, 24)
        main_layout.setSpacing(18)

        header_layout = QHBoxLayout()
        title_layout = QVBoxLayout()

        title = QLabel("Disk Analizi")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Klasörlerin ve dosya türlerinin depolama kullanımını incele."
        )
        subtitle.setObjectName("pageSubtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        self.select_button = QPushButton("Klasör Seç")
        self.select_button.setObjectName("secondaryButton")
        self.select_button.clicked.connect(self.select_folder)

        self.scan_button = QPushButton("Analizi Başlat")
        self.scan_button.clicked.connect(self.start_scan)

        header_layout.addWidget(self.select_button)
        header_layout.addWidget(self.scan_button)

        main_layout.addLayout(header_layout)

        self.path_label = QLabel(
            f"Seçili klasör: {self.selected_path}"
        )
        self.path_label.setObjectName("pathLabel")
        self.path_label.setWordWrap(True)

        main_layout.addWidget(self.path_label)

        self.status_label = QLabel(
            "Analiz için bir klasör seçebilirsin."
        )
        self.status_label.setObjectName("statusLabel")

        main_layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.hide()

        main_layout.addWidget(self.progress_bar)

        stats_layout = QGridLayout()
        stats_layout.setSpacing(14)

        self.total_size_value = self.create_stat_card(
            stats_layout, 0, 0, "Toplam Boyut", "0 B"
        )

        self.file_count_value = self.create_stat_card(
            stats_layout, 0, 1, "Dosya Sayısı", "0"
        )

        self.folder_count_value = self.create_stat_card(
            stats_layout, 0, 2, "Klasör Sayısı", "0"
        )

        main_layout.addLayout(stats_layout)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(16)

        folder_layout = QVBoxLayout()

        folder_title = QLabel("En Büyük Klasörler")
        folder_title.setObjectName("sectionTitle")

        folder_layout.addWidget(folder_title)

        self.folder_table = QTableWidget()
        self.folder_table.setColumnCount(3)
        self.folder_table.setHorizontalHeaderLabels([
            "Klasör", "Boyut", "Konum"
        ])

        self.folder_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        self.folder_table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        self.folder_table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )

        self.folder_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.folder_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.folder_table.setAlternatingRowColors(True)
        self.folder_table.verticalHeader().setVisible(False)
        self.folder_table.setShowGrid(False)

        self.folder_table.doubleClicked.connect(
            self.open_selected_folder
        )

        folder_layout.addWidget(self.folder_table)

        category_layout = QVBoxLayout()

        category_title = QLabel("Dosya Türlerine Göre Kullanım")
        category_title.setObjectName("sectionTitle")

        category_layout.addWidget(category_title)

        category_frame = QFrame()
        category_frame.setObjectName("categoryFrame")
        category_frame.setMinimumWidth(280)

        category_frame_layout = QVBoxLayout(category_frame)
        category_frame_layout.setContentsMargins(8, 8, 8, 8)

        self.category_scroll = QScrollArea()
        self.category_scroll.setWidgetResizable(True)
        self.category_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.category_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.category_scroll.setMinimumHeight(250)

        self.category_container = QWidget()
        self.category_container.setObjectName("categoryContainer")

        self.category_layout = QVBoxLayout(self.category_container)
        self.category_layout.setContentsMargins(8, 8, 8, 8)
        self.category_layout.setSpacing(18)

        self.category_layout.addStretch()

        self.category_scroll.setWidget(self.category_container)

        category_frame_layout.addWidget(self.category_scroll)
        category_layout.addWidget(category_frame)

        content_layout.addLayout(folder_layout, 3)
        content_layout.addLayout(category_layout, 2)

        main_layout.addLayout(content_layout, 1)

    def set_theme(self, theme):
        styles.clear_local_styles(self)

    def create_stat_card(self, layout, row, column, title, value):
        card = QFrame()
        card.setObjectName("statCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)

        title_label = QLabel(title)
        title_label.setObjectName("cardTitle")

        value_label = QLabel(value)
        value_label.setObjectName("cardValue")

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)

        layout.addWidget(card, row, column)

        return value_label

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Analiz Edilecek Klasörü Seç",
            self.selected_path
        )

        if folder:
            self.selected_path = folder
            self.path_label.setText(f"Seçili klasör: {folder}")
            self.status_label.setText(
                "Klasör seçildi. Analizi başlatabilirsin."
            )

    def start_scan(self):
        if self.worker and self.worker.isRunning():
            return

        if not os.path.isdir(self.selected_path):
            self.status_label.setText(
                "Seçilen klasör artık mevcut değil."
            )
            return

        self.scan_button.setEnabled(False)
        self.select_button.setEnabled(False)

        self.progress_bar.show()
        self.status_label.setText("Analiz başlatılıyor...")

        self.folder_table.setRowCount(0)
        self.clear_categories()

        self.total_size_value.setText("0 B")
        self.file_count_value.setText("0")
        self.folder_count_value.setText("0")

        self.worker = DiskAnalysisWorker(self.selected_path)

        self.worker.results_ready.connect(self.show_results)
        self.worker.status_changed.connect(self.status_label.setText)
        self.worker.scan_error.connect(self.show_error)
        self.worker.finished.connect(self.scan_finished)

        self.worker.start()

    def show_results(self, results):
        self.total_size_value.setText(
            format_size(results["total_size"])
        )

        self.file_count_value.setText(
            f'{results["file_count"]:,}'
        )

        self.folder_count_value.setText(
            f'{results["folder_count"]:,}'
        )

        folders = results["folders"]
        self.folder_table.setRowCount(len(folders))

        for row, folder in enumerate(folders):
            name_item = QTableWidgetItem(folder["name"])
            size_item = QTableWidgetItem(format_size(folder["size"]))
            path_item = QTableWidgetItem(folder["path"])

            size_item.setTextAlignment(
                Qt.AlignmentFlag.AlignRight |
                Qt.AlignmentFlag.AlignVCenter
            )

            self.folder_table.setItem(row, 0, name_item)
            self.folder_table.setItem(row, 1, size_item)
            self.folder_table.setItem(row, 2, path_item)

        self.show_categories(
            results["category_sizes"],
            results["category_counts"],
            results["total_size"]
        )

        self.status_label.setText(
            f'Analiz tamamlandı. {results["file_count"]:,} dosya incelendi.'
        )

    def clear_categories(self):
        while self.category_layout.count():
            item = self.category_layout.takeAt(0)
            widget = item.widget()

            if widget:
                widget.deleteLater()

        self.category_layout.addStretch()

    def show_categories(self, sizes, counts, total_size):
        category_names = {
            "images": "Fotoğraflar",
            "videos": "Videolar",
            "audio": "Ses Dosyaları",
            "documents": "Belgeler",
            "archives": "Arşivler",
            "applications": "Uygulamalar",
            "other": "Diğer Dosyalar",
        }

        ordered_categories = sorted(
            sizes.items(),
            key=lambda item: item[1],
            reverse=True
        )

        for category, size in ordered_categories:
            if size == 0 and counts.get(category, 0) == 0:
                continue

            category_name = category_names.get(category, category)
            count = counts.get(category, 0)

            percentage = (
                (size / total_size) * 100
                if total_size > 0 else 0
            )

            item_widget = QWidget()
            item_widget.setObjectName("categoryItem")
            item_widget.setMinimumHeight(85)

            item_layout = QVBoxLayout(item_widget)
            item_layout.setContentsMargins(4, 4, 4, 4)
            item_layout.setSpacing(7)

            info_layout = QHBoxLayout()
            info_layout.setSpacing(8)

            name_label = QLabel(category_name)
            name_label.setObjectName("categoryName")

            size_label = QLabel(
                f"{format_size(size)} ({percentage:.1f}%)"
            )
            size_label.setObjectName("categorySize")
            size_label.setAlignment(
                Qt.AlignmentFlag.AlignRight |
                Qt.AlignmentFlag.AlignVCenter
            )

            info_layout.addWidget(name_label)
            info_layout.addStretch()
            info_layout.addWidget(size_label)

            count_label = QLabel(f"{count:,} dosya")
            count_label.setObjectName("categoryCount")

            progress = QProgressBar()
            progress.setRange(0, 100)
            progress.setValue(round(percentage))
            progress.setFormat("")
            progress.setFixedHeight(10)

            item_layout.addLayout(info_layout)
            item_layout.addWidget(progress)
            item_layout.addWidget(count_label)

            self.category_layout.insertWidget(
                self.category_layout.count() - 1,
                item_widget
            )

    def open_selected_folder(self):
        row = self.folder_table.currentRow()

        if row < 0:
            return

        path_item = self.folder_table.item(row, 2)

        if path_item:
            folder_path = path_item.text()

            if os.path.isdir(folder_path):
                QDesktopServices.openUrl(
                    QUrl.fromLocalFile(folder_path)
                )

    def show_error(self, error_message):
        self.status_label.setText(
            f"Tarama hatası: {error_message}"
        )

    def scan_finished(self):
        self.progress_bar.hide()
        self.scan_button.setEnabled(True)
        self.select_button.setEnabled(True)
