"""
纠察模拟器 - 班长指示弹窗场景
在开始游戏前弹出卡片，展示本局重点纠治类别和特殊提醒
"""

import pygame
import random
from src.scenes.base import Scene
from src.constants import VIRTUAL_WIDTH, VIRTUAL_HEIGHT, Colors


class BriefingScene(Scene):
    """班长的指示弹窗——卡片从上方落下，显示任务简报"""

    def __init__(self, game):
        super().__init__(game)
        self.card_y = -400           # 卡片起始位置（屏幕外）
        self.target_y = VIRTUAL_HEIGHT // 2 - 200
        self.card_alpha = 0
        self.ready_to_start = False
        self.stamp_scale = 3.0       # 印章缩放
        self.typed_chars = 0         # 打字机效果计数
        self.full_text = ""
        self.type_timer = 0.0

        # 徽章/星标动画
        self.stars = []

    def on_enter(self):
        super().on_enter()
        self.card_y = -400
        self.card_alpha = 0
        self.ready_to_start = False
        self.stamp_scale = 3.0
        self.typed_chars = 0
        self.type_timer = 0.0

        # 根据场景生成班长指示内容
        scene_id = self.game.shared_data.get("scene_id", "canteen")
        self.briefing_data = self._generate_briefing(scene_id)

        # 生成飘浮星星
        self.stars = []
        for _ in range(15):
            self.stars.append({
                "x": random.randint(0, VIRTUAL_WIDTH),
                "y": random.randint(0, VIRTUAL_HEIGHT),
                "size": random.uniform(1, 3),
                "speed": random.uniform(0.2, 0.8),
                "phase": random.uniform(0, 6.28),
            })

    def _generate_briefing(self, scene_id):
        """根据场景生成班长指示和提醒内容"""
        briefings = {
            "canteen": {
                "instruction": "班长指示：本局重点纠治右手提包人员，\n该类别额外 +50 分。",
                "warning": "班长提醒：食堂附近人流密集，\n注意区分正常背包和违规背包。",
                "bonus_label": "右手提包 +50",
                "full_text": "同志们，今天我们在食堂前执行纠察任务。\n\n班长指示：本局重点纠治右手提包人员，该类别额外 +50 分。\n\n班长提醒：食堂附近人流密集，注意区分正常背包和违规背包。\n\n特殊事件：暂无。\n\n—— 认真履职，严格执纪 ——",
            },
            "statue": {
                "instruction": "班长指示：本局重点纠治队列问题，\n队列违规额外 +60 分。",
                "warning": "班长提醒：今日有首长可能路过，\n务必保持警惕，不要误纠！",
                "bonus_label": "队列问题 +60",
                "full_text": "同志们，今天我们在陈赓雕像前执行纠察任务。\n\n班长指示：本局重点纠治队列问题，队列违规额外 +60 分。\n\n班长提醒：今日有首长可能路过，务必保持警惕，不要误纠！\n\n特殊事件：首长可能路过。\n\n—— 认真履职，严格执纪 ——",
            },
            "teaching_building": {
                "instruction": "班长指示：本局重点纠治长发人员和书包水杯，\n该类别额外 +50 分。",
                "warning": "班长提醒：现在是禁骑时间段，\n骑自行车经过的人员属于违规。",
                "bonus_label": "长发/书包水杯 +50",
                "full_text": "同志们，今天我们在教学楼前执行纠察任务。\n\n班长指示：本局重点纠治长发人员和书包水杯，该类别额外 +50 分。\n\n班长提醒：现在是禁骑时间段，骑自行车经过的人员属于违规。\n\n特殊事件：禁骑时间。\n\n—— 认真履职，严格执纪 ——",
            },
        }
        return briefings.get(scene_id, briefings["canteen"])

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                if self.ready_to_start:
                    self._start_game()
                else:
                    # 快速显示全文
                    self.typed_chars = len(self.full_text)
                    self.ready_to_start = True
            elif event.key == pygame.K_ESCAPE:
                from src.scenes.scene_select import SceneSelectScene
                self.game.change_scene(SceneSelectScene(self.game))

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.ready_to_start:
                self._start_game()

    def update(self, dt):
        # 卡片下落动画
        if self.card_y < self.target_y:
            self.card_y += (self.target_y - self.card_y) * min(dt * 6, 1.0) + 20 * dt
            if abs(self.card_y - self.target_y) < 2:
                self.card_y = self.target_y

        # 透明度渐变
        self.card_alpha = min(255, self.card_alpha + 300 * dt)

        # 打字机效果
        if self.card_y >= self.target_y - 10 and self.typed_chars < len(self.full_text):
            self.type_timer += dt
            chars_per_sec = 60
            new_chars = int(self.type_timer * chars_per_sec)
            self.typed_chars = min(len(self.full_text),
                                   self.typed_chars + new_chars)
            self.type_timer = 0
            if self.typed_chars >= len(self.full_text):
                self.ready_to_start = True

        # 印章缩放动画
        if self.ready_to_start and self.stamp_scale > 1.0:
            self.stamp_scale += (1.0 - self.stamp_scale) * min(dt * 8, 1.0)

        # 星星动画
        for star in self.stars:
            star["phase"] += star["speed"] * dt
            star["alpha"] = 0.4 + 0.3 * abs(pygame.math.Vector2(0, 1).rotate(
                star["phase"] * 100).y)

    def draw(self, screen):
        # 半透明背景
        screen.fill(Colors.ARMY_DARK)

        # 飘浮星星
        for star in self.stars:
            alpha = int(star.get("alpha", 0.5) * 150)
            color = (255, 255, 200, alpha)
            star_surf = pygame.Surface((star["size"] * 3, star["size"] * 3),
                                       pygame.SRCALPHA)
            pygame.draw.circle(star_surf, color,
                               (int(star["size"] * 1.5), int(star["size"] * 1.5)),
                               int(star["size"]))
            screen.blit(star_surf, (int(star["x"]), int(star["y"])))

        # ---- 卡片主体 ----
        card_w, card_h = 700, 380
        card_x = VIRTUAL_WIDTH // 2 - card_w // 2
        card_y = int(self.card_y)

        card = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        card.set_alpha(min(255, int(self.card_alpha)))

        # 卡片背景
        pygame.draw.rect(card, (30, 35, 45), (0, 0, card_w, card_h), border_radius=12)
        pygame.draw.rect(card, Colors.PANEL_BORDER,
                         (0, 0, card_w, card_h), width=2, border_radius=12)

        # 顶部标题栏
        pygame.draw.rect(card, Colors.ARMY_GREEN,
                         (0, 0, card_w, 50), border_top_left_radius=12,
                         border_top_right_radius=12)
        title_font = self.game.asset_manager.get_font(None, 28)
        title = title_font.render("班 长 的 指 示", True, Colors.GOLD)
        title_rect = title.get_rect(center=(card_w // 2, 25))
        card.blit(title, title_rect)

        # 打字机文本
        text_font = self.game.asset_manager.get_font(None, 18)
        visible_text = self.full_text[:self.typed_chars]
        lines = visible_text.split("\n")
        y = 65
        for line in lines:
            if line.startswith("班长指示") or line.startswith("班长提醒") or line.startswith("特殊事件"):
                color = Colors.YELLOW if "指示" in line else Colors.CYAN if "提醒" in line else Colors.ORANGE
            elif line.startswith("——"):
                color = Colors.TEXT_SECONDARY
            elif line.startswith("本局重点"):
                color = Colors.GOLD
            else:
                color = Colors.TEXT_PRIMARY

            line_surf = text_font.render(line, True, color)
            card.blit(line_surf, (40, y))
            y += 26

        # 右下角印章
        if self.ready_to_start:
            stamp_text = "任务确认"
            stamp_font = self.game.asset_manager.get_font(None, 30)
            stamp_surf = stamp_font.render(stamp_text, True, Colors.RED)
            stamp_s = self.stamp_scale
            stamp_w = int(stamp_surf.get_width() * stamp_s)
            stamp_h = int(stamp_surf.get_height() * stamp_s)
            stamp_scaled = pygame.transform.scale(stamp_surf, (stamp_w, stamp_h))
            stamp_scaled = pygame.transform.rotate(stamp_scaled, -15)
            stamp_rect = stamp_scaled.get_rect(
                bottomright=(card_w - 30, card_h - 20)
            )
            card.blit(stamp_scaled, stamp_rect)

        screen.blit(card, (card_x, card_y))

        # 底部提示
        if self.ready_to_start:
            hint_font = self.game.asset_manager.get_font(None, 22)
            hint_text = "点击任意位置 或 按空格键开始任务"
            # 闪烁效果
            alpha = int(150 + 105 * abs(pygame.math.Vector2(0, 1).rotate(
                pygame.time.get_ticks() / 300).y))
            hint = hint_font.render(hint_text, True, Colors.GOLD)
            hint.set_alpha(alpha)
            hint_rect = hint.get_rect(center=(VIRTUAL_WIDTH // 2, card_y + card_h + 45))
            screen.blit(hint, hint_rect)

    def _start_game(self):
        """进入游戏"""
        from src.scenes.gameplay import GameplayScene
        self.game.change_scene(GameplayScene(self.game))
