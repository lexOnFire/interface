# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QImage, QRadialGradient, QPen, QBrush
import math
import os

class AssetPreviewWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_file = "brick_diffuse.png"
        self.current_type = "texture"
        
        # Carregar imagem de textura
        self.texture_img = None
        self.load_texture()

        # Configurar UI
        self.init_ui()
        
        # Variáveis de animação
        self.anim_angle = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(30) # ~33 fps

    def load_texture(self):
        # Tentar carregar da pasta de assets
        path = os.path.join("assets", "brick_diffuse.png")
        if os.path.exists(path):
            self.texture_img = QImage(path)
        else:
            # Fallback caso não exista (criar textura procedural rápida)
            self.texture_img = QImage(128, 128, QImage.Format.Format_RGB32)
            self.texture_img.fill(QColor("#7b3f00"))
            painter = QPainter(self.texture_img)
            painter.setPen(QColor("#5a2c00"))
            for i in range(0, 128, 16):
                painter.drawLine(0, i, 128, i)
            for i in range(0, 128, 16):
                offset = 8 if (i // 16) % 2 == 0 else 0
                for j in range(offset, 128 + 8, 16):
                    painter.drawLine(j, i, j, i + 16)
            painter.end()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QWidget()
        header.setObjectName("PanelHeader")
        header.setStyleSheet("background-color: #222222; border-bottom: 1px solid #2b2b2b;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(8, 4, 8, 4)
        
        title = QLabel("Asset Preview")
        title.setStyleSheet("font-weight: bold; color: #aaaaaa; font-size: 11px;")
        header_buttons = QLabel("⚙ ×")
        header_buttons.setStyleSheet("color: #666666;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(header_buttons)
        layout.addWidget(header)

        # Conteúdo do Preview
        content = QWidget()
        content.setStyleSheet("background-color: #1c1c1c;")
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(8, 8, 8, 8)
        content_layout.setSpacing(15)

        # Canvas de visualização 3D/gráfica
        self.canvas = PreviewCanvas(self)
        content_layout.addWidget(self.canvas, 1)

        # Informações de Metadados
        self.info_panel = QWidget()
        info_layout = QVBoxLayout(self.info_panel)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(6)

        self.lbl_name = QLabel("brick_diffuse.png")
        self.lbl_name.setStyleSheet("font-weight: bold; font-size: 12px; color: #ffffff;")
        
        # Tabela de atributos mockada com estilos customizados
        self.attrs = {}
        for key in ["Tipo:", "Tamanho:", "Formato:", "Tamanho (Disco):", "Importado:", "Caminho:"]:
            row = QWidget()
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 0, 0, 0)
            
            key_lbl = QLabel(key)
            key_lbl.setStyleSheet("color: #8c8c8c; width: 80px;")
            key_lbl.setFixedWidth(90)
            
            val_lbl = QLabel("-")
            val_lbl.setStyleSheet("color: #e2e2e2;")
            val_lbl.setWordWrap(True)
            
            row_layout.addWidget(key_lbl)
            row_layout.addWidget(val_lbl)
            row_layout.addStretch()
            
            info_layout.addWidget(row)
            self.attrs[key] = val_lbl

        info_layout.insertWidget(0, self.lbl_name)
        info_layout.addStretch()
        content_layout.addWidget(self.info_panel, 1.5)

        layout.addWidget(content)

        # Atualizar metadados para o arquivo padrão
        self.update_metadata("brick_diffuse.png", "texture")

    def animate(self):
        self.anim_angle += 0.03
        if self.anim_angle > 2 * math.pi:
            self.anim_angle -= 2 * math.pi
        self.canvas.update()

    def update_metadata(self, file_name, file_type):
        self.current_file = file_name
        self.current_type = file_type
        
        self.lbl_name.setText(file_name)
        
        if file_type == "texture":
            self.attrs["Tipo:"].setText("Textura 2D")
            self.attrs["Tamanho:"].setText("1024 x 1024" if file_name == "brick_diffuse.png" else "512 x 512")
            self.attrs["Formato:"].setText("PNG")
            self.attrs["Tamanho (Disco):"].setText("1.42 MB" if file_name == "brick_diffuse.png" else "612 KB")
            self.attrs["Importado:"].setText("12/05/2024 12:30")
            self.attrs["Caminho:"].setText(f"Assets/Textures/{file_name}")
        elif file_type == "script":
            self.attrs["Tipo:"].setText("Script Python")
            self.attrs["Tamanho:"].setText("48 linhas" if file_name == "player.py" else "32 linhas")
            self.attrs["Formato:"].setText("PY")
            self.attrs["Tamanho (Disco):"].setText("2.1 KB" if file_name == "player.py" else "1.2 KB")
            self.attrs["Importado:"].setText("10/05/2024 09:15")
            self.attrs["Caminho:"].setText(f"Assets/Scripts/{file_name}")
        elif file_type == "model":
            self.attrs["Tipo:"].setText("Modelo 3D (FBX)")
            self.attrs["Tamanho:"].setText("3.420 Polígonos")
            self.attrs["Formato:"].setText("FBX")
            self.attrs["Tamanho (Disco):"].setText("14.2 MB")
            self.attrs["Importado:"].setText("14/05/2024 18:22")
            self.attrs["Caminho:"].setText(f"Assets/Meshes/{file_name}")
        elif file_type == "audio":
            self.attrs["Tipo:"].setText("Arquivo de Áudio")
            self.attrs["Tamanho:"].setText("03:14 min" if file_name == "theme.ogg" else "00:02 min")
            self.attrs["Formato:"].setText(file_name.split(".")[-1].upper())
            self.attrs["Tamanho (Disco):"].setText("4.8 MB" if file_name == "theme.ogg" else "412 KB")
            self.attrs["Importado:"].setText("08/05/2024 15:40")
            self.attrs["Caminho:"].setText(f"Assets/Audio/{file_name}")
        else:
            self.attrs["Tipo:"].setText("Recurso Genérico")
            self.attrs["Tamanho:"].setText("-")
            self.attrs["Formato:"].setText(file_name.split(".")[-1].upper() if "." in file_name else "DESCONHECIDO")
            self.attrs["Tamanho (Disco):"].setText("-")
            self.attrs["Importado:"].setText("-")
            self.attrs["Caminho:"].setText(f"Assets/{file_name}")

        self.canvas.update()


class PreviewCanvas(QWidget):
    def __init__(self, owner, parent=None):
        super().__init__(parent)
        self.owner = owner
        # Fixar tamanho para manter um preview quadrado bonito
        self.setMinimumSize(120, 120)
        self.setMaximumSize(120, 120)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()
        
        # Desenhar caixa de fundo cinza escuro
        painter.fillRect(0, 0, w, h, QColor("#121212"))
        painter.setPen(QColor("#252525"))
        painter.drawRect(0, 0, w-1, h-1)

        t = self.owner.anim_angle

        if self.owner.current_type == "texture":
            self.draw_texture_sphere(painter, w, h, t)
        elif self.owner.current_type == "script":
            self.draw_script_preview(painter, w, h, t)
        elif self.owner.current_type == "model":
            self.draw_model_mesh(painter, w, h, t)
        elif self.owner.current_type == "audio":
            self.draw_audio_wave(painter, w, h, t)
        else:
            self.draw_generic(painter, w, h)

    def draw_texture_sphere(self, painter, w, h, t):
        # Raiz da projeção da esfera
        r = 45.0
        cx = w / 2.0
        cy = h / 2.0
        
        # Se temos a textura carregada, fazemos a simulação de esfera rotacional
        if self.owner.texture_img:
            img = self.owner.texture_img
            # Para criar um efeito de rotação convicente, fatiamos o círculo e desenhamos partes da textura
            # O offset horizontal é baseado no tempo 't'
            offset_x = int((t * 20) % img.width())
            
            # Vamos desenhar fatias horizontais da esfera
            slices = 40
            for i in range(slices):
                # Calcular y local de -r a +r
                y_local = -r + (i * (2*r / slices))
                # Altura da fatia
                slice_h = max(1.0, 2*r / slices)
                # Raio da fatia horizontal usando pitágoras
                dx = math.sqrt(max(0.0, r*r - y_local*y_local))
                
                if dx <= 0:
                    continue
                
                # Mapear y_local para coordenadas da textura
                ty_norm = (y_local + r) / (2*r)
                ty = int(ty_norm * img.height())
                
                # Alvo do desenho na tela
                target_rect = QRectF(cx - dx, cy + y_local, 2*dx, slice_h)
                
                # A largura da textura visível mapeada na fatia (simula esfericidade se for menor no meio)
                # Vamos usar um fator de compressão senoidal para simular perspectiva esférica horizontal!
                # Para uma rotação cilíndrica simples:
                src_w = img.width() * 0.4
                src_x = (offset_x + (img.width() - src_w) / 2) % img.width()
                
                source_rect = QRectF(src_x, ty, src_w, max(1.0, img.height()/slices))
                
                painter.drawImage(target_rect, img, source_rect)

        # Desenhar sombreado de iluminação 3D na esfera (esfera de luz gradiente radial)
        grad = QRadialGradient(cx - r/3.0, cy - r/3.0, r * 1.3)
        grad.setColorAt(0.0, QColor(255, 255, 255, 60))  # Highlight
        grad.setColorAt(0.3, QColor(0, 0, 0, 0))
        grad.setColorAt(0.8, QColor(0, 0, 0, 180))       # Sombra de borda
        grad.setColorAt(1.0, QColor(0, 0, 0, 240))       # Borda externa escura
        
        painter.setBrush(QBrush(grad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(cx, cy), r, r)
        
        # Borda fina
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#2d2d2d"), 1))
        painter.drawEllipse(QPointF(cx, cy), r, r)

    def draw_script_preview(self, painter, w, h, t):
        # Desenhar ícone bonito do Python e linhas de código mockadas
        cx, cy = w / 2, h / 2
        
        # Símbolo Cobra Python (Cores: Azul e Amarelo)
        # Desenhamos linhas de código piscando
        painter.setPen(QPen(QColor("#454545"), 1.5))
        
        # Linhas de código mockadas
        lines_y = [25, 35, 45, 55, 65, 75, 85, 95]
        indent = [15, 15, 30, 30, 45, 15, 30, 15]
        widths = [40, 60, 35, 50, 20, 45, 55, 30]
        colors = [
            QColor("#e0b034"), # def / import
            QColor("#52a3ff"), # class
            QColor("#8c8c8c"), # coment
            QColor("#e2e2e2"), # var
            QColor("#ff527b"), # return
            QColor("#4caf50"), # string
            QColor("#e2e2e2"),
            QColor("#8c8c8c")
        ]
        
        for i, y in enumerate(lines_y):
            # Animar cursor piscando no fim
            if i == len(lines_y) - 1 and int(t * 3) % 2 == 0:
                painter.setPen(QPen(QColor("#ffffff"), 1.5))
                painter.drawLine(indent[i] + widths[i] + 4, y - 4, indent[i] + widths[i] + 4, y + 4)
            
            painter.setPen(QPen(colors[i % len(colors)], 2.5))
            painter.drawLine(indent[i], y, indent[i] + widths[i], y)

    def draw_model_mesh(self, painter, w, h, t):
        # Renderiza um cubo 3D giratório desenhado com linhas em perspectiva
        cx = w / 2.0
        cy = h / 2.0
        size = 28.0
        
        # Rotação em torno dos eixos Y e X
        rot_y = t
        rot_x = 0.5 # ângulo fixo de inclinação vertical
        
        # Vértices do cubo em 3D local
        vertices = [
            [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
            [-1, -1, 1],  [1, -1, 1],  [1, 1, 1],  [-1, 1, 1]
        ]
        
        # Arestas do cubo
        edges = [
            (0,1), (1,2), (2,3), (3,0), # base traseira
            (4,5), (5,6), (6,7), (7,4), # base frontal
            (0,4), (1,5), (2,6), (3,7)  # colunas conectando
        ]
        
        projected = []
        for v in vertices:
            # Multiplicar por tamanho
            x, y, z = v[0] * size, v[1] * size, v[2] * size
            
            # Rotacionar Y
            x_r1 = x * math.cos(rot_y) - z * math.sin(rot_y)
            z_r1 = x * math.sin(rot_y) + z * math.cos(rot_y)
            
            # Rotacionar X
            y_r2 = y * math.cos(rot_x) - z_r1 * math.sin(rot_x)
            z_r2 = y * math.sin(rot_x) + z_r1 * math.cos(rot_x)
            
            # Projeção de perspectiva simples
            distance = 120.0
            factor = distance / (distance + z_r2)
            px = cx + x_r1 * factor
            py = cy + y_r2 * factor
            
            projected.append(QPointF(px, py))
            
        # Desenhar as arestas com degradê/azul neon estilo wireframe
        painter.setPen(QPen(QColor("#007acc"), 1.2, Qt.PenStyle.SolidLine))
        
        # Desenhar faces levemente sombreadas
        # Para isso podemos desenhar as arestas primeiro
        for edge in edges:
            p1 = projected[edge[0]]
            p2 = projected[edge[1]]
            painter.drawLine(p1, p2)
            
        # Desenhar pequenos nós nos vértices
        painter.setBrush(QBrush(QColor("#00cbff")))
        painter.setPen(Qt.PenStyle.NoPen)
        for pt in projected:
            painter.drawEllipse(pt, 2, 2)

    def draw_audio_wave(self, painter, w, h, t):
        # Desenhar uma onda senoidal dinâmica que se move
        cx = w / 2.0
        cy = h / 2.0
        
        painter.setPen(QPen(QColor("#4caf50"), 1.5))
        
        points = []
        for x in range(10, w - 10, 2):
            # Onda senoidal com modulação de envelope
            norm_x = (x - 10) / (w - 20)
            envelope = math.sin(norm_x * math.pi) # Zera nas pontas
            
            # Frequências combinadas
            wave = math.sin(norm_x * 8 * math.pi - t * 4) * 15 * envelope
            wave += math.sin(norm_x * 16 * math.pi + t * 6) * 5 * envelope
            
            points.append(QPointF(x, cy + wave))
            
        for i in range(len(points) - 1):
            painter.drawLine(points[i], points[i+1])
            
        # Desenhar ícone de alto-falante estilizado
        painter.setBrush(QBrush(QColor("#8c8c8c")))
        painter.setPen(Qt.PenStyle.NoPen)

    def draw_generic(self, painter, w, h):
        cx = w / 2.0
        cy = h / 2.0
        painter.setPen(QPen(QColor("#8c8c8c"), 1))
        painter.drawText(QRectF(0, 0, w, h), Qt.AlignmentFlag.AlignCenter, "Nenhum Preview")
