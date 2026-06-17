"""
纠察模拟器 - 结算界面
显示分数、评级、评语、任务完成情况、新解锁成就
"""

import pygame
import math
from src.scenes.base import Scene
from src.constants import VIRTUAL_WIDTH, VIRTUAL_HEIGHT, Colors
from src.systems.scoring import ScoringSystem


class ResultScene(Scene):
    """结算界面——评级动画、分数滚动、成就展示"""

    def __init__(self, game):
        super().__init__(game)
        self.stats = {}
        self.rating = "F"
        self.comment = ""
        self.target_score = 1000
        self.level_cfg = {}

        # 动画状态
        self.display_score = 0       # 滚动显示的分数
        self.target_display_score = 0
        self.score_roll_speed = 2000  # 每秒滚动速度

        self.rating_revealed = False
        self.rating_scale = 3.0
        self.rating_target_scale = 1.0

        self.phase = 0              # 0=分数滚动, 1=评级揭晓, 2=任务展示, 3=完成
        self.phase_timer = 0.0

        self.missions_done = []
        self.new_achievements = []

        # 粒子背景
        self.bg_particles = []

        # 按钮
        self.buttons = []

    def on_enter(self):
        super().on_enter()

        # 获取游戏数据
        self.stats = self.game.shared_data.get("stats", {})
        self.target_score = self.game.shared_data.get("target_score", 1000)
        self.level_cfg = self.game.shared_data.get("level_cfg", {})
        game_mode = self.game.shared_data.get("game_mode", "normal")

        # 计算评级
        sc = ScoringSystem(scoring_config={
            "rating_thresholds": {
                "S": 0.95, "A": 0.85, "B": 0.70, "C": 0.55,
                "D": 0.40, "E": 0.25,
            },
            "rating_comments": {
                "S": "无冕之王！但记得退伍时提前一天走",
                "A": "你就是纠察界冉冉升起的新星！",
                "B": "眼神不错，手速还可以再练。",
                "C": "基本完成任务，但漏网之鱼有点多。",
                "D": "今天的纠察压力确实不小。",
                "E": "班长沉默了，但还愿意再给你一次机会。",
                "F": "别纠了，先把条令背熟。",
            },
        })
        # 临时设置分数以计算评级
        sc.score = self.stats.get("score", 0)
        self.rating, self.comment = sc.get_rating(self.target_score)

        # 初始化动画
        self.display_score = 0
        self.target_display_score = self.stats.get("score", 0)
        self.rating_revealed = False
        self.rating_scale = 3.0
        self.phase = 0
        self.phase_timer = 0.0

        # 背景粒子
        self.bg_particles = []
        import random
        for _ in range(40):
            self.bg_particles.append({
                "x": random.uniform(0, VIRTUAL_WIDTH),
                "y": random.uniform(0, VIRTUAL_HEIGHT),
                "size": random.uniform(1, 4),
                "speed": random.uniform(10, 40),
                "alpha": random.uniform(0.2, 0.6),
            })

        # 任务完成情况
        missions = self.level_cfg.get("missions", [])
        self.missions_done = []
        for m in missions:
            self.missions_done.append({
                "name": m.get("name", m.get("type", "?")),
                "target": m.get("target", 0),
                "current": self.stats.get("category_counts", {}).get(
                    m.get("type", ""), 0
                ),
            })

        # 成就检查
        from src.systems.save_system import SaveSystem
        from src.systems.achievement import AchievementSystem
        from src.constants import SAVES_DIR
        save_sys = SaveSystem(SAVES_DIR)
        save_sys.load()
        ach_sys = AchievementSystem(save_sys)
        self.new_achievements = ach_sys.check_unlocks(self.stats, game_mode)

        # 更新累计统计
        save_sys.update_stats({
            "total_score": self.stats.get("score", 0),
            "total_correct": self.stats.get("correct_count", 0),
            "total_wrong": self.stats.get("wrong_count", 0),
            "total_bombs": self.stats.get("bomb_count", 0),
            "total_games": 1,
            "highest_combo": self.stats.get("combo", 0),
            "highest_score": self.stats.get("score", 0),
            "best_rating": self.rating,
            "formation_corrections": self.stats.get("category_counts", {}).get("formation_order", 0),
            "backpack_cup_corrections": self.stats.get("category_counts", {}).get("backpack_cup", 0),
        })

        if game_mode == "frenzy":
            save_sys.update_stats({
                "frenzy_games": 1,
                "frenzy_best_score": self.stats.get("score", 0),
            })

        # 按钮
        btn_w, btn_h = 180, 50
        self.buttons = []
        if game_mode != "frenzy":
            btns = [
                ("下一关", self._next_level, (VIRTUAL_WIDTH // 2 - btn_w - 120, 620, btn_w, btn_h)),
                ("重玩", self._retry, (VIRTUAL_WIDTH // 2 - btn_w // 2, 620, btn_w, btn_h)),
                ("返回菜单", self._go_to_menu, (VIRTUAL_WIDTH // 2 + 120, 620, btn_w, btn_h)),
            ]
        else:
            btns = [
                ("再战狂暴", self._retry, (VIRTUAL_WIDTH // 2 - btn_w - 60, 620, btn_w, btn_h)),
                ("返回菜单", self._go_to_menu, (VIRTUAL_WIDTH // 2 + 60, 620, btn_w, btn_h)),
            ]
        for text, cb, rect in btns:
            self.buttons.append({
                "text": text, "callback": cb, "rect": pygame.Rect(rect),
                "hover": False,
            })

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            for btn in self.buttons:
                btn["hover"] = btn["rect"].collidepoint(event.pos)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for btn in self.buttons:
                if btn["hover"] and btn["callback"]:
                    btn["callback"]()
                    return

            # 点击任意位置加速/跳过
            if self.phase < 3:
                if self.phase == 0:
                    self.display_score = self.target_display_score
                    self.phase = 1
                    self.phase_timer = 0
                elif self.phase == 1:
                    self.rating_revealed = True
                    self.rating_scale = 1.0
                    self.phase = 2
                    self.phase_timer = 0
                elif self.phase == 2:
                    self.phase = 3

    def update(self, dt):
        self.phase_timer += dt

        # 背景粒子
        for p in self.bg_particles:
            p["y"] -= p["speed"] * dt
            if p["y"] < -10:
                p["y"] = VIRTUAL_HEIGHT + 10
                import random
                p["x"] = random.uniform(0, VIRTUAL_WIDTH)

        if self.phase == 0:
            # 分数滚动动画
            diff = self.target_display_score - self.display_score
            if abs(diff) > 1:
                step = self.score_roll_speed * dt
                if abs(diff) < step:
                    self.display_score = self.target_display_score
                else:
                    self.display_score += step * (1 if diff > 0 else -1)
            else:
                self.display_score = self.target_display_score
                self.phase = 1
                self.phase_timer = 0

        elif self.phase == 1:
            # 评级揭晓
            if not self.rating_revealed:
                self.rating_scale += (self.rating_target_scale - self.rating_scale) * min(dt * 5, 1.0)
                if abs(self.rating_scale - self.rating_target_scale) < 0.02:
                    self.rating_scale = 1.0
                    self.rating_revealed = True
            if self.phase_timer > 2.0:
                self.phase = 2
                self.phase_timer = 0

        elif self.phase == 2:
            if self.phase_timer > 3.0:
                self.phase = 3

    def draw(self, screen):
        # 背景
        screen.fill(Colors.ARMY_DARK)

        # 背景粒子
        for p in self.bg_particles:
            alpha = int(p["alpha"] * 150)
            color = (255, 255, 200, alpha)
            ps = pygame.Surface((int(p["size"] * 2), int(p["size"] * 2)),
                                pygame.SRCALPHA)
            pygame.draw.circle(ps, color,
                               (int(p["size"]), int(p["size"])), int(p["size"]))
            screen.blit(ps, (int(p["x"]), int(p["y"])))

        # ---- 标题 ----
        title_font = self.game.asset_manager.get_font(None, 42)
        title = title_font.render("任 务 结 束", True, Colors.GOLD)
        title_rect = title.get_rect(center=(VIRTUAL_WIDTH // 2, 50))
        screen.blit(title, title_rect)

        # ---- 分数 ----
        score_font = self.game.asset_manager.get_font(None, 64)
        score_text = score_font.render(
            f"{int(self.display_score)}", True, Colors.WHITE
        )
        score_rect = score_text.get_rect(center=(VIRTUAL_WIDTH // 2, 150))
        screen.blit(score_text, score_rect)

        score_label = self.game.asset_manager.get_font(None, 18).render(
            "最终得分", True, Colors.TEXT_SECONDARY
        )
        label_rect = score_label.get_rect(center=(VIRTUAL_WIDTH // 2, 115))
        screen.blit(score_label, label_rect)

        # ---- 评级 ----
        if self.phase >= 1:
            rating_font = self.game.asset_manager.get_font(None, 96)
            rating_colors = {
                "S": Colors.GOLD, "A": Colors.RED, "B": Colors.ORANGE,
                "C": Colors.YELLOW, "D": Colors.GREEN, "E": Colors.CYAN,
                "F": Colors.GRAY,
            }
            rating_color = rating_colors.get(self.rating, Colors.WHITE)

            rating_surf = rating_font.render(self.rating, True, rating_color)
            rw = int(rating_surf.get_width() * self.rating_scale)
            rh = int(rating_surf.get_height() * self.rating_scale)
            if self.rating_scale != 1.0:
                rating_surf = pygame.transform.scale(rating_surf, (rw, rh))
            rating_rect = rating_surf.get_rect(
                center=(VIRTUAL_WIDTH // 2 - 100, 210)
            )
            screen.blit(rating_surf, rating_rect)

            # S 级特殊光效
            if self.rating == "S" and self.rating_revealed:
                glow_alpha = int(
                    60 + 40 * math.sin(pygame.time.get_ticks() / 300)
                )
                glow = pygame.Surface((rw + 30, rh + 30), pygame.SRCALPHA)
                pygame.draw.circle(glow, (255, 215, 0, glow_alpha),
                                   (glow.get_width() // 2, glow.get_height() // 2),
                                   rw // 2)
                screen.blit(glow, (rating_rect.x - 15, rating_rect.y - 15))

        # ---- 评语 ----
        if self.phase >= 1 and self.rating_revealed:
            comment_font = self.game.asset_manager.get_font(None, 20)
            comment = comment_font.render(self.comment, True, Colors.TEXT_PRIMARY)
            comment_rect = comment.get_rect(
                center=(VIRTUAL_WIDTH // 2 + 120, 210)
            )
            screen.blit(comment, comment_rect)

        # ---- 统计详情 ----
        if self.phase >= 1:
            detail_font = self.game.asset_manager.get_font(None, 18)
            details = [
                f"正确纠治: {self.stats.get('correct_count', 0)}",
                f"误纠次数: {self.stats.get('wrong_count', 0)}",
                f"触雷次数: {self.stats.get('bomb_count', 0)}",
                f"最高连击: {self.stats.get('combo', 0)}",
            ]
            y = 270
            for detail in details:
                d = detail_font.render(detail, True, Colors.TEXT_SECONDARY)
                screen.blit(d, (VIRTUAL_WIDTH // 2 - 80, y))
                y += 26

        # ---- 任务完成 ----
        if self.phase >= 2:
            section_font = self.game.asset_manager.get_font(None, 22)
            section = section_font.render("任务完成情况", True, Colors.CYAN)
            screen.blit(section, (VIRTUAL_WIDTH // 2 - 80, 390))

            mission_font = self.game.asset_manager.get_font(None, 16)
            y = 420
            for m in self.missions_done:
                done = m["current"] >= m["target"]
                color = Colors.GREEN if done else Colors.RED
                marker = "✓" if done else "✗"
                text = mission_font.render(
                    f"{marker} {m['name']}: {min(m['current'], m['target'])}/{m['target']}",
                    True, color
                )
                screen.blit(text, (VIRTUAL_WIDTH // 2 - 120, y))
                y += 24

        # ---- 新成就 ----
        if self.phase >= 2 and self.new_achievements:
            ach_font = self.game.asset_manager.get_font(None, 20)
            ach_title = ach_font.render("新解锁成就", True, Colors.GOLD)
            screen.blit(ach_title, (VIRTUAL_WIDTH // 2 + 180, 390))

            ach_small = self.game.asset_manager.get_font(None, 15)
            y = 420
            for ach in self.new_achievements[:3]:
                text = ach_small.render(f"★ {ach['name']}", True, Colors.GOLD)
                screen.blit(text, (VIRTUAL_WIDTH // 2 + 180, y))
                y += 24

        # ---- 按钮 ----
        if self.phase >= 2:
            btn_font = self.game.asset_manager.get_font(None, 22)
            for btn in self.buttons:
                from src.systems.ui import draw_button
                draw_button(screen, btn["text"], btn["rect"], btn_font,
                            hover=btn["hover"],
                            normal_color=Colors.BUTTON_NORMAL,
                            hover_color=Colors.BUTTON_HOVER)

    # ============================================================
    # 按钮回调
    # ============================================================
    def _next_level(self):
        """进入下一关"""
        current_scene = self.game.shared_data.get("scene_id", "canteen")
        scene_order = ["canteen", "statue", "teaching_building"]
        if current_scene in scene_order:
            idx = scene_order.index(current_scene)
            if idx < len(scene_order) - 1:
                self.game.shared_data["scene_id"] = scene_order[idx + 1]
                from src.scenes.briefing import BriefingScene
                self.game.change_scene(BriefingScene(self.game))
                return
        # 没有下一关，回菜单
        self._go_to_menu()

    def _retry(self):
        """重玩本关"""
        from src.scenes.gameplay import GameplayScene
        self.game.change_scene(GameplayScene(self.game))

    def _go_to_menu(self):
        """返回主菜单"""
        from src.scenes.main_menu import MainMenuScene
        self.game.change_scene(MainMenuScene(self.game))
