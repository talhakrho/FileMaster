
import os
import shutil

from send2trash import send2trash

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTableWidget,
    QTableWidgetItem, QHeaderView, QMenu,
    QMessageBox, QInputDialog
)
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices

from src.ui import icons, styles


class FileExplorer(QWidget):
    def __init__(self):
        super().__init__()

        self.current_path = os.path.expanduser("~")
        self.clipboard_path = None
        self.clipboard_action = None

        self.setup_ui()
        self.set_theme("light")
        self.load_directory(self.current_path)

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 28, 30, 28)
        main_layout.setSpacing(14)

        title = QLabel("Dosya Gezgini")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Klasörlerine göz at, dosyalarını düzenle."
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        navigation_layout = QHBoxLayout()
        navigation_layout.setSpacing(8)

        self.back_button = QPushButton("← Geri")
        self.back_button.clicked.connect(self.go_back)

        self.path_input = QLineEdit()
        self.path_input.returnPressed.connect(self.go_to_path)
        self.path_input.setPlaceholderText("Klasör yolu girin...")

        self.go_button = QPushButton("Git")
        self.go_button.clicked.connect(self.go_to_path)

        self.refresh_button = QPushButton("↻ Yenile")
        self.refresh_button.clicked.connect(
            lambda: self.load_directory(self.current_path)
        )

        self.new_folder_button = QPushButton("+ Yeni Klasör")
        self.new_folder_button.clicked.connect(self.create_folder)

        navigation_layout.addWidget(self.back_button)
        navigation_layout.addWidget(self.path_input, 1)
        navigation_layout.addWidget(self.go_button)
        navigation_layout.addWidget(self.refresh_button)
        navigation_layout.addWidget(self.new_folder_button)

        main_layout.addLayout(navigation_layout)

        self.location_label = QLabel()
        self.location_label.setObjectName("locationLabel")
        main_layout.addWidget(self.location_label)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(
            ["Dosya Adı", "Tür", "Boyut"]
        )

        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.Stretch
        )
        self.table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeToContents
        )
        self.table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeToContents
        )

        for index, align in (
            (0, Qt.AlignmentFlag.AlignLeft),
            (1, Qt.AlignmentFlag.AlignLeft),
            (2, Qt.AlignmentFlag.AlignRight),
        ):
            self.table.horizontalHeaderItem(index).setTextAlignment(
                align | Qt.AlignmentFlag.AlignVCenter
            )

        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(42)
        self.table.setShowGrid(False)

        self.table.cellDoubleClicked.connect(self.open_item)

        self.table.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu
        )
        self.table.customContextMenuRequested.connect(
            self.show_context_menu
        )

        main_layout.addWidget(self.table)

    def set_theme(self, theme):
        styles.clear_local_styles(self, self.table)

        self.icon_color = styles.tokens(theme)["muted"]

        if self.table.rowCount():
            self.load_directory(self.current_path)

    def load_directory(self, path):
        try:
            if not os.path.isdir(path):
                return

            self.current_path = os.path.abspath(path)
            self.path_input.setText(self.current_path)
            self.location_label.setText(
                f"Konum:  {self.current_path}"
            )

            self.table.setRowCount(0)

            with os.scandir(self.current_path) as directory:
                entries = list(directory)

            entries.sort(
                key=lambda entry: (
                    not entry.is_dir(follow_symlinks=False),
                    entry.name.lower()
                )
            )

            for entry in entries:
                try:
                    is_directory = entry.is_dir(
                        follow_symlinks=False
                    )

                    row = self.table.rowCount()
                    self.table.insertRow(row)

                    name = entry.name

                    if is_directory:
                        file_type = "Klasör"
                        size = "-"
                        icon_name = "folder"
                    else:
                        file_type = (
                            os.path.splitext(entry.name)[1].upper()
                            or "Dosya"
                        )
                        size = self.format_size(
                            entry.stat(follow_symlinks=False).st_size
                        )
                        icon_name = "file"

                    name_item = QTableWidgetItem(name)
                    name_item.setIcon(
                        icons.qicon(icon_name, self.icon_color)
                    )
                    name_item.setTextAlignment(
                        Qt.AlignmentFlag.AlignLeft
                        | Qt.AlignmentFlag.AlignVCenter
                    )

                    type_item = QTableWidgetItem(file_type)
                    type_item.setTextAlignment(
                        Qt.AlignmentFlag.AlignLeft
                        | Qt.AlignmentFlag.AlignVCenter
                    )

                    size_item = QTableWidgetItem(size)
                    size_item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight
                        | Qt.AlignmentFlag.AlignVCenter
                    )

                    self.table.setItem(row, 0, name_item)
                    self.table.setItem(row, 1, type_item)
                    self.table.setItem(row, 2, size_item)

                except (PermissionError, OSError):
                    continue

        except (PermissionError, OSError) as error:
            QMessageBox.warning(
                self, "Erişim Hatası", str(error)
            )

    def get_selected_path(self):
        row = self.table.currentRow()

        if row < 0:
            return None

        item = self.table.item(row, 0)

        if item is None:
            return None

        return os.path.join(self.current_path, item.text())

    def show_context_menu(self, position):
        row = self.table.rowAt(position.y())

        if row < 0:
            menu = QMenu(self)
            menu.addAction("Yeni Klasör", self.create_folder)
            menu.addAction("Yapıştır", self.paste_item)
            menu.addAction(
                "Yenile",
                lambda: self.load_directory(self.current_path)
            )
            menu.exec(self.table.viewport().mapToGlobal(position))
            return

        self.table.selectRow(row)

        menu = QMenu(self)
        menu.addAction("Aç", self.open_selected)
        menu.addSeparator()
        menu.addAction("Kopyala", self.copy_item)
        menu.addAction("Kes", self.cut_item)
        menu.addAction("Yapıştır", self.paste_item)
        menu.addSeparator()
        menu.addAction("Yeniden Adlandır", self.rename_item)
        menu.addAction("Sil", self.delete_item)
        menu.addSeparator()
        menu.addAction("Özellikler", self.show_properties)

        menu.exec(self.table.viewport().mapToGlobal(position))

    def open_item(self, row, column):
        self.open_selected()

    def open_selected(self):
        path = self.get_selected_path()

        if not path:
            return

        if os.path.isdir(path):
            self.load_directory(path)
        elif os.path.isfile(path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def copy_item(self):
        path = self.get_selected_path()

        if path:
            self.clipboard_path = path
            self.clipboard_action = "copy"

    def cut_item(self):
        path = self.get_selected_path()

        if path:
            self.clipboard_path = path
            self.clipboard_action = "cut"

    def paste_item(self):
        source = self.clipboard_path

        if not source or not os.path.exists(source):
            return

        destination = os.path.join(
            self.current_path,
            os.path.basename(source)
        )

        if os.path.abspath(source) == os.path.abspath(destination):
            QMessageBox.information(
                self, "Bilgi",
                "Kaynak ve hedef aynı konumda."
            )
            return

        if os.path.isdir(source):
            try:
                if os.path.commonpath([
                    os.path.abspath(source),
                    os.path.abspath(destination)
                ]) == os.path.abspath(source):
                    QMessageBox.warning(
                        self, "İşlem Engellendi",
                        "Bir klasör kendi içine kopyalanamaz veya taşınamaz."
                    )
                    return
            except ValueError:
                pass

        if os.path.exists(destination):
            QMessageBox.warning(
                self, "Hedef Mevcut",
                "Bu isimde bir dosya veya klasör zaten var."
            )
            return

        try:
            if self.clipboard_action == "copy":
                if os.path.isdir(source):
                    shutil.copytree(source, destination)
                else:
                    shutil.copy2(source, destination)

            elif self.clipboard_action == "cut":
                shutil.move(source, destination)
                self.clipboard_path = None
                self.clipboard_action = None

            self.load_directory(self.current_path)

        except (OSError, shutil.Error) as error:
            QMessageBox.critical(
                self, "İşlem Hatası", str(error)
            )

    def rename_item(self):
        path = self.get_selected_path()

        if not path:
            return

        old_name = os.path.basename(path)

        new_name, accepted = QInputDialog.getText(
            self,
            "Yeniden Adlandır",
            "Yeni isim:",
            text=old_name
        )

        if not accepted or not new_name.strip():
            return

        new_path = os.path.join(
            self.current_path,
            new_name.strip()
        )

        if os.path.exists(new_path):
            QMessageBox.warning(
                self, "Hata",
                "Bu isim zaten kullanılıyor."
            )
            return

        try:
            os.rename(path, new_path)
            self.load_directory(self.current_path)

        except OSError as error:
            QMessageBox.critical(
                self, "Yeniden Adlandırma Hatası",
                str(error)
            )

    def delete_item(self):
        path = self.get_selected_path()

        if not path:
            return

        item_name = os.path.basename(path)

        answer = QMessageBox.question(
            self,
            "Silme Onayı",
            f"'{item_name}' öğesini Geri Dönüşüm Kutusu'na taşımak istiyor musun?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            send2trash(path)
            self.load_directory(self.current_path)

            QMessageBox.information(
                self,
                "İşlem Başarılı",
                f"'{item_name}' Geri Dönüşüm Kutusu'na taşındı."
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Silme Hatası",
                "Öğe Geri Dönüşüm Kutusu'na taşınamadı.\n\n"
                f"Hata: {error}\n\n"
                "Dosya veya klasör silinmedi."
            )

    def create_folder(self):
        name, accepted = QInputDialog.getText(
            self,
            "Yeni Klasör",
            "Klasör adı:"
        )

        if not accepted or not name.strip():
            return

        path = os.path.join(
            self.current_path,
            name.strip()
        )

        if os.path.exists(path):
            QMessageBox.warning(
                self, "Hata",
                "Bu isimde bir öğe zaten var."
            )
            return

        try:
            os.mkdir(path)
            self.load_directory(self.current_path)

        except OSError as error:
            QMessageBox.critical(
                self, "Klasör Oluşturma Hatası",
                str(error)
            )

    def show_properties(self):
        path = self.get_selected_path()

        if not path:
            return

        try:
            stats = os.stat(path)

            if os.path.isdir(path):
                item_type = "Klasör"
                size = "Hesaplanmadı"
            else:
                item_type = "Dosya"
                size = self.format_size(stats.st_size)

            QMessageBox.information(
                self,
                "Özellikler",
                f"Ad: {os.path.basename(path)}\n"
                f"Tür: {item_type}\n"
                f"Boyut: {size}\n"
                f"Konum: {os.path.dirname(path)}"
            )

        except OSError as error:
            QMessageBox.warning(self, "Hata", str(error))

    def go_to_path(self):
        path = self.path_input.text().strip()

        if os.path.isdir(path):
            self.load_directory(path)
        else:
            QMessageBox.warning(
                self, "Geçersiz Yol",
                "Belirtilen klasör bulunamadı."
            )

    def go_back(self):
        parent = os.path.dirname(self.current_path)

        if parent and parent != self.current_path:
            self.load_directory(parent)

    @staticmethod
    def format_size(size):
        units = ["B", "KB", "MB", "GB", "TB"]

        for unit in units:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024

        return f"{size:.1f} PB"
