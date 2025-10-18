"""
数据库管理模块
使用SQLite存储使用时间记录
"""
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
import os


class Database:
    """数据库管理类"""
    
    def __init__(self, db_file: Optional[str] = None):
        # 默认数据库文件路径为data目录
        if db_file is None:
            # 获取项目根目录（src的父目录）
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            db_file = os.path.join(project_root, "data", "time_records.db")
        
        self.db_file = db_file
        
        # 确保 data 目录存在
        db_dir = os.path.dirname(self.db_file)
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)
        
        self.init_database()
    
    def init_database(self) -> None:
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        # 创建使用记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usage_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                program_name TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT,
                duration_seconds INTEGER DEFAULT 0,
                date TEXT NOT NULL
            )
        ''')
        
        # 创建每日统计表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT UNIQUE NOT NULL,
                total_seconds INTEGER DEFAULT 0,
                program_stats TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def start_session(self, program_name: str) -> int:
        """开始一个新的使用会话"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO usage_records (program_name, start_time, date)
            VALUES (?, ?, ?)
        ''', (program_name, time_str, date_str))
        
        session_id = cursor.lastrowid if cursor.lastrowid else 0
        conn.commit()
        conn.close()
        
        return session_id
    
    def end_session(self, session_id: int) -> None:
        """结束使用会话"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        now = datetime.now()
        time_str = now.strftime("%Y-%m-%d %H:%M:%S")
        
        # 获取开始时间
        cursor.execute('SELECT start_time FROM usage_records WHERE id = ?', (session_id,))
        result = cursor.fetchone()
        
        if result:
            start_time = datetime.strptime(result[0], "%Y-%m-%d %H:%M:%S")
            duration = int((now - start_time).total_seconds())
            
            cursor.execute('''
                UPDATE usage_records
                SET end_time = ?, duration_seconds = ?
                WHERE id = ?
            ''', (time_str, duration, session_id))
            
            conn.commit()
        
        conn.close()
    
    def update_session_duration(self, session_id: int) -> int:
        """更新会话持续时间（用于正在进行的会话）"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute('SELECT start_time FROM usage_records WHERE id = ?', (session_id,))
        result = cursor.fetchone()
        
        duration = 0
        if result:
            start_time = datetime.strptime(result[0], "%Y-%m-%d %H:%M:%S")
            duration = int((datetime.now() - start_time).total_seconds())
            
            cursor.execute('''
                UPDATE usage_records
                SET duration_seconds = ?
                WHERE id = ?
            ''', (duration, session_id))
            
            conn.commit()
        
        conn.close()
        return duration
    
    def get_today_usage(self) -> int:
        """获取今日总使用时长（秒）"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        cursor.execute('''
            SELECT SUM(duration_seconds) FROM usage_records
            WHERE date = ?
        ''', (today,))
        
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result[0] else 0
    
    def get_usage_by_date_range(self, days: int = 7) -> List[Tuple[str, int]]:
        """获取指定天数内的使用统计"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        
        cursor.execute('''
            SELECT date, SUM(duration_seconds) as total
            FROM usage_records
            WHERE date >= ?
            GROUP BY date
            ORDER BY date
        ''', (start_date,))
        
        results = cursor.fetchall()
        conn.close()
        
        return results
    
    def get_program_stats_today(self) -> List[Tuple[str, int]]:
        """获取今日各程序使用时长"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        cursor.execute('''
            SELECT program_name, SUM(duration_seconds) as total
            FROM usage_records
            WHERE date = ?
            GROUP BY program_name
            ORDER BY total DESC
        ''', (today,))
        
        results = cursor.fetchall()
        conn.close()
        
        return results
    
    def clear_old_records(self, days: int = 30) -> None:
        """清理旧记录（保留最近N天）"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        
        cursor.execute('DELETE FROM usage_records WHERE date < ?', (cutoff_date,))
        cursor.execute('DELETE FROM daily_stats WHERE date < ?', (cutoff_date,))
        
        conn.commit()
        conn.close()
