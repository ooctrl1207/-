"""
纠察模拟器 - 素材管理器
负责图片、字体、音效的加载，缺失时自动生成像素风占位图
单例模式，全局唯一实例
"""

import os
import pygame
from src.constants import (
    ASSETS_DIR, FONTS_DIR, IMAGES_DIR, AUDIO_DIR, VIRTUAL_WIDTH, VIRTUAL_HEIGHT, Colors
)


class AssetManager:
    """素材管理器单例——统一 get_image/get_font/get_sound 接口"""

    def __init__(self):
        self._image_cache = {}   # 路径 -> Surface
        self._font_cache = {}    # (路径, 大小) -> Font
        self._sound_cache = {}   # 路径 -> Sound
        self._default_font = None

    # ================================================================
    # 图片加载
    # ================================================================
    def get_image(self, relative_path, width=None, height=None,
                  placeholder_color=None, placeholder_label=""):
        """
        加载图片，缺失时自动生成像素风占位图
        :param relative_path: 相对于 assets/images/ 的路径，如 "characters/student.png"
        :param width:  目标宽度（None=原图大小）
        :param height: 目标高度
        :param placeholder_color: 占位图主色调 (R,G,B)
        :param placeholder_label: 占位图上显示的文字标签
        :return: pygame.Surface
        """
        full_path = os.path.join(IMAGES_DIR, relative_path)

        # 缓存命中
        cache_key = (relative_path, width, height)
        if cache_key in self._image_cache:
            return self._image_cache[cache_key]

        # 尝试加载真实图片
        if os.path.exists(full_path):
            try:
                img = pygame.image.load(full_path).convert_alpha()
                if width and height:
                    img = pygame.transform.scale(img, (width, height))
                self._image_cache[cache_key] = img
                return img
            except pygame.error:
                pass  # 加载失败，走占位图逻辑

        # 生成占位图
        img = self._generate_placeholder(
            width or 64, height or 96,
            placeholder_color, placeholder_label
        )
        self._image_cache[cache_key] = img
        return img

    def _generate_placeholder(self, width, height, color=None, label=""):
        """
        生成像素风占位图
        :param width: 宽度
        :param height: 高度
        :param color: 主色调，None 则随机
        :param label: 文字标签
        :return: pygame.Surface
        """
        if color is None:
            # 根据标签生成稳定颜色
            import hashlib
            h = int(hashlib.md5(label.encode()).hexdigest()[:6], 16)
            color = ((h >> 16) & 0xFF, (h >> 8) & 0xFF, h & 0xFF)

        surf = pygame.Surface((width, height), pygame.SRCALPHA)

        # 填充主色
        surf.fill(color)

        # 深色边框（像素风）
        border = 2
        darker = tuple(max(0, c - 60) for c in color)
        pygame.draw.rect(surf, darker, (0, 0, width, height), border)

        # 内部十字线（像素风格细节）
        mid_x, mid_y = width // 2, height // 2
        pygame.draw.line(surf, darker, (mid_x, 0), (mid_x, height), 1)
        pygame.draw.line(surf, darker, (0, mid_y), (width, mid_y), 1)

        # 绘制文字标签
        if label:
            font = self.get_font(None, max(10, min(height // 4, 16)))
            # 根据背景亮度选择文字颜色
            brightness = (color[0] * 299 + color[1] * 587 + color[2] * 114) / 1000
            text_color = Colors.BLACK if brightness > 128 else Colors.WHITE
            text = font.render(label, True, text_color)
            text_rect = text.get_rect(center=(mid_x, mid_y))
            surf.blit(text, text_rect)

        return surf

    # ================================================================
    # 字体加载
    # ================================================================
    def get_font(self, font_path, size=24):
        """
        加载字体，支持回退
        :param font_path: 相对于 assets/fonts/ 的路径，None 使用默认系统字体
        :param size: 字号
        :return: pygame.font.Font
        """
        cache_key = (font_path, size)
        if cache_key in self._font_cache:
            return self._font_cache[cache_key]

        font = None

        # 1. 尝试加载指定字体文件
        if font_path:
            full_path = os.path.join(FONTS_DIR, font_path) if not os.path.isabs(font_path) else font_path
            if os.path.exists(full_path):
                try:
                    font = pygame.font.Font(full_path, size)
                except (pygame.error, OSError):
                    pass

        # 2. 尝试常见中文字体
        if font is None:
            chinese_fonts = [
                "simhei", "simsun", "msyh", "microsoftyahei",
                "notosanscjk", "wenquanyi", "fangsong",
            ]
            for name in chinese_fonts:
                try:
                    font = pygame.font.SysFont(name, size)
                    # 验证是否能渲染中文
                    test = font.render("中", True, Colors.WHITE)
                    if test.get_width() > 5:
                        break
                    font = None
                except (pygame.error, OSError):
                    continue

        # 3. 最终回退——系统默认字体
        if font is None:
            font = pygame.font.Font(None, size)

        self._font_cache[cache_key] = font
        return font

    # ================================================================
    # 音效加载
    # ================================================================
    def get_sound(self, relative_path):
        """
        加载音效，缺失时返回 None（静默失败）
        :param relative_path: 相对于 assets/audio/ 的路径
        :return: pygame.mixer.Sound 或 None
        """
        if relative_path in self._sound_cache:
            return self._sound_cache[relative_path]

        full_path = os.path.join(AUDIO_DIR, relative_path)
        if os.path.exists(full_path):
            try:
                sound = pygame.mixer.Sound(full_path)
                self._sound_cache[relative_path] = sound
                return sound
            except (pygame.error, OSError):
                pass

        # 音效缺失——返回 None，调用方需判空
        self._sound_cache[relative_path] = None
        return None

    # ================================================================
    # 便捷方法：生成人物占位图
    # ================================================================
    def get_character_placeholder(self, person_type, width=48, height=96):
        """
        生成人物像素占位图
        :param person_type: 人员类型字典（来自 entities.json）
        :param width: 精灵宽度
        :param height: 精灵高度
        :return: pygame.Surface
        """
        color = tuple(person_type.get("placeholder_color", [100, 120, 100]))
        label = person_type.get("short_label", "???")
        return self._generate_character_sprite(width, height, color, label,
                                               person_type.get("violation", False),
                                               person_type.get("violation_type", ""))

    def _generate_character_sprite(self, w, h, color, label, is_violation, v_type):
        """绘制像素风人物精灵"""
        surf = pygame.Surface((w, h), pygame.SRCALPHA)

        # 身体比例：头占 1/4，身体占 3/4
        head_h = h // 4
        body_h = h - head_h
        body_w = w // 2
        body_x = (w - body_w) // 2

        # ---- 头部 ----
        head_center = (w // 2, head_h // 2)
        head_radius = head_h // 2
        skin = (255, 210, 170)
        pygame.draw.circle(surf, skin, head_center, head_radius)

        # 帽子（军绿色）
        hat_color = Colors.ARMY_GREEN
        hat_rect = pygame.Rect(
            head_center[0] - head_radius - 1,
            head_center[1] - head_radius - 2,
            head_radius * 2 + 2,
            head_radius + 2
        )
        pygame.draw.rect(surf, hat_color, hat_rect)
        # 帽檐
        brim_rect = pygame.Rect(
            head_center[0] - head_radius - 3,
            head_center[1] - 1,
            head_radius * 2 + 6,
            3
        )
        pygame.draw.rect(surf, Colors.DARK_GRAY, brim_rect)

        # ---- 身体 (军装) ----
        body_rect = pygame.Rect(body_x, head_h, body_w, body_h)
        pygame.draw.rect(surf, Colors.ARMY_GREEN, body_rect)
        pygame.draw.rect(surf, Colors.ARMY_DARK, body_rect, 2)

        # ---- 根据违规类型添加细节 ----
        if is_violation:
            if v_type == "long_hair":
                # 长发：黑色区域延伸到帽子外面
                hair_rect = pygame.Rect(
                    head_center[0] - head_radius - 2,
                    head_center[1] - 2,
                    head_radius * 2 + 4,
                    head_radius + 8
                )
                pygame.draw.rect(surf, Colors.BLACK, hair_rect)
                # 重新画帽子在头发上面
                pygame.draw.rect(surf, hat_color, hat_rect)
                pygame.draw.rect(surf, Colors.DARK_GRAY, brim_rect)

            elif v_type == "right_hand_bag":
                # 右手侧背包（右侧的棕色方块）
                bag_rect = pygame.Rect(
                    body_x + body_w + 2,
                    head_h + body_h // 3,
                    w // 4, body_h // 3
                )
                pygame.draw.rect(surf, Colors.CAMO_BROWN, bag_rect)

            elif v_type == "backpack_cup":
                # 背包 + 水杯（身体背后 + 上方小蓝圆）
                pack_rect = pygame.Rect(
                    body_x - 2, head_h + 2,
                    body_w + 4, body_h - 4
                )
                darker_green = tuple(max(0, c - 30) for c in Colors.ARMY_GREEN)
                pygame.draw.rect(surf, darker_green, pack_rect)
                # 水杯
                cup_x, cup_y = w // 2, head_h - 3
                pygame.draw.circle(surf, Colors.BLUE, (cup_x, cup_y), 5)
                pygame.draw.rect(surf, Colors.CYAN,
                                 (cup_x - 3, cup_y - 10, 6, 9))

            elif v_type == "rank_missing":
                # 军衔掉落——肩部空白区域标红
                shoulder_y = head_h + 2
                left_shoulder = pygame.Rect(body_x, shoulder_y, 6, 6)
                right_shoulder = pygame.Rect(body_x + body_w - 6, shoulder_y, 6, 6)
                pygame.draw.rect(surf, Colors.RED, left_shoulder)
                pygame.draw.rect(surf, Colors.RED, right_shoulder)

            elif v_type == "bicycle":
                # 骑自行车——下方画两个轮子
                wheel_r = w // 5
                pygame.draw.circle(surf, Colors.DARK_GRAY,
                                   (body_x, h - wheel_r), wheel_r, 2)
                pygame.draw.circle(surf, Colors.DARK_GRAY,
                                   (body_x + body_w, h - wheel_r), wheel_r, 2)
                # 车架
                pygame.draw.line(surf, Colors.GRAY,
                                 (body_x, h - wheel_r),
                                 (body_x + body_w, h - wheel_r), 2)

            # 违规标记：右上角红色小三角
            tri_points = [(w - 1, 0), (w - 8, 0), (w - 1, 8)]
            pygame.draw.polygon(surf, Colors.RED, tri_points)

        # ---- 文字标签 ----
        font = self.get_font(None, max(8, min(w // 3, 11)))
        text = font.render(label, True, Colors.WHITE)
        text_rect = text.get_rect(center=(w // 2, h - 8))
        # 文字阴影
        shadow = font.render(label, True, Colors.BLACK)
        surf.blit(shadow, (text_rect.x + 1, text_rect.y + 1))
        surf.blit(text, text_rect)

        return surf

    def get_bomb_placeholder(self, bomb_type, width=48, height=96):
        """
        生成炸弹人员占位图（特殊外观以区分）
        :param bomb_type: 炸弹类型字典
        :return: pygame.Surface
        """
        color = tuple(bomb_type.get("placeholder_color", [200, 50, 50]))
        label = bomb_type.get("short_label", "!!")
        surf = self._generate_character_sprite(width, height, color, label,
                                               False, "")

        # 炸弹特殊标记：金色边框闪烁感（用金色角标）
        gold = Colors.GOLD
        for i in range(3):
            pygame.draw.rect(surf, gold, (i, i, width - 2 * i, height - 2 * i), 1)

        # 顶部金色感叹号
        warn_rect = pygame.Rect(width // 2 - 4, 0, 8, 8)
        pygame.draw.rect(surf, gold, warn_rect)

        return surf

    def get_background_placeholder(self, scene_id, width=VIRTUAL_WIDTH, height=600):
        """
        生成场景背景占位图
        :param scene_id: 场景ID字符串
        :return: pygame.Surface
        """
        surf = pygame.Surface((width, height))

        scene_configs = {
            "canteen": {
                "sky": (135, 180, 220),
                "ground": (160, 160, 170),
                "road": (100, 105, 110),
                "building_color": (210, 190, 160),
                "label": "食堂前",
            },
            "statue": {
                "sky": (140, 175, 215),
                "ground": (150, 160, 155),
                "road": (95, 100, 105),
                "building_color": (180, 180, 185),
                "label": "陈赓雕像前",
            },
            "teaching_building": {
                "sky": (130, 170, 210),
                "ground": (155, 155, 165),
                "road": (90, 95, 100),
                "building_color": (200, 195, 180),
                "label": "教学楼前",
            },
            "menu": {
                "sky": (120, 150, 190),
                "ground": (140, 145, 150),
                "road": (85, 90, 95),
                "building_color": (170, 170, 175),
                "label": "营区大门",
            },
        }

        cfg = scene_configs.get(scene_id, scene_configs["canteen"])

        # 天空渐变
        for y in range(height // 2):
            t = y / (height // 2)
            r = int(cfg["sky"][0] * (1 - t * 0.3))
            g = int(cfg["sky"][1] * (1 - t * 0.3))
            b = int(cfg["sky"][2] * (1 - t * 0.3))
            pygame.draw.line(surf, (r, g, b), (0, y), (width, y))

        # 远景建筑
        bldg_h = height // 4
        for bx in range(0, width, 80):
            bh = bldg_h + (hash(str(bx)) % 40)
            pygame.draw.rect(surf, cfg["building_color"],
                             (bx, height // 2 - bh, 70, bh))
            pygame.draw.rect(surf, Colors.DARK_GRAY,
                             (bx, height // 2 - bh, 70, bh), 1)

        # 道路
        road_y = int(height * 0.65)
        road_h = int(height * 0.25)
        pygame.draw.rect(surf, cfg["road"],
                         (0, road_y, width, road_h))

        # 道路标线
        for lx in range(0, width, 50):
            pygame.draw.rect(surf, Colors.YELLOW,
                             (lx, road_y + road_h // 2 - 2, 30, 4))

        # 人行道/路缘
        pygame.draw.rect(surf, Colors.LIGHT_GRAY,
                         (0, road_y - 6, width, 6))
        pygame.draw.rect(surf, Colors.LIGHT_GRAY,
                         (0, road_y + road_h, width, 6))

        # 地面
        ground_y = road_y + road_h + 6
        pygame.draw.rect(surf, cfg["ground"],
                         (0, ground_y, width, height - ground_y))

        # 特殊场景元素
        if scene_id == "statue":
            # 雕像
            statue_x = width // 3
            pygame.draw.rect(surf, Colors.DARK_GRAY,
                             (statue_x - 15, road_y - 100, 30, 100))
            pygame.draw.circle(surf, Colors.DARK_GRAY,
                               (statue_x, road_y - 105), 20)
        elif scene_id == "teaching_building":
            # 台阶
            for sx in range(width // 2 - 80, width // 2 + 80, 20):
                pygame.draw.rect(surf, Colors.LIGHT_GRAY,
                                 (sx, road_y - 10 - (sx % 3) * 5, 18, 8))

        # 标签
        font = self.get_font(None, 48)
        text = font.render(cfg["label"], True, Colors.WHITE)
        text.set_alpha(80)
        text_rect = text.get_rect(center=(width // 2, height // 2))
        surf.blit(text, text_rect)

        return surf
