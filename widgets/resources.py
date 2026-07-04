# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QTreeWidgetItem, QTreeWidget, QHeaderView)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor

class ResourcesWidget(QWidget):
    # Sinal emitido quando um arquivo é selecionado
    file_selected = Signal(str, str) # (nome_do_arquivo, tipo_do_arquivo)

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
        
        title = QLabel("Recursos")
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

        # Tree Widget para os Arquivos
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(15)
        self.tree.header().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        # Popular a árvore de arquivos
        self.populate_tree()
        
        self.tree.itemSelectionChanged.connect(self.on_selection_changed)
        
        layout.addWidget(self.tree)

    def populate_tree(self):
        # Pasta raiz: Assets
        assets_item = QTreeWidgetItem(self.tree, ["📁 Assets"])
        assets_item.setData(0, Qt.UserRole, ("Assets", "directory"))
        assets_item.setForeground(0, QColor("#e2e2e2"))
        
        # Animations
        anim_item = QTreeWidgetItem(assets_item, ["📁 Animations"])
        anim_item.setData(0, Qt.UserRole, ("Animations", "directory"))
        
        # Materials
        mat_item = QTreeWidgetItem(assets_item, ["📁 Materials"])
        mat_item.setData(0, Qt.UserRole, ("Materials", "directory"))
        
        # Meshes
        meshes_item = QTreeWidgetItem(assets_item, ["📁 Meshes"])
        meshes_item.setData(0, Qt.UserRole, ("Meshes", "directory"))
        
        char_mesh = QTreeWidgetItem(meshes_item, ["📄 Character.fbx"])
        char_mesh.setData(0, Qt.UserRole, ("Character.fbx", "model"))
        
        cube_mesh = QTreeWidgetItem(meshes_item, ["📄 Cube.fbx"])
        cube_mesh.setData(0, Qt.UserRole, ("Cube.fbx", "model"))
        
        enemy_mesh = QTreeWidgetItem(meshes_item, ["📄 Enemy.fbx"])
        enemy_mesh.setData(0, Qt.UserRole, ("Enemy.fbx", "model"))

        # Prefabs
        prefabs_item = QTreeWidgetItem(assets_item, ["📁 Prefabs"])
        prefabs_item.setData(0, Qt.UserRole, ("Prefabs", "directory"))

        # Scenes
        scenes_item = QTreeWidgetItem(assets_item, ["📁 Scenes"])
        scenes_item.setData(0, Qt.UserRole, ("Scenes", "directory"))
        
        scene_file = QTreeWidgetItem(scenes_item, ["📄 MainScene.zs"])
        scene_file.setData(0, Qt.UserRole, ("MainScene.zs", "scene"))
        scene_file.setForeground(0, QColor("#4caf50")) # Destacar a cena principal

        # Scripts
        scripts_item = QTreeWidgetItem(assets_item, ["📁 Scripts"])
        scripts_item.setData(0, Qt.UserRole, ("Scripts", "directory"))
        
        player_script = QTreeWidgetItem(scripts_item, ["🐍 player.py"])
        player_script.setData(0, Qt.UserRole, ("player.py", "script"))
        player_script.setForeground(0, QColor("#e0b034")) # Amarelo para scripts python
        
        enemy_script = QTreeWidgetItem(scripts_item, ["🐍 enemy.py"])
        enemy_script.setData(0, Qt.UserRole, ("enemy.py", "script"))
        enemy_script.setForeground(0, QColor("#e0b034"))

        # Textures
        textures_item = QTreeWidgetItem(assets_item, ["📁 Textures"])
        textures_item.setData(0, Qt.UserRole, ("Textures", "directory"))
        
        brick_tex = QTreeWidgetItem(textures_item, ["🖼 brick_diffuse.png"])
        brick_tex.setData(0, Qt.UserRole, ("brick_diffuse.png", "texture"))
        
        grass_tex = QTreeWidgetItem(textures_item, ["🖼 grass.png"])
        grass_tex.setData(0, Qt.UserRole, ("grass.png", "texture"))

        # Audio
        audio_item = QTreeWidgetItem(assets_item, ["📁 Audio"])
        audio_item.setData(0, Qt.UserRole, ("Audio", "directory"))
        
        theme_audio = QTreeWidgetItem(audio_item, ["🎵 theme.ogg"])
        theme_audio.setData(0, Qt.UserRole, ("theme.ogg", "audio"))
        
        explosion_audio = QTreeWidgetItem(audio_item, ["🎵 explosion.wav"])
        explosion_audio.setData(0, Qt.UserRole, ("explosion.wav", "audio"))

        self.tree.expandAll()

    def on_selection_changed(self):
        selected_items = self.tree.selectedItems()
        if selected_items:
            item = selected_items[0]
            data = item.data(0, Qt.UserRole)
            if data:
                file_name, file_type = data
                self.file_selected.emit(file_name, file_type)

    def filter_tree(self, text):
        text = text.lower()
        
        def filter_item(item):
            match = text in item.text(0).lower()
            any_child_visible = False
            for i in range(item.childCount()):
                child_visible = filter_item(item.child(i))
                any_child_visible = any_child_visible or child_visible
            visible = match or any_child_visible
            item.setHidden(not visible)
            return visible

        for i in range(self.tree.topLevelItemCount()):
            filter_item(self.tree.topLevelItem(i))
