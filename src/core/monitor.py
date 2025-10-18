"""
进程监控模块
监控指定程序的运行状态和时间
"""
import psutil
from datetime import datetime
from typing import List, Dict, Optional
from PyQt5.QtCore import QObject, QTimer, pyqtSignal


class ProcessMonitor(QObject):
    """进程监控器"""
    
    # 信号定义
    program_started = pyqtSignal(str)  # 程序启动信号
    program_stopped = pyqtSignal(str)  # 程序停止信号
    time_updated = pyqtSignal(int)  # 时间更新信号（秒）
    warning_triggered = pyqtSignal(str)  # 警告信号
    overtime_triggered = pyqtSignal(str)  # 超时信号
    break_reminder_triggered = pyqtSignal()  # 休息提醒信号
    forbidden_time_triggered = pyqtSignal()  # 禁用时段信号
    
    def __init__(self, config, database):
        super().__init__()
        self.config = config
        self.database = database
        
        # 监控状态
        self.running_programs: Dict[str, int] = {}  # {程序名: session_id}
        self.today_usage_seconds = 0
        self.last_warning_time = None
        self.warning_sent = False
        self.overtime_sent = False
        self.last_break_reminder_time = None  # 上次休息提醒时间
        self.last_forbidden_check_time = None  # 上次禁用时段检查时间
        
        # 定时器
        self.check_timer = QTimer()
        self.check_timer.timeout.connect(self.check_processes)
        self.check_timer.setInterval(1000)  # 每秒检查一次
        
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_usage_time)
        self.update_timer.setInterval(1000)  # 每秒更新一次
    
    def start_monitoring(self) -> None:
        """开始监控"""
        self.check_timer.start()
        self.update_timer.start()
        print("监控已启动")
    
    def stop_monitoring(self) -> None:
        """停止监控"""
        self.check_timer.stop()
        self.update_timer.stop()
        
        # 结束所有活动会话
        for session_id in self.running_programs.values():
            self.database.end_session(session_id)
        
        self.running_programs.clear()
        print("监控已停止")
    
    def check_processes(self) -> None:
        """检查进程状态"""
        monitored_programs = self.config.get_monitored_programs()
        
        if not monitored_programs:
            return
        
        # 获取当前运行的进程
        running_now = set()
        for proc in psutil.process_iter(['name']):
            try:
                proc_name = proc.info['name']
                if proc_name in monitored_programs:
                    running_now.add(proc_name)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # 检测新启动的程序
        for program in running_now:
            if program not in self.running_programs:
                session_id = self.database.start_session(program)
                self.running_programs[program] = session_id
                self.program_started.emit(program)
                print(f"检测到程序启动: {program}")
        
        # 检测已停止的程序
        stopped_programs = set(self.running_programs.keys()) - running_now
        for program in stopped_programs:
            session_id = self.running_programs.pop(program)
            self.database.end_session(session_id)
            self.program_stopped.emit(program)
            print(f"检测到程序停止: {program}")
    
    def update_usage_time(self) -> None:
        """更新使用时间统计"""
        # 更新所有活动会话的时长
        for session_id in self.running_programs.values():
            self.database.update_session_duration(session_id)
        
        # 获取今日总使用时长
        self.today_usage_seconds = self.database.get_today_usage()
        self.time_updated.emit(self.today_usage_seconds)
        
        # 检查是否需要发送警告
        self.check_time_limits()
        
        # 检查休息提醒
        self.check_break_reminder()
        
        # 检查禁用时段
        self.check_forbidden_time()
    
    def check_time_limits(self) -> None:
        """检查时间限制并发送提醒"""
        if not self.running_programs:
            return
        
        daily_limit_minutes = self.config.get("daily_limit_minutes", 120)
        warning_before_minutes = self.config.get("warning_before_minutes", 15)
        
        daily_limit_seconds = daily_limit_minutes * 60
        warning_threshold_seconds = (daily_limit_minutes - warning_before_minutes) * 60
        
        # 检查是否到达警告时间
        if (self.today_usage_seconds >= warning_threshold_seconds and 
            self.today_usage_seconds < daily_limit_seconds and 
            not self.warning_sent):
            remaining_minutes = (daily_limit_seconds - self.today_usage_seconds) // 60
            message = f"提醒：还剩 {remaining_minutes} 分钟就要到达今日限制时间了！"
            self.warning_triggered.emit(message)
            self.warning_sent = True
            print(f"发送警告: {message}")
        
        # 检查是否超时
        if self.today_usage_seconds >= daily_limit_seconds and not self.overtime_sent:
            message = self.config.get("overtime_message", "使用时间已超限，该休息了！")
            self.overtime_triggered.emit(message)
            self.overtime_sent = True
            print(f"发送超时通知: {message}")
        
        # 重置当天标志（用于第二天）
        current_hour = datetime.now().hour
        if current_hour == 0 and (self.warning_sent or self.overtime_sent):
            self.warning_sent = False
            self.overtime_sent = False
    
    def get_current_usage_minutes(self) -> int:
        """获取当前使用时长（分钟）"""
        return self.today_usage_seconds // 60
    
    def get_running_programs(self) -> List[str]:
        """获取当前运行的监控程序"""
        return list(self.running_programs.keys())
    
    def is_any_program_running(self) -> bool:
        """是否有监控的程序在运行"""
        return len(self.running_programs) > 0
    
    def check_break_reminder(self) -> None:
        """检查是否需要休息提醒"""
        # 检查是否启用休息提醒
        if not self.config.get("enable_break_reminder", False):
            return
        
        # 检查是否有程序运行
        if not self.running_programs:
            return
        
        break_interval_minutes = self.config.get("break_interval_minutes", 60)
        break_interval_seconds = break_interval_minutes * 60
        
        now = datetime.now()
        
        # 如果是第一次检查，初始化时间
        if self.last_break_reminder_time is None:
            self.last_break_reminder_time = now
            return
        
        # 计算距离上次提醒的时间
        elapsed = (now - self.last_break_reminder_time).total_seconds()
        
        if elapsed >= break_interval_seconds:
            self.break_reminder_triggered.emit()
            self.last_break_reminder_time = now
            print(f"发送休息提醒")
    
    def check_forbidden_time(self) -> None:
        """检查是否在禁用时段"""
        # 检查是否启用禁用时段
        if not self.config.get("enable_forbidden_time", False):
            return
        
        # 检查是否有程序运行
        if not self.running_programs:
            return
        
        now = datetime.now()
        current_time = now.time()
        
        # 获取禁用时段
        start_str = self.config.get("forbidden_start_time", "23:00")
        end_str = self.config.get("forbidden_end_time", "07:00")
        
        try:
            start_hour, start_minute = map(int, start_str.split(':'))
            end_hour, end_minute = map(int, end_str.split(':'))
            
            from datetime import time as dt_time
            start_time = dt_time(start_hour, start_minute)
            end_time = dt_time(end_hour, end_minute)
            
            # 判断是否在禁用时段内
            is_forbidden = False
            if start_time < end_time:
                # 普通情况，如 09:00-17:00
                is_forbidden = start_time <= current_time <= end_time
            else:
                # 跨天情况，如 23:00-07:00
                is_forbidden = current_time >= start_time or current_time <= end_time
            
            if is_forbidden:
                # 防止频繁提醒，每5分钟最多提醒一次
                if self.last_forbidden_check_time is None:
                    self.last_forbidden_check_time = now
                    self.forbidden_time_triggered.emit()
                    print(f"检测到禁用时段：{start_str}-{end_str}")
                else:
                    elapsed = (now - self.last_forbidden_check_time).total_seconds()
                    if elapsed >= 300:  # 5分钟
                        self.last_forbidden_check_time = now
                        self.forbidden_time_triggered.emit()
                        print(f"检测到禁用时段：{start_str}-{end_str}")
            else:
                # 如果不在禁用时段，重置检查时间
                self.last_forbidden_check_time = None
        
        except Exception as e:
            print(f"禁用时段检查错误: {e}")
