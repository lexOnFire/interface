# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QCheckBox, QComboBox, QPushButton, 
                             QScrollArea, QFrame, QGridLayout)
from PySide6.QtCore import Qt

class CollapsibleHeader(QWidget):
    """Um cabeçalho colapsável customizado com seta indicadora e botão de engrenagem/opções."""
    def __init__(self, title, checked=True, parent=None):
        super().__init__(parent)
        self.is_collapsed = False
        self.target_widget = None
        self.setStyleSheet("""
            QWidget#HeaderContainer {
                background-color: #222222;
                border-top: 1px solid #2d2d2d;
                border-bottom: 1px solid #2d2d2d;
            }
        """)
        self.setObjectName("HeaderContainer")
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 4, 6, 4)
        
        # Checkbox ou ícone de expansão (seta ▼ / ▶)
        self.arrow_lbl = QLabel("▼")
        self.arrow_lbl.setStyleSheet("color: #8c8c8c; font-size: 10px; font-weight: bold;")
        layout.addWidget(self.arrow_lbl)
        
        # Nome do Componente
        self.title_lbl = QLabel(title)
        self.title_lbl.setStyleSheet("font-weight: bold; color: #d0d0d0; font-size: 11px;")
        layout.addWidget(self.title_lbl)
        
        layout.addStretch()
        
        # Botão de Opções (engrenagem ou menu)
        self.opt_lbl = QLabel("⋮")
        self.opt_lbl.setStyleSheet("color: #8c8c8c; font-weight: bold; font-size: 12px;")
        layout.addWidget(self.opt_lbl)

    def set_target(self, widget):
        self.target_widget = widget

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle_collapse()

    def toggle_collapse(self):
        if not self.target_widget:
            return
        
        self.is_collapsed = not self.is_collapsed
        if self.is_collapsed:
            self.arrow_lbl.setText("▶")
            self.target_widget.hide()
        else:
            self.arrow_lbl.setText("▼")
            self.target_widget.show()


class InspectorWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_object = "Player"
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header do Inspetor
        header = QWidget()
        header.setObjectName("PanelHeader")
        header.setStyleSheet("background-color: #222222; border-bottom: 1px solid #2b2b2b;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(8, 4, 8, 4)
        
        title = QLabel("Inspector")
        title.setStyleSheet("font-weight: bold; color: #aaaaaa; font-size: 11px;")
        header_buttons = QLabel("⚙ ×")
        header_buttons.setStyleSheet("color: #666666;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(header_buttons)
        layout.addWidget(header)

        # Scroll Area para os componentes
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setContentsMargins(8, 8, 8, 8)
        self.scroll_layout.setSpacing(10)
        self.scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self.scroll.setWidget(self.scroll_content)
        layout.addWidget(self.scroll)

        # Inicialmente carregar o Player
        self.load_object_properties("Player")

    def clear_layout(self):
        # Remove todos os widgets do scroll layout
        while self.scroll_layout.count():
            item = self.scroll_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def create_vector3_row(self, label_text, x_val, y_val, z_val):
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(4)

        lbl = QLabel(label_text)
        lbl.setStyleSheet("color: #8c8c8c;")
        lbl.setFixedWidth(55)
        row_layout.addWidget(lbl)

        # Campo X
        x_lbl = QLabel("X")
        x_lbl.setStyleSheet("color: #666666; font-size: 9px;")
        x_input = QLineEdit(f"{x_val:.2f}")
        x_input.setFixedWidth(45)
        x_input.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        # Campo Y
        y_lbl = QLabel("Y")
        y_lbl.setStyleSheet("color: #666666; font-size: 9px;")
        y_input = QLineEdit(f"{y_val:.2f}")
        y_input.setFixedWidth(45)
        y_input.setAlignment(Qt.AlignmentFlag.AlignRight)

        # Campo Z
        z_lbl = QLabel("Z")
        z_lbl.setStyleSheet("color: #666666; font-size: 9px;")
        z_input = QLineEdit(f"{z_val:.2f}")
        z_input.setFixedWidth(45)
        z_input.setAlignment(Qt.AlignmentFlag.AlignRight)

        row_layout.addWidget(x_lbl)
        row_layout.addWidget(x_input)
        row_layout.addWidget(y_lbl)
        row_layout.addWidget(y_input)
        row_layout.addWidget(z_lbl)
        row_layout.addWidget(z_input)
        row_layout.addStretch()

        return row

    def load_object_properties(self, obj_name):
        self.current_object = obj_name
        self.clear_layout()

        if not obj_name:
            no_sel = QLabel("Selecione um objeto na Hierarquia.")
            no_sel.setStyleSheet("color: #8c8c8c; font-style: italic;")
            self.scroll_layout.addWidget(no_sel)
            return

        # 1. Cabeçalho do Objeto (Checkbox de ativação, Nome, Estático)
        header_widget = QWidget()
        header_grid = QGridLayout(header_widget)
        header_grid.setContentsMargins(0, 0, 0, 4)
        header_grid.setSpacing(6)

        active_check = QCheckBox()
        active_check.setChecked(True)
        header_grid.addWidget(active_check, 0, 0)

        name_input = QLineEdit(obj_name)
        name_input.setStyleSheet("font-weight: bold; font-size: 11px;")
        header_grid.addWidget(name_input, 0, 1)

        static_check = QCheckBox("Estático")
        static_check.setChecked(obj_name in ["Environment", "Terrain", "Skybox"])
        static_check.setStyleSheet("color: #8c8c8c;")
        header_grid.addWidget(static_check, 0, 2)

        # Dropdowns Tag e Layer
        tag_lbl = QLabel("Tag")
        tag_lbl.setStyleSheet("color: #8c8c8c;")
        tag_combo = QComboBox()
        tag_combo.addItems(["Untagged", "MainCamera", "Player", "Enemy", "Light"])
        if obj_name == "Player":
            tag_combo.setCurrentText("Player")
        elif "Enemy" in obj_name:
            tag_combo.setCurrentText("Enemy")
        elif "Light" in obj_name:
            tag_combo.setCurrentText("Light")
        else:
            tag_combo.setCurrentText("Untagged")

        layer_lbl = QLabel("Layer")
        layer_lbl.setStyleSheet("color: #8c8c8c;")
        layer_combo = QComboBox()
        layer_combo.addItems(["Default", "UI", "Ignore Raycast", "Water", "TransparentFX"])
        layer_combo.setCurrentText("Default")

        header_grid.addWidget(tag_lbl, 1, 0)
        header_grid.addWidget(tag_combo, 1, 1)
        header_grid.addWidget(layer_lbl, 1, 2)
        header_grid.addWidget(layer_combo, 1, 3)

        self.scroll_layout.addWidget(header_widget)

        # Linha divisória
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #2b2b2b; height: 1px; border: none;")
        self.scroll_layout.addWidget(line)

        # Carregar componentes dependendo do objeto
        if obj_name == "Player" or "Enemy" in obj_name:
            self.setup_physics_actor(obj_name)
        elif obj_name == "DirectionalLight" or obj_name == "Light":
            self.setup_light_source(obj_name)
        elif obj_name == "Skybox" or obj_name == "Terrain":
            self.setup_environment_asset(obj_name)
        else:
            self.setup_default_transform(obj_name)

        # Botão Adicionar Componente
        self.scroll_layout.addSpacing(15)
        add_comp_btn = QPushButton("Adicionar Componente")
        add_comp_btn.setObjectName("ActionButton")
        self.scroll_layout.addWidget(add_comp_btn)

    def setup_physics_actor(self, name):
        # --- COMPONENTE: TRANSFORM ---
        t_header = CollapsibleHeader("Transform")
        self.scroll_layout.addWidget(t_header)

        t_body = QWidget()
        t_layout = QVBoxLayout(t_body)
        t_layout.setContentsMargins(0, 4, 0, 4)
        t_layout.setSpacing(6)
        
        is_player = (name == "Player")
        px = 0.0 if is_player else (5.0 if "02" in name else (-5.0 if "01" in name else 2.5))
        py = 1.0 if is_player else 1.0
        pz = 0.0 if is_player else 12.0
        
        t_layout.addWidget(self.create_vector3_row("Posição", px, py, pz))
        t_layout.addWidget(self.create_vector3_row("Rotação", 0.0, 90.0 if is_player else 180.0, 0.0))
        t_layout.addWidget(self.create_vector3_row("Escala", 1.0, 1.0, 1.0))
        
        self.scroll_layout.addWidget(t_body)
        t_header.set_target(t_body)

        # --- COMPONENTE: MESH RENDERER ---
        m_header = CollapsibleHeader("Mesh Renderer")
        self.scroll_layout.addWidget(m_header)

        m_body = QWidget()
        m_layout = QGridLayout(m_body)
        m_layout.setContentsMargins(0, 4, 0, 4)
        m_layout.setSpacing(6)

        mesh_lbl = QLabel("Mesh")
        mesh_lbl.setStyleSheet("color: #8c8c8c;")
        mesh_input = QLineEdit("Character.fbx" if is_player else "Enemy.fbx")
        mesh_input.setReadOnly(True)
        m_layout.addWidget(mesh_lbl, 0, 0)
        m_layout.addWidget(mesh_input, 0, 1)

        mat_lbl = QLabel("Material")
        mat_lbl.setStyleSheet("color: #8c8c8c;")
        mat_combo = QComboBox()
        mat_combo.addItems(["Default_Material", "Brick_Material", "Grass_Material"])
        m_layout.addWidget(mat_lbl, 1, 0)
        m_layout.addWidget(mat_combo, 1, 1)

        self.scroll_layout.addWidget(m_body)
        m_header.set_target(m_body)

        # --- COMPONENTE: BOX COLLIDER ---
        c_header = CollapsibleHeader("Box Collider")
        self.scroll_layout.addWidget(c_header)

        c_body = QWidget()
        c_layout = QVBoxLayout(c_body)
        c_layout.setContentsMargins(0, 4, 0, 4)
        c_layout.setSpacing(6)

        edit_col_btn = QPushButton("⚙ Editar Collider")
        edit_col_btn.setCheckable(True)
        edit_col_btn.setStyleSheet("""
            QPushButton {
                background-color: #2b2b2b;
                border: 1px solid #3c3c3c;
                font-size: 10px;
                padding: 3px;
            }
            QPushButton:checked {
                background-color: #007acc;
                border-color: #00cbff;
            }
        """)
        c_layout.addWidget(edit_col_btn)
        
        c_layout.addWidget(self.create_vector3_row("Centro", 0.0, 0.9, 0.0))
        c_layout.addWidget(self.create_vector3_row("Tamanho", 0.8, 1.8, 0.6))

        self.scroll_layout.addWidget(c_body)
        c_header.set_target(c_body)

        # --- COMPONENTE: SCRIPT ---
        s_header = CollapsibleHeader(f"{name} (Script)")
        self.scroll_layout.addWidget(s_header)

        s_body = QWidget()
        s_layout = QGridLayout(s_body)
        s_layout.setContentsMargins(0, 4, 0, 4)
        s_layout.setSpacing(6)

        script_lbl = QLabel("Script")
        script_lbl.setStyleSheet("color: #8c8c8c;")
        script_input = QLineEdit("player.py" if is_player else "enemy.py")
        script_input.setReadOnly(True)
        s_layout.addWidget(script_lbl, 0, 0)
        s_layout.addWidget(script_input, 0, 1)

        val1_lbl = QLabel("Velocidade" if is_player else "Velocidade")
        val1_lbl.setStyleSheet("color: #8c8c8c;")
        val1_input = QLineEdit("5.00" if is_player else "3.00")
        s_layout.addWidget(val1_lbl, 1, 0)
        s_layout.addWidget(val1_input, 1, 1)

        if is_player:
            val2_lbl = QLabel("Pulo")
            val2_lbl.setStyleSheet("color: #8c8c8c;")
            val2_input = QLineEdit("10.00")
            s_layout.addWidget(val2_lbl, 2, 0)
            s_layout.addWidget(val2_input, 2, 1)

        self.scroll_layout.addWidget(s_body)
        s_header.set_target(s_body)

    def setup_light_source(self, name):
        # Transform
        t_header = CollapsibleHeader("Transform")
        self.scroll_layout.addWidget(t_header)
        t_body = QWidget()
        t_layout = QVBoxLayout(t_body)
        t_layout.setContentsMargins(0, 4, 0, 4)
        t_layout.setSpacing(6)
        t_layout.addWidget(self.create_vector3_row("Posição", 0.0, 20.0, 0.0))
        t_layout.addWidget(self.create_vector3_row("Rotação", 50.0, -30.0, 0.0))
        t_layout.addWidget(self.create_vector3_row("Escala", 1.0, 1.0, 1.0))
        self.scroll_layout.addWidget(t_body)
        t_header.set_target(t_body)

        # Light Component
        l_header = CollapsibleHeader("Light")
        self.scroll_layout.addWidget(l_header)

        l_body = QWidget()
        l_layout = QGridLayout(l_body)
        l_layout.setContentsMargins(0, 4, 0, 4)
        l_layout.setSpacing(6)

        type_lbl = QLabel("Tipo")
        type_lbl.setStyleSheet("color: #8c8c8c;")
        type_combo = QComboBox()
        type_combo.addItems(["Directional", "Point", "Spot", "Area"])
        type_combo.setCurrentText("Directional")
        l_layout.addWidget(type_lbl, 0, 0)
        l_layout.addWidget(type_combo, 0, 1)

        color_lbl = QLabel("Cor")
        color_lbl.setStyleSheet("color: #8c8c8c;")
        color_combo = QComboBox()
        color_combo.addItems(["Amarelo Suave (Sol)", "Branco Puro", "Azul Noturno"])
        l_layout.addWidget(color_lbl, 1, 0)
        l_layout.addWidget(color_combo, 1, 1)

        int_lbl = QLabel("Intensidade")
        int_lbl.setStyleSheet("color: #8c8c8c;")
        int_input = QLineEdit("1.50")
        l_layout.addWidget(int_lbl, 2, 0)
        l_layout.addWidget(int_input, 2, 1)

        shadow_lbl = QLabel("Sombras")
        shadow_lbl.setStyleSheet("color: #8c8c8c;")
        shadow_combo = QComboBox()
        shadow_combo.addItems(["Soft Shadows", "Hard Shadows", "No Shadows"])
        l_layout.addWidget(shadow_lbl, 3, 0)
        l_layout.addWidget(shadow_combo, 3, 1)

        self.scroll_layout.addWidget(l_body)
        l_header.set_target(l_body)

    def setup_environment_asset(self, name):
        # Transform
        t_header = CollapsibleHeader("Transform")
        self.scroll_layout.addWidget(t_header)
        t_body = QWidget()
        t_layout = QVBoxLayout(t_body)
        t_layout.setContentsMargins(0, 4, 0, 4)
        t_layout.setSpacing(6)
        t_layout.addWidget(self.create_vector3_row("Posição", 0.0, 0.0, 0.0))
        t_layout.addWidget(self.create_vector3_row("Rotação", 0.0, 0.0, 0.0))
        t_layout.addWidget(self.create_vector3_row("Escala", 1.0, 1.0, 1.0))
        self.scroll_layout.addWidget(t_body)
        t_header.set_target(t_body)

        # Env Settings Component
        e_header = CollapsibleHeader(f"{name} Settings")
        self.scroll_layout.addWidget(e_header)

        e_body = QWidget()
        e_layout = QGridLayout(e_body)
        e_layout.setContentsMargins(0, 4, 0, 4)
        e_layout.setSpacing(6)

        if name == "Skybox":
            sky_lbl = QLabel("Textura Skybox")
            sky_lbl.setStyleSheet("color: #8c8c8c;")
            sky_input = QLineEdit("sky_sunny.hdr")
            sky_input.setReadOnly(True)
            e_layout.addWidget(sky_lbl, 0, 0)
            e_layout.addWidget(sky_input, 0, 1)
        else: # Terrain
            ter_lbl = QLabel("Resolução")
            ter_lbl.setStyleSheet("color: #8c8c8c;")
            ter_input = QLineEdit("2048 x 2048")
            ter_input.setReadOnly(True)
            
            mat_lbl = QLabel("Textura Solo")
            mat_lbl.setStyleSheet("color: #8c8c8c;")
            mat_combo = QComboBox()
            mat_combo.addItems(["grass.png", "dirt.png"])
            
            e_layout.addWidget(ter_lbl, 0, 0)
            e_layout.addWidget(ter_input, 0, 1)
            e_layout.addWidget(mat_lbl, 1, 0)
            e_layout.addWidget(mat_combo, 1, 1)

        self.scroll_layout.addWidget(e_body)
        e_header.set_target(e_body)

    def setup_default_transform(self, name):
        t_header = CollapsibleHeader("Transform")
        self.scroll_layout.addWidget(t_header)
        t_body = QWidget()
        t_layout = QVBoxLayout(t_body)
        t_layout.setContentsMargins(0, 4, 0, 4)
        t_layout.setSpacing(6)
        t_layout.addWidget(self.create_vector3_row("Posição", 0.0, 0.0, 0.0))
        t_layout.addWidget(self.create_vector3_row("Rotação", 0.0, 0.0, 0.0))
        t_layout.addWidget(self.create_vector3_row("Escala", 1.0, 1.0, 1.0))
        self.scroll_layout.addWidget(t_body)
        t_header.set_target(t_body)
