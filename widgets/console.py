# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, 
                             QTextBrowser, QLineEdit, QPushButton)
from PySide6.QtCore import Qt, Signal
import datetime

class ConsoleWidget(QWidget):
    # Sinal emitido para enviar comandos para outros painéis
    command_executed = Signal(str, list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Tab Widget
        self.tabs = QTabWidget()
        
        # Widget do Console
        console_tab = QWidget()
        console_layout = QVBoxLayout(console_tab)
        console_layout.setContentsMargins(5, 5, 5, 5)
        console_layout.setSpacing(5)

        # Log de texto (usando HTML)
        self.log_browser = QTextBrowser()
        self.log_browser.setStyleSheet("""
            QTextBrowser {
                background-color: #121212;
                border: 1px solid #252525;
                font-family: "Consolas", "Courier New", monospace;
                font-size: 11px;
                line-height: 140%;
            }
        """)
        self.log_browser.setOpenExternalLinks(True)
        console_layout.addWidget(self.log_browser)

        # Linha inferior de comandos e botão Limpar
        input_layout = QHBoxLayout()
        input_layout.setSpacing(5)

        self.cmd_input = QLineEdit()
        self.cmd_input.setPlaceholderText("Inserir comando...")
        self.cmd_input.setStyleSheet("""
            QLineEdit {
                background-color: #1a1a1a;
                border: 1px solid #2b2b2b;
                font-family: "Consolas", "Courier New", monospace;
                padding: 4px;
            }
        """)
        self.cmd_input.returnPressed.connect(self.handle_command)
        input_layout.addWidget(self.cmd_input)

        self.clear_btn = QPushButton("Limpar")
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #252525;
                border: 1px solid #353535;
                padding: 4px 12px;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #303030;
                border-color: #4caf50;
            }
        """)
        self.clear_btn.clicked.connect(self.clear_logs)
        input_layout.addWidget(self.clear_btn)

        console_layout.addLayout(input_layout)

        # Adicionar abas
        self.tabs.addTab(console_tab, "Console")
        
        # Outras abas mockadas
        output_tab = QTextBrowser()
        output_tab.setStyleSheet("background-color: #121212; border: 1px solid #252525;")
        output_tab.setHtml("<span style='color: #8c8c8c;'>Nenhum processo em execução no compilador.</span>")
        
        debug_tab = QTextBrowser()
        debug_tab.setStyleSheet("background-color: #121212; border: 1px solid #252525;")
        debug_tab.setHtml("<span style='color: #8c8c8c;'>Depurador pronto. Nenhuma sessão ativa.</span>")

        self.tabs.addTab(output_tab, "Saída")
        self.tabs.addTab(debug_tab, "Depurador")

        layout.addWidget(self.tabs)

        # Adicionar logs iniciais exatamente como na imagem
        self.add_initial_logs()

    def get_timestamp(self):
        return datetime.datetime.now().strftime("[%H:%M:%S]")

    def log(self, level, message):
        timestamp = self.get_timestamp()
        color = "#e2e2e2"
        prefix = f"<span style='color: #888888;'>{timestamp}</span> "
        
        if level == "INFO":
            color = "#4caf50"
            level_text = f"<span style='color: {color}; font-weight: bold;'>[INFO]</span>"
            msg_text = f"<span style='color: #e2e2e2;'>{message}</span>"
        elif level == "WARNING":
            color = "#ff9800"
            level_text = f"<span style='color: {color}; font-weight: bold;'>[WARNING]</span>"
            msg_text = f"<span style='color: {color};'>{message}</span>"
        elif level == "ERROR":
            color = "#f44336"
            level_text = f"<span style='color: {color}; font-weight: bold;'>[ERROR]</span>"
            msg_text = f"<span style='color: {color}; font-weight: bold;'>{message}</span>"
        elif level == "SYSTEM":
            color = "#00cbff"
            level_text = f"<span style='color: {color}; font-weight: bold;'>[SYS]</span>"
            msg_text = f"<span style='color: {color};'>{message}</span>"
        else:
            level_text = f"<span style='color: #e2e2e2;'>[{level}]</span>"
            msg_text = f"<span style='color: #e2e2e2;'>{message}</span>"

        full_line = f"{prefix} {level_text} {msg_text}"
        self.log_browser.append(full_line)

    def add_initial_logs(self):
        self.log_browser.clear()
        self.log("INFO", "Zennity Engine 0.1.0 inicializado com sucesso.")
        self.log("INFO", "Carregando cena: <span style='color: #52a3ff;'>MainScene.zs</span>")
        self.log("INFO", "Textura carregada: <span style='color: #e0b034;'>grass.png</span> (1024x1024)")
        self.log("INFO", "Shader compilado: <span style='color: #ff527b;'>basic_lit</span>")
        self.log("WARNING", "Mesh 'Enemy.fbx' não possui UVs.")
        self.log("INFO", "Cena carregada em 1.23s")
        self.log("INFO", "Iniciando jogo...")

    def clear_logs(self):
        self.log_browser.clear()
        self.log("SYSTEM", "Console limpo.")

    def handle_command(self):
        text = self.cmd_input.text().strip()
        if not text:
            return

        self.cmd_input.clear()
        self.log("SYSTEM", f"&gt; {text}")

        # Processar comandos simples
        if text.startswith("/"):
            parts = text.split(" ")
            cmd = parts[0].lower()
            args = parts[1:]

            if cmd == "/help":
                self.log("INFO", "Lista de comandos disponíveis:")
                self.log("INFO", "  <b>/help</b> - Mostra esta ajuda.")
                self.log("INFO", "  <b>/clear</b> - Limpa o console.")
                self.log("INFO", "  <b>/spawn [enemy|light|cube]</b> - Cria um objeto na cena.")
                self.log("INFO", "  <b>/fps [número]</b> - Altera a simulação de taxa de quadros.")
                self.log("INFO", "  <b>/stats</b> - Exibe estatísticas de memória e objetos.")
            elif cmd == "/clear":
                self.clear_logs()
            elif cmd == "/spawn":
                if args:
                    obj_type = args[0].lower()
                    if obj_type in ["enemy", "light", "cube"]:
                        self.log("INFO", f"Objeto '{obj_type}' instanciado com sucesso na cena.")
                        self.command_executed.emit("spawn", [obj_type])
                    else:
                        self.log("ERROR", f"Tipo de objeto desconhecido: '{obj_type}'. Use enemy, light ou cube.")
                else:
                    self.log("ERROR", "Uso: /spawn [enemy|light|cube]")
            elif cmd == "/fps":
                if args:
                    try:
                        fps_val = int(args[0])
                        self.log("INFO", f"FPS alterado para {fps_val} fps.")
                        self.command_executed.emit("fps", [fps_val])
                    except ValueError:
                        self.log("ERROR", "FPS precisa ser um número inteiro.")
                else:
                    self.log("ERROR", "Uso: /fps [número]")
            elif cmd == "/stats":
                self.command_executed.emit("stats", [])
            else:
                self.log("ERROR", f"Comando desconhecido: '{cmd}'. Digite /help para ver a lista de comandos.")
        else:
            self.log("INFO", f"Comando inserido como script de depuração: {text}")
            self.log("WARNING", "Interpretador de scripts offline.")
