# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF
import random
import math
from collections import deque

class ChartWidget(QWidget):
    def __init__(self, chart_type="line", color=QColor("#4caf50"), max_val=100, y_label="", parent=None):
        super().__init__(parent)
        self.chart_type = chart_type
        self.color = color
        self.max_val = max_val
        self.y_label = y_label
        
        # Guardar histórico de pontos
        self.history_len = 120
        if self.chart_type == "stacked":
            # 5 componentes: Update, Physics, Render, Scripts, Outros
            self.history = deque([[0.0]*5 for _ in range(self.history_len)], maxlen=self.history_len)
        else:
            self.history = deque([0.0 for _ in range(self.history_len)], maxlen=self.history_len)
            
        self.tick = 0

    def add_data(self, data):
        self.history.append(data)
        self.tick += 1
        self.update() # Força redesenho

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()
        
        # Limpar fundo do gráfico
        painter.fillRect(0, 0, w, h, QColor("#121212"))
        
        # Desenhar borda do gráfico
        painter.setPen(QColor("#252525"))
        painter.drawRect(0, 0, w-1, h-1)
        
        # Desenhar linhas de grade horizontais
        painter.setPen(QPen(QColor("#1e1e1e"), 1, Qt.PenStyle.DashLine))
        for y_step in [0.25, 0.5, 0.75]:
            y_pos = int(h * y_step)
            painter.drawLine(0, y_pos, w, y_pos)

        if not self.history:
            return

        # Desenhar dados
        if self.chart_type == "line":
            self.draw_line_chart(painter, w, h)
        elif self.chart_type == "area":
            self.draw_area_chart(painter, w, h)
        elif self.chart_type == "stacked":
            self.draw_stacked_chart(painter, w, h)

    def draw_line_chart(self, painter, w, h):
        pen = QPen(self.color, 1.5)
        painter.setPen(pen)
        
        points = []
        step = w / (self.history_len - 1)
        
        for i, val in enumerate(self.history):
            x = i * step
            # Mapear val (0 a max_val) para coordenada y (h a 0)
            norm_val = min(val / self.max_val, 1.0)
            y = h - (norm_val * (h - 10)) - 5
            points.append(QPointF(x, y))
            
        for i in range(len(points) - 1):
            painter.drawLine(points[i], points[i+1])

    def draw_area_chart(self, painter, w, h):
        points = []
        step = w / (self.history_len - 1)
        
        for i, val in enumerate(self.history):
            x = i * step
            norm_val = min(val / self.max_val, 1.0)
            y = h - (norm_val * (h - 10)) - 2
            points.append(QPointF(x, y))
            
        if len(points) < 2:
            return
            
        # Fechar o polígono para preenchimento de área
        poly = QPolygonF()
        poly.append(QPointF(0, h))
        for pt in points:
            poly.append(pt)
        poly.append(QPointF(w, h))
        
        # Desenhar preenchimento com gradiente
        brush_color = QColor(self.color)
        brush_color.setAlpha(40)
        painter.setBrush(QBrush(brush_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(poly)
        
        # Desenhar linha de topo
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(self.color, 1.5))
        for i in range(len(points) - 1):
            painter.drawLine(points[i], points[i+1])

    def draw_stacked_chart(self, painter, w, h):
        # 5 cores para os componentes: Update, Physics, Render, Scripts, Outros
        # Cores batendo com a legenda: Azul, Laranja, Verde, Amarelo/Laranja Escuro, Cinza
        colors = [
            QColor("#3a7af2"), # Update
            QColor("#f28e2b"), # Physics
            QColor("#4caf50"), # Render
            QColor("#d9be3b"), # Scripts
            QColor("#666666")  # Outros
        ]
        
        step = w / (self.history_len - 1)
        
        # Desenhar cada camada de baixo para cima
        for comp_idx in range(5):
            poly = QPolygonF()
            poly.append(QPointF(0, h))
            
            points_top = []
            
            for i, val_list in enumerate(self.history):
                x = i * step
                # A altura acumulada para a camada atual
                accum_before = sum(val_list[:comp_idx])
                accum_total = sum(val_list[:comp_idx + 1])
                
                # Mapear valores acumulados para y
                norm_total = min(accum_total / self.max_val, 1.0)
                y_top = h - (norm_total * (h - 10)) - 2
                points_top.append(QPointF(x, y_top))
                
            # Adicionar pontos de topo
            for pt in points_top:
                poly.append(pt)
                
            # Pontos de base (são os pontos de topo do componente anterior, invertidos)
            if comp_idx == 0:
                poly.append(QPointF(w, h))
            else:
                for i in range(self.history_len - 1, -1, -1):
                    x = i * step
                    accum_prev = sum(self.history[i][:comp_idx])
                    norm_prev = min(accum_prev / self.max_val, 1.0)
                    y_base = h - (norm_prev * (h - 10)) - 2
                    poly.append(QPointF(x, y_base))
                    
            # Desenhar polígono da camada
            painter.setBrush(QBrush(colors[comp_idx]))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(poly)


class ProfilerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.fps_simulation = 60
        self.init_ui()
        self.start_timer()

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
        
        title = QLabel("Profiler")
        title.setStyleSheet("font-weight: bold; color: #aaaaaa; font-size: 11px;")
        header_buttons = QLabel("⚙ ×")
        header_buttons.setStyleSheet("color: #666666;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(header_buttons)
        layout.addWidget(header)

        # Container dos Gráficos
        charts_container = QWidget()
        charts_container.setStyleSheet("background-color: #1c1c1c;")
        charts_layout = QHBoxLayout(charts_container)
        charts_layout.setContentsMargins(8, 8, 8, 8)
        charts_layout.setSpacing(10)

        # 1. Gráfico de Frame Time
        ft_layout = QVBoxLayout()
        ft_layout.setSpacing(2)
        self.ft_label = QLabel("Frame Time: 16.67 ms (60 FPS)")
        self.ft_label.setStyleSheet("font-size: 10px; color: #aaaaaa;")
        self.ft_chart = ChartWidget(chart_type="line", color=QColor("#4caf50"), max_val=30, y_label="ms")
        ft_layout.addWidget(self.ft_label)
        ft_layout.addWidget(self.ft_chart)
        charts_layout.addLayout(ft_layout, 1)

        # 2. Gráfico de CPU Usage
        cpu_layout = QVBoxLayout()
        cpu_layout.setSpacing(2)
        
        cpu_title_layout = QHBoxLayout()
        cpu_label = QLabel("CPU (ms)")
        cpu_label.setStyleSheet("font-size: 10px; color: #aaaaaa;")
        cpu_title_layout.addWidget(cpu_label)
        cpu_title_layout.addStretch()
        
        # Legendas
        legend = QLabel(
            "<span style='color:#3a7af2;'>■</span> Upd "
            "<span style='color:#f28e2b;'>■</span> Phys "
            "<span style='color:#4caf50;'>■</span> Rend "
            "<span style='color:#d9be3b;'>■</span> Scr "
            "<span style='color:#666666;'>■</span> Otr"
        )
        legend.setStyleSheet("font-size: 9px; color: #8c8c8c;")
        cpu_title_layout.addWidget(legend)
        
        self.cpu_chart = ChartWidget(chart_type="stacked", color=QColor("#007acc"), max_val=20, y_label="ms")
        
        cpu_layout.addLayout(cpu_title_layout)
        cpu_layout.addWidget(self.cpu_chart)
        charts_layout.addLayout(cpu_layout, 1.2)

        # 3. Gráfico de Memória
        mem_layout = QVBoxLayout()
        mem_layout.setSpacing(2)
        self.mem_label = QLabel("Memory (MB): 112 MB")
        self.mem_label.setStyleSheet("font-size: 10px; color: #aaaaaa;")
        self.mem_chart = ChartWidget(chart_type="area", color=QColor("#00cbff"), max_val=150, y_label="MB")
        mem_layout.addWidget(self.mem_label)
        mem_layout.addWidget(self.mem_chart)
        charts_layout.addLayout(mem_layout, 1)

        layout.addWidget(charts_container)
        
        self.tick_count = 0

    def start_timer(self):
        # Timer para atualizar os gráficos a cada 100ms
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(100)

    def set_fps_simulation(self, val):
        self.fps_simulation = val

    def update_stats(self):
        self.tick_count += 1
        t = self.tick_count * 0.1
        
        # 1. Simular Frame Time baseado no FPS
        # Se FPS é 60, o frame time é ~16.6ms + flutuação
        target_ms = 1000.0 / self.fps_simulation
        base_noise = (math.sin(t * 3.0) * 0.8) + (math.cos(t * 7.5) * 0.4)
        noise = base_noise + random.uniform(-0.5, 0.5)
        
        # Picos ocasionais para simular lags realistas
        lag_spike = 0
        if random.random() < 0.02:
            lag_spike = random.uniform(8.0, 15.0)
            
        frame_time = max(2.0, target_ms + noise + lag_spike)
        self.ft_chart.add_data(frame_time)
        self.ft_label.setText(f"Frame Time: {frame_time:.2f} ms ({int(1000.0/frame_time)} FPS)")

        # 2. Simular componentes de CPU (Stacked Area)
        # Update, Physics, Render, Scripts, Outros. Total deve somar ~ CPU Time (que é menor ou igual ao frame_time)
        cpu_factor = 0.65 # CPU geralmente trabalha menos que o frame total
        cpu_time = frame_time * cpu_factor
        
        comp_upd = max(0.5, (cpu_time * 0.25) + math.sin(t * 1.2) * 0.5 + random.uniform(-0.2, 0.2))
        comp_phys = max(0.5, (cpu_time * 0.15) + math.cos(t * 0.8) * 0.3 + random.uniform(-0.1, 0.1))
        comp_rend = max(0.5, (cpu_time * 0.30) + math.sin(t * 2.0) * 0.8 + random.uniform(-0.3, 0.3))
        comp_scr = max(0.5, (cpu_time * 0.20) + math.cos(t * 1.5) * 0.6 + random.uniform(-0.2, 0.2))
        comp_otr = max(0.2, (cpu_time * 0.10) + random.uniform(-0.1, 0.1))
        
        self.cpu_chart.add_data([comp_upd, comp_phys, comp_rend, comp_scr, comp_otr])

        # 3. Simular uso de memória (MB)
        # Sobe devagar, estabiliza ou cai se coletar lixo
        mem_wave = (math.sin(t * 0.2) * 5.0) + (math.cos(t * 0.05) * 2.0)
        mem_base = 110.0
        mem_noise = random.uniform(-0.5, 0.5)
        
        # De vez em quando simulamos um carregamento de asset que sobe a memória
        if 50 < (self.tick_count % 300) < 150:
            mem_base += 12.0
            
        memory = max(10.0, mem_base + mem_wave + mem_noise)
        self.mem_chart.add_data(memory)
        self.mem_label.setText(f"Memory (MB): {memory:.1f} MB")
