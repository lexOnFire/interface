# -*- coding: utf-8 -*-
import sys
import os
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                             QVBoxLayout, QSplitter, QStatusBar, QLabel, QComboBox,
                             QToolButton, QMenuBar, QMenu)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QAction, QColor

# Importar widgets customizados
from widgets.theme import setup_app_theme
from widgets.hierarchy import HierarchyWidget
from widgets.resources import ResourcesWidget
from widgets.viewport import ViewportWidget
from widgets.console import ConsoleWidget
from widgets.profiler import ProfilerWidget
from widgets.preview import AssetPreviewWidget
from widgets.inspector import InspectorWidget

class ZennityEngineEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Zennity Engine Editor - NovoProjeto.zproj*")
        self.resize(1200, 800)
        self.object_count = 3245
        self.init_ui()

    def init_ui(self):
        # 1. Menu Bar
        self.create_menu_bar()

        # 2. Tool Bar
        self.create_tool_bar()

        # 3. Main Splitter Setup
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_splitter.setHandleWidth(4)

        # Painel Esquerdo (Hierarquia + Recursos)
        left_splitter = QSplitter(Qt.Orientation.Vertical)
        left_splitter.setHandleWidth(4)
        
        self.hierarchy_panel = HierarchyWidget()
        self.resources_panel = ResourcesWidget()
        
        left_splitter.addWidget(self.hierarchy_panel)
        left_splitter.addWidget(self.resources_panel)
        
        # Ajustar proporções iniciais do painel esquerdo (50% cada)
        left_splitter.setSizes([350, 350])

        # Painel Central (Viewport + Console + [Asset Preview + Profiler])
        center_splitter = QSplitter(Qt.Orientation.Vertical)
        center_splitter.setHandleWidth(4)

        self.viewport_panel = ViewportWidget()
        self.console_panel = ConsoleWidget()
        
        # Linha inferior do centro (Asset Preview + Profiler)
        bottom_splitter = QSplitter(Qt.Orientation.Horizontal)
        bottom_splitter.setHandleWidth(4)
        
        self.preview_panel = AssetPreviewWidget()
        self.profiler_panel = ProfilerWidget()
        
        bottom_splitter.addWidget(self.preview_panel)
        bottom_splitter.addWidget(self.profiler_panel)
        bottom_splitter.setSizes([450, 450])

        center_splitter.addWidget(self.viewport_panel)
        center_splitter.addWidget(self.console_panel)
        center_splitter.addWidget(bottom_splitter)
        
        # Ajustar proporções iniciais do painel central
        # Viewport (50%), Console (25%), Preview/Profiler (25%)
        center_splitter.setSizes([400, 200, 200])

        # Painel Direito (Inspetor)
        self.inspector_panel = InspectorWidget()

        # Adicionar painéis ao splitter principal
        main_splitter.addWidget(left_splitter)
        main_splitter.addWidget(center_splitter)
        main_splitter.addWidget(self.inspector_panel)

        # Ajustar tamanhos iniciais das três colunas principais
        # Esquerda (20%), Centro (60%), Direita (20%)
        main_splitter.setSizes([220, 760, 220])

        self.setCentralWidget(main_splitter)

        # 4. Status Bar
        self.create_status_bar()

        # 5. Conectar Sinais (Integração e Sincronização)
        self.connect_signals()

    def create_menu_bar(self):
        menu_bar = self.menuBar()

        # Arquivo
        file_menu = menu_bar.addMenu("Arquivo")
        file_menu.addAction("Novo Projeto (Ctrl+N)")
        file_menu.addAction("Abrir Projeto (Ctrl+O)")
        file_menu.addAction("Salvar (Ctrl+S)")
        file_menu.addSeparator()
        file_menu.addAction("Sair (Alt+F4)")

        # Editar
        edit_menu = menu_bar.addMenu("Editar")
        edit_menu.addAction("Desfazer (Ctrl+Z)")
        edit_menu.addAction("Refazer (Ctrl+Y)")
        edit_menu.addSeparator()
        edit_menu.addAction("Recortar (Ctrl+X)")
        edit_menu.addAction("Copiar (Ctrl+C)")
        edit_menu.addAction("Colar (Ctrl+V)")

        # Janela
        window_menu = menu_bar.addMenu("Janela")
        window_menu.addAction("Hierarquia")
        window_menu.addAction("Recursos")
        window_menu.addAction("Viewport")
        window_menu.addAction("Console")
        window_menu.addAction("Profiler")
        window_menu.addAction("Inspetor")

        # Criar
        create_menu = menu_bar.addMenu("Criar")
        create_menu.addAction("Objeto Vazio")
        create_menu.addAction("Luz Direcional")
        create_menu.addAction("Câmera")
        create_menu.addSeparator()
        create_menu.addAction("Cubo")
        create_menu.addAction("Esfera")
        create_menu.addAction("Cápsula")

        # Ferramentas
        tools_menu = menu_bar.addMenu("Ferramentas")
        tools_menu.addAction("Configurações do Editor")
        tools_menu.addAction("Estatísticas do Projeto")
        tools_menu.addAction("Terminal de Python")

        # Build + Executar
        build_menu = menu_bar.addMenu("Build + Executar")
        build_menu.addAction("Compilar Projeto")
        build_menu.addAction("Executar Cena Principal (F5)")
        build_menu.addAction("Configurar Build...")

        # Ajuda
        help_menu = menu_bar.addMenu("Ajuda")
        help_menu.addAction("Documentação Online")
        help_menu.addAction("Reportar Bug")
        help_menu.addSeparator()
        help_menu.addAction("Sobre o Zennity Engine")

    def create_tool_bar(self):
        toolbar = self.addToolBar("MainToolBar")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(16, 16))

        # Ações Rápidas (Esquerda)
        btn_open = QToolButton()
        btn_open.setText("📁")
        btn_open.setToolTip("Abrir Projeto")
        toolbar.addWidget(btn_open)

        btn_save = QToolButton()
        btn_save.setText("💾")
        btn_save.setToolTip("Salvar Tudo (Ctrl+S)")
        toolbar.addWidget(btn_save)

        btn_undo = QToolButton()
        btn_undo.setText("↩")
        btn_undo.setToolTip("Desfazer (Ctrl+Z)")
        toolbar.addWidget(btn_undo)

        btn_redo = QToolButton()
        btn_redo.setText("↪")
        btn_redo.setToolTip("Refazer (Ctrl+Y)")
        toolbar.addWidget(btn_redo)

        # Espaçador Flexível para centralizar controles de Play
        spacer_left = QWidget()
        from PySide6.QtWidgets import QSizePolicy
        spacer_left.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer_left)

        # Controles de Simulação (Centro)
        self.btn_play = QToolButton()
        self.btn_play.setText("▶")
        self.btn_play.setToolTip("Iniciar Simulação (Play)")
        self.btn_play.setCheckable(True)
        self.btn_play.clicked.connect(self.toggle_play)
        toolbar.addWidget(self.btn_play)

        self.btn_pause = QToolButton()
        self.btn_pause.setText("⏸")
        self.btn_pause.setToolTip("Pausar Simulação")
        self.btn_pause.setCheckable(True)
        toolbar.addWidget(self.btn_pause)

        self.btn_stop = QToolButton()
        self.btn_stop.setText("⏹")
        self.btn_stop.setToolTip("Parar Simulação")
        self.btn_stop.clicked.connect(self.stop_play)
        toolbar.addWidget(self.btn_stop)

        # Espaçador Flexível para empurrar configurações para a direita
        spacer_right = QWidget()
        spacer_right.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer_right)

        # Filtros de Build (Direita)
        self.debug_combo = QComboBox()
        self.debug_combo.addItems(["Debug", "Release", "Profile"])
        self.debug_combo.setStyleSheet("""
            QComboBox {
                background-color: #252525;
                border: 1px solid #353535;
                font-size: 10px;
                padding: 2px 10px;
            }
        """)
        toolbar.addWidget(self.debug_combo)

        self.platform_combo = QComboBox()
        self.platform_combo.addItems(["Windows", "Linux", "macOS", "Android", "iOS"])
        self.platform_combo.setStyleSheet("""
            QComboBox {
                background-color: #252525;
                border: 1px solid #353535;
                font-size: 10px;
                padding: 2px 10px;
            }
        """)
        toolbar.addWidget(self.platform_combo)

        # Ícones adicionais
        btn_settings = QToolButton()
        btn_settings.setText("⚙")
        btn_settings.setToolTip("Configurações do Projeto")
        toolbar.addWidget(btn_settings)

        btn_search = QToolButton()
        btn_search.setText("🔍")
        btn_search.setToolTip("Pesquisar nos Arquivos")
        toolbar.addWidget(btn_search)

        btn_help = QToolButton()
        btn_help.setText("❓")
        btn_help.setToolTip("Ajuda")
        toolbar.addWidget(btn_help)

    def create_status_bar(self):
        status = QStatusBar()
        self.setStatusBar(status)
        
        self.lbl_status_msg = QLabel("Projeto salvo.")
        self.lbl_status_msg.setStyleSheet("color: #8c8c8c; font-size: 10px;")
        status.addWidget(self.lbl_status_msg)

        # Lado direito
        self.lbl_right_stats = QLabel(f"FPS: 60  |  Memória: 512.3 MB  |  Objetos: {self.object_count:,}".replace(",", "."))
        self.lbl_right_stats.setStyleSheet("color: #8c8c8c; font-size: 10px; margin-right: 15px;")
        status.addPermanentWidget(self.lbl_right_stats)

    def connect_signals(self):
        # Seleção na Hierarquia atualiza o Inspetor e o Viewport
        self.hierarchy_panel.object_selected.connect(self.inspector_panel.load_object_properties)
        self.hierarchy_panel.object_selected.connect(self.viewport_panel.set_selected_object)

        # Seleção de Recursos atualiza o Asset Preview
        self.resources_panel.file_selected.connect(self.preview_panel.update_metadata)

        # O console envia comandos que afetam outros componentes
        self.console_panel.command_executed.connect(self.handle_console_command)

    def handle_console_command(self, cmd_type, args):
        if cmd_type == "fps" and args:
            # Alterar taxa de FPS simulado no Profiler
            fps_val = args[0]
            self.profiler_panel.set_fps_simulation(fps_val)
            self.lbl_right_stats.setText(f"FPS: {fps_val}  |  Memória: 512.3 MB  |  Objetos: {self.object_count}")
        elif cmd_type == "spawn" and args:
            # Adicionar dinamicamente na árvore de hierarquia
            obj_name = args[0].capitalize()
            # Gerar um nome único
            item_name = f"{obj_name}_{self.object_count % 100}"
            self.object_count += 1
            
            # Adicionar sob a raiz
            from PySide6.QtWidgets import QTreeWidgetItem
            root = self.hierarchy_panel.root_item
            new_item = QTreeWidgetItem(root, [f"  {item_name}", "👁"])
            new_item.setData(0, Qt.ItemDataRole.UserRole, item_name)
            new_item.setForeground(0, QColor("#e2e2e2"))
            self.hierarchy_panel.tree.expandAll()
            
            # Atualizar stats na barra de status
            self.lbl_right_stats.setText(f"FPS: 60  |  Memória: 512.3 MB  |  Objetos: {self.object_count:,}".replace(",", "."))
        elif cmd_type == "stats":
            self.console_panel.log("INFO", f"<b>Métricas Atuais do Editor:</b>")
            self.console_panel.log("INFO", f"  Total de objetos carregados: {self.object_count}")
            self.console_panel.log("INFO", f"  Caminho do Projeto: <i>C:/Projetos/NovoProjeto.zproj</i>")
            self.console_panel.log("INFO", f"  Motor Gráfico: ZenRenderer 3D v0.1.0")

    def toggle_play(self, checked):
        if checked:
            self.btn_play.setText("⏸")
            self.btn_play.setStyleSheet("QToolButton { background-color: #2e3b2e; border: 1px solid #4caf50; color: #4caf50; }")
            self.lbl_status_msg.setText("Simulação ativa. Engine rodando...")
            self.console_panel.log("INFO", "Jogo inicializado com sucesso. Modo Play ativo.")
        else:
            self.btn_play.setText("▶")
            self.btn_play.setStyleSheet("")
            self.lbl_status_msg.setText("Simulação pausada.")
            self.console_panel.log("INFO", "Jogo pausado.")

    def stop_play(self):
        self.btn_play.setChecked(False)
        self.btn_play.setText("▶")
        self.btn_play.setStyleSheet("")
        self.btn_pause.setChecked(False)
        self.lbl_status_msg.setText("Simulação parada. Projeto salvo.")
        self.console_panel.log("INFO", "Simulação finalizada. Retornando ao editor.")

def main():
    app = QApplication(sys.argv)
    
    # Aplicar fonte limpa global
    font = app.font()
    font.setFamily("Segoe UI")
    font.setPointSize(11)
    app.setFont(font)

    # Configurar estilo e tema escuro
    setup_app_theme(app)

    editor = ZennityEngineEditor()
    editor.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
