# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QComboBox, QToolButton, QFrame, QStackedWidget)
from PySide6.QtCore import Qt, QPoint, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QImage, QPen, QBrush, QPolygonF, QFont
import os
import math

class ViewportWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_object = "Player"
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 1. Barra de Abas do Viewport (Viewport / Cena)
        tabs_header = QWidget()
        tabs_header.setObjectName("PanelHeader")
        tabs_header.setStyleSheet("background-color: #222222; border-bottom: 1px solid #2b2b2b;")
        tabs_layout = QHBoxLayout(tabs_header)
        tabs_layout.setContentsMargins(4, 2, 4, 0)
        tabs_layout.setSpacing(5)

        self.tab_viewport = QToolButton()
        self.tab_viewport.setText("• Viewport")
        self.tab_viewport.setCheckable(True)
        self.tab_viewport.setChecked(True)
        self.tab_viewport.setStyleSheet("""
            QToolButton {
                color: #ffffff;
                background-color: #1c1c1c;
                border-top-left-radius: 3px;
                border-top-right-radius: 3px;
                border: 1px solid #2b2b2b;
                border-bottom: 1px solid #1c1c1c;
                padding: 4px 10px;
                font-weight: bold;
            }
        """)

        self.tab_cena = QToolButton()
        self.tab_cena.setText("Cena")
        self.tab_cena.setCheckable(True)
        self.tab_cena.setStyleSheet("""
            QToolButton {
                color: #8c8c8c;
                background-color: transparent;
                border: 1px solid transparent;
                padding: 4px 10px;
            }
            QToolButton:hover {
                color: #ffffff;
            }
        """)

        tabs_layout.addWidget(self.tab_viewport)
        tabs_layout.addWidget(self.tab_cena)
        tabs_layout.addStretch()
        layout.addWidget(tabs_header)

        # 2. Barra de Ferramentas Interna (Perspectiva, Mover, Rotacionar, Escala, etc.)
        toolbar = QWidget()
        toolbar.setStyleSheet("background-color: #1c1c1c; border-bottom: 1px solid #252525;")
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(8, 4, 8, 4)
        toolbar_layout.setSpacing(6)

        # Dropdown de Perspectiva
        persp_combo = QComboBox()
        persp_combo.addItems(["Perspectiva", "Ortográfica", "Topo", "Frente", "Lado"])
        persp_combo.setStyleSheet("""
            QComboBox {
                background-color: #2b2b2b;
                border: 1px solid #3c3c3c;
                padding: 2px 15px 2px 6px;
                font-size: 10px;
            }
        """)
        toolbar_layout.addWidget(persp_combo)

        # Separador
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.VLine)
        sep1.setStyleSheet("background-color: #2b2b2b; width: 1px;")
        toolbar_layout.addWidget(sep1)

        # Botões de Transformação (Mover, Rotacionar, Escalar)
        self.btn_translate = QToolButton()
        self.btn_translate.setText("✛") # Mover / Translate
        self.btn_translate.setToolTip("Mover (W)")
        self.btn_translate.setCheckable(True)
        self.btn_translate.setChecked(True)
        
        self.btn_rotate = QToolButton()
        self.btn_rotate.setText("↻") # Rotacionar
        self.btn_rotate.setToolTip("Rotacionar (E)")
        self.btn_rotate.setCheckable(True)
        
        self.btn_scale = QToolButton()
        self.btn_scale.setText("⤌⤍") # Escalar
        self.btn_scale.setToolTip("Escalar (R)")
        self.btn_scale.setCheckable(True)

        toolbar_layout.addWidget(self.btn_translate)
        toolbar_layout.addWidget(self.btn_rotate)
        toolbar_layout.addWidget(self.btn_scale)

        toolbar_layout.addStretch()

        # Configurações de Snapping e Grid
        snap_lbl = QLabel("Local")
        snap_lbl.setStyleSheet("color: #8c8c8c; font-size: 10px;")
        toolbar_layout.addWidget(snap_lbl)

        grid_combo = QComboBox()
        grid_combo.addItems(["10°", "5°", "45°", "90°"])
        grid_combo.setStyleSheet("""
            QComboBox {
                background-color: #2b2b2b;
                border: 1px solid #3c3c3c;
                padding: 1px 10px 1px 4px;
                font-size: 9px;
            }
        """)
        toolbar_layout.addWidget(grid_combo)

        # Ícones adicionais de view
        for sym in ["🎛", "👁", "📷", "⚙"]:
            btn = QToolButton()
            btn.setText(sym)
            btn.setStyleSheet("QToolButton { border: none; background: transparent; color: #8c8c8c; } QToolButton:hover { color: white; }")
            toolbar_layout.addWidget(btn)

        layout.addWidget(toolbar)

        # 3. Canvas 3D Interativo
        self.canvas = ViewportCanvas(self)
        layout.addWidget(self.canvas, 1)

    def set_selected_object(self, obj_name):
        self.selected_object = obj_name
        self.canvas.update()


class ViewportCanvas(QWidget):
    def __init__(self, owner, parent=None):
        super().__init__(parent)
        self.owner = owner
        self.bg_image = None
        self.load_background()
        
        # Estado da Câmera (Orbit)
        self.camera_yaw = 0.0   # Ângulo horizontal
        self.camera_pitch = 0.4 # Ângulo vertical
        
        # Posição do Gizmo de Translação no espaço 2D
        self.gizmo_pos = QPointF(240.0, 190.0)
        self.gizmo_screen_pos = QPointF(240.0, 190.0)
        
        # Estados de Interação
        self.hover_axis = None   # 'X' (vermelho), 'Y' (verde), 'Z' (azul)
        self.active_axis = None
        self.is_dragging_gizmo = False
        self.is_orbiting = False
        self.last_mouse_pos = QPoint()

        # Habilitar rastreamento do mouse para hover
        self.setMouseTracking(True)

    def load_background(self):
        path = os.path.join("assets", "viewport_bg.png")
        if os.path.exists(path):
            self.bg_image = QImage(path)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()

        # 1. Desenhar a imagem de fundo mockada (com leve deslocamento baseado no Orbit da câmera)
        if self.bg_image:
            # Simular rotação 3D deslocando a imagem levemente em 2.5D
            offset_x = int(-self.camera_yaw * 120)
            offset_y = int((self.camera_pitch - 0.4) * 120)
            
            # Cortar e esticar para preencher
            source_rect = QRectF(40 + offset_x, 40 + offset_y, self.bg_image.width() - 80, self.bg_image.height() - 80)
            painter.drawImage(QRectF(0, 0, w, h), self.bg_image, source_rect)
        else:
            # Fundo sólido cinza escuro se não houver imagem
            painter.fillRect(0, 0, w, h, QColor("#1c1e20"))
            painter.setPen(QColor("#2d3033"))
            for i in range(0, w, 20):
                painter.drawLine(i, 0, i, h)
            for i in range(0, h, 20):
                painter.drawLine(0, i, w, i)

        # Ajustar posição do gizmo na tela com base no orbit da câmera (parallax)
        offset_x = -self.camera_yaw * 150
        offset_y = (self.camera_pitch - 0.4) * 150
        self.gizmo_screen_pos = QPointF(self.gizmo_pos.x() + offset_x, self.gizmo_pos.y() + offset_y)

        # 2. Desenhar Gizmos Vetoriais na cena dependendo do objeto selecionado
        if self.owner.selected_object:
            self.draw_scene_gizmos(painter)

        # 3. Desenhar a bússola de coordenadas 3D no canto superior direito
        self.draw_coordinate_compass(painter, w, h)

        # 4. Desenhar bordas de seleção gerais
        painter.setPen(QColor("#252525"))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(0, 0, w-1, h-1)

    def draw_scene_gizmos(self, painter):
        obj = self.owner.selected_object
        cx = self.gizmo_screen_pos.x()
        cy = self.gizmo_screen_pos.y()

        # Gizmo de luz direcional (sol + linhas paralelas)
        if obj == "DirectionalLight":
            # Ícone do Sol
            painter.setBrush(QBrush(QColor(255, 235, 120, 180)))
            painter.setPen(QPen(QColor(255, 200, 50), 1.5))
            painter.drawEllipse(QPointF(cx - 30, cy - 80), 8, 8)
            # Raios do sol
            for angle in range(0, 360, 45):
                rad = math.radians(angle)
                lx1 = cx - 30 + 11 * math.cos(rad)
                ly1 = cy - 80 + 11 * math.sin(rad)
                lx2 = cx - 30 + 16 * math.cos(rad)
                ly2 = cy - 80 + 16 * math.sin(rad)
                painter.drawLine(QPointF(lx1, ly1), QPointF(lx2, ly2))

            # Linhas de direção da luz direcional
            painter.setPen(QPen(QColor(255, 235, 120, 60), 1, Qt.PenStyle.DashLine))
            painter.drawLine(cx - 30, cy - 80, cx + 50, cy + 20)
            painter.drawLine(cx - 50, cy - 70, cx + 30, cy + 30)

        # Gizmo de Câmera virtual
        elif obj == "Camera":
            # Desenhar ícone da Câmera
            painter.setPen(QPen(QColor(255, 255, 255, 220), 1.2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            
            # Caixa da câmera
            painter.drawRect(QRectF(cx - 15, cy - 10, 30, 20))
            # Lente (trapézio)
            poly = QPolygonF([
                QPointF(cx + 15, cy - 5), QPointF(cx + 25, cy - 8),
                QPointF(cx + 25, cy + 8), QPointF(cx + 15, cy + 5)
            ])
            painter.setBrush(QBrush(QColor(255, 255, 255, 30)))
            painter.drawPolygon(poly)
            
            # Cone de visão (Frustum)
            painter.setPen(QPen(QColor(255, 255, 255, 60), 1, Qt.PenStyle.DotLine))
            painter.drawLine(cx + 25, cy, cx + 120, cy - 40)
            painter.drawLine(cx + 25, cy, cx + 120, cy + 40)
            painter.drawLine(cx + 120, cy - 40, cx + 120, cy + 40)

        # Se for o Player, desenhar o cilindro/gizmo de seleção verde
        elif obj == "Player":
            # Caixa ou círculo de seleção ao redor do robô no centro
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor("#00ff66"), 1.2, Qt.PenStyle.SolidLine))
            
            # Elipse de base
            painter.drawEllipse(QPointF(cx, cy + 50), 20, 6)
            # Elipse de topo
            painter.drawEllipse(QPointF(cx, cy - 40), 20, 6)
            # Laterais da cápsula de colisão
            painter.drawLine(cx - 20, cy - 40, cx - 20, cy + 50)
            painter.drawLine(cx + 20, cy - 40, cx + 20, cy + 50)

            # Desenhar o wireframe da câmera focado nele
            painter.setPen(QPen(QColor(255, 255, 255, 140), 1.0))
            painter.drawRect(QRectF(cx - 110, cy - 65, 22, 14))
            poly = QPolygonF([QPointF(cx - 88, cy - 61), QPointF(cx - 80, cy - 64), QPointF(cx - 80, cy - 54), QPointF(cx - 88, cy - 57)])
            painter.drawPolygon(poly)
            
            # Linhas do foco da câmera para o player
            painter.setPen(QPen(QColor(255, 255, 255, 50), 1.0, Qt.PenStyle.DashLine))
            painter.drawLine(cx - 80, cy - 59, cx - 8, cy - 10)
            painter.drawLine(cx - 80, cy - 59, cx - 8, cy + 20)

        # Desenhar o GIZMO DE TRANSLACAO 3D (Seletor de eixos)
        # O gizmo é desenhado por cima de tudo para estar sempre visível
        axis_len = 50.0
        
        # Cores dos eixos
        color_x = QColor("#ff4d4f") if self.hover_axis != 'X' else QColor("#ff7875")
        color_y = QColor("#52c41a") if self.hover_axis != 'Y' else QColor("#73d13d")
        color_z = QColor("#1890ff") if self.hover_axis != 'Z' else QColor("#40a9ff")
        
        # Eixo Y (Verde - Cima)
        pen_y = QPen(color_y, 2.5 if self.hover_axis == 'Y' else 1.8)
        painter.setPen(pen_y)
        painter.drawLine(cx, cy, cx, cy - axis_len)
        self.draw_arrow_head(painter, cx, cy - axis_len, 0, color_y)

        # Eixo X (Vermelho - Direita)
        pen_x = QPen(color_x, 2.5 if self.hover_axis == 'X' else 1.8)
        painter.setPen(pen_x)
        painter.drawLine(cx, cy, cx + axis_len, cy)
        self.draw_arrow_head(painter, cx + axis_len, cy, 90, color_x)

        # Eixo Z (Azul - Profundidade / Diagonal)
        pen_z = QPen(color_z, 2.5 if self.hover_axis == 'Z' else 1.8)
        painter.setPen(pen_z)
        painter.drawLine(cx, cy, cx - axis_len*0.6, cy + axis_len*0.6)
        self.draw_arrow_head(painter, cx - axis_len*0.6, cy + axis_len*0.6, 225, color_z)

        # Ponto Central do Gizmo
        painter.setBrush(QBrush(QColor("#ffffff")))
        painter.setPen(QPen(QColor("#000000"), 1))
        painter.drawEllipse(QPointF(cx, cy), 4, 4)

    def draw_arrow_head(self, painter, x, y, angle_deg, color):
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        
        rad = math.radians(angle_deg)
        size = 6.0
        
        # Definir triângulo da ponta da seta rotacionado
        p1 = QPointF(x + size * math.sin(rad), y - size * math.cos(rad))
        p2 = QPointF(x - size * math.sin(rad + 0.5), y + size * math.cos(rad + 0.5))
        p3 = QPointF(x - size * math.sin(rad - 0.5), y + size * math.cos(rad - 0.5))
        
        poly = QPolygonF([p1, p2, p3])
        painter.drawPolygon(poly)

    def draw_coordinate_compass(self, painter, w, h):
        # Bússola 3D no canto superior direito para representar orientação espacial
        ox = w - 40
        oy = 40
        
        painter.setBrush(QBrush(QColor(30, 30, 30, 120)))
        painter.setPen(QPen(QColor(60, 60, 60, 150), 1))
        painter.drawEllipse(QPointF(ox, oy), 22, 22)
        
        yaw = self.camera_yaw
        pitch = self.camera_pitch
        
        # Calcular projeção dos 3 eixos (X, Y, Z) na bússola
        # Eixo X (1,0,0)
        xx = ox + 18 * math.cos(yaw)
        xy = oy - 18 * math.sin(yaw) * math.sin(pitch)
        
        # Eixo Y (0,1,0) - vertical
        yx = ox
        yy = oy - 18 * math.cos(pitch)
        
        # Eixo Z (0,0,1)
        zx = ox + 18 * math.sin(yaw)
        zy = oy + 18 * math.cos(yaw) * math.sin(pitch)

        # Desenhar eixos com rótulos
        font = QFont("Segoe UI", 8, QFont.Weight.Bold)
        painter.setFont(font)

        # Eixo X
        painter.setPen(QPen(QColor("#ff4d4f"), 1.5))
        painter.drawLine(ox, oy, xx, xy)
        painter.setPen(QColor("#ff4d4f"))
        painter.drawText(QRectF(xx-5, xy-5, 10, 10), Qt.AlignmentFlag.AlignCenter, "X")

        # Eixo Z
        painter.setPen(QPen(QColor("#1890ff"), 1.5))
        painter.drawLine(ox, oy, zx, zy)
        painter.setPen(QColor("#1890ff"))
        painter.drawText(QRectF(zx-5, zy-5, 10, 10), Qt.AlignmentFlag.AlignCenter, "Z")

        # Eixo Y
        painter.setPen(QPen(QColor("#52c41a"), 1.5))
        painter.drawLine(ox, oy, yx, yy)
        painter.setPen(QColor("#52c41a"))
        painter.drawText(QRectF(yx-5, yy-7, 10, 10), Qt.AlignmentFlag.AlignCenter, "Y")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # 1. Verificar clique no Gizmo
            if self.hover_axis:
                self.is_dragging_gizmo = True
                self.active_axis = self.hover_axis
                self.last_mouse_pos = event.pos()
            else:
                # 2. Iniciar órbita de câmera (se não clicou no gizmo)
                self.is_orbiting = True
                self.last_mouse_pos = event.pos()
        elif event.button() == Qt.MouseButton.RightButton:
            # Botão direito sempre orbita
            self.is_orbiting = True
            self.last_mouse_pos = event.pos()

    def mouseMoveEvent(self, event):
        pos = event.pos()
        cx = self.gizmo_screen_pos.x()
        cy = self.gizmo_screen_pos.y()
        axis_len = 50.0

        # Se estiver arrastando o gizmo, mover a posição do gizmo
        if self.is_dragging_gizmo and self.active_axis:
            delta = pos - self.last_mouse_pos
            self.last_mouse_pos = pos
            
            if self.active_axis == 'X':
                self.gizmo_pos.setX(self.gizmo_pos.x() + delta.x())
            elif self.active_axis == 'Y':
                self.gizmo_pos.setY(self.gizmo_pos.y() + delta.y())
            elif self.active_axis == 'Z':
                # Mover diagonalmente no eixo Z
                self.gizmo_pos.setX(self.gizmo_pos.x() - delta.y() * 0.7)
                self.gizmo_pos.setY(self.gizmo_pos.y() + delta.y() * 0.7)
            
            self.update()
            return

        # Se estiver orbitando a câmera, rotacionar bússola e fundo
        if self.is_orbiting:
            delta = pos - self.last_mouse_pos
            self.last_mouse_pos = pos
            
            self.camera_yaw += delta.x() * 0.005
            self.camera_pitch = max(0.05, min(math.pi/2 - 0.05, self.camera_pitch + delta.y() * 0.005))
            
            self.update()
            return

        # Hover check do Gizmo (ver se o mouse está próximo das setas)
        # Distâncias em 2D para as pontas das setas
        d_x = math.hypot(pos.x() - (cx + axis_len), pos.y() - cy)
        d_y = math.hypot(pos.x() - cx, pos.y() - (cy - axis_len))
        d_z = math.hypot(pos.x() - (cx - axis_len*0.6), pos.y() - (cy + axis_len*0.6))
        d_center = math.hypot(pos.x() - cx, pos.y() - cy)

        old_hover = self.hover_axis
        if d_y < 10.0:
            self.hover_axis = 'Y'
        elif d_x < 10.0:
            self.hover_axis = 'X'
        elif d_z < 10.0:
            self.hover_axis = 'Z'
        elif d_center < 12.0:
            # Qualquer eixo próximo ao centro
            self.hover_axis = 'Y'
        else:
            self.hover_axis = None

        if old_hover != self.hover_axis:
            self.update()

    def mouseReleaseEvent(self, event):
        self.is_dragging_gizmo = False
        self.active_axis = None
        self.is_orbiting = False
