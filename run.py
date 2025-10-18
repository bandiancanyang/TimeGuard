#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
时间管理助手 - 启动脚本
"""
import sys
import os

# 将 src 目录添加到 Python 路径
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
sys.path.insert(0, src_path)

# 导入并运行主程序
from main import main

if __name__ == "__main__":
    main()
