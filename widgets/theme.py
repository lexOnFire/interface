# -*- coding: utf-8 -*-
"""
Tema escuro premium para o Zennity Engine Editor.
Define as cores e a folha de estilo (QSS) para a interface.
"""

DARK_THEME_STYLE = """
/* Cores principais:
   Fundo escuro principal: #151515
   Fundo de painéis: #1c1c1c
   Fundo de widgets editáveis/campos: #252525
   Fundo de cabeçalhos/bordas: #2d2d2d
   Borda ativa/destaque: #3e3e3e
   Texto principal: #e2e2e2
   Texto secundário/desabilitado: #8c8c8c
   Verde Destaque (Play/Status): #4caf50 (ou verde neon #52c41a)
   Azul Seleção (Destaque): #007acc
*/

QMainWindow {
    background-color: #151515;
}

QWidget {
    color: #e2e2e2;
    font-family: "Segoe UI", "Segoe UI Semibold", "Inter", sans-serif;
    font-size: 11px;
}

QMenuBar {
    background-color: #151515;
    border-bottom: 1px solid #2d2d2d;
    padding: 2px 5px;
}

QMenuBar::item {
    background-color: transparent;
    padding: 4px 10px;
    border-radius: 3px;
}

QMenuBar::item:selected {
    background-color: #2b2b2b;
}

QMenuBar::item:pressed {
    background-color: #353535;
}

QMenu {
    background-color: #1c1c1c;
    border: 1px solid #2d2d2d;
    padding: 4px 0px;
}

QMenu::item {
    padding: 6px 20px 6px 25px;
    background-color: transparent;
}

QMenu::item:selected {
    background-color: #2b2b2b;
    color: #ffffff;
}

QMenu::separator {
    height: 1px;
    background-color: #2d2d2d;
    margin: 4px 0px;
}

QToolBar {
    background-color: #1a1a1a;
    border-bottom: 1px solid #252525;
    spacing: 5px;
    padding: 3px 5px;
}

QToolButton {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 3px;
    padding: 3px;
    font-weight: bold;
}

QToolButton:hover {
    background-color: #2a2a2a;
    border: 1px solid #3c3c3c;
}

QToolButton:pressed {
    background-color: #353535;
    border: 1px solid #4a4a4a;
}

QToolButton:checked {
    background-color: #2e3b2e;
    border: 1px solid #4caf50;
    color: #4caf50;
}

QSplitter::handle {
    background-color: #151515;
}

QSplitter::handle:horizontal {
    width: 4px;
}

QSplitter::handle:vertical {
    height: 4px;
}

/* Estilo para painéis/containers customizados */
QFrame#PanelContainer {
    background-color: #1c1c1c;
    border: 1px solid #2b2b2b;
    border-radius: 4px;
}

QLabel#PanelTitle {
    font-size: 11px;
    font-weight: bold;
    color: #c5c5c5;
    padding: 4px 6px;
    background-color: #222222;
    border-top-left-radius: 3px;
    border-top-right-radius: 3px;
    border-bottom: 1px solid #2b2b2b;
}

/* Árvores (Hierarchy e Resources) */
QTreeWidget {
    background-color: #1c1c1c;
    border: none;
    outline: none;
}

QTreeWidget::item {
    padding: 4px 0px;
    border-radius: 2px;
}

QTreeWidget::item:hover {
    background-color: #252525;
}

QTreeWidget::item:selected {
    background-color: #223e5a;
    color: #ffffff;
}

QTreeWidget::branch:has-children:!has-siblings:closed,
QTreeWidget::branch:closed:has-children:has-siblings {
    image: url(no_image); /* Podemos desenhar usando Unicode */
}

QTreeView::branch:open:has-children:!has-siblings,
QTreeView::branch:open:has-children:has-siblings  {
    image: url(no_image);
}

/* Inputs de texto e numéricos */
QLineEdit {
    background-color: #252525;
    border: 1px solid #353535;
    border-radius: 3px;
    padding: 3px 5px;
    color: #e2e2e2;
    selection-background-color: #007acc;
}

QLineEdit:focus {
    border: 1px solid #007acc;
    background-color: #2a2a2a;
}

QLineEdit#SearchBox {
    background-color: #1a1a1a;
    border: 1px solid #2b2b2b;
    border-radius: 12px;
    padding: 3px 10px;
    font-size: 10px;
}

QLineEdit#SearchBox:focus {
    border: 1px solid #4a4a4a;
}

/* Abas (Console, Saída, Depurador) */
QTabWidget::pane {
    border-top: 1px solid #2d2d2d;
    background-color: #1c1c1c;
}

QTabBar::tab {
    background-color: #151515;
    border-top-left-radius: 3px;
    border-top-right-radius: 3px;
    padding: 5px 12px;
    margin-right: 2px;
    border: 1px solid #252525;
    border-bottom: none;
    color: #8c8c8c;
}

QTabBar::tab:hover {
    background-color: #1e1e1e;
}

QTabBar::tab:selected {
    background-color: #1c1c1c;
    border-color: #2d2d2d;
    border-bottom: 1px solid #1c1c1c;
    color: #ffffff;
    font-weight: bold;
}

/* Botões */
QPushButton {
    background-color: #2a2a2a;
    border: 1px solid #3c3c3c;
    border-radius: 3px;
    padding: 5px 12px;
    color: #e2e2e2;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #353535;
    border-color: #4a4a4a;
}

QPushButton:pressed {
    background-color: #202020;
    border-color: #2d2d2d;
}

QPushButton:disabled {
    background-color: #1e1e1e;
    color: #666666;
    border-color: #252525;
}

QPushButton#ActionButton {
    background-color: #252525;
    border: 1px solid #3c3c3c;
    padding: 6px 15px;
    font-weight: bold;
}

QPushButton#ActionButton:hover {
    background-color: #323232;
    border-color: #555555;
}

/* Combobox (Dropdown) */
QComboBox {
    background-color: #252525;
    border: 1px solid #353535;
    border-radius: 3px;
    padding: 3px 20px 3px 6px;
    color: #e2e2e2;
}

QComboBox:hover {
    border-color: #4a4a4a;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 15px;
    border-left-width: 0px;
}

QComboBox::down-arrow {
    image: none;
    border: none;
    /* Podemos usar QPainter ou apenas Unicode */
}

QComboBox QAbstractItemView {
    background-color: #1c1c1c;
    border: 1px solid #2d2d2d;
    selection-background-color: #2b2b2b;
    selection-color: #ffffff;
}

/* Barra de rolagem customizada */
QScrollBar:vertical {
    border: none;
    background-color: #151515;
    width: 8px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background-color: #303030;
    min-height: 20px;
    border-radius: 4px;
}

QScrollBar::handle:vertical:hover {
    background-color: #454545;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background-color: #151515;
    height: 8px;
    margin: 0px;
}

QScrollBar::handle:horizontal {
    background-color: #303030;
    min-width: 20px;
    border-radius: 4px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #454545;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* Checkbox */
QCheckBox {
    spacing: 5px;
}

QCheckBox::indicator {
    width: 13px;
    height: 13px;
    background-color: #252525;
    border: 1px solid #353535;
    border-radius: 2px;
}

QCheckBox::indicator:hover {
    border-color: #4a4a4a;
}

QCheckBox::indicator:checked {
    background-color: #007acc;
    border-color: #007acc;
}

/* Scroll Area do Inspector */
QScrollArea {
    border: none;
    background-color: #1c1c1c;
}

QScrollArea QWidget {
    background-color: #1c1c1c;
}

/* Status Bar */
QStatusBar {
    background-color: #151515;
    border-top: 1px solid #2d2d2d;
    color: #8c8c8c;
}

QStatusBar::item {
    border: none;
}
"""

def setup_app_theme(app):
    """Aplica o tema escuro premium à instância QApplication."""
    app.setStyleSheet(DARK_THEME_STYLE)
