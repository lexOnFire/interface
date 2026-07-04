# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QTreeWidgetItem, QTreeWidget, QHeaderView)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QColor

class HierarchyWidget(QWidget):
    # Sinal emitido quando o objeto selecionado mudar
    object_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header do Painel
        header = QWidget()
        header.setObjectName("PanelHeader")
        header.setStyleSheet("background-color: #222222; border-bottom: 1px solid #2b2b2b;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(8, 4, 8, 4)
        
        title = QLabel("Hierarchy")
        title.setStyleSheet("font-weight: bold; color: #aaaaaa; font-size: 11px;")
        
        # Botões do cabeçalho mockados
        header_buttons = QLabel("⚙ ×")
        header_buttons.setStyleSheet("color: #666666; font-size: 11px;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(header_buttons)
        
        layout.addWidget(header)

        # Barra de Pesquisa
        search_widget = QWidget()
        search_widget.setStyleSheet("background-color: #1c1c1c; padding: 4px 6px;")
        search_layout = QHBoxLayout(search_widget)
        search_layout.setContentsMargins(4, 4, 4, 4)
        
        self.search_input = QLineEdit()
        self.search_input.setObjectName("SearchBox")
        self.search_input.setPlaceholderText("Filtrar...")
        self.search_input.textChanged.connect(self.filter_tree)
        search_layout.addWidget(self.search_input)
        
        layout.addWidget(search_widget)

        # Tree Widget para os Objetos
        self.tree = QTreeWidget()
        self.tree.setColumnCount(2)
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(15)
        self.tree.setColumnWidth(0, 160)
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.tree.setColumnWidth(1, 24)
        
        # Popular a árvore
        self.populate_tree()
        
        self.tree.itemSelectionChanged.connect(self.on_selection_changed)
        
        layout.addWidget(self.tree)

    def populate_tree(self):
        # Raiz: MainScene
        self.root_item = QTreeWidgetItem(self.tree, ["  MainScene", "👁"])
        self.root_item.setData(0, Qt.UserRole, "MainScene")
        self.root_item.setForeground(0, QColor("#4caf50")) # Verde para destacar a cena ativa
        
        # Grupo Environment
        env_item = QTreeWidgetItem(self.root_item, ["  Environment", "👁"])
        env_item.setData(0, Qt.UserRole, "Environment")
        
        light_item = QTreeWidgetItem(env_item, ["  DirectionalLight", "👁"])
        light_item.setData(0, Qt.UserRole, "DirectionalLight")
        
        sky_item = QTreeWidgetItem(env_item, ["  Skybox", "👁"])
        sky_item.setData(0, Qt.UserRole, "Skybox")
        
        terrain_item = QTreeWidgetItem(env_item, ["  Terrain", "👁"])
        terrain_item.setData(0, Qt.UserRole, "Terrain")

        # Objeto Player
        player_item = QTreeWidgetItem(self.root_item, ["  Player", "👁"])
        player_item.setData(0, Qt.UserRole, "Player")
        player_item.setForeground(0, QColor("#52a3ff")) # Azul claro para destacar o Player
        
        camera_item = QTreeWidgetItem(player_item, ["  Camera", "👁"])
        camera_item.setData(0, Qt.UserRole, "Camera")
        
        mesh_item = QTreeWidgetItem(player_item, ["  Mesh", "👁"])
        mesh_item.setData(0, Qt.UserRole, "Mesh")
        
        p_light_item = QTreeWidgetItem(player_item, ["  Light", "👁"])
        p_light_item.setData(0, Qt.UserRole, "Light")

        # Grupo Enemies
        enemies_item = QTreeWidgetItem(self.root_item, ["  Enemies", "👁"])
        enemies_item.setData(0, Qt.UserRole, "Enemies")
        
        for i in range(1, 4):
            enemy = QTreeWidgetItem(enemies_item, [f"  Enemy_0{i}", "👁"])
            enemy.setData(0, Qt.UserRole, f"Enemy_0{i}")

        self.tree.expandAll()

    def on_selection_changed(self):
        selected_items = self.tree.selectedItems()
        if selected_items:
            item = selected_items[0]
            obj_name = item.data(0, Qt.UserRole)
            self.object_selected.emit(obj_name)

    def filter_tree(self, text):
        text = text.lower()
        
        # Função recursiva para filtrar itens da árvore
        def filter_item(item):
            match = text in item.text(0).lower()
            any_child_visible = False
            
            for i in range(item.childCount()):
                child_visible = filter_item(item.child(i))
                any_child_visible = any_child_visible or child_visible
            
            # Um item é visível se ele próprio bate com a busca OR se algum filho bate com a busca
            visible = match or any_child_visible
            item.setHidden(not visible)
            return visible

        # Aplica o filtro a partir do nó raiz
        for i in range(self.tree.topLevelItemCount()):
            filter_item(self.tree.topLevelItem(i))
