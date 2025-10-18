"""
进程选择器 - 帮助用户方便地选择要监控的程序
"""
import psutil
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QListWidget, QListWidgetItem,
                             QLineEdit, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class ProcessSelectorDialog(QDialog):
    """进程选择对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_process = None
        self.init_ui()
        self.load_processes()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("选择要监控的程序")
        self.setMinimumSize(600, 500)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        
        layout = QVBoxLayout()
        
        # 说明文字
        info_label = QLabel("💡 从下方列表中选择要监控的程序，或在搜索框中筛选")
        info_label.setStyleSheet("padding: 10px; background-color: #e3f2fd; border-radius: 5px;")
        layout.addWidget(info_label)
        
        # 搜索框
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("🔍 搜索:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入程序名称进行筛选...")
        self.search_input.textChanged.connect(self.filter_processes)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        
        # 进程列表
        self.process_list = QListWidget()
        self.process_list.setAlternatingRowColors(True)
        self.process_list.itemDoubleClicked.connect(self.on_item_double_clicked)
        layout.addWidget(self.process_list)
        
        # 显示选中的进程
        self.selected_label = QLabel("未选择程序")
        self.selected_label.setStyleSheet("""
            padding: 8px; 
            background-color: #f5f5f5; 
            border: 1px solid #ddd;
            border-radius: 3px;
            font-weight: bold;
        """)
        layout.addWidget(self.selected_label)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        refresh_button = QPushButton("🔄 刷新列表")
        refresh_button.clicked.connect(self.load_processes)
        button_layout.addWidget(refresh_button)
        
        button_layout.addStretch()
        
        cancel_button = QPushButton("取消")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        ok_button = QPushButton("确定添加")
        ok_button.setDefault(True)
        ok_button.clicked.connect(self.accept_selection)
        button_layout.addWidget(ok_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        # 样式
        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
            }
            QPushButton {
                padding: 8px 16px;
                border-radius: 4px;
                font-size: 10pt;
            }
            QPushButton[text="确定添加"] {
                background-color: #4CAF50;
                color: white;
                border: none;
            }
            QPushButton[text="确定添加"]:hover {
                background-color: #45a049;
            }
            QPushButton[text="取消"] {
                background-color: #f44336;
                color: white;
                border: none;
            }
            QPushButton[text="取消"]:hover {
                background-color: #da190b;
            }
            QPushButton[text="🔄 刷新列表"] {
                background-color: #2196F3;
                color: white;
                border: none;
            }
            QPushButton[text="🔄 刷新列表"]:hover {
                background-color: #0b7dda;
            }
            QListWidget {
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f0f0f0;
            }
            QListWidget::item:selected {
                background-color: #2196F3;
                color: white;
            }
            QListWidget::item:hover {
                background-color: #e3f2fd;
            }
            QLineEdit {
                padding: 8px;
                border: 2px solid #ddd;
                border-radius: 4px;
                font-size: 10pt;
            }
            QLineEdit:focus {
                border-color: #2196F3;
            }
        """)
    
    def load_processes(self):
        """加载所有运行中的进程"""
        self.process_list.clear()
        self.all_processes = []
        
        # 获取所有进程
        processes = {}
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                proc_name = proc.info['name']
                if proc_name.endswith('.exe') and proc_name not in processes:
                    processes[proc_name] = proc.info['pid']
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # 排序并添加到列表
        self.all_processes = sorted(processes.keys())
        
        for proc_name in self.all_processes:
            item = QListWidgetItem(f"🎯 {proc_name}")
            item.setData(Qt.UserRole, proc_name)
            self.process_list.addItem(item)
        
        # 连接选择事件
        self.process_list.itemClicked.connect(self.on_item_clicked)
        
        # 显示统计
        self.setWindowTitle(f"选择要监控的程序 (共 {len(self.all_processes)} 个进程)")
    
    def filter_processes(self, text):
        """根据搜索文本筛选进程"""
        search_text = text.lower()
        
        for i in range(self.process_list.count()):
            item = self.process_list.item(i)
            proc_name = item.data(Qt.UserRole)
            
            # 显示或隐藏项目
            if search_text in proc_name.lower():
                item.setHidden(False)
            else:
                item.setHidden(True)
    
    def on_item_clicked(self, item):
        """点击列表项"""
        proc_name = item.data(Qt.UserRole)
        self.selected_process = proc_name
        self.selected_label.setText(f"已选择: {proc_name}")
    
    def on_item_double_clicked(self, item):
        """双击列表项直接确定"""
        self.on_item_clicked(item)
        self.accept_selection()
    
    def accept_selection(self):
        """确定选择"""
        if self.selected_process:
            self.accept()
        else:
            QMessageBox.warning(self, "提示", "请先选择一个程序")
    
    def get_selected_process(self):
        """获取选中的进程名"""
        return self.selected_process
