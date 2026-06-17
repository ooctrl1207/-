"""
纠察模拟器 - 荣誉室
展示柜/荣誉墙，已解锁成就亮色展示，未解锁灰色剪影
"""

import pygame
import math
from src.scenes.base import Scene
from src.constants import VIRTUAL_WIDTH, VIRTUAL_HEIGHT, Colors
from src.systems.save_system import SaveSystem
from src.systems.achievement import AchievementSystem, DEFAULT_ACHIEVEMENTS


class HonorRoomScene(Scene):
    """荣誉室场景——展示所有成就"""

    def __init__(self, game):
        super().__init__(game)
        self.save_system = None
        self.achievements = []
        self.cards = []         # 成就卡片
        self.card_anim_offset = []  # 卡片入场动画偏移

        # 闪光粒子
        self.sparkles = []

        # 返回按钮
        self.back_btn = None
        self.back_hover = False

        # 入场动画
        self.entry_alpha = 0

    def on_enter(self):
        super().on_enter()

        # 加载存档和成就
        from src.constants import SAVES_DIR
        self.save_system = SaveSystem(SAVES_DIR)
        self.save_system.load()

        ach_system = AchievementSystem(self.save_system)
        self.achievements = DEFAULT_ACHIEVEMENTS

        # 生成卡片位置
        self.cards = []
        self.card_anim_offset = []

        cols = 4
        card_w, card_h = 240, 180
        gap_x, gap_y = 35, 30
        total_w = cols * card_w + (cols - 1) * gap_x
        start_x = (VIRTUAL_WIDTH - total_w) // 2
        start_y = 120

        import random
        for i, ach in enumerate(self.achievements):
            col = i % cols
            row = i // cols
            x = start_x + col * (card_w + gap_x)
            y = start_y + row * (card_h + gap_y)

            unlocked = self.save_system.is_achievement_unlocked(ach["id"])
            ach_data = self.save_system.get_achievement(ach["id"])

            self.cards.append({
                "achievement": ach,
                "unlocked": unlocked,
                "unlock_time": ach_data.get("unlock_time", ""),
                "rect": pygame.Rect(x, y, card_w, card_h),
                "hover": False,
                "bob_phase": random.uniform(0, 6.28),
            })
            self.card_anim_offset.append(200 + i * 50)  # 从下方入场

        # 背景闪光
        self.sparkles = []
        for _ in range(30):
            self.sparkles.append({
                "x": random.uniform(0, VIRTUAL_WIDTH),
                "y": random.uniform(0, VIRTUAL_HEIGHT),
                "size": random.uniform(1, 3),
                "phase": random.uniform(0, 6.28),
                "speed": random.uniform(0.3, 1.5),
            })

        # 返回按钮
        self.back_btn = pygame.Rect(20, 20, 100, 40)
        self.back_hover = False
        self.entry_alpha = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.back_hover = self.back_btn.collidepoint(event.pos)
            for card in self.cards:
                card["hover"] = card["rect"].collidepoint(event.pos)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_hover:
                from src.scenes.main_menu import MainMenuScene
                self.game.change_scene(MainMenuScene(self.game))
                return

        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            from src.scenes.main_menu import MainMenuScene
            self.game.change_scene(MainMenuScene(self.game))

    def update(self, dt):
        # 入场动画
        self.entry_alpha = min(255, self.entry_alpha + 150 * dt)

        for i, offset in enumerate(self.card_anim_offset):
            if offset > 0:
                self.card_anim_offset[i] -= 300 * dt
                if self.card_anim_offset[i] < 0:
                    self.card_anim_offset[i] = 0

        # 卡片浮动
        for card in self.cards:
            card["bob_phase"] += 1.2 * dt
            if card["hover"]:
                card["bob_phase"] += 3 * dt  # 悬停加速浮动

        # 闪光动画
        for s in self.sparkles:
            s["phase"] += s["speed"] * dt

    def draw(self, screen):
        # 暗色背景（荣誉室氛围）
        screen.fill((15, 15, 25))

        # 顶部聚光灯效果
        spotlight = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
        for i in range(VIRTUAL_WIDTH):
            alpha = int(40 * math.sin(i / VIRTUAL_WIDTH * math.pi))
            pygame.draw.line(spotlight, (255, 255, 200, alpha),
                             (i, 0), (i, VIRTUAL_HEIGHT))
        screen.blit(spotlight, (0, 0))

        # 背景闪光
        for s in self.sparkles:
            alpha = int(abs(math.sin(s["phase"])) * 100)
            color = (255, 255, 200, alpha)
            ss = pygame.Surface((4, 4), pygame.SRCALPHA)
            ss.fill(color)
            screen.blit(ss, (int(s["x"]), int(s["y"])))

        # ---- 标题 ----
        title_font = self.game.asset_manager.get_font(None, 48)
        title = title_font.render("荣  誉  室", True, Colors.GOLD)
        title.set_alpha(min(255, int(self.entry_alpha)))
        title_rect = title.get_rect(center=(VIRTUAL_WIDTH // 2, 45))
        screen.blit(title, title_rect)

        sub_font = self.game.asset_manager.get_font(None, 16)
        sub = sub_font.render("Honor Room — 每一枚勋章都记录着你的纠察生涯",
                              True, Colors.TEXT_SECONDARY)
        sub.set_alpha(min(255, int(self.entry_alpha)))
        sub_rect = sub.get_rect(center=(VIRTUAL_WIDTH // 2, 80))
        screen.blit(sub, sub_rect)

        # 统计信息条
        stats = self.save_system.get_stats()
        stat_font = self.game.asset_manager.get_font(None, 15)
        stat_text = (
            f"总游戏: {stats.get('total_games', 0)} | "
            f"最高分: {stats.get('highest_score', 0)} | "
            f"最佳评级: {stats.get('best_rating', '-')} | "
            f"最高连击: {stats.get('highest_combo', 0)}"
        )
        stat_surf = stat_font.render(stat_text, True, Colors.TEXT_SECONDARY)
        stat_surf.set_alpha(min(255, int(self.entry_alpha)))
        stat_rect = stat_surf.get_rect(center=(VIRTUAL_WIDTH // 2, 102))
        screen.blit(stat_surf, stat_rect)

        # ---- 成就卡片 ----
        for i, card in enumerate(self.cards):
            offset = self.card_anim_offset[i]
            if offset > 0:
                continue  # 还没入场

            self._draw_achievement_card(screen, card)

        # ---- 返回按钮 ----
        from src.systems.ui import draw_button
        btn_font = self.game.asset_manager.get_font(None, 20)
        draw_button(screen, "← 返回", self.back_btn, btn_font,
                    hover=self.back_hover)

    def _draw_achievement_card(self, screen, card):
        """绘制单个成就卡片"""
        ach = card["achievement"]
        unlocked = card["unlocked"]
        r = card["rect"]

        # 浮动效果
        bob = math.sin(card["bob_phase"]) * 3
        ry = r.y + bob

        # 卡片背景
        card_surf = pygame.Surface((r.w, r.h), pygame.SRCALPHA)

        if unlocked:
            # 亮色卡片
            bg_color = (35, 40, 55, 240)
            border_color = Colors.GOLD
            pygame.draw.rect(card_surf, bg_color,
                             (0, 0, r.w, r.h), border_radius=8)
            pygame.draw.rect(card_surf, border_color,
                             (0, 0, r.w, r.h), width=2, border_radius=8)

            # 成就图标
            icon_color = ach.get("icon_color", [200, 200, 50])
            icon_size = 50
            pygame.draw.rect(card_surf, icon_color,
                             (r.w // 2 - icon_size // 2, 20, icon_size, icon_size),
                             border_radius=6)
            pygame.draw.rect(card_surf, Colors.GOLD,
                             (r.w // 2 - icon_size // 2, 20, icon_size, icon_size),
                             width=2, border_radius=6)

            # 图标内星号
            icon_font = pygame.font.Font(None, 30)
            star = icon_font.render("★", True, Colors.GOLD)
            star_rect = star.get_rect(
                center=(r.w // 2, 20 + icon_size // 2)
            )
            card_surf.blit(star, star_rect)

            # 名称
            name_font = pygame.font.Font(None, 18)
            name = name_font.render(ach["name"], True, Colors.GOLD)
            name_rect = name.get_rect(center=(r.w // 2, 90))
            card_surf.blit(name, name_rect)

            # 描述
            desc_font = pygame.font.Font(None, 12)
            desc = desc_font.render(ach["desc"], True, Colors.TEXT_PRIMARY)
            desc_rect = desc.get_rect(center=(r.w // 2, 115))
            card_surf.blit(desc, desc_rect)

            # 解锁时间
            time_text = card.get("unlock_time", "")
            if time_text:
                time_font = pygame.font.Font(None, 11)
                time_s = time_font.render(time_text, True, Colors.TEXT_SECONDARY)
                time_rect = time_s.get_rect(center=(r.w // 2, 155))
                card_surf.blit(time_s, time_rect)

        else:
            # 灰色剪影卡片
            bg_color = (30, 30, 38, 200)
            border_color = Colors.DARK_GRAY
            pygame.draw.rect(card_surf, bg_color,
                             (0, 0, r.w, r.h), border_radius=8)
            pygame.draw.rect(card_surf, border_color,
                             (0, 0, r.w, r.h), width=1, border_radius=8)

            # 问号图标
            icon_size = 50
            pygame.draw.rect(card_surf, Colors.DARK_GRAY,
                             (r.w // 2 - icon_size // 2, 20, icon_size, icon_size),
                             border_radius=6)
            q_font = pygame.font.Font(None, 36)
            q = q_font.render("?", True, Colors.GRAY)
            q_rect = q.get_rect(center=(r.w // 2, 20 + icon_size // 2))
            card_surf.blit(q, q_rect)

            # "???" 名称
            name_font = pygame.font.Font(None, 18)
            name = name_font.render("???", True, Colors.GRAY)
            name_rect = name.get_rect(center=(r.w // 2, 90))
            card_surf.blit(name, name_rect)

            # 解锁提示
            hint_font = pygame.font.Font(None, 11)
            hint = hint_font.render(ach.get("hint", ""), True, Colors.DARK_GRAY)
            hint_rect = hint.get_rect(center=(r.w // 2, 130))
            card_surf.blit(hint, hint_rect)

            # "未解锁" 标签
            lock_font = pygame.font.Font(None, 12)
            lock = lock_font.render("未解锁", True, Colors.DARK_GRAY)
            lock_rect = lock.get_rect(center=(r.w // 2, 155))
            card_surf.blit(lock, lock_rect)

        # 悬停放大
        if card["hover"] and unlocked:
            scale = 1.05
            w = int(r.w * scale)
            h = int(r.h * scale)
            card_surf = pygame.transform.scale(card_surf, (w, h))
            rx = r.x - (w - r.w) // 2
            ry = ry - (h - r.h) // 2
        else:
            rx, ry = r.x, int(ry)

        screen.blit(card_surf, (rx, ry))
