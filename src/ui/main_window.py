
import psutil

from datetime import datetime

from PySide6.QtCore import QPointF, QSize, Qt, QSettings, QTimer
from PySide6.QtGui import (
    QPainter,
    QPen,
    QColor,
    QPainterPath,
    QLinearGradient,
    QPixmap,
)
from PySide6.QtWidgets import (
    QApplication,
    QGraphicsDropShadowEffect,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QStackedWidget,
    QLabel,
    QPushButton,
    QFrame,
    QProgressBar,
    QGridLayout,
    QScrollArea,
)

from src.ui.explorer import FileExplorer
from src.ui.large_files import LargeFilesPage
from src.ui.duplicates import DuplicatesPage
from src.ui.disk_analysis import DiskAnalysisPage
from src.ui.search import SearchPage
from src.ui.settings import SettingsPage
from src.ui import icons, styles


class SystemMonitorChart(QWidget):
    def __init__(self):
        super().__init__()

        self.cpu_values = []
        self.ram_values = []
        self.current_theme = "light"

        self.setMinimumHeight(220)

    def add_data(self, cpu, ram):
        self.cpu_values.append(cpu)
        self.ram_values.append(ram)

        self.cpu_values = self.cpu_values[-30:]
        self.ram_values = self.ram_values[-30:]

        self.update()

    def set_theme(self, theme):
        self.current_theme = theme
        self.update()

    def paintEvent(self, event):
        colors = styles.tokens(self.current_theme)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        background = QColor(colors["surface"])
        border_color = QColor(colors["border"])
        grid_color = QColor(colors["grid"])
        text_color = QColor(colors["muted"])
        cpu_color = QColor(colors["primary"])
        ram_color = QColor(colors["success"])

        painter.setPen(QPen(border_color, 1))
        painter.setBrush(background)
        painter.drawRoundedRect(
            0,
            0,
            self.width() - 1,
            self.height() - 1,
            16,
            16
        )
        painter.setPen(Qt.PenStyle.NoPen)

        left = 48
        right = self.width() - 22
        top = 45
        bottom = self.height() - 35

        graph_height = bottom - top
        graph_width = right - left

        painter.setFont(self.font())
        painter.setPen(QPen(text_color, 1))

        for value in (0, 25, 50, 75, 100):
            y = bottom - (value / 100) * graph_height

            painter.setPen(
                QPen(
                    grid_color,
                    1,
                    Qt.PenStyle.DashLine
                )
            )
            painter.drawLine(
                int(left),
                int(y),
                int(right),
                int(y)
            )

            painter.setPen(QPen(text_color, 1))
            painter.drawText(
                8,
                int(y + 5),
                f"{value}%"
            )

        def draw_series(values, color):
            if len(values) < 2:
                return

            path = QPainterPath()

            first_x = left
            last_x = left

            for index, value in enumerate(values):
                x = left + (
                    index / max(len(values) - 1, 1)
                ) * graph_width

                y = bottom - (
                    max(0, min(100, value)) / 100
                ) * graph_height

                if index == 0:
                    path.moveTo(x, y)
                    first_x = x
                else:
                    path.lineTo(x, y)

                last_x = x

            area = QPainterPath(path)
            area.lineTo(last_x, bottom)
            area.lineTo(first_x, bottom)
            area.closeSubpath()

            fill_top = QColor(color)
            fill_top.setAlpha(70 if self.current_theme == "dark" else 40)

            fill_bottom = QColor(color)
            fill_bottom.setAlpha(0)

            gradient = QLinearGradient(0, top, 0, bottom)
            gradient.setColorAt(0.0, fill_top)
            gradient.setColorAt(1.0, fill_bottom)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(gradient)
            painter.drawPath(area)
            painter.setBrush(Qt.BrushStyle.NoBrush)

            painter.setPen(
                QPen(
                    color,
                    2.5,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap,
                    Qt.PenJoinStyle.RoundJoin
                )
            )

            painter.drawPath(path)

            last_value = max(0, min(100, values[-1]))
            last_y = bottom - (last_value / 100) * graph_height

            painter.setBrush(background)
            painter.setPen(QPen(color, 2))
            painter.drawEllipse(
                QPointF(last_x, last_y),
                3.2,
                3.2
            )

        draw_series(self.cpu_values, cpu_color)
        draw_series(self.ram_values, ram_color)

        legend_y = 20

        painter.setPen(QPen(cpu_color, 3))
        painter.drawLine(55, legend_y, 78, legend_y)

        painter.setPen(QPen(text_color, 1))
        painter.drawText(84, legend_y + 5, "CPU")

        painter.setPen(QPen(ram_color, 3))
        painter.drawLine(145, legend_y, 168, legend_y)

        painter.setPen(QPen(text_color, 1))
        painter.drawText(174, legend_y + 5, "RAM")

        painter.end()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.settings = QSettings("FileMaster", "FileMaster")
        self.current_theme = self.settings.value(
            "theme", "light", type=str
        )

        if self.current_theme not in ("light", "dark"):
            self.current_theme = "light"

        self.ram_status_label = None
        self.cpu_status_label = None

        self.stat_items = []
        self.disk_items = []
        self.stat_columns = 0
        self.disk_columns = 0

        self.setWindowTitle("FileMaster")
        self.resize(1350, 850)
        self.setMinimumSize(1050, 650)

        self.setup_ui()
        self.apply_theme(self.current_theme)

        self.dashboard_timer = QTimer(self)
        self.dashboard_timer.timeout.connect(
            self.refresh_dashboard
        )
        self.dashboard_timer.start(30000)

        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(
            self.update_system_chart
        )
        self.monitor_timer.start(2000)

        self.update_system_chart()

    # USER INTERFACE

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.create_sidebar(main_layout)
        self.create_content_area(main_layout)

    # SIDEBAR

    def create_sidebar(self, main_layout):
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(245)

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(16, 22, 16, 18)
        sidebar_layout.setSpacing(6)

        brand = QWidget()
        brand.setObjectName("sidebarBrand")

        brand_layout = QHBoxLayout(brand)
        brand_layout.setContentsMargins(8, 2, 8, 18)
        brand_layout.setSpacing(10)

        brand_icon = QLabel()
        brand_icon.setFixedSize(30, 30)
        brand_icon.setPixmap(
            QPixmap(str(styles.ASSETS / "app_icon.png")).scaled(
                30,
                30,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

        brand_name = QLabel("FileMaster")
        brand_name.setObjectName("brandName")

        brand_layout.addWidget(brand_icon)
        brand_layout.addWidget(brand_name)
        brand_layout.addStretch()

        sidebar_layout.addWidget(brand)

        section_label = QLabel("ANA MENÜ")
        section_label.setObjectName("sidebarSection")

        sidebar_layout.addWidget(section_label)

        menu_items = [
            ("Dashboard", "home", 0),
            ("Dosya Gezgini", "folder", 1),
            ("Büyük Dosyalar", "box", 2),
            ("Yinelenen Dosyalar", "copy", 3),
            ("Disk Analizi", "drive", 4),
            ("Dosya Arama", "search", 5),
            ("Ayarlar", "gear", 6),
        ]

        self.menu_buttons = []
        self.menu_icons = []

        for title, icon_name, index in menu_items:
            button = QPushButton("  " + title)
            button.setObjectName("menuButton")
            button.setFixedHeight(44)
            button.setIconSize(QSize(18, 18))
            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, i=index: self.change_page(i)
            )

            sidebar_layout.addWidget(button)
            self.menu_buttons.append(button)
            self.menu_icons.append(icon_name)

        sidebar_layout.addStretch()

        self.theme_button = QPushButton()
        self.theme_button.setObjectName("themeButton")
        self.theme_button.setFixedHeight(42)
        self.theme_button.setIconSize(QSize(16, 16))
        self.theme_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.theme_button.clicked.connect(self.toggle_theme)

        sidebar_layout.addWidget(self.theme_button)

        version = QLabel("FileMaster v1.3.0")
        version.setObjectName("sidebarVersion")

        sidebar_layout.addWidget(version)

        main_layout.addWidget(self.sidebar)
        self.menu_buttons[0].setChecked(True)
        self.update_nav_icons()

    # CONTENT AREA

    def create_content_area(self, main_layout):
        self.content_widget = QWidget()
        self.content_widget.setObjectName("contentWidget")

        content_layout = QVBoxLayout(self.content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self.pages = QStackedWidget()

        self.pages.addWidget(self.create_dashboard())
        self.pages.addWidget(FileExplorer())
        self.pages.addWidget(LargeFilesPage())
        self.pages.addWidget(DuplicatesPage())
        self.pages.addWidget(DiskAnalysisPage())
        self.pages.addWidget(SearchPage())

        settings_page = SettingsPage()
        settings_page.theme_changed.connect(self.apply_theme)
        self.pages.addWidget(settings_page)

        content_layout.addWidget(self.pages)
        main_layout.addWidget(self.content_widget)

    # DASHBOARD

    def create_dashboard(self):
        page = QWidget()
        page.setObjectName("dashboardPage")

        self.dashboard_scroll = QScrollArea()
        self.dashboard_scroll.setWidgetResizable(True)
        self.dashboard_scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        dashboard_content = QWidget()
        dashboard_content.setObjectName("dashboardContent")

        layout = QVBoxLayout(dashboard_content)
        layout.setContentsMargins(32, 28, 32, 30)
        layout.setSpacing(22)

        header_layout = QHBoxLayout()
        title_layout = QVBoxLayout()

        title_layout.setSpacing(4)

        title = QLabel("Dashboard")
        title.setObjectName("dashboardTitle")

        subtitle = QLabel(
            "Bilgisayarının depolama durumuna genel bakış."
        )
        subtitle.setObjectName("dashboardSubtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header_layout.setSpacing(16)
        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        self.updated_label = QLabel(
            "Son güncelleme: --:--:--"
        )
        self.updated_label.setObjectName("dashboardUpdated")
        header_layout.addWidget(self.updated_label)

        refresh_button = QPushButton("  Yenile")
        refresh_button.setObjectName("refreshButton")
        refresh_button.setIcon(
            icons.qicon("refresh", "#ffffff", sizes=(14, 16, 32))
        )
        refresh_button.setIconSize(QSize(15, 15))
        refresh_button.setFixedHeight(40)
        refresh_button.setMinimumWidth(112)
        refresh_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        refresh_button.clicked.connect(
            self.refresh_dashboard
        )

        header_layout.addWidget(refresh_button)
        layout.addLayout(header_layout)

        stats_title = QLabel("Genel Bakış")
        stats_title.setObjectName("sectionTitle")
        layout.addWidget(stats_title)

        self.stats_layout = QGridLayout()
        self.stats_layout.setSpacing(16)
        layout.addLayout(self.stats_layout)

        chart_title = QLabel("Sistem Performansı")
        chart_title.setObjectName("sectionTitle")
        layout.addWidget(chart_title)

        self.system_chart = SystemMonitorChart()
        layout.addWidget(self.system_chart)

        disk_header = QHBoxLayout()

        disk_title = QLabel("Disk Durumu")
        disk_title.setObjectName("sectionTitle")

        disk_header.addWidget(disk_title)
        disk_header.addStretch()
        layout.addLayout(disk_header)

        self.disk_layout = QGridLayout()
        self.disk_layout.setSpacing(16)
        layout.addLayout(self.disk_layout)

        quick_title = QLabel("Hızlı İşlemler")
        quick_title.setObjectName("sectionTitle")
        layout.addWidget(quick_title)

        quick_layout = QGridLayout()
        quick_layout.setSpacing(16)

        large_files_button = self.create_quick_action(
            "box",
            "Büyük Dosyalar",
            "En çok yer kaplayan dosyaları bul.",
            2
        )

        duplicate_button = self.create_quick_action(
            "copy",
            "Yinelenen Dosyalar",
            "Aynı dosyaları tespit et.",
            3
        )

        explorer_button = self.create_quick_action(
            "folder",
            "Dosya Gezgini",
            "Dosyalarını görüntüle ve yönet.",
            1
        )

        quick_layout.addWidget(large_files_button, 0, 0)
        quick_layout.addWidget(duplicate_button, 0, 1)
        quick_layout.addWidget(explorer_button, 0, 2)

        layout.addLayout(quick_layout)
        layout.addStretch()

        self.dashboard_scroll.setWidget(dashboard_content)

        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(self.dashboard_scroll)

        self.refresh_dashboard()

        return page

    # STATISTICS CARD

    def create_stat_card(
        self,
        title,
        value,
        description,
        icon,
        status_text=None,
        status_color=None
    ):
        card = QFrame()
        card.setObjectName("statCard")
        card.setMinimumHeight(152)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.setSpacing(10)

        top_layout = QHBoxLayout()
        top_layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setObjectName("cardDescription")

        icon_chip = self.create_icon_chip(icon, 34)

        top_layout.addWidget(icon_chip)
        top_layout.addWidget(title_label)
        top_layout.addStretch()

        value_label = QLabel(value)
        value_label.setObjectName("cardValue")

        title_label.setWordWrap(True)

        description_label = QLabel(description)
        description_label.setObjectName("cardSecondary")
        description_label.setWordWrap(True)

        card_layout.addLayout(top_layout)
        card_layout.addWidget(value_label)
        card_layout.addWidget(description_label)

        if status_text is not None:
            status_label = QLabel(status_text)
            status_label.setObjectName("usageStatus")
            status_label.setStyleSheet(
                f"color: {status_color}; font-weight: bold;"
            )

            card_layout.addWidget(status_label)

            if title == "RAM Kullanımı":
                self.ram_status_label = status_label

            elif title == "İşlemci Kullanımı":
                self.cpu_status_label = status_label

        self.apply_card_shadow(card)

        return card

    # DISK STATUS

    def get_disk_status(self, usage):
        if usage < 70:
            return "Normal kullanım", "#16a34a"

        elif usage < 90:
            return "Alan azalıyor", "#d97706"

        return "Kritik alan", "#dc2626"

    # DISK CARD

    def create_disk_card(self, partition, usage):
        card = QFrame()
        card.setObjectName("diskCard")
        card.setMinimumHeight(175)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(8)

        disk_icon = QLabel()
        disk_icon.setPixmap(
            icons.pixmap(
                "drive",
                styles.tokens(self.current_theme)["muted"],
                16
            )
        )

        name = QLabel(
            partition.device or partition.mountpoint
        )
        name.setObjectName("diskName")

        percentage = QLabel(f"{usage.percent:.0f}%")
        percentage.setObjectName("diskPercentage")

        status_text, status_color = self.get_disk_status(
            usage.percent
        )

        percentage.setStyleSheet(
            f"color: {status_color}; font-weight: bold;"
        )

        header.addWidget(disk_icon)
        header.addWidget(name)
        header.addStretch()
        header.addWidget(percentage)

        progress = QProgressBar()
        progress.setRange(0, 100)
        progress.setValue(int(usage.percent))
        progress.setTextVisible(False)
        progress.setFixedHeight(8)
        progress.setObjectName("diskProgress")

        progress.setStyleSheet(f"""
            QProgressBar#diskProgress {{
                background-color: {styles.tokens(self.current_theme)["track"]};
                border: none;
                border-radius: 4px;
            }}

            QProgressBar#diskProgress::chunk {{
                background-color: {status_color};
                border-radius: 4px;
            }}
        """)

        status_label = QLabel(status_text)
        status_label.setObjectName("diskStatus")
        status_label.setStyleSheet(
            f"color: {status_color}; font-weight: bold;"
        )

        details = QLabel(
            f"{self.format_size(usage.used)} kullanılıyor / "
            f"{self.format_size(usage.total)} toplam"
        )
        details.setObjectName("cardDescription")

        free_space = QLabel(
            f"Boş alan: {self.format_size(usage.free)}"
        )
        free_space.setObjectName("freeSpace")

        card_layout.addLayout(header)
        card_layout.addWidget(progress)
        card_layout.addWidget(status_label)
        card_layout.addWidget(details)
        card_layout.addWidget(free_space)

        self.apply_card_shadow(card)

        return card

    # QUICK ACTION

    def create_quick_action(
        self, icon, title, description, page_index
    ):
        card = QFrame()
        card.setObjectName("quickActionCard")
        card.setMinimumHeight(96)
        card.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(14)

        icon_chip = self.create_icon_chip(icon, 42)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(3)

        title_label = QLabel(title)
        title_label.setObjectName("quickActionTitle")

        description_label = QLabel(description)
        description_label.setObjectName("cardDescription")
        description_label.setWordWrap(True)

        text_layout.addWidget(title_label)
        text_layout.addWidget(description_label)

        arrow_label = QLabel()
        arrow_label.setPixmap(
            icons.pixmap(
                "chevron_right",
                styles.tokens(self.current_theme)["subtle"],
                16
            )
        )

        card_layout.addWidget(icon_chip)
        card_layout.addLayout(text_layout, 1)
        card_layout.addWidget(arrow_label)

        card.mousePressEvent = (
            lambda event: self.change_page(page_index)
        )

        self.apply_card_shadow(card)

        return card

    # SHARED WIDGETS

    def create_icon_chip(self, icon_name, size=36):
        chip = QFrame()
        chip.setObjectName("iconChip")
        chip.setFixedSize(size, size)

        chip_layout = QVBoxLayout(chip)
        chip_layout.setContentsMargins(0, 0, 0, 0)

        icon_label = QLabel()
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setPixmap(
            icons.pixmap(
                icon_name,
                styles.tokens(self.current_theme)["primary"],
                round(size * 0.52)
            )
        )

        chip_layout.addWidget(icon_label)

        return chip

    def apply_card_shadow(self, card):
        effect = QGraphicsDropShadowEffect(card)
        effect.setBlurRadius(26)
        effect.setOffset(0, 5)

        if self.current_theme == "dark":
            effect.setColor(QColor(0, 0, 0, 110))
        else:
            effect.setColor(QColor(23, 32, 63, 22))

        card.setGraphicsEffect(effect)

    def update_nav_icons(self):
        if not hasattr(self, "menu_icons"):
            return

        for button, icon_name in zip(
            self.menu_buttons,
            self.menu_icons
        ):
            color = "#ffffff" if button.isChecked() else "#8d9cb5"

            button.setIcon(
                icons.qicon(icon_name, color, sizes=(16, 18, 36))
            )

    # USAGE STATUS

    def get_usage_status(self, usage):
        if usage < 60:
            return "Normal kullanım", "#16a34a"

        elif usage < 85:
            return "Yüksek kullanım", "#d97706"

        return "Çok yüksek kullanım", "#dc2626"

    def update_usage_status(self, usage, label_name):
        status_label = getattr(self, label_name, None)

        if status_label is None:
            return

        status_text, status_color = self.get_usage_status(usage)

        status_label.setText(status_text)
        status_label.setStyleSheet(
            f"color: {status_color}; font-weight: bold;"
        )

    # REFRESH DASHBOARD

    def refresh_dashboard(self):
        try:
            partitions = psutil.disk_partitions()
        except (PermissionError, OSError):
            partitions = []

        total_space = 0
        used_space = 0
        free_space = 0

        valid_disks = []
        seen_mountpoints = set()

        for partition in partitions:
            mountpoint = partition.mountpoint

            if mountpoint in seen_mountpoints:
                continue

            seen_mountpoints.add(mountpoint)

            try:
                usage = psutil.disk_usage(mountpoint)

                valid_disks.append((partition, usage))

                total_space += usage.total
                used_space += usage.used
                free_space += usage.free

            except (PermissionError, OSError):
                continue

        memory = psutil.virtual_memory()

        cpu_usage = psutil.cpu_percent(interval=None)
        cpu_cores = psutil.cpu_count(logical=True) or 0

        ram_status, ram_color = self.get_usage_status(
            memory.percent
        )

        cpu_status, cpu_color = self.get_usage_status(
            cpu_usage
        )

        stat_items = [
            (
                "Bağlı Diskler",
                str(len(valid_disks)),
                "Kullanılabilir disk bölümleri",
                "drive"
            ),
            (
                "Toplam Alan",
                self.format_size(total_space),
                "Toplam depolama kapasitesi",
                "chart"
            ),
            (
                "Kullanılan Alan",
                self.format_size(used_space),
                "Disklerde kullanılan alan",
                "folder"
            ),
            (
                "Boş Alan",
                self.format_size(free_space),
                "Kullanılabilir depolama alanı",
                "sparkle"
            ),
            (
                "RAM Kullanımı",
                f"%{memory.percent:.1f}",
                f"{self.format_size(memory.used)} / "
                f"{self.format_size(memory.total)} kullanılıyor",
                "cpu",
                ram_status,
                ram_color
            ),
            (
                "Kullanılabilir RAM",
                self.format_size(memory.available),
                "Boşta kullanılabilecek bellek",
                "bolt"
            ),
            (
                "İşlemci Kullanımı",
                f"%{cpu_usage:.1f}",
                f"{cpu_cores} mantıksal işlemci çekirdeği",
                "activity",
                cpu_status,
                cpu_color
            )
        ]

        self.stat_items = stat_items
        self.disk_items = valid_disks

        self.layout_cards(force=True)

        if hasattr(self, "updated_label"):
            current_time = datetime.now().strftime("%H:%M:%S")

            self.updated_label.setText(
                f"Son güncelleme: {current_time}"
            )

    # RESPONSIVE CARD GRID

    def layout_cards(self, force=False):
        available = self.dashboard_scroll.viewport().width() - 64

        if available >= 1080:
            columns = 4
        elif available >= 810:
            columns = 3
        else:
            columns = 2

        disk_columns = 2 if available >= 700 else 1

        if not force:
            if (
                columns == self.stat_columns
                and disk_columns == self.disk_columns
            ):
                return

        self.stat_columns = columns
        self.disk_columns = disk_columns

        self.clear_layout(self.stats_layout)
        self.clear_layout(self.disk_layout)

        for index, item in enumerate(self.stat_items):
            self.stats_layout.addWidget(
                self.create_stat_card(*item),
                index // columns,
                index % columns
            )

        for index, (partition, usage) in enumerate(self.disk_items):
            self.disk_layout.addWidget(
                self.create_disk_card(partition, usage),
                index // disk_columns,
                index % disk_columns
            )

    @staticmethod
    def clear_layout(layout):
        while layout.count():
            item = layout.takeAt(0)

            if item.widget():
                item.widget().hide()
                item.widget().deleteLater()

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if hasattr(self, "stats_layout"):
            self.layout_cards()

    # LIVE SYSTEM MONITOR

    def update_system_chart(self):
        cpu_usage = psutil.cpu_percent(interval=None)
        ram_usage = psutil.virtual_memory().percent

        self.system_chart.add_data(
            cpu_usage,
            ram_usage
        )

        self.update_usage_status(
            cpu_usage,
            "cpu_status_label"
        )

        self.update_usage_status(
            ram_usage,
            "ram_status_label"
        )

    # NAVIGATION

    def change_page(self, index):
        if index < 0 or index >= self.pages.count():
            return

        self.pages.setCurrentIndex(index)

        for button_index, button in enumerate(self.menu_buttons):
            button.setChecked(button_index == index)

        self.update_nav_icons()

        if index == 0:
            self.refresh_dashboard()

    # THEME SYSTEM

    def toggle_theme(self):
        new_theme = (
            "dark" if self.current_theme == "light" else "light"
        )

        self.apply_theme(new_theme)

    def apply_theme(self, theme):
        self.current_theme = theme
        self.settings.setValue("theme", theme)

        if theme == "dark":
            self.theme_button.setText("  Açık Temaya Geç")
        else:
            self.theme_button.setText("  Koyu Temaya Geç")

        self.theme_button.setIcon(
            icons.qicon("contrast", "#cfdaee", sizes=(16, 18, 32))
        )

        app = QApplication.instance()

        if app:
            styles.apply(app, theme)

        for index in range(1, self.pages.count()):
            page = self.pages.widget(index)

            if hasattr(page, "set_theme"):
                page.set_theme(theme)

            if hasattr(page, "sync_theme"):
                page.sync_theme(theme)

        if hasattr(self, "system_chart"):
            self.system_chart.set_theme(theme)

        self.update_nav_icons()

        if hasattr(self, "stats_layout"):
            self.layout_cards(force=True)

        self.update()

    @staticmethod
    def format_size(size):
        units = ["B", "KB", "MB", "GB", "TB"]

        for unit in units:
            if size < 1024:
                return f"{size:.2f} {unit}"

            size /= 1024

        return f"{size:.2f} PB"
