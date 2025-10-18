"""
配置管理模块
管理应用程序的所有配置项
"""
import json
import os
from typing import Dict, List, Any, Optional


class Config:
    """配置管理类"""
    
    def __init__(self, config_file: Optional[str] = None):
        # 默认配置文件路径为data目录
        if config_file is None:
            # 获取项目根目录（src的父目录）
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            config_file = os.path.join(project_root, "data", "settings.json")
        
        self.config_file = config_file
        
        # 确保 data 目录存在
        config_dir = os.path.dirname(self.config_file)
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)
        
        self.default_config = {
            "monitored_programs": [],  # 监控的程序列表
            "daily_limit_minutes": 120,  # 每日限制时长（分钟）
            "warning_before_minutes": 15,  # 提前提醒时间（分钟）
            "break_interval_minutes": 60,  # 休息间隔（分钟）
            "break_duration_minutes": 5,  # 休息时长（分钟）
            "forbidden_time_ranges": [],  # 禁用时段 [{"start": "23:00", "end": "07:00"}]
            "enable_sound": True,  # 是否启用声音
            "auto_start": False,  # 开机自启
            "warning_message": "你已经使用了较长时间，注意休息哦！",
            "overtime_message": "使用时间已超限，该休息了！",
            "forbidden_message": "当前时段不建议使用电脑，早点休息吧！"
        }
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # 合并默认配置和加载的配置
                    return {**self.default_config, **loaded_config}
            except Exception as e:
                print(f"加载配置文件失败: {e}")
                return self.default_config.copy()
        return self.default_config.copy()
    
    def save_config(self) -> bool:
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """设置配置项"""
        self.config[key] = value
        self.save_config()
    
    def add_monitored_program(self, program_name: str) -> None:
        """添加监控程序"""
        programs = self.config.get("monitored_programs", [])
        if program_name not in programs:
            programs.append(program_name)
            self.set("monitored_programs", programs)
    
    def remove_monitored_program(self, program_name: str) -> None:
        """移除监控程序"""
        programs = self.config.get("monitored_programs", [])
        if program_name in programs:
            programs.remove(program_name)
            self.set("monitored_programs", programs)
    
    def get_monitored_programs(self) -> List[str]:
        """获取监控程序列表"""
        return self.config.get("monitored_programs", [])
