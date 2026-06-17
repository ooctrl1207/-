"""
纠察模拟器 - 人员实体 (Actor)
单个移动单位：正常学员、违规人员、炸弹人员
"""

import pygame
import random
from src.constants import VIRTUAL_WIDTH, VIRTUAL_HEIGHT, Colors, Z_DEPTHS


class Actor:
    """
    单个人员单位
    - 从左侧或右侧出现，向对面移动
    - 拥有 z_depth 控制伪3D缩放和速度
    - 可标记违规 (violation) 或炸弹 (bomb)
    """

    def __init__(self, person_config, direction, z_depth="mid",
                 is_violation=False, violation_type="", is_bomb=False,
                 bomb_type="", asset_manager=None):
        """
        :param person_config: 人员类型配置字典（来自 entities.json）
        :param direction: 移动方向 1（左→右）或 -1（右→左）
        :param z_depth: 深度层级 "far"/"mid"/"near"
        :param is_violation: 是否含有违规
        :param violation_type: 违规类型字符串
        :param is_bomb: 是否为炸弹
        :param bomb_type: 炸弹类型字符串
        :param asset_manager: AssetManager 实例
        """
        self.person_config = person_config
        self.direction = direction
        self.z_depth = z_depth
        self.is_violation = is_violation
        self.violation_type = violation_type
        self.is_bomb = is_bomb
        self.bomb_type = bomb_type

        # Z深度参数
        zd = Z_DEPTHS.get(z_depth, Z_DEPTHS["mid"])
        self.scale_factor = zd["scale"]
        self.speed_factor = zd["speed_factor"]
        self.y_offset = zd["y_offset"]

        # 基础速度（像素/秒）
        base_speed = person_config.get("speed", [120, 180])
        if isinstance(base_speed, list):
            base_speed = random.uniform(*base_speed)
        self.speed = base_speed * self.speed_factor * direction

        # 精灵尺寸
        self.sprite_w = int(48 * self.scale_factor)
        self.sprite_h = int(96 * self.scale_factor)

        # 位置
        road_center_y = 340 + self.y_offset  # 道路中心
        # 加入随机垂直偏移避免完全重叠
        self.x = -self.sprite_w if direction > 0 else VIRTUAL_WIDTH + self.sprite_w
        self.y = road_center_y + random.uniform(-30, 30)

        # 命中区域
        self.hitbox = pygame.Rect(0, 0, self.sprite_w, self.sprite_h)

        # 状态
        self.processed = False    # 已被纠治（不能再被点击）
        self.off_screen = False   # 已离开屏幕
        self.alive = True

        # 精灵
        self.sprite = None
        self._load_sprite(asset_manager)

        # 动画
        self.bob_offset = 0.0       # 走路上下摆动
        self.bob_phase = random.uniform(0, 6.28)

        # 缩放后的 hitbox 更新
        self._update_hitbox()

    def _load_sprite(self, asset_manager):
        """加载或生成精灵图"""
        if asset_manager is None:
            return

        if self.is_bomb:
            # 炸弹类型使用专门外观
            bomb_cfg = {
                "short_label": self.bomb_type[:3] if self.bomb_type else "!!",
                "placeholder_color": [200, 50, 50],
            }
            # 不同炸弹类型不同颜色
            bomb_colors = {
                "senior_leader": [200, 170, 40],     # 金色（首长）
                "old_squad_leader": [180, 60, 40],   # 暗红（老班长）
                "dog_leader": [180, 140, 80],        # 棕色（狗班长）
                "hajimi": [255, 180, 100],           # 橙色（哈吉米）
                "cleaner": [80, 160, 80],            # 绿色（环卫工）
            }
            bomb_cfg["placeholder_color"] = bomb_colors.get(
                self.bomb_type, [200, 50, 50]
            )
            self.sprite = asset_manager.get_bomb_placeholder(
                bomb_cfg, self.sprite_w, self.sprite_h
            )
        else:
            self.sprite = asset_manager.get_character_placeholder(
                self.person_config, self.sprite_w, self.sprite_h
            )

    def _update_hitbox(self):
        """更新命中区域"""
        self.hitbox.x = self.x
        self.hitbox.y = self.y
        self.hitbox.width = self.sprite_w
        self.hitbox.height = self.sprite_h

    def update(self, dt):
        """每帧更新位置"""
        if not self.alive:
            return

        self.x += self.speed * dt
        self.bob_phase += 8 * dt
        self.bob_offset = abs(pygame.math.Vector2(0, 1).rotate(
            self.bob_phase * 50).y) * 2

        self._update_hitbox()

        # 检查是否离开屏幕
        margin = self.sprite_w + 50
        if self.direction > 0 and self.x > VIRTUAL_WIDTH + margin:
            self.off_screen = True
            self.alive = False
        elif self.direction < 0 and self.x < -margin:
            self.off_screen = True
            self.alive = False

    def draw(self, screen, shake_offset=(0, 0)):
        """绘制人员精灵"""
        if not self.alive:
            return

        sx = int(self.x) + shake_offset[0]
        sy = int(self.y + self.bob_offset) + shake_offset[1]

        if self.sprite:
            screen.blit(self.sprite, (sx, sy))
        else:
            # 极端回退——纯色矩形
            pygame.draw.rect(screen, Colors.GRAY,
                             (sx, sy, self.sprite_w, self.sprite_h))

        # 调试模式：显示 hitbox
        # pygame.draw.rect(screen, Colors.GREEN,
        #                  (self.hitbox.x + shake_offset[0],
        #                   self.hitbox.y + shake_offset[1],
        #                   self.hitbox.w, self.hitbox.h), 1)

    def contains_point(self, point):
        """检查点是否在命中区域内"""
        return self.hitbox.collidepoint(point)
