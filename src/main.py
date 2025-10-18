"""
时间管理助手 - 主程序入口
"""
import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QListWidget, 
                             QLineEdit, QSpinBox, QTabWidget, QSystemTrayIcon,
                             QMenu, QAction, QMessageBox, QGroupBox, QCheckBox,
                             QProgressBar, QTimeEdit, QListWidgetItem, QFrame)
from PyQt5.QtCore import Qt, QTimer, pyqtSlot, QTime
from PyQt5.QtGui import QIcon, QFont, QColor
import os

from core import Config, Database, ProcessMonitor
from ui import NotificationManager, ProcessSelectorDialog, SimpleBarChart


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        
        # 初始化组件
        self.config = Config()
        self.database = Database()
        self.monitor = ProcessMonitor(self.config, self.database)
        self.notification_manager = NotificationManager(self.config, self)
        
        # 连接信号
        self.monitor.program_started.connect(self.on_program_started)
        self.monitor.program_stopped.connect(self.on_program_stopped)
        self.monitor.time_updated.connect(self.on_time_updated)
        self.monitor.warning_triggered.connect(self.on_warning_triggered)
        self.monitor.overtime_triggered.connect(self.on_overtime_triggered)
        self.monitor.break_reminder_triggered.connect(self.on_break_reminder)
        self.monitor.forbidden_time_triggered.connect(self.on_forbidden_time)
        
        # 初始化UI
        self.init_ui()
        
        # 初始化系统托盘
        self.init_tray()
        
        # 启动监控
        self.monitor.start_monitoring()
        
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("时间管理助手")
        self.setMinimumSize(700, 550)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 创建选项卡
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # 添加各个标签页
        self.create_overview_tab()
        self.create_settings_tab()
        self.create_stats_tab()
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ffffff;
            }
            QTabWidget::pane {
                border: 1px solid #cccccc;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #e0e0e0;
                padding: 10px 20px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: white;
                border-bottom: 2px solid #0078d4;
            }
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 8px 16px;
                font-size: 10pt;
            }
            QPushButton:hover {
                background-color: #106ebe;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
    
    def create_overview_tab(self):
        """创建概览标签页"""
        overview_widget = QWidget()
        layout = QVBoxLayout()
        overview_widget.setLayout(layout)
        
        # 欢迎信息
        welcome_label = QLabel("⏰ 欢迎使用时间管理助手")
        welcome_font = QFont()
        welcome_font.setPointSize(16)
        welcome_font.setBold(True)
        welcome_label.setFont(welcome_font)
        welcome_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(welcome_label)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        layout.addWidget(line)
        
        # 今日使用统计
        stats_group = QGroupBox("📊 今日使用统计")
        stats_layout = QVBoxLayout()
        
        self.today_usage_label = QLabel("今日已使用: 0 分钟")
        self.today_usage_label.setFont(QFont("", 13))
        self.today_usage_label.setStyleSheet("color: #1976D2; font-weight: bold;")
        stats_layout.addWidget(self.today_usage_label)
        
        # 添加进度条
        self.usage_progress = QProgressBar()
        self.usage_progress.setMinimum(0)
        self.usage_progress.setMaximum(100)
        self.usage_progress.setValue(0)
        self.usage_progress.setTextVisible(True)
        self.usage_progress.setFormat("%p%")
        self.usage_progress.setStyleSheet("""
            QProgressBar {
                border: 2px solid #ddd;
                border-radius: 5px;
                text-align: center;
                height: 25px;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                                  stop:0 #4CAF50, stop:0.5 #8BC34A,
                                                  stop:0.75 #FFC107, stop:1 #F44336);
                border-radius: 3px;
            }
        """)
        stats_layout.addWidget(self.usage_progress)
        
        self.remaining_label = QLabel("剩余时间: 120 分钟")
        self.remaining_label.setFont(QFont("", 12))
        self.remaining_label.setStyleSheet("color: #388E3C;")
        stats_layout.addWidget(self.remaining_label)
        
        self.status_label = QLabel("状态: 未监控到程序运行")
        self.status_label.setFont(QFont("", 11))
        self.status_label.setStyleSheet("color: #757575; font-style: italic;")
        stats_layout.addWidget(self.status_label)
        
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # 正在运行的程序
        running_group = QGroupBox("🎮 正在运行的监控程序")
        running_layout = QVBoxLayout()
        
        self.running_list = QListWidget()
        self.running_list.setMaximumHeight(150)
        self.running_list.setStyleSheet("""
            QListWidget {
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                background-color: #fafafa;
            }
            QListWidget::item {
                padding: 5px;
                color: #2196F3;
                font-weight: bold;
            }
        """)
        running_layout.addWidget(self.running_list)
        
        running_group.setLayout(running_layout)
        layout.addWidget(running_group)
        
        # 快速操作
        action_group = QGroupBox("⚙️ 快速操作")
        action_layout = QHBoxLayout()
        
        self.pause_button = QPushButton("⏸️ 暂停监控")
        self.pause_button.clicked.connect(self.toggle_monitoring)
        self.pause_button.setMinimumHeight(40)
        action_layout.addWidget(self.pause_button)
        
        reset_button = QPushButton("🔄 重置今日统计")
        reset_button.clicked.connect(self.reset_today_stats)
        reset_button.setMinimumHeight(40)
        action_layout.addWidget(reset_button)
        
        action_group.setLayout(action_layout)
        layout.addWidget(action_group)
        
        layout.addStretch()
        
        self.tabs.addTab(overview_widget, "概览")
    
    def create_settings_tab(self):
        """创建设置标签页"""
        settings_widget = QWidget()
        layout = QVBoxLayout()
        settings_widget.setLayout(layout)
        
        # 监控程序设置
        program_group = QGroupBox("🎯 监控程序设置")
        program_layout = QVBoxLayout()
        
        # 提示文字
        tip_label = QLabel("💡 建议：使用 '从进程列表选择' 按钮，快速添加正在运行的程序")
        tip_label.setWordWrap(True)
        tip_label.setStyleSheet("""
            padding: 10px;
            background-color: #fff3cd;
            border-left: 4px solid #ffc107;
            border-radius: 4px;
            color: #856404;
        """)
        program_layout.addWidget(tip_label)
        
        # 添加程序 - 手动输入
        manual_layout = QHBoxLayout()
        manual_layout.addWidget(QLabel("程序名称:"))
        self.program_input = QLineEdit()
        self.program_input.setPlaceholderText("输入程序的完整文件名 (如: chrome.exe)")
        manual_layout.addWidget(self.program_input)
        
        add_button = QPushButton("➕ 添加")
        add_button.clicked.connect(self.add_program)
        add_button.setMinimumWidth(80)
        manual_layout.addWidget(add_button)
        program_layout.addLayout(manual_layout)
        
        # 从进程列表选择
        select_layout = QHBoxLayout()
        select_button = QPushButton("🔍 从进程列表选择...")
        select_button.clicked.connect(self.select_from_processes)
        select_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                font-size: 11pt;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        select_layout.addWidget(select_button)
        select_layout.addStretch()
        program_layout.addLayout(select_layout)
        
        # 程序列表
        list_label = QLabel("已监控的程序列表：")
        list_label.setFont(QFont("", 10, QFont.Bold))
        program_layout.addWidget(list_label)
        
        self.program_list = QListWidget()
        self.program_list.setStyleSheet("""
            QListWidget {
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                background-color: white;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f0f0f0;
            }
            QListWidget::item:selected {
                background-color: #2196F3;
                color: white;
            }
        """)
        self.refresh_program_list()
        program_layout.addWidget(self.program_list)
        
        remove_button = QPushButton("❌ 移除选中")
        remove_button.clicked.connect(self.remove_program)
        program_layout.addWidget(remove_button)
        
        program_group.setLayout(program_layout)
        layout.addWidget(program_group)
        
        # 时间限制设置
        time_group = QGroupBox("⏱️ 时间限制设置")
        time_layout = QVBoxLayout()
        
        daily_layout = QHBoxLayout()
        daily_layout.addWidget(QLabel("每日使用限制:"))
        self.daily_limit_spin = QSpinBox()
        self.daily_limit_spin.setRange(10, 600)
        self.daily_limit_spin.setValue(self.config.get("daily_limit_minutes", 120))
        self.daily_limit_spin.setSuffix(" 分钟")
        self.daily_limit_spin.setMinimumWidth(120)
        daily_layout.addWidget(self.daily_limit_spin)
        daily_layout.addStretch()
        time_layout.addLayout(daily_layout)
        
        warning_layout = QHBoxLayout()
        warning_layout.addWidget(QLabel("提前提醒时间:"))
        self.warning_spin = QSpinBox()
        self.warning_spin.setRange(5, 60)
        self.warning_spin.setValue(self.config.get("warning_before_minutes", 15))
        self.warning_spin.setSuffix(" 分钟")
        self.warning_spin.setMinimumWidth(120)
        warning_layout.addWidget(self.warning_spin)
        warning_layout.addStretch()
        time_layout.addLayout(warning_layout)
        
        # 休息提醒
        break_layout = QHBoxLayout()
        self.break_reminder_checkbox = QCheckBox("启用定时休息提醒 (每")
        self.break_reminder_checkbox.setChecked(self.config.get("enable_break_reminder", False))
        break_layout.addWidget(self.break_reminder_checkbox)
        
        self.break_interval_spin = QSpinBox()
        self.break_interval_spin.setRange(15, 120)
        self.break_interval_spin.setValue(self.config.get("break_interval_minutes", 60))
        self.break_interval_spin.setSuffix(" 分钟提醒一次)")
        self.break_interval_spin.setMinimumWidth(150)
        break_layout.addWidget(self.break_interval_spin)
        break_layout.addStretch()
        time_layout.addLayout(break_layout)
        
        time_group.setLayout(time_layout)
        layout.addWidget(time_group)
        
        # 禁用时段设置
        forbidden_group = QGroupBox("🌙 禁用时段设置")
        forbidden_layout = QVBoxLayout()
        
        self.forbidden_time_checkbox = QCheckBox("启用禁用时段 (在此时段内会弹出提醒)")
        self.forbidden_time_checkbox.setChecked(self.config.get("enable_forbidden_time", False))
        forbidden_layout.addWidget(self.forbidden_time_checkbox)
        
        time_range_layout = QHBoxLayout()
        time_range_layout.addWidget(QLabel("禁用时段:"))
        
        self.forbidden_start_time = QTimeEdit()
        self.forbidden_start_time.setDisplayFormat("HH:mm")
        self.forbidden_start_time.setTime(QTime(23, 0))  # 默认晚上11点
        time_range_layout.addWidget(self.forbidden_start_time)
        
        time_range_layout.addWidget(QLabel("至"))
        
        self.forbidden_end_time = QTimeEdit()
        self.forbidden_end_time.setDisplayFormat("HH:mm")
        self.forbidden_end_time.setTime(QTime(7, 0))  # 默认早上7点
        time_range_layout.addWidget(self.forbidden_end_time)
        
        time_range_layout.addStretch()
        forbidden_layout.addLayout(time_range_layout)
        
        forbidden_group.setLayout(forbidden_layout)
        layout.addWidget(forbidden_group)
        
        # 其他设置
        other_group = QGroupBox("🔔 其他设置")
        other_layout = QVBoxLayout()
        
        self.sound_checkbox = QCheckBox("启用声音提醒")
        self.sound_checkbox.setChecked(self.config.get("enable_sound", True))
        other_layout.addWidget(self.sound_checkbox)
        
        self.minimize_to_tray_checkbox = QCheckBox("启动时最小化到系统托盘")
        self.minimize_to_tray_checkbox.setChecked(self.config.get("start_minimized", False))
        other_layout.addWidget(self.minimize_to_tray_checkbox)
        
        other_group.setLayout(other_layout)
        layout.addWidget(other_group)
        
        # 保存按钮
        save_button = QPushButton("💾 保存设置")
        save_button.setMinimumHeight(40)
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 12pt;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        save_button.clicked.connect(self.save_settings)
        layout.addWidget(save_button)
        
        layout.addStretch()
        
        self.tabs.addTab(settings_widget, "设置")
    
    def create_stats_tab(self):
        """创建统计标签页"""
        stats_widget = QWidget()
        layout = QVBoxLayout()
        stats_widget.setLayout(layout)
        
        # 标题
        title_layout = QHBoxLayout()
        title_label = QLabel("📈 使用统计")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        refresh_button = QPushButton("🔄 刷新数据")
        refresh_button.clicked.connect(self.refresh_stats)
        title_layout.addWidget(refresh_button)
        layout.addLayout(title_layout)
        
        # 图表
        chart_group = QGroupBox("📊 最近7天使用趋势")
        chart_layout = QVBoxLayout()
        
        self.usage_chart = SimpleBarChart()
        self.usage_chart.setStyleSheet("""
            QWidget {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 5px;
            }
        """)
        chart_layout.addWidget(self.usage_chart)
        
        chart_group.setLayout(chart_layout)
        layout.addWidget(chart_group)
        
        # 今日统计
        today_group = QGroupBox("🎯 今日程序使用明细")
        today_layout = QVBoxLayout()
        
        self.today_stats_list = QListWidget()
        self.today_stats_list.setStyleSheet("""
            QListWidget {
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                background-color: white;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f0f0f0;
            }
        """)
        today_layout.addWidget(self.today_stats_list)
        
        today_group.setLayout(today_layout)
        layout.addWidget(today_group)
        
        # 初始化数据
        self.refresh_stats()
        
        self.tabs.addTab(stats_widget, "统计")
    
    def init_tray(self):
        """初始化系统托盘"""
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setToolTip("时间管理助手")
        
        # 创建托盘菜单
        tray_menu = QMenu()
        
        show_action = QAction("显示主窗口", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(self.quit_app)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_activated)
        
        # 使用默认图标（实际使用时应该设置自定义图标）
        self.tray_icon.setIcon(self.style().standardIcon(self.style().SP_ComputerIcon))
        self.tray_icon.show()
    
    def closeEvent(self, event):
        """关闭事件 - 最小化到托盘"""
        event.ignore()
        self.hide()
        self.tray_icon.showMessage(
            "时间管理助手",
            "程序已最小化到系统托盘",
            QSystemTrayIcon.Information,
            2000
        )
    
    def on_tray_activated(self, reason):
        """托盘图标激活"""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show()
    
    def quit_app(self):
        """退出应用"""
        self.monitor.stop_monitoring()
        QApplication.quit()
    
    @pyqtSlot(str)
    def on_program_started(self, program_name):
        """程序启动回调"""
        self.running_list.addItem(f"▶️ {program_name}")
        self.status_label.setText(f"状态: {program_name} 正在运行")
    
    @pyqtSlot(str)
    def on_program_stopped(self, program_name):
        """程序停止回调"""
        # 从列表中移除
        for i in range(self.running_list.count()):
            if program_name in self.running_list.item(i).text():
                self.running_list.takeItem(i)
                break
        
        if self.running_list.count() == 0:
            self.status_label.setText("状态: 未监控到程序运行")
    
    @pyqtSlot(int)
    def on_time_updated(self, seconds):
        """时间更新回调"""
        minutes = seconds // 60
        self.today_usage_label.setText(f"今日已使用: {minutes} 分钟")
        
        daily_limit = self.config.get("daily_limit_minutes", 120)
        remaining = max(0, daily_limit - minutes)
        self.remaining_label.setText(f"剩余时间: {remaining} 分钟")
        
        # 更新进度条
        if daily_limit > 0:
            progress = int((minutes / daily_limit) * 100)
            self.usage_progress.setValue(min(progress, 100))
        
        # 更新托盘提示
        self.tray_icon.setToolTip(f"时间管理助手 - 今日已用 {minutes} 分钟")
    
    @pyqtSlot(str)
    def on_warning_triggered(self, message):
        """警告触发回调"""
        self.notification_manager.show_warning(message)
    
    @pyqtSlot(str)
    def on_overtime_triggered(self, message):
        """超时触发回调"""
        self.notification_manager.show_overtime(message)
    
    @pyqtSlot()
    def on_break_reminder(self):
        """休息提醒回调"""
        self.notification_manager.show_break_reminder()
    
    @pyqtSlot()
    def on_forbidden_time(self):
        """禁用时段回调"""
        self.notification_manager.show_forbidden_time()
    
    def toggle_monitoring(self):
        """切换监控状态"""
        if self.monitor.check_timer.isActive():
            self.monitor.stop_monitoring()
            self.pause_button.setText("开始监控")
            self.status_label.setText("状态: 监控已暂停")
        else:
            self.monitor.start_monitoring()
            self.pause_button.setText("暂停监控")
            self.status_label.setText("状态: 监控中")
    
    def reset_today_stats(self):
        """重置今日统计"""
        reply = QMessageBox.question(
            self,
            "确认重置",
            "确定要重置今日的使用统计吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 这里可以添加重置逻辑
            self.monitor.today_usage_seconds = 0
            self.monitor.warning_sent = False
            self.monitor.overtime_sent = False
            self.on_time_updated(0)
            QMessageBox.information(self, "成功", "今日统计已重置")
    
    def add_program(self):
        """添加监控程序"""
        program_name = self.program_input.text().strip()
        if program_name:
            self.config.add_monitored_program(program_name)
            self.program_input.clear()
            self.refresh_program_list()
            QMessageBox.information(self, "成功", f"已添加程序: {program_name}")
    
    def select_from_processes(self):
        """从进程列表选择"""
        dialog = ProcessSelectorDialog(self)
        if dialog.exec_():
            selected = dialog.get_selected_process()
            if selected:
                # 检查是否已经添加
                if selected in self.config.get_monitored_programs():
                    QMessageBox.information(self, "提示", f"程序 '{selected}' 已经在监控列表中")
                else:
                    self.config.add_monitored_program(selected)
                    self.refresh_program_list()
                    QMessageBox.information(self, "成功", f"已添加程序: {selected}")
    
    def remove_program(self):
        """移除监控程序"""
        current_item = self.program_list.currentItem()
        if current_item:
            program_name = current_item.text()
            self.config.remove_monitored_program(program_name)
            self.refresh_program_list()
            QMessageBox.information(self, "成功", f"已移除程序: {program_name}")
    
    def refresh_program_list(self):
        """刷新程序列表"""
        self.program_list.clear()
        programs = self.config.get_monitored_programs()
        self.program_list.addItems(programs)
    
    def save_settings(self):
        """保存设置"""
        self.config.set("daily_limit_minutes", self.daily_limit_spin.value())
        self.config.set("warning_before_minutes", self.warning_spin.value())
        self.config.set("enable_sound", self.sound_checkbox.isChecked())
        self.config.set("enable_break_reminder", self.break_reminder_checkbox.isChecked())
        self.config.set("break_interval_minutes", self.break_interval_spin.value())
        self.config.set("enable_forbidden_time", self.forbidden_time_checkbox.isChecked())
        self.config.set("forbidden_start_time", self.forbidden_start_time.time().toString("HH:mm"))
        self.config.set("forbidden_end_time", self.forbidden_end_time.time().toString("HH:mm"))
        self.config.set("start_minimized", self.minimize_to_tray_checkbox.isChecked())
        
        QMessageBox.information(self, "成功", "设置已保存！")
    
    def refresh_stats(self):
        """刷新统计数据"""
        # 刷新今日程序统计
        self.today_stats_list.clear()
        stats = self.database.get_program_stats_today()
        
        if not stats:
            self.today_stats_list.addItem("今日暂无使用记录")
        else:
            total_minutes = 0
            for program, seconds in stats:
                minutes = seconds // 60
                total_minutes += minutes
                item_text = f"{program}: {minutes} 分钟 ({seconds // 3600}小时{(seconds % 3600) // 60}分钟)"
                self.today_stats_list.addItem(item_text)
            
            # 添加总计
            self.today_stats_list.addItem("")
            total_item = QListWidgetItem(f"✨ 今日总计: {total_minutes} 分钟 ({total_minutes // 60}小时{total_minutes % 60}分钟)")
            total_item.setFont(QFont("", 10, QFont.Bold))
            total_item.setForeground(QColor(33, 150, 243))
            self.today_stats_list.addItem(total_item)
        
        # 刷新图表数据
        week_data = self.database.get_usage_by_date_range(7)
        chart_data = []
        for date, seconds in week_data:
            minutes = seconds // 60
            # 格式化日期，只显示月-日
            formatted_date = date[5:]  # 去掉年份
            chart_data.append((formatted_date, minutes))
        
        self.usage_chart.set_data(chart_data)


def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setApplicationName("时间管理助手")
    
    # 设置应用程序不在关闭最后一个窗口时退出
    app.setQuitOnLastWindowClosed(False)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
