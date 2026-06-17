"""
纠察模拟器 - 常量定义
集中管理所有颜色、尺寸、路径、枚举等常量
"""

import os
from enum import Enum, auto

# ============================================================
# 路径常量
# ============================================================
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
CONFIG_DIR = os.path.join(ROOT_DIR, "config")
SAVES_DIR = os.path.join(ROOT_DIR, "saves")

IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")

# ============================================================
# 屏幕常量
# ============================================================
VIRTUAL_WIDTH = 1280
VIRTUAL_HEIGHT = 720
FPS = 60

# 画面布局：下方 1/6 为信息区，上方 5/6 为观察区
GAMEPLAY_AREA_HEIGHT = 600  # 上方观察区高度 (720 * 5/6)
INFO_PANEL_HEIGHT = 120      # 下方信息区高度 (720 * 1/6)
INFO_PANEL_Y = 600           # 信息区起始 Y 坐标

# 信息区三个子区域
INFO_ZONE_LEFT_W = 420       # 任务区宽度
INFO_ZONE_CENTER_W = 440     # 班长指示区宽度
INFO_ZONE_RIGHT_W = 420      # 分值区宽度

# ============================================================
# 游戏状态枚举
# ============================================================
class GameState(Enum):
    LOADING = auto()
    MAIN_MENU = auto()
    SCENE_SELECT = auto()
    BRIEFING = auto()
    GAMEPLAY = auto()
    RESULT = auto()
    HONOR_ROOM = auto()
    PAUSED = auto()

# ============================================================
# 违规类型枚举
# ============================================================
class ViolationType(Enum):
    LONG_HAIR = "long_hair"              # 头发过长
    RIGHT_HAND_BAG = "right_hand_bag"    # 右手提包
    BACKPACK_CUP = "backpack_cup"        # 背包上放水杯
    RANK_MISSING = "rank_missing"        # 军衔/肩章掉落
    BICYCLE = "bicycle"                  # 禁骑时间骑自行车
    FORMATION_BACKPACK = "formation_backpack"  # 队列背包位置错误
    FORMATION_ORDER = "formation_order"  # 未"两人成列三人成路"

# ============================================================
# 炸弹类型枚举
# ============================================================
class BombType(Enum):
    SENIOR_LEADER = "senior_leader"      # 大首长/少将
    OLD_SQUAD_LEADER = "old_squad_leader"  # 六期老班长
    DOG_LEADER = "dog_leader"            # 狗班长
    HAJIMI = "hajimi"                    # 哈吉米(猫)
    CLEANER = "cleaner"                  # 环卫工人

# ============================================================
# 队列类型枚举
# ============================================================
class FormationType(Enum):
    SINGLE = "single"              # 单人
    TWO_COLUMN = "two_column"      # 两人成列
    THREE_ROW = "three_row"        # 三人成路
    SQUAD = "squad"                # 四人及以上队列+值班员

# ============================================================
# 场景枚举
# ============================================================
class SceneID(Enum):
    CANTEEN = "canteen"                      # 食堂前
    STATUE = "statue"                        # 陈赓雕像前
    TEACHING_BUILDING = "teaching_building"  # 教学楼前

# ============================================================
# 游戏模式
# ============================================================
class GameMode(Enum):
    NORMAL = "normal"    # 正常模式
    FRENZY = "frenzy"    # 狂暴模式

# ============================================================
# 颜色常量 (RGB)
# ============================================================
class Colors:
    """常用颜色"""
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    RED = (255, 60, 60)
    GREEN = (60, 200, 60)
    BLUE = (60, 120, 255)
    YELLOW = (255, 220, 40)
    ORANGE = (255, 150, 30)
    GOLD = (255, 200, 50)
    GRAY = (128, 128, 128)
    DARK_GRAY = (50, 50, 50)
    LIGHT_GRAY = (200, 200, 200)
    CYAN = (60, 220, 220)
    PINK = (255, 100, 150)

    # 军旅色调
    ARMY_GREEN = (60, 100, 40)
    ARMY_DARK = (30, 50, 20)
    KHAKI = (195, 175, 140)
    CAMO_GREEN = (85, 107, 47)
    CAMO_BROWN = (139, 119, 68)

    # UI 颜色
    PANEL_BG = (20, 20, 30, 220)       # 面板背景（带透明度）
    PANEL_BORDER = (100, 120, 140)
    BUTTON_NORMAL = (70, 90, 120)
    BUTTON_HOVER = (100, 130, 170)
    BUTTON_PRESS = (40, 60, 80)
    TEXT_PRIMARY = (240, 240, 245)
    TEXT_SECONDARY = (180, 185, 195)
    TEXT_ACCENT = (255, 220, 40)

    # 动效颜色
    CORRECT_FLASH = (80, 220, 80)
    WRONG_FLASH = (220, 60, 60)
    BOMB_FLASH = (255, 30, 30)
    COMBO_COLOR = (255, 200, 30)
    GOLDEN_GLOW = (255, 215, 0, 180)

# ============================================================
# Z深度层级
# ============================================================
# 用于伪3D视差效果，值越大越近（越大、越快）
Z_DEPTHS = {
    "far":     {"scale": 0.55, "speed_factor": 0.6, "y_offset": -60},
    "mid":     {"scale": 0.80, "speed_factor": 1.0, "y_offset": -20},
    "near":    {"scale": 1.10, "speed_factor": 1.5, "y_offset": 30},
}
