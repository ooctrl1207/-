"""
纠察模拟器 - 场景选择界面
选择关卡场景：食堂前、陈赓雕像前、教学楼前
"""

import pygame
from src.scenes.base import Scene
from src.constants import VIRTUAL_WIDTH, VIRTUAL_HEIGHT, Colors


class SceneSelectScene(Scene):
    """场景选择界面——展示 3 个可选场景卡片"""

    def __init__(self, game):
        super().__init__(game)
        self.bg = None
        self.cards = []
        self.hovered_card = -1

    def on_enter(self):
        super().on_enter()
        am = self.game.asset_manager
        self.bg = am.get_background_placeholder("menu")

        # 三个场景卡片
        scenes = [
            {"id": "canteen", "name": "食堂前", "desc": "人流密集，背包/提包类问题多",
             "color": (210, 190, 160)},
            {"id": "statue", "name": "陈赓雕像前", "desc": "队列类问题多，首长路过概率高",
             "color": (180, 180, 185)},
            {"id": "teaching_building", "name": "教学楼前", "desc": "学员多，长发/书包水杯问题多",
             "color": (200, 195, 180)},
        ]

        card_w, card_h = 280, 340
        total_w = 3 * card_w + 2 * 40
        start_x = (VIRTUAL_WIDTH - total_w) // 2
        card_y = (VIRTUAL_HEIGHT - card_h) // 2

        self.cards = []
        for i, sc in enumerate(scenes):
            x = start_x + i * (card_w + 40)
            self.cards.append({
                **sc,
                "rect": pygame.Rect(x, card_y, card_w, card_h),
                "hover_scale": 1.0,
                "target_scale": 1.0,
            })

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            for i, card in enumerate(self.cards):
                if card["rect"].collidepoint(event.pos):
                    card["target_scale"] = 1.05
                    self.hovered_card = i
                else:
                    card["target_scale"] = 1.0

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, card in enumerate(self.cards):
                if card["rect"].collidepoint(event.pos):
                    self._select_scene(card["id"])
                    return

        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            from src.scenes.main_menu import MainMenuScene
            self.game.change_scene(MainMenuScene(self.game))

    def update(self, dt):
        for card in self.cards:
            card["hover_scale"] += (card["target_scale"] - card["hover_scale"]) * min(dt * 10, 1.0)

    def draw(self, screen):
        if self.bg:
            screen.blit(self.bg, (0, 0))
        else:
            screen.fill(Colors.ARMY_DARK)

        # 标题
        font = self.game.asset_manager.get_font(None, 42)
        title = font.render("选 择 场 景", True, Colors.GOLD)
        title_rect = title.get_rect(center=(VIRTUAL_WIDTH // 2, 80))
        screen.blit(title, title_rect)

        # 场景卡片
        for card in self.cards:
            self._draw_card(screen, card)

        # 底部返回提示
        hint_font = self.game.asset_manager.get_font(None, 16)
        hint = hint_font.render("ESC 返回主菜单", True, Colors.DARK_GRAY)
        hint_rect = hint.get_rect(center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT - 20))
        screen.blit(hint, hint_rect)

    def _draw_card(self, screen, card):
        """绘制场景卡片"""
        r = card["rect"]
        s = card["hover_scale"]
        w, h = int(r.width * s), int(r.height * s)
        x, y = r.centerx - w // 2, r.centery - h // 2

        # 阴影
        shadow = pygame.Surface((w + 8, h + 8), pygame.SRCALPHA)
        shadow.fill((0, 0, 0, 60))
        screen.blit(shadow, (x - 4, y - 4))

        # 卡片主体
        card_surf = pygame.Surface((w, h))
        card_surf.fill(card["color"])

        # 顶部预览图（占位）
        preview_h = int(h * 0.6)
        preview = self.game.asset_manager.get_background_placeholder(
            card["id"], w, preview_h
        )
        card_surf.blit(preview, (0, 0))

        # 场景名称
        name_font = self.game.asset_manager.get_font(None, 28)
        name = name_font.render(card["name"], True, Colors.TEXT_PRIMARY)
        name_rect = name.get_rect(center=(w // 2, preview_h + 35))
        card_surf.blit(name, name_rect)

        # 描述文字
        desc_font = self.game.asset_manager.get_font(None, 15)
        desc = desc_font.render(card["desc"], True, Colors.TEXT_SECONDARY)
        desc_rect = desc.get_rect(center=(w // 2, preview_h + 65))
        card_surf.blit(desc, desc_rect)

        # 边框
        border_color = Colors.GOLD if card["hover_scale"] > 1.02 else Colors.PANEL_BORDER
        pygame.draw.rect(card_surf, border_color, (0, 0, w, h), 2)

        screen.blit(card_surf, (x, y))

    def _select_scene(self, scene_id):
        """选择场景，进入班长指示弹窗"""
        self.game.shared_data["scene_id"] = scene_id
        from src.scenes.briefing import BriefingScene
        self.game.change_scene(BriefingScene(self.game))
