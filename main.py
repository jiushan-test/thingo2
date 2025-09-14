# -*- coding: utf-8 -*-
"""
Thingo自动注册系统主程序
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cli_interface import main

if __name__ == "__main__":
    main()
