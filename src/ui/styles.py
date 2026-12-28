"""Central design tokens and global stylesheet for FileMaster."""

from pathlib import Path
from string import Template

from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication, QWidget


LIGHT = {
    "bg": "#f5f7fc",
    "surface": "#ffffff",
    "surface_alt": "#f7f9fd",
    "surface_hover": "#f3f6fc",
    "border": "#e8edf6",
    "border_strong": "#d6e0ee",
    "text": "#101828",
    "muted": "#667085",
    "subtle": "#98a2b3",
    "primary": "#4f46e5",
    "primary_hover": "#4338ca",
    "primary_soft": "#eef2ff",
    "on_primary": "#ffffff",
    "track": "#e9eef6",
    "success": "#059669",
    "selection_bg": "#e7eaff",
    "selection_text": "#1b1f4b",
    "sidebar": "#0d1526",
    "sidebar_border": "#1b2740",
    "sidebar_text": "#c3cfe2",
    "sidebar_muted": "#7b8ba6",
    "sidebar_hover": "#17233a",
    "scrollbar": "#c7d1e0",
    "scrollbar_hover": "#a9b6c9",
    "menu_bg": "#ffffff",
    "grid": "#e6ebf3",
}

DARK = {
    "bg": "#0a101f",
    "surface": "#121c2e",
    "surface_alt": "#0f172a",
    "surface_hover": "#1a2740",
    "border": "#22314a",
    "border_strong": "#2f4260",
    "text": "#e8eefb",
    "muted": "#94a3b8",
    "subtle": "#7b8ba3",
    "primary": "#6366f1",
    "primary_hover": "#7c7ff3",
    "primary_soft": "#1d2748",
    "on_primary": "#ffffff",
    "track": "#22314a",
    "success": "#34d399",
    "selection_bg": "#1f2d4a",
    "selection_text": "#e8eefb",
    "sidebar": "#070d19",
    "sidebar_border": "#16223a",
    "sidebar_text": "#c3cfe2",
    "sidebar_muted": "#7b8ba6",
    "sidebar_hover": "#131f33",
    "scrollbar": "#2f4260",
    "scrollbar_hover": "#3d5478",
    "menu_bg": "#121c2e",
    "grid": "#22314a",
}


def tokens(theme: str) -> dict:
    return DARK if theme == "dark" else LIGHT


def palette(theme: str) -> QPalette:
    t = tokens(theme)

    result = QPalette()
    result.setColor(QPalette.ColorRole.Window, QColor(t["bg"]))
    result.setColor(QPalette.ColorRole.WindowText, QColor(t["text"]))
    result.setColor(QPalette.ColorRole.Base, QColor(t["surface"]))
    result.setColor(QPalette.ColorRole.AlternateBase, QColor(t["surface_alt"]))
    result.setColor(QPalette.ColorRole.Text, QColor(t["text"]))
    result.setColor(QPalette.ColorRole.Button, QColor(t["surface"]))
    result.setColor(QPalette.ColorRole.ButtonText, QColor(t["text"]))
    result.setColor(QPalette.ColorRole.Highlight, QColor(t["primary"]))
    result.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
    result.setColor(QPalette.ColorRole.ToolTipBase, QColor(t["menu_bg"]))
    result.setColor(QPalette.ColorRole.ToolTipText, QColor(t["text"]))
    result.setColor(QPalette.ColorRole.PlaceholderText, QColor(t["subtle"]))
    result.setColor(QPalette.ColorRole.Mid, QColor(t["border"]))
    result.setColor(QPalette.ColorRole.Midlight, QColor(t["border"]))
    result.setColor(QPalette.ColorRole.Dark, QColor(t["border_strong"]))

    for role in (
        QPalette.ColorRole.Text,
        QPalette.ColorRole.WindowText,
        QPalette.ColorRole.ButtonText,
    ):
        result.setColor(
            QPalette.ColorGroup.Disabled,
            role,
            QColor(t["subtle"])
        )

    return result


QSS = Template("""
    * {
        font-family: "Segoe UI", "Inter", Arial, sans-serif;
    }

    QWidget {
        color: $text;
    }

    QMainWindow, QDialog {
        background-color: $bg;
    }

    QWidget#contentWidget,
    QWidget#dashboardPage,
    QWidget#dashboardContent,
    QWidget#settingsContent,
    QWidget#categoryContainer,
    QWidget#categoryItem,
    QWidget#sectionHeader,
    QWidget#infoRow {
        background-color: transparent;
    }

    QWidget#contentWidget,
    QWidget#dashboardPage,
    QWidget#dashboardContent,
    QWidget#settingsContent {
        background-color: $bg;
    }

    QScrollArea {
        background: transparent;
        border: none;
    }

    QScrollArea#settingsScrollArea QWidget#qt_scrollarea_viewport {
        background-color: $bg;
        border: none;
    }

    /* SIDEBAR */

    QFrame#sidebar {
        background-color: $sidebar;
        border: none;
        border-right: 1px solid $sidebar_border;
    }

    QWidget#sidebarBrand {
        background: transparent;
    }

    QLabel#brandName {
        color: #ffffff;
        font-size: 18px;
        font-weight: 800;
        letter-spacing: 0.2px;
    }

    QLabel#sidebarSection {
        color: $sidebar_muted;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.4px;
        padding: 2px 12px 6px 12px;
    }

    QLabel#sidebarVersion {
        color: $sidebar_muted;
        font-size: 11px;
        font-weight: 500;
        padding: 8px 12px 0 12px;
    }

    QPushButton#menuButton {
        background-color: transparent;
        color: $sidebar_text;
        text-align: left;
        padding-left: 14px;
        border: none;
        border-radius: 11px;
        font-size: 13px;
        font-weight: 600;
    }

    QPushButton#menuButton:hover {
        background-color: $sidebar_hover;
        color: #ffffff;
    }

    QPushButton#menuButton:checked {
        background-color: rgba(99, 102, 241, 0.22);
        color: #ffffff;
        font-weight: 700;
    }

    QPushButton#themeButton {
        background-color: rgba(148, 163, 184, 0.10);
        color: #e2e8f5;
        border: 1px solid $sidebar_border;
        border-radius: 11px;
        font-size: 12px;
        font-weight: 600;
        padding: 8px 12px;
        text-align: left;
        padding-left: 14px;
    }

    QPushButton#themeButton:hover {
        background-color: $sidebar_hover;
        color: #ffffff;
    }

    /* HEADINGS */

    QLabel#dashboardTitle,
    QLabel#pageTitle {
        color: $text;
        font-size: 26px;
        font-weight: 800;
        letter-spacing: -0.4px;
    }

    QLabel#dashboardSubtitle,
    QLabel#pageSubtitle,
    QLabel#pageDescription,
    QLabel#dashboardUpdated,
    QLabel#statusLabel,
    QLabel#sectionDescription,
    QLabel#fieldDescription,
    QLabel#safetyDescription {
        color: $muted;
        font-size: 12px;
        font-weight: 500;
    }

    QLabel#sectionTitle {
        color: $text;
        font-size: 14px;
        font-weight: 700;
    }

    QLabel#fieldTitle {
        color: $text;
        font-size: 12px;
        font-weight: 600;
    }

    /* CARDS */

    QFrame#statCard,
    QFrame#diskCard,
    QFrame#quickActionCard,
    QFrame#searchCard,
    QFrame#settingsCard,
    QFrame#categoryFrame {
        background-color: $surface;
        border: 1px solid $border;
        border-radius: 16px;
    }

    QFrame#quickActionCard:hover {
        background-color: $surface_hover;
        border: 1px solid $border_strong;
    }

    QFrame#iconChip {
        background-color: $primary_soft;
        border: none;
        border-radius: 10px;
    }

    QLabel#cardValue {
        color: $text;
        font-size: 23px;
        font-weight: 800;
    }

    QLabel#cardTitle,
    QLabel#cardDescription,
    QLabel#cardSecondary {
        color: $muted;
        font-size: 11.5px;
        font-weight: 500;
    }

    QLabel#diskName,
    QLabel#quickActionTitle {
        color: $text;
        font-size: 13.5px;
        font-weight: 700;
    }

    QLabel#diskPercentage {
        color: $primary;
        font-size: 13.5px;
        font-weight: 700;
    }

    QLabel#freeSpace {
        color: $success;
        font-size: 11.5px;
        font-weight: 600;
    }

    QLabel#pathLabel {
        background-color: $surface_alt;
        color: $text;
        border: 1px solid $border;
        border-radius: 10px;
        padding: 11px 13px;
        font-size: 12px;
    }

    QLabel#summaryCard {
        background-color: $surface;
        color: $text;
        border: 1px solid $border;
        border-radius: 12px;
        padding: 12px 16px;
        font-size: 12px;
        font-weight: 700;
    }

    QLabel#locationLabel {
        color: $text;
        font-size: 12.5px;
        font-weight: 700;
        padding: 4px 2px;
    }

    QLabel#infoTitle {
        color: $muted;
        font-size: 12px;
    }

    QLabel#infoValue {
        color: $text;
        font-size: 12px;
        font-weight: 600;
    }

    QWidget#infoRow {
        border-bottom: 1px solid $border;
    }

    QLabel#safetyIcon {
        background-color: $primary_soft;
        color: $primary;
        border-radius: 18px;
        font-size: 16px;
        font-weight: 700;
    }

    /* CATEGORY ITEMS */

    QLabel#categoryName {
        color: $text;
        font-size: 12px;
        font-weight: 700;
    }

    QLabel#categorySize {
        color: $muted;
        font-size: 12px;
        font-weight: 600;
    }

    QLabel#categoryCount {
        color: $subtle;
        font-size: 11px;
    }

    /* BUTTONS */

    QPushButton {
        background-color: $surface;
        color: $text;
        border: 1px solid $border_strong;
        border-radius: 10px;
        padding: 9px 16px;
        font-size: 12px;
        font-weight: 600;
    }

    QPushButton:hover {
        background-color: $surface_hover;
        border: 1px solid $primary;
    }

    QPushButton:pressed {
        background-color: $primary_soft;
    }

    QPushButton:disabled {
        background-color: $surface_alt;
        color: $subtle;
        border: 1px solid $border;
    }

    QPushButton#primaryButton,
    QPushButton#refreshButton {
        background-color: $primary;
        color: $on_primary;
        border: 1px solid $primary;
    }

    QPushButton#primaryButton:hover,
    QPushButton#refreshButton:hover {
        background-color: $primary_hover;
        border: 1px solid $primary_hover;
        color: $on_primary;
    }

    QPushButton#secondaryButton {
        background-color: $surface_alt;
        color: $text;
        border: 1px solid $border_strong;
    }

    QPushButton#secondaryButton:hover {
        background-color: $surface_hover;
        border: 1px solid $primary;
    }

    /* INPUTS */

    QLineEdit,
    QComboBox,
    QSpinBox,
    QDoubleSpinBox {
        background-color: $surface_alt;
        color: $text;
        border: 1px solid $border_strong;
        border-radius: 10px;
        padding: 9px 12px;
        font-size: 12px;
        selection-background-color: $primary;
        selection-color: #ffffff;
    }

    QLineEdit:focus,
    QComboBox:focus,
    QSpinBox:focus,
    QDoubleSpinBox:focus {
        background-color: $surface;
        border: 1px solid $primary;
    }

    QComboBox::drop-down {
        border: none;
        background: transparent;
        width: 26px;
    }

    QComboBox::down-arrow {
        image: url("$chevron_down");
        width: 12px;
        height: 12px;
    }

    QSpinBox::up-button,
    QDoubleSpinBox::up-button {
        subcontrol-origin: border;
        subcontrol-position: top right;
        width: 22px;
        border: none;
        background: transparent;
    }

    QSpinBox::down-button,
    QDoubleSpinBox::down-button {
        subcontrol-origin: border;
        subcontrol-position: bottom right;
        width: 22px;
        border: none;
        background: transparent;
    }

    QSpinBox::up-arrow,
    QDoubleSpinBox::up-arrow {
        image: url("$chevron_up");
        width: 11px;
        height: 11px;
    }

    QSpinBox::down-arrow,
    QDoubleSpinBox::down-arrow {
        image: url("$chevron_down");
        width: 11px;
        height: 11px;
    }

    QComboBox QAbstractItemView {
        background-color: $menu_bg;
        color: $text;
        border: 1px solid $border;
        border-radius: 8px;
        padding: 4px;
        outline: none;
        selection-background-color: $primary_soft;
        selection-color: $primary;
    }

    QComboBox#themeCombo {
        min-width: 150px;
    }

    /* TABLES */

    QTableWidget,
    QTableView,
    QListWidget,
    QTreeWidget {
        background-color: $surface;
        alternate-background-color: $surface_alt;
        color: $text;
        border: 1px solid $border;
        border-radius: 14px;
        gridline-color: $border;
        outline: none;
        selection-background-color: $selection_bg;
        selection-color: $selection_text;
    }

    QTableWidget::item,
    QTableView::item {
        padding: 10px 12px;
        border: none;
        border-bottom: 1px solid $border;
    }

    QTableWidget::item:hover,
    QTableView::item:hover {
        background-color: $surface_hover;
    }

    QHeaderView::section {
        background-color: $surface_alt;
        color: $muted;
        padding: 12px 12px;
        border: none;
        border-bottom: 1px solid $border;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.3px;
    }

    QTableCornerButton::section {
        background-color: $surface_alt;
        border: none;
    }

    /* PROGRESS */

    QProgressBar {
        background-color: $track;
        border: none;
        border-radius: 5px;
        height: 8px;
        text-align: center;
        color: $muted;
        font-size: 10px;
    }

    QProgressBar::chunk {
        background-color: $primary;
        border-radius: 5px;
    }

    /* MENUS AND DIALOGS */

    QMenu {
        background-color: $menu_bg;
        color: $text;
        border: 1px solid $border;
        border-radius: 10px;
        padding: 6px;
    }

    QMenu::item {
        padding: 8px 22px;
        border-radius: 7px;
    }

    QMenu::item:selected {
        background-color: $primary_soft;
        color: $primary;
    }

    QMenu::separator {
        height: 1px;
        background-color: $border;
        margin: 5px 8px;
    }

    QToolTip {
        background-color: $menu_bg;
        color: $text;
        border: 1px solid $border;
        border-radius: 8px;
        padding: 6px 8px;
    }

    QMessageBox,
    QInputDialog {
        background-color: $bg;
    }

    QMessageBox QLabel,
    QInputDialog QLabel {
        color: $text;
    }

    /* SCROLLBARS */

    QScrollBar:vertical {
        background: transparent;
        width: 10px;
        margin: 2px;
    }

    QScrollBar::handle:vertical {
        background-color: $scrollbar;
        border-radius: 5px;
        min-height: 32px;
    }

    QScrollBar::handle:vertical:hover {
        background-color: $scrollbar_hover;
    }

    QScrollBar:horizontal {
        background: transparent;
        height: 10px;
        margin: 2px;
    }

    QScrollBar::handle:horizontal {
        background-color: $scrollbar;
        border-radius: 5px;
        min-width: 32px;
    }

    QScrollBar::handle:horizontal:hover {
        background-color: $scrollbar_hover;
    }

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {
        height: 0px;
    }

    QScrollBar::add-line:horizontal,
    QScrollBar::sub-line:horizontal {
        width: 0px;
    }

    QScrollBar::add-page:vertical,
    QScrollBar::sub-page:vertical,
    QScrollBar::add-page:horizontal,
    QScrollBar::sub-page:horizontal {
        background: transparent;
    }
""")


ASSETS = Path(__file__).parent / "assets"


def stylesheet(theme: str) -> str:
    suffix = "dark" if theme == "dark" else "light"
    values = dict(tokens(theme))
    values["chevron_down"] = (
        ASSETS / f"chevron_down_{suffix}.png"
    ).as_posix()
    values["chevron_up"] = (
        ASSETS / f"chevron_up_{suffix}.png"
    ).as_posix()
    return QSS.substitute(values)


def apply(app: QApplication, theme: str) -> None:
    font = QFont("Segoe UI", 9)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)

    app.setFont(font)
    app.setPalette(palette(theme))
    app.setStyleSheet(stylesheet(theme))


def clear_local_styles(*widgets: QWidget) -> None:
    """Drop per-widget stylesheets so the global theme applies."""

    for widget in widgets:
        widget.setStyleSheet("")
        widget.style().unpolish(widget)
        widget.style().polish(widget)
        widget.update()
