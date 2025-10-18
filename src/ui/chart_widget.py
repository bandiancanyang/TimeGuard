"""
简单的图表组件 - 使用 PyQt5 绘制柱状图
"""
from PyQt5.QtWidgets import QWidget
from PyQt5.QtGui import QPainter, QColor, QFont, QPen
from PyQt5.QtCore import Qt, QRect
from typing import List, Tuple


class SimpleBarChart(QWidget):
    """简单的柱状图组件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data: List[Tuple[str, int]] = []  # [(日期, 分钟数)]
        self.max_value = 0
        self.title = "最近7天使用时长"
        self.setMinimumHeight(300)
    
    def set_data(self, data: List[Tuple[str, int]]):
        """设置图表数据"""
        self.data = data
        if data:
            self.max_value = max([val for _, val in data])
        else:
            self.max_value = 0
        self.update()
    
    def set_title(self, title: str):
        """设置标题"""
        self.title = title
        self.update()
    
    def paintEvent(self, event):
        """绘制图表"""
        if not self.data:
            self._draw_no_data()
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制背景
        painter.fillRect(self.rect(), QColor(255, 255, 255))
        
        # 绘制标题
        self._draw_title(painter)
        
        # 绘制坐标轴和柱状图
        self._draw_bars(painter)
        
        painter.end()
    
    def _draw_no_data(self):
        """绘制无数据提示"""
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(250, 250, 250))
        
        font = QFont("Arial", 14)
        painter.setFont(font)
        painter.setPen(QColor(150, 150, 150))
        
        painter.drawText(self.rect(), Qt.AlignCenter, "暂无数据")
        painter.end()
    
    def _draw_title(self, painter: QPainter):
        """绘制标题"""
        font = QFont("Arial", 12, QFont.Bold)
        painter.setFont(font)
        painter.setPen(QColor(50, 50, 50))
        
        title_rect = QRect(0, 10, self.width(), 30)
        painter.drawText(title_rect, Qt.AlignCenter, self.title)
    
    def _draw_bars(self, painter: QPainter):
        """绘制柱状图"""
        if not self.data or self.max_value == 0:
            return
        
        # 图表区域
        margin_left = 60
        margin_right = 20
        margin_top = 60
        margin_bottom = 80
        
        chart_width = self.width() - margin_left - margin_right
        chart_height = self.height() - margin_top - margin_bottom
        
        if chart_width <= 0 or chart_height <= 0:
            return
        
        # 柱子数量
        bar_count = len(self.data)
        bar_width = max(20, chart_width / (bar_count * 2))
        spacing = (chart_width - bar_width * bar_count) / (bar_count + 1)
        
        # 绘制Y轴刻度和网格线
        self._draw_y_axis(painter, margin_left, margin_top, chart_height)
        
        # 绘制柱子
        for i, (label, value) in enumerate(self.data):
            x = margin_left + spacing + i * (bar_width + spacing)
            bar_height = (value / self.max_value) * chart_height
            y = margin_top + chart_height - bar_height
            
            # 柱子颜色渐变
            color = self._get_bar_color(value)
            painter.fillRect(int(x), int(y), int(bar_width), int(bar_height), color)
            
            # 绘制数值
            font = QFont("Arial", 9, QFont.Bold)
            painter.setFont(font)
            painter.setPen(QColor(50, 50, 50))
            value_text = f"{value}分"
            text_rect = QRect(int(x), int(y) - 20, int(bar_width), 20)
            painter.drawText(text_rect, Qt.AlignCenter, value_text)
            
            # 绘制标签
            font = QFont("Arial", 8)
            painter.setFont(font)
            painter.setPen(QColor(100, 100, 100))
            
            # 旋转绘制日期
            painter.save()
            label_x = x + bar_width / 2
            label_y = margin_top + chart_height + 15
            painter.translate(label_x, label_y)
            painter.rotate(-45)
            painter.drawText(0, 0, label)
            painter.restore()
    
    def _draw_y_axis(self, painter: QPainter, margin_left: int, margin_top: int, chart_height: int):
        """绘制Y轴"""
        # 绘制Y轴线
        painter.setPen(QPen(QColor(200, 200, 200), 1))
        painter.drawLine(margin_left, margin_top, margin_left, margin_top + chart_height)
        
        # 绘制刻度
        tick_count = 5
        font = QFont("Arial", 8)
        painter.setFont(font)
        painter.setPen(QColor(100, 100, 100))
        
        for i in range(tick_count + 1):
            y = margin_top + chart_height - (i * chart_height / tick_count)
            value = int(i * self.max_value / tick_count)
            
            # 绘制刻度线和网格线
            painter.setPen(QPen(QColor(220, 220, 220), 1, Qt.DashLine))
            painter.drawLine(margin_left, int(y), self.width() - 20, int(y))
            
            # 绘制刻度值
            painter.setPen(QColor(100, 100, 100))
            text_rect = QRect(0, int(y) - 10, margin_left - 10, 20)
            painter.drawText(text_rect, Qt.AlignRight | Qt.AlignVCenter, f"{value}分")
    
    def _get_bar_color(self, value: int) -> QColor:
        """根据值获取柱子颜色"""
        if value == 0:
            return QColor(200, 200, 200)
        
        # 根据值的大小设置颜色
        ratio = value / self.max_value if self.max_value > 0 else 0
        
        if ratio < 0.5:
            # 绿色系
            return QColor(76, 175, 80)
        elif ratio < 0.75:
            # 黄色系
            return QColor(255, 193, 7)
        else:
            # 红色系
            return QColor(244, 67, 54)
