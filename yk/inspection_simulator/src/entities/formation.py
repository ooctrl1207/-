"""
纠察模拟器 - 队列实体
管理两人成列、三人成路、四人及以上队列 + 值班员
"""

import random
from src.constants import VIRTUAL_WIDTH, Z_DEPTHS


class Formation:
    """
    队列实体——包含多个 Actor + 可选值班员
    处理队列级违规判定（队形错误、背包位置错误）
    """

    def __init__(self, formation_config, members, direction, z_depth, asset_manager):
        """
        :param formation_config: 队列类型配置
        :param members: Actor 列表
        :param direction: 移动方向
        :param z_depth: 深度层级
        :param asset_manager: AssetManager
        """
        self.config = formation_config
        self.members = members        # 所有成员
        self.leader = None            # 值班员（四人及以上队列有）
        self.direction = direction
        self.z_depth = z_depth

        zd = Z_DEPTHS.get(z_depth, Z_DEPTHS["mid"])
        self.scale_factor = zd["scale"]

        # 队列类型
        self.formation_type = formation_config.get("type", "single")

        # 队列级违规
        self.has_formation_violation = False
        self.formation_violation_type = ""  # "formation_order" 或 "formation_backpack"

        # 排列成员
        self._arrange_members()

        # 队列整体移动速度（与成员一致）
        if members:
            self.speed = members[0].speed
            self.x = members[0].x
            self.y = members[0].y
        else:
            self.speed = 120 * zd["speed_factor"] * direction
            self.x = 0
            self.y = 0

        # 命中区域（覆盖所有成员 + 值班员）
        self.hitbox = None
        self._update_hitbox()

        # 状态
        self.processed = False
        self.alive = True

    def _arrange_members(self):
        """按队形排列成员位置"""
        if not self.members:
            return

        spacing_x = int(40 * self.scale_factor)   # 水平间距
        spacing_y = int(50 * self.scale_factor)   # 垂直间距

        base_x = self.members[0].x
        base_y = self.members[0].y

        ft = self.formation_type

        if ft == "single":
            # 单人——不需要额外排列
            pass

        elif ft == "two_column":
            # 两人成列——前后排列（垂直对齐）
            # 检测是否违规（两人横着走）
            if random.random() < 0.3:  # 30% 概率队形错误
                self.has_formation_violation = True
                self.formation_violation_type = "formation_order"
                # 横排排列（错误）
                for i, m in enumerate(self.members):
                    m.x = base_x + i * spacing_x
                    m.y = base_y
            else:
                # 正确：前后排列
                for i, m in enumerate(self.members):
                    m.x = base_x
                    m.y = base_y - i * spacing_y * 0.3

        elif ft == "three_row":
            # 三人成路——横向排列（水平对齐）
            if random.random() < 0.3:
                self.has_formation_violation = True
                self.formation_violation_type = "formation_order"
                # 竖排排列（错误）
                for i, m in enumerate(self.members):
                    m.x = base_x
                    m.y = base_y - i * spacing_y * 0.4
            else:
                # 正确：横排排列
                for i, m in enumerate(self.members):
                    m.x = base_x + i * spacing_x
                    m.y = base_y

        elif ft == "squad":
            # 四人及以上队列——多路排列 + 值班员在左侧
            # 成员排成 2 列
            cols = 2
            for i, m in enumerate(self.members):
                col = i % cols
                row = i // cols
                m.x = base_x + col * spacing_x * 1.5
                m.y = base_y - row * spacing_y * 0.35

            # 队列级问题检测
            if random.random() < 0.25:
                self.has_formation_violation = True
                if random.random() < 0.5:
                    self.formation_violation_type = "formation_order"
                else:
                    self.formation_violation_type = "formation_backpack"

    def _update_hitbox(self):
        """更新队列整体命中区域"""
        all_entities = list(self.members)
        if self.leader:
            all_entities.append(self.leader)

        if not all_entities:
            self.hitbox = None
            return

        min_x = min(e.x for e in all_entities)
        min_y = min(e.y for e in all_entities)
        max_x = max(e.x + e.sprite_w for e in all_entities)
        max_y = max(e.y + e.sprite_h for e in all_entities)

        import pygame
        self.hitbox = pygame.Rect(min_x, min_y,
                                  max_x - min_x, max_y - min_y)

    def update(self, dt):
        """更新队列中所有成员"""
        if not self.alive:
            return

        all_alive = False
        for m in self.members:
            m.update(dt)
            if m.alive:
                all_alive = True

        if self.leader:
            self.leader.update(dt)
            if self.leader.alive:
                all_alive = True

        if not all_alive:
            self.alive = False

        self._update_hitbox()

    def draw(self, screen, shake_offset=(0, 0)):
        """绘制队列所有成员"""
        if not self.alive:
            return

        # 先画普通成员
        for m in self.members:
            m.draw(screen, shake_offset)

        # 值班员最后画（在最前）
        if self.leader:
            # 值班员特殊边框
            self.leader.draw(screen, shake_offset)
            if self.has_formation_violation:
                # 队列违规时值班员有红色标记
                lx = int(self.leader.x) + shake_offset[0]
                ly = int(self.leader.y) + shake_offset[1]
                import pygame
                from src.constants import Colors
                pygame.draw.rect(screen, Colors.RED,
                                 (lx - 2, ly - 2,
                                  self.leader.sprite_w + 4,
                                  self.leader.sprite_h + 4), 2)

    def get_click_target(self):
        """
        获取正确的点击目标
        - squad 队列违规时：必须点击值班员
        - 小队列违规时：可点击任一成员
        - 返回 (target_actor, is_correct)
        """
        if not self.has_formation_violation:
            return None

        if self.formation_type == "squad" and self.leader:
            return self.leader
        elif self.members:
            return self.members[0]  # 点击队列中第一个成员
        return None

    def contains_point(self, point):
        """检查点是否在队列区域内"""
        if self.hitbox is None:
            return False
        return self.hitbox.collidepoint(point)
