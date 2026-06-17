"""
纠察模拟器 - 主菜单场景
标题 + 三个按钮：开始生涯、狂暴模式、荣誉室
支持鼠标悬停放大/发光、点击按压效果
"""

import pygame
import math
from src.scenes.base import Scene
from src.constants import VIRTUAL_WIDTH, VIRTUAL_HEIGHT, Colors


class Button:
    """菜单按钮——支持悬停/点击动画"""

    def __init__(self, text, rect, callback, font_size=32):
        self.text = text
        self.rect = pygame.Rect(rect)
        self.callback = callback
        self.font_size = font_size

        # 动画状态
        self.hovered = False
        self.pressed = False
        self.scale = 1.0
        self.target_scale = 1.0
        self.glow_alpha = 0.0
        self.target_glow = 0.0

    def handle_event(self, event):
        """处理鼠标事件，返回是否触发了回调"""
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
            self.target_scale = 1.08 if self.hovered else 1.0
            self.target_glow = 1.0 if self.hovered else 0.0

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered:
                self.pressed = True
                self.target_scale = 0.92

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            was_pressed = self.pressed
            self.pressed = False
            self.target_scale = 1.08 if self.hovered else 1.0
            if was_pressed and self.hovered:
                if self.callback:
                    self.callback()
                return True
        return False

    def update(self, dt):
        """平滑动画过渡"""
        self.scale += (self.target_scale - self.scale) * min(dt * 12, 1.0)
        self.glow_alpha += (self.target_glow - self.glow_alpha) * min(dt * 8, 1.0)

    def draw(self, screen, font):
        """绘制按钮"""
        r = self.rect
        w, h = int(r.width * self.scale), int(r.height * self.scale)
        x = r.centerx - w // 2
        y = r.centery - h // 2

        # 发光效果
        if self.glow_alpha > 0.01:
            glow_surf = pygame.Surface((w + 20, h + 20), pygame.SRCALPHA)
            glow_rect = glow_surf.get_rect(center=(r.centerx, r.centery))
            glow_color = (100, 160, 220, int(self.glow_alpha * 80))
            pygame.draw.rect(glow_surf, glow_color,
                             (0, 0, w + 20, h + 20), border_radius=8)
            screen.blit(glow_surf, glow_rect)

        # 按钮主体
        if self.pressed:
            btn_color = Colors.BUTTON_PRESS
        elif self.hovered:
            btn_color = Colors.BUTTON_HOVER
        else:
            btn_color = Colors.BUTTON_NORMAL

        btn_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(btn_surf, btn_color, (0, 0, w, h), border_radius=6)
        pygame.draw.rect(btn_surf, Colors.PANEL_BORDER, (0, 0, w, h),
                         width=2, border_radius=6)

        # 文字
        text_surf = font.render(self.text, True, Colors.TEXT_PRIMARY)
        text_rect = text_surf.get_rect(center=(w // 2, h // 2))
        btn_surf.blit(text_surf, text_rect)

        screen.blit(btn_surf, (x, y))


class MainMenuScene(Scene):
    """主菜单场景"""

    def __init__(self, game):
        super().__init__(game)

        # 背景
        self.bg = None

        # 标题动画
        self.title_phase = 0.0  # 呼吸/闪光周期
        self.title_slide_in = 0.0  # 标题滑入进度

        # 按钮
        btn_w, btn_h = 240, 60
        btn_x = VIRTUAL_WIDTH // 2 - btn_w // 2
        start_y = VIRTUAL_HEIGHT * 0.42

        self.buttons = [
            Button("开 始 生 涯",
                   (btn_x, start_y, btn_w, btn_h),
                   self._on_start_career, 32),
            Button("狂 暴 模 式",
                   (btn_x, start_y + 90, btn_w, btn_h),
                   self._on_frenzy, 32),
            Button("荣  誉  室",
                   (btn_x, start_y + 180, btn_w, btn_h),
                   self._on_honor_room, 32),
        ]

        # 版本号
        self.version_text = "v1.0 - 开发版"

    def on_enter(self):
        super().on_enter()
        self.title_slide_in = 0.0

        # 加载背景（或占位图）
        am = self.game.asset_manager
        self.bg = am.get_background_placeholder("menu")

    def handle_event(self, event):
        for btn in self.buttons:
            btn.handle_event(event)

    def update(self, dt):
        self.title_phase += dt
        self.title_slide_in = min(1.0, self.title_slide_in + dt * 1.5)

        for btn in self.buttons:
            btn.update(dt)

    def draw(self, screen):
        # ---- 背景 ----
        if self.bg:
            screen.blit(self.bg, (0, 0))
        else:
            screen.fill(Colors.ARMY_DARK)

        # 半透明遮罩让 UI 更突出
        overlay = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        screen.blit(overlay, (0, 0))

        # ---- 标题 ----
        title_font = self.game.asset_manager.get_font(None, 64)
        title_text = "纠 察 模 拟 器"

        # 呼吸效果：轻微缩放
        breath = 1.0 + math.sin(self.title_phase * 2.5) * 0.03
        # 闪光效果：描边颜色在金色和白色之间
        flash_t = (math.sin(self.title_phase * 3.0) + 1) / 2
        glow_color = (
            int(255),
            int(200 + 55 * flash_t),
            int(30 + 150 * flash_t)
        )

        # 先将标题从上方滑入
        base_y = VIRTUAL_HEIGHT * 0.16
        if self.title_slide_in < 1.0:
            slide_offset = (1.0 - self.title_slide_in) * -60
            base_y += slide_offset

        # 多层渲染形成发光描边
        for layer in range(3, 0, -1):
            offset = layer * 2
            alpha = 80 // layer
            layer_color = (*glow_color, alpha)
            glow_surf = title_font.render(title_text, True, layer_color[:3])
            glow_surf.set_alpha(alpha)
            glow_rect = glow_surf.get_rect(
                center=(VIRTUAL_WIDTH // 2 + offset, int(base_y))
            )
            screen.blit(glow_surf, glow_rect)

        # 主标题
        main_surf = title_font.render(title_text, True, Colors.GOLD)
        main_w = int(main_surf.get_width() * breath)
        main_h = int(main_surf.get_height() * breath)
        if breath != 1.0:
            main_surf = pygame.transform.scale(main_surf, (main_w, main_h))
        main_rect = main_surf.get_rect(center=(VIRTUAL_WIDTH // 2, int(base_y)))
        screen.blit(main_surf, main_rect)

        # 副标题
        sub_font = self.game.asset_manager.get_font(None, 20)
        sub_text = sub_font.render("INSPECTOR SIMULATOR", True, Colors.TEXT_SECONDARY)
        sub_rect = sub_text.get_rect(
            center=(VIRTUAL_WIDTH // 2, int(base_y) + 42)
        )
        screen.blit(sub_text, sub_rect)

        # ---- 按钮 ----
        btn_font = self.game.asset_manager.get_font(None, 28)
        for btn in self.buttons:
            btn.draw(screen, btn_font)

        # ---- 底部版本号 ----
        ver_font = self.game.asset_manager.get_font(None, 14)
        ver_surf = ver_font.render(self.version_text, True, Colors.DARK_GRAY)
        ver_rect = ver_surf.get_rect(
            center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT - 20)
        )
        screen.blit(ver_surf, ver_rect)

        # ---- 底部提示 ----
        hint_font = self.game.asset_manager.get_font(None, 14)
        hint = hint_font.render("F11 全屏 | M 静音 | ESC 退出", True, Colors.DARK_GRAY)
        hint_rect = hint.get_rect(center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT - 5))
        screen.blit(hint, hint_rect)

    # ============================================================
    # 按钮回调
    # ============================================================
    def _on_start_career(self):
        """开始生涯 → 场景选择"""
        from src.scenes.scene_select import SceneSelectScene
        self.game.shared_data["game_mode"] = "normal"
        self.game.change_scene(SceneSelectScene(self.game))

    def _on_frenzy(self):
        """狂暴模式 → 直接进入游戏"""
        from src.scenes.gameplay import GameplayScene
        self.game.shared_data["game_mode"] = "frenzy"
        self.game.shared_data["scene_id"] = "canteen"  # 默认场景
        self.game.change_scene(GameplayScene(self.game))

    def _on_honor_room(self):
        """荣誉室"""
        from src.honor_room import HonorRoomScene
        self.game.change_scene(HonorRoomScene(self.game))
