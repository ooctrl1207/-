"""
纠察模拟器 - 载入场景
用两张运兵车图片形成纠察下车的类动画
缺失素材时用像素占位图 + 淡入淡出效果
"""

import pygame
import math
from src.scenes.base import Scene
from src.constants import VIRTUAL_WIDTH, VIRTUAL_HEIGHT, Colors


class LoadingScene(Scene):
    """载入动画场景——展示纠察从运兵车下车的过程"""

    def __init__(self, game):
        super().__init__(game)
        self.phase = 0            # 0=第一张图, 1=过渡, 2=第二张图
        self.phase_timer = 0.0
        self.transition_progress = 0.0  # 0~1 过渡进度

        # 各阶段时长
        self.PHASE0_DURATION = 1.5   # 第一张画面停留
        self.TRANSITION_DURATION = 1.2  # 过渡动画
        self.PHASE2_DURATION = 1.5   # 第二张画面停留
        self.FADE_OUT_DURATION = 0.5  # 淡出到主菜单

        # 加载两张载入画面（或占位图）
        self.slide1 = self._load_slide("loading/truck_1.png", "纠察在运兵车上")
        self.slide2 = self._load_slide("loading/truck_2.png", "纠察踏下运兵车")

        # 粒子效果——尘土
        self.dust_particles = []
        self._init_dust()

        # 字幕
        self.subtitle_alpha = 0
        self.subtitle_text = "任务开始..."

    def _load_slide(self, path, label):
        """加载载入画面，缺失时生成占位图"""
        am = self.game.asset_manager
        img = am.get_image(path, VIRTUAL_WIDTH, VIRTUAL_HEIGHT,
                           placeholder_color=(60, 70, 50), placeholder_label=label)
        return img

    def _init_dust(self):
        """初始化尘土粒子（用于下车时）"""
        import random
        for _ in range(30):
            self.dust_particles.append({
                "x": VIRTUAL_WIDTH * 0.35 + random.uniform(-30, 30),
                "y": VIRTUAL_HEIGHT * 0.65 + random.uniform(-10, 40),
                "vx": random.uniform(-20, 30),
                "vy": random.uniform(-40, -10),
                "size": random.uniform(2, 6),
                "alpha": random.uniform(0.3, 0.8),
                "speed": random.uniform(0.5, 1.5),
            })

    def _update_dust(self, dt):
        """更新尘土粒子"""
        for p in self.dust_particles:
            p["x"] += p["vx"] * dt * p["speed"]
            p["y"] += p["vy"] * dt * p["speed"]
            p["vy"] += 30 * dt  # 轻微上升
            p["alpha"] -= 0.3 * dt
            if p["alpha"] < 0:
                p["alpha"] = 0.7
                p["y"] = VIRTUAL_HEIGHT * 0.65
                import random
                p["x"] = VIRTUAL_WIDTH * 0.35 + random.uniform(-30, 30)

    def on_enter(self):
        super().on_enter()
        self.phase = 0
        self.phase_timer = 0.0

    def handle_event(self, event):
        # 载入界面可按任意键跳过
        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            self._go_to_menu()

    def update(self, dt):
        self.phase_timer += dt

        if self.phase == 0:
            # 第一张画面
            if self.phase_timer >= self.PHASE0_DURATION:
                self.phase = 1
                self.phase_timer = 0.0

        elif self.phase == 1:
            # 过渡动画（淡入淡出 + 尘土）
            self.transition_progress = min(
                1.0, self.phase_timer / self.TRANSITION_DURATION
            )
            self._update_dust(dt)
            if self.phase_timer >= self.TRANSITION_DURATION:
                self.phase = 2
                self.phase_timer = 0.0

        elif self.phase == 2:
            # 第二张画面
            self.subtitle_alpha = min(255, self.subtitle_alpha + 200 * dt)
            if self.phase_timer >= self.PHASE2_DURATION:
                self.phase = 3
                self.phase_timer = 0.0

        elif self.phase == 3:
            # 淡出
            if self.phase_timer >= self.FADE_OUT_DURATION:
                self._go_to_menu()

    def draw(self, screen):
        fade_alpha = 255
        if self.phase == 3:
            # 淡出阶段
            t = self.phase_timer / self.FADE_OUT_DURATION
            fade_alpha = int(255 * (1 - t))

        if self.phase == 0:
            # 第一张画面
            screen.blit(self.slide1, (0, 0))

        elif self.phase == 1:
            # 过渡：slide1 淡出，slide2 淡入
            t = self.transition_progress
            # 用 ease_in_out 使过渡更平滑
            et = t * t * (3 - 2 * t)

            # slide1 逐渐变暗
            darkened = self.slide1.copy()
            alpha_surf = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
            alpha_surf.set_alpha(int(255 * et))
            alpha_surf.fill(Colors.BLACK)
            screen.blit(self.slide1, (0, 0))
            screen.blit(alpha_surf, (0, 0))

            # slide2 逐渐显现
            if et > 0.3:
                self.slide2.set_alpha(int(255 * (et - 0.3) / 0.7))
            screen.blit(self.slide2, (0, 0))
            self.slide2.set_alpha(255)

            # 绘制尘土粒子
            for p in self.dust_particles:
                alpha = int(p["alpha"] * 200 * et)
                if alpha > 0:
                    color = (180, 160, 130, alpha)
                    dust_surf = pygame.Surface((int(p["size"]), int(p["size"])),
                                               pygame.SRCALPHA)
                    dust_surf.fill(color)
                    screen.blit(dust_surf, (int(p["x"]), int(p["y"])))

        else:
            # 第二张画面
            screen.blit(self.slide2, (0, 0))

        # 字幕
        if self.phase >= 2 and self.subtitle_alpha > 5:
            font = self.game.asset_manager.get_font(None, 36)
            text = font.render(self.subtitle_text, True,
                               (255, 255, 255, int(self.subtitle_alpha)))
            text.set_alpha(min(255, int(self.subtitle_alpha)))
            text_rect = text.get_rect(
                center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT * 0.85)
            )
            screen.blit(text, text_rect)

        # 整体淡出
        if fade_alpha < 255:
            fade = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
            fade.set_alpha(255 - fade_alpha)
            fade.fill(Colors.BLACK)
            screen.blit(fade, (0, 0))

        # 底部提示文字
        if self.phase <= 2:
            font = self.game.asset_manager.get_font(None, 18)
            hint = font.render("按任意键跳过", True, Colors.LIGHT_GRAY)
            hint_rect = hint.get_rect(
                center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT - 30)
            )
            # 闪烁
            alpha = int(128 + 127 * math.sin(pygame.time.get_ticks() / 500))
            hint.set_alpha(alpha)
            screen.blit(hint, hint_rect)

    def _go_to_menu(self):
        """跳转到主菜单"""
        from src.scenes.main_menu import MainMenuScene
        self.game.change_scene(MainMenuScene(self.game))
