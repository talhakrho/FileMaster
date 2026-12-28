
import os

from PySide6.QtCore import QSettings, Signal, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QFrame,
    QComboBox,
    QScrollArea,
    QSizePolicy,
    QLayout,
)

from src.ui import styles


class SettingsPage(QWidget):
    theme_changed = Signal(str)

    def __init__(self):
        super().__init__()

        self.settings = QSettings("FileMaster", "FileMaster")

        self.default_path = self.settings.value(
            "default_scan_folder",
            os.path.expanduser("~"),
            type=str
        )

        self.current_theme_value = self.current_theme()

        self.setup_ui()
        self.set_theme(self.current_theme_value)

    def current_theme(self):
        return self.settings.value("theme", "light", type=str)

    def setup_ui(self):
        # Main layout

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Scroll area

        self.scroll_area = QScrollArea()
        self.scroll_area.setObjectName("settingsScrollArea")
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.content_widget = QWidget()
        self.content_widget.setObjectName("settingsContent")

        main_layout = QVBoxLayout(self.content_widget)
        main_layout.setContentsMargins(32, 28, 32, 30)
        main_layout.setSpacing(22)
        main_layout.setSizeConstraint(
            QLayout.SizeConstraint.SetMinimumSize
        )

        # Page header

        title = QLabel("Ayarlar")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "FileMaster deneyimini kişiselleştir ve uygulama tercihlerini yönet."
        )
        subtitle.setObjectName("pageSubtitle")
        subtitle.setWordWrap(True)

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)
        main_layout.addSpacing(5)

        # Appearance card

        appearance_card = self.create_card()
        appearance_layout = QVBoxLayout(appearance_card)
        appearance_layout.setContentsMargins(24, 22, 24, 22)
        appearance_layout.setSpacing(18)
        appearance_layout.setSizeConstraint(
            QLayout.SizeConstraint.SetMinimumSize
        )

        appearance_layout.addWidget(
            self.create_section_header(
                "Görünüm",
                "Uygulamanın renk temasını ve görünümünü düzenle."
            )
        )

        theme_row = QHBoxLayout()
        theme_row.setSpacing(15)

        theme_text_layout = QVBoxLayout()
        theme_text_layout.setSpacing(5)

        theme_label = QLabel("Uygulama Teması")
        theme_label.setObjectName("fieldTitle")

        theme_description = QLabel(
            "Açık veya koyu görünüm arasında seçim yap."
        )
        theme_description.setObjectName("fieldDescription")
        theme_description.setWordWrap(True)

        theme_text_layout.addWidget(theme_label)
        theme_text_layout.addWidget(theme_description)

        self.theme_combo = QComboBox()
        self.theme_combo.setObjectName("themeCombo")
        self.theme_combo.addItem("Açık Tema", "light")
        self.theme_combo.addItem("Koyu Tema", "dark")

        theme_index = self.theme_combo.findData(
            self.current_theme_value
        )

        if theme_index >= 0:
            self.theme_combo.setCurrentIndex(theme_index)

        self.theme_combo.currentIndexChanged.connect(
            self.change_theme
        )

        theme_row.addLayout(theme_text_layout)
        theme_row.addStretch()
        theme_row.addWidget(self.theme_combo)

        appearance_layout.addLayout(theme_row)
        main_layout.addWidget(appearance_card)

        # Scan settings card

        scan_card = self.create_card()
        scan_layout = QVBoxLayout(scan_card)
        scan_layout.setContentsMargins(24, 22, 24, 22)
        scan_layout.setSpacing(16)
        scan_layout.setSizeConstraint(
            QLayout.SizeConstraint.SetMinimumSize
        )

        scan_layout.addWidget(
            self.create_section_header(
                "Tarama Ayarları",
                "Dosya taramalarında kullanılacak varsayılan klasörü belirle."
            )
        )

        path_title = QLabel("Varsayılan tarama klasörü")
        path_title.setObjectName("fieldTitle")

        self.path_label = QLabel(self.default_path)
        self.path_label.setObjectName("pathLabel")
        self.path_label.setWordWrap(True)
        self.path_label.setMinimumHeight(48)
        self.path_label.setAlignment(
            Qt.AlignmentFlag.AlignVCenter |
            Qt.AlignmentFlag.AlignLeft
        )

        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        choose_button = QPushButton("Klasör Seç")
        choose_button.setObjectName("primaryButton")
        choose_button.clicked.connect(self.choose_folder)

        reset_button = QPushButton("Varsayılana Dön")
        reset_button.setObjectName("secondaryButton")
        reset_button.clicked.connect(self.reset_folder)

        button_layout.addWidget(choose_button)
        button_layout.addWidget(reset_button)
        button_layout.addStretch()

        scan_layout.addWidget(path_title)
        scan_layout.addWidget(self.path_label)
        scan_layout.addLayout(button_layout)

        main_layout.addWidget(scan_card)

        # Application information card

        info_card = self.create_card()
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(24, 22, 24, 22)
        info_layout.setSpacing(12)
        info_layout.setSizeConstraint(
            QLayout.SizeConstraint.SetMinimumSize
        )

        info_layout.addWidget(
            self.create_section_header(
                "Uygulama Bilgileri",
                "FileMaster hakkında teknik bilgiler."
            )
        )

        info_layout.addSpacing(5)

        info_layout.addWidget(
            self.create_info_row("Uygulama", "FileMaster")
        )
        info_layout.addWidget(
            self.create_info_row("Sürüm", "1.3.0")
        )
        info_layout.addWidget(
            self.create_info_row("Arayüz", "PySide6")
        )
        info_layout.addWidget(
            self.create_info_row("Programlama Dili", "Python")
        )

        main_layout.addWidget(info_card)

        # Privacy and safety card

        safety_card = self.create_card()
        safety_layout = QVBoxLayout(safety_card)
        safety_layout.setContentsMargins(24, 22, 24, 22)
        safety_layout.setSpacing(14)
        safety_layout.setSizeConstraint(
            QLayout.SizeConstraint.SetMinimumSize
        )

        safety_layout.addWidget(
            self.create_section_header(
                "Güvenlik ve Gizlilik",
                "Dosyaların ve verilerin korunması hakkında."
            )
        )

        safety_row = QHBoxLayout()
        safety_row.setSpacing(14)

        safety_icon = QLabel("✓")
        safety_icon.setObjectName("safetyIcon")
        safety_icon.setFixedSize(36, 36)
        safety_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        safety_description = QLabel(
            "FileMaster tarama sırasında dosyalarını inceleyebilir. "
            "Tarama işlemi dosyalarını silmez veya değiştirmez. "
            "Dosya silme işlemlerinde kullanıcı onayı alınır."
        )
        safety_description.setObjectName("safetyDescription")
        safety_description.setWordWrap(True)

        safety_row.addWidget(safety_icon)
        safety_row.addWidget(safety_description, 1)

        safety_layout.addLayout(safety_row)

        main_layout.addWidget(safety_card)
        main_layout.addStretch()

        self.scroll_area.setWidget(self.content_widget)
        root_layout.addWidget(self.scroll_area)

    def create_card(self):
        card = QFrame()
        card.setObjectName("settingsCard")
        card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Maximum
        )
        return card

    def create_section_header(self, title, description):
        container = QWidget()
        container.setObjectName("sectionHeader")

        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        title_label = QLabel(title)
        title_label.setObjectName("sectionTitle")

        description_label = QLabel(description)
        description_label.setObjectName("sectionDescription")
        description_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(description_label)

        return container

    def create_info_row(self, title, value):
        row = QWidget()
        row.setObjectName("infoRow")
        row.setMinimumHeight(38)

        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 5, 0, 5)
        layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setObjectName("infoTitle")

        value_label = QLabel(value)
        value_label.setObjectName("infoValue")
        value_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        layout.addWidget(title_label)
        layout.addStretch()
        layout.addWidget(value_label)

        return row

    def sync_theme(self, theme):
        index = self.theme_combo.findData(theme)

        if index < 0 or index == self.theme_combo.currentIndex():
            return

        self.theme_combo.blockSignals(True)
        self.theme_combo.setCurrentIndex(index)
        self.theme_combo.blockSignals(False)

    def set_theme(self, theme):
        self.current_theme_value = theme
        styles.clear_local_styles(self)

    def change_theme(self):
        theme = self.theme_combo.currentData()

        if not theme:
            return

        self.settings.setValue("theme", theme)
        self.set_theme(theme)
        self.theme_changed.emit(theme)

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Varsayılan Tarama Klasörünü Seç",
            self.default_path
        )

        if not folder:
            return

        self.default_path = folder
        self.settings.setValue("default_scan_folder", folder)
        self.path_label.setText(folder)

    def reset_folder(self):
        self.default_path = os.path.expanduser("~")

        self.settings.setValue(
            "default_scan_folder",
            self.default_path
        )

        self.path_label.setText(self.default_path)
