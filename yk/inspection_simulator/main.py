"""
╔══════════════════════════════════════╗
║       纠 察 模 拟 器                ║
║   Inspector Simulator v1.0          ║
║   2D 伪第一人称点击找茬小游戏         ║
║   基于 Python + pygame-ce 开发       ║
╚══════════════════════════════════════╝

运行方法：
    pip install -r requirements.txt
    python main.py

快捷键：
    F11 - 全屏切换
    M   - 静音切换
    ESC - 返回/暂停
    P   - 暂停游戏
"""

import sys
import os

# 确保项目根目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.game import Game


def main():
    """游戏入口"""
    print("=" * 50)
    print("  纠察模拟器 - Inspector Simulator")
    print("  正在启动...")
    print("=" * 50)

    game = Game()
    game.run()


if __name__ == "__main__":
    main()
