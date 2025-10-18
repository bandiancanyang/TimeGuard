"""
通知提醒模块
显示各种提醒弹窗
"""
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QIcon
import winsound


class NotificationDialog(QDialog):
    """通知对话框"""
    
    def __init__(self, title: str, message: str, duration: int = 0, parent=None):
        super().__init__(parent)
        self.duration = duration  # 自动关闭时间（秒），0表示不自动关闭
        self.init_ui(title, message)
        
    def init_ui(self, title: str, message: str):
        """初始化界面"""
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.Dialog)
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel(title)
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 消息内容
        message_label = QLabel(message)
        message_label.setWordWrap(True)
        message_label.setAlignment(Qt.AlignCenter)
        message_font = QFont()
        message_font.setPointSize(11)
        message_label.setFont(message_font)
        layout.addWidget(message_label)
        
        # 按钮
        button_layout = QHBoxLayout()
        ok_button = QPushButton("知道了")
        ok_button.clicked.connect(self.accept)
        ok_button.setMinimumHeight(35)
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
        
        # 设置样式
        self.setStyleSheet("""
            QDialog {
                background-color: #f0f0f0;
            }
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 8px 20px;
                font-size: 11pt;
            }
            QPushButton:hover {
                background-color: #106ebe;
            }
        """)
        
        # 如果设置了自动关闭时间
        if self.duration > 0:
            QTimer.singleShot(self.duration * 1000, self.accept)
    
    def show_with_sound(self):
        """显示对话框并播放提示音"""
        try:
            # Windows系统提示音
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except:
            pass
        self.exec_()


class NotificationManager:
    """通知管理器"""
    
    def __init__(self, config, parent=None):
        self.config = config
        self.parent = parent
        self.last_notification_time = None
    
    def show_warning(self, message: str) -> None:
        """显示警告提醒"""
        dialog = NotificationDialog("⏰ 时间提醒", message, parent=self.parent)
        if self.config.get("enable_sound", True):
            dialog.show_with_sound()
        else:
            dialog.exec_()
    
    def show_overtime(self, message: str) -> None:
        """显示超时提醒"""
        dialog = NotificationDialog("⚠️ 超时警告", message, parent=self.parent)
        if self.config.get("enable_sound", True):
            dialog.show_with_sound()
        else:
            dialog.exec_()
    
    def show_break_reminder(self) -> None:
        """显示休息提醒"""
        message = "你已经连续使用了一段时间，该休息一下了！\n建议离开屏幕，活动一下身体，看看远处。"
        dialog = NotificationDialog("💡 休息提醒", message, duration=10, parent=self.parent)
        if self.config.get("enable_sound", True):
            dialog.show_with_sound()
        else:
            dialog.exec_()
    
    def show_forbidden_time(self) -> None:
        """显示禁用时段提醒"""
        message = self.config.get("forbidden_message", "当前时段不建议使用电脑，早点休息吧！")
        dialog = NotificationDialog("🌙 休息时间", message, parent=self.parent)
        if self.config.get("enable_sound", True):
            dialog.show_with_sound()
        else:
            dialog.exec_()
    
    def show_info(self, title: str, message: str) -> None:
        """显示普通信息"""
        dialog = NotificationDialog(title, message, parent=self.parent)
        dialog.exec_()
