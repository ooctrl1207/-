"""
纠察模拟器 - 游戏主场景
核心玩法：观察道路、点击违规人员、避开炸弹、完成任务
"""

import pygame
import random
import math
from src.scenes.base import Scene
from src.constants import (
    VIRTUAL_WIDTH, VIRTUAL_HEIGHT, GAMEPLAY_AREA_HEIGHT,
    INFO_PANEL_Y, INFO_PANEL_HEIGHT, Colors, Z_DEPTHS
)
from src.systems.spawn_manager import SpawnManager
from src.systems.scoring import ScoringSystem
from src.systems.ui import UIRenderer
from src.entities.effects import EffectManager


# ================================================================
# 默认配置（当 JSON 文件不存在时使用）
# ================================================================
DEFAULT_ENTITIES = {
    "person_types": [
        {"type": "normal_student", "name": "正常学员", "short_label": "学员",
         "violation": False, "violation_type": "", "speed": [100, 150],
         "placeholder_color": [80, 120, 80]},
        {"type": "backpack_normal", "name": "背包(正常)", "short_label": "背包",
         "violation": False, "violation_type": "", "speed": [90, 140],
         "placeholder_color": [85, 115, 75]},
        {"type": "left_hand_bag", "name": "左手提包(正常)", "short_label": "左提包",
         "violation": False, "violation_type": "", "speed": [95, 145],
         "placeholder_color": [90, 125, 85]},
        {"type": "long_hair", "name": "头发过长", "short_label": "长发",
         "violation": True, "violation_type": "long_hair", "speed": [100, 150],
         "placeholder_color": [80, 90, 100]},
        {"type": "right_hand_bag", "name": "右手提包", "short_label": "右提包",
         "violation": True, "violation_type": "right_hand_bag", "speed": [100, 150],
         "placeholder_color": [90, 80, 80]},
        {"type": "backpack_cup", "name": "书包放水杯", "short_label": "包+杯",
         "violation": True, "violation_type": "backpack_cup", "speed": [95, 140],
         "placeholder_color": [85, 100, 120]},
        {"type": "rank_missing", "name": "军衔掉落", "short_label": "无衔",
         "violation": True, "violation_type": "rank_missing", "speed": [100, 155],
         "placeholder_color": [100, 85, 85]},
        {"type": "bicycle", "name": "禁骑时间骑车", "short_label": "骑车",
         "violation": True, "violation_type": "bicycle", "speed": [160, 220],
         "placeholder_color": [110, 110, 90]},
    ],
    "bomb_types": [
        {"type": "senior_leader", "name": "大首长/少将", "short_label": "首长",
         "placeholder_color": [200, 170, 40], "penalty": -300},
        {"type": "old_squad_leader", "name": "六期老班长", "short_label": "老班长",
         "placeholder_color": [180, 60, 40], "penalty": -250},
        {"type": "dog_leader", "name": "路过的狗班长", "short_label": "狗班长",
         "placeholder_color": [180, 140, 80], "penalty": -200},
        {"type": "hajimi", "name": "路过的哈吉米", "short_label": "哈吉米",
         "placeholder_color": [255, 180, 100], "penalty": -150},
        {"type": "cleaner", "name": "环卫工人", "short_label": "环卫",
         "placeholder_color": [80, 160, 80], "penalty": -150},
    ],
    "formation_types": [
        {"type": "single", "name": "单人", "member_count": 1},
        {"type": "two_column", "name": "两人成列", "member_count": 2},
        {"type": "three_row", "name": "三人成路", "member_count": 3},
        {"type": "squad", "name": "四人队列", "member_count": 4},
    ],
}

DEFAULT_SCORING = {
    "correct_base": 100,
    "correct_formation": 150,
    "bonus_extra": 50,
    "wrong_penalty": -50,
    "miss_penalty": 0,
    "empty_click_cost": 0,
    "bomb_penalties": {
        "senior_leader": -300,
        "old_squad_leader": -250,
        "dog_leader": -200,
        "hajimi": -150,
        "cleaner": -150,
    },
    "combo_threshold": 5,
    "combo_bonus": 50,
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
}

DEFAULT_LEVELS = {
    "canteen": {
        "level_id": 1, "scene": "canteen", "name": "食堂前",
        "duration": 60, "target_score": 1500,
        "spawn_rate_start": 1.5, "spawn_rate_end": 0.6,
        "speed_multiplier_start": 1.0, "speed_multiplier_end": 1.6,
        "violation_prob_start": 0.35, "violation_prob_end": 0.55,
        "bomb_prob_start": 0.05, "bomb_prob_end": 0.12,
        "missions": [
            {"type": "right_hand_bag", "name": "纠治右手提包", "target": 4},
            {"type": "long_hair", "name": "纠治长发人员", "target": 3},
            {"type": "backpack_cup", "name": "纠治书包水杯", "target": 2},
        ],
        "bonus_category": "right_hand_bag",
        "bonus_label": "右手提包 +50",
        "instruction": "本局重点纠治右手提包人员",
        "warning": "食堂附近人流密集，注意区分正常背包和违规背包。",
    },
    "statue": {
        "level_id": 2, "scene": "statue", "name": "陈赓雕像前",
        "duration": 70, "target_score": 2000,
        "spawn_rate_start": 1.3, "spawn_rate_end": 0.5,
        "speed_multiplier_start": 1.1, "speed_multiplier_end": 1.8,
        "violation_prob_start": 0.4, "violation_prob_end": 0.6,
        "bomb_prob_start": 0.08, "bomb_prob_end": 0.15,
        "missions": [
            {"type": "formation_order", "name": "纠治队列错误", "target": 4},
            {"type": "right_hand_bag", "name": "纠治右手提包", "target": 3},
            {"type": "rank_missing", "name": "纠治军衔掉落", "target": 3},
        ],
        "bonus_category": "formation_order",
        "bonus_label": "队列问题 +60",
        "instruction": "本局重点纠治队列问题",
        "warning": "今日有首长可能路过，务必保持警惕，不要误纠！",
    },
    "teaching_building": {
        "level_id": 3, "scene": "teaching_building", "name": "教学楼前",
        "duration": 75, "target_score": 2500,
        "spawn_rate_start": 1.2, "spawn_rate_end": 0.45,
        "speed_multiplier_start": 1.15, "speed_multiplier_end": 1.9,
        "violation_prob_start": 0.4, "violation_prob_end": 0.6,
        "bomb_prob_start": 0.06, "bomb_prob_end": 0.14,
        "missions": [
            {"type": "long_hair", "name": "纠治长发人员", "target": 5},
            {"type": "backpack_cup", "name": "纠治书包水杯", "target": 4},
            {"type": "bicycle", "name": "纠治禁骑骑车", "target": 3},
        ],
        "bonus_category": "long_hair",
        "bonus_label": "长发 +50",
        "instruction": "本局重点纠治长发人员和书包水杯",
        "warning": "现在是禁骑时间段，骑自行车经过的人员属于违规。",
    },
}

FRENZY_CONFIG = {
    "name": "狂暴模式",
    "duration": 0,   # 0 = 无限
    "target_score": 99999,
    "spawn_rate_start": 0.35,
    "spawn_rate_end": 0.35,
    "speed_multiplier_start": 2.0,
    "speed_multiplier_end": 2.0,
    "violation_prob_start": 0.65,
    "violation_prob_end": 0.65,
    "bomb_prob_start": 0.18,
    "bomb_prob_end": 0.18,
    "missions": [
        {"type": "long_hair", "name": "纠治长发人员", "target": 8},
        {"type": "right_hand_bag", "name": "纠治右手提包", "target": 8},
        {"type": "formation_order", "name": "纠治队列错误", "target": 6},
        {"type": "backpack_cup", "name": "纠治书包水杯", "target": 6},
        {"type": "rank_missing", "name": "纠治军衔掉落", "target": 5},
    ],
    "bonus_category": "long_hair",
    "bonus_label": "长发 +50",
    "instruction": "狂暴模式：高密度、高速度、高违规率！",
    "warning": "炸弹更多、惩罚更高！坚持就是胜利！",
}


class GameplayScene(Scene):
    """核心游戏场景"""

    def __init__(self, game):
        super().__init__(game)

        # 背景图层
        self.bg_layers = {}       # z_depth → Surface
        self.bg_scroll = {}       # z_depth → scroll_x

        # 实体列表
        self.actors = []          # 单独行走的人员
        self.formations = []      # 队列

        # 系统
        self.spawn_manager = None
        self.scoring = None
        self.ui_renderer = None
        self.effects = EffectManager()

        # 游戏状态
        self.game_mode = "normal"
        self.time_left = 60.0
        self.total_time = 60.0
        self.paused = False
        self.game_over = False

        # 难度进度
        self.elapsed = 0.0

        # 鼠标光标
        self.cursor_normal = None
        self.cursor_hover = None

    def on_enter(self):
        super().on_enter()
        self.game_mode = self.game.shared_data.get("game_mode", "normal")
        scene_id = self.game.shared_data.get("scene_id", "canteen")

        # 加载关卡配置
        if self.game_mode == "frenzy":
            level_cfg = FRENZY_CONFIG
            level_cfg["scene"] = scene_id
        else:
            level_cfg = DEFAULT_LEVELS.get(scene_id, DEFAULT_LEVELS["canteen"])

        # 加载实体配置
        entities_cfg = DEFAULT_ENTITIES

        # 初始化背景
        self._init_backgrounds(scene_id)

        # 初始化生成管理器
        self.spawn_manager = SpawnManager(
            level_cfg, entities_cfg,
            self.game.asset_manager, self.game_mode
        )

        # 初始化计分系统
        self.scoring = ScoringSystem(
            scoring_config=DEFAULT_SCORING,
            missions=level_cfg.get("missions", []),
            bonus_category=level_cfg.get("bonus_category"),
        )

        # UI 渲染器
        self.ui_renderer = UIRenderer(self.game.asset_manager)

        # 时间
        self.time_left = level_cfg.get("duration", 60)
        self.total_time = max(1, self.time_left)

        # 重置状态
        self.actors.clear()
        self.formations.clear()
        self.paused = False
        self.game_over = False
        self.elapsed = 0.0
        self.effects = EffectManager()
        self.scoring.reset()

        # 存储关卡引用
        self.level_cfg = level_cfg
        self.scene_id = scene_id

    def _init_backgrounds(self, scene_id):
        """初始化多层视差背景"""
        am = self.game.asset_manager

        for z_name, zd in Z_DEPTHS.items():
            layer_w = VIRTUAL_WIDTH + 200
            layer_h = GAMEPLAY_AREA_HEIGHT
            bg = am.get_background_placeholder(scene_id, layer_w, layer_h)
            self.bg_layers[z_name] = bg
            self.bg_scroll[z_name] = 0.0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.game_over:
                    self._go_to_menu()
                else:
                    self.paused = not self.paused
            elif event.key == pygame.K_p:
                self.paused = not self.paused

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.paused or self.game_over:
                return

            # 获取点击位置（屏幕坐标）
            mouse_pos = event.pos

            # 应用震屏偏移的反向
            shake = self.effects.get_shake_offset()

            # 先检查队列点击
            clicked_entity = None
            clicked_formation = None

            for fm in reversed(self.formations):
                if not fm.alive:
                    continue
                # 检查值班员
                if fm.leader and fm.leader.alive and fm.leader.contains_point(mouse_pos):
                    clicked_entity = fm.leader
                    clicked_formation = fm
                    break
                # 检查队列成员
                for m in fm.members:
                    if m.alive and m.contains_point(mouse_pos):
                        clicked_entity = m
                        clicked_formation = fm
                        break
                if clicked_entity:
                    break
                # 检查队列整体 hitbox
                if fm.contains_point(mouse_pos):
                    clicked_formation = fm
                    if fm.members:
                        clicked_entity = fm.members[0]
                    break

            # 然后检查单人
            if clicked_entity is None:
                for actor in reversed(self.actors):
                    if actor.alive and actor.contains_point(mouse_pos):
                        clicked_entity = actor
                        break

            # 处理点击结果
            if clicked_entity and not clicked_entity.processed:
                self._handle_click(clicked_entity, clicked_formation)
            elif clicked_entity is None:
                # 点击空白
                cost = self.scoring.on_empty_click()
                if cost != 0:
                    self.effects.add_float_text(
                        str(cost), mouse_pos[0], mouse_pos[1],
                        color=Colors.LIGHT_GRAY, speed=50, duration=0.6, size=20
                    )

    def _handle_click(self, entity, formation):
        """处理点击实体后的计分和特效"""
        entity.processed = True
        x = entity.x + entity.sprite_w // 2
        y = entity.y

        if entity.is_bomb:
            # ---- 点击炸弹 ----
            penalty = self.scoring.on_bomb(entity.bomb_type)
            self.effects.flash(Colors.RED, 0.5)
            self.effects.shake(15.0)
            self.effects.add_float_text(
                str(penalty), x, y, Colors.RED, speed=60, duration=1.5, size=36
            )
            self.effects.add_particles(x, y, 20, Colors.RED, 250, 0.8)
            self.effects.add_stamp(x, y, "误纠!")

            # 播放音效
            if not self.game.muted:
                snd = self.game.asset_manager.get_sound("sfx/bomb.wav")
                if snd:
                    snd.play()

        elif entity.is_violation or (formation and formation.has_formation_violation):
            # ---- 正确纠治 ----
            vt = entity.violation_type
            is_fm = formation and formation.has_formation_violation
            if is_fm:
                vt = formation.formation_violation_type

            score_change, is_bonus = self.scoring.on_correct(vt, is_fm)

            # 特效
            color = Colors.GOLD if is_bonus else Colors.GREEN
            self.effects.flash(Colors.CORRECT_FLASH, 0.15)
            self.effects.shake(4.0)
            self.effects.add_float_text(
                f"+{score_change}", x, y, color, speed=100, duration=1.0, size=30
            )
            self.effects.add_particles(x, y, 10, Colors.GOLD, 180, 0.5)
            self.effects.add_stamp(x, y, "纠！")

            # 连击特效
            if self.scoring.combo > 0 and self.scoring.combo % 5 == 0:
                combo_text = f"连击 x{self.scoring.combo}!"
                self.effects.add_float_text(
                    combo_text, VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 3,
                    Colors.ORANGE, speed=60, duration=1.5, size=42
                )

            if not self.game.muted:
                snd = self.game.asset_manager.get_sound("sfx/correct.wav")
                if snd:
                    snd.play()

        else:
            # ---- 误纠正常人员 ----
            penalty = self.scoring.on_wrong()
            self.effects.flash((100, 100, 100), 0.15)
            self.effects.shake(5.0)
            self.effects.add_float_text(
                str(penalty), x, y, Colors.RED, speed=80, duration=1.0, size=28
            )
            self.effects.add_wrong_mark(x, y)

            if not self.game.muted:
                snd = self.game.asset_manager.get_sound("sfx/wrong.wav")
                if snd:
                    snd.play()

    def update(self, dt):
        if self.paused:
            return

        # 游戏结束
        if self.game_over:
            self.effects.update(dt)
            return

        self.elapsed += dt

        # 更新计时器（狂暴模式无限时间）
        if self.game_mode == "frenzy":
            self.time_left = 99999  # 显示用
        else:
            self.time_left -= dt

        # 生成新实体（SpawnManager.update 直接返回列表）
        new_entities = self.spawn_manager.update(dt)

        # 处理新生成的实体
        for entity in new_entities:
            if hasattr(entity, 'members'):  # Formation
                self.formations.append(entity)
            else:  # Actor
                self.actors.append(entity)

        # 更新所有实体
        for actor in self.actors[:]:
            actor.update(dt)
            # 违规对象离开屏幕 -> miss
            if not actor.alive and actor.off_screen and actor.is_violation and not actor.processed:
                self.scoring.on_miss()
            if not actor.alive:
                self.actors.remove(actor)

        for fm in self.formations[:]:
            fm.update(dt)
            if not fm.alive:
                self.formations.remove(fm)

        # 视差滚动
        for z_name, zd in Z_DEPTHS.items():
            self.bg_scroll[z_name] += 30 * zd["speed_factor"] * dt

        # 更新特效
        self.effects.update(dt)

        # 检查关卡结束（正常模式）
        if self.game_mode != "frenzy" and self.time_left <= 0:
            self._end_game()

    def draw(self, screen):
        shake = self.effects.get_shake_offset()

        # ---- 观察区域（上方 5/6） ----
        # 视差背景
        for z_name in ["far", "mid", "near"]:
            if z_name in self.bg_layers:
                bg = self.bg_layers[z_name]
                scroll = self.bg_scroll.get(z_name, 0)
                # 循环滚动
                x = -(scroll % (bg.get_width() - VIRTUAL_WIDTH))
                screen.blit(bg, (int(x) + shake[0], shake[1]))

        # 绘制所有队列
        for fm in self.formations:
            fm.draw(screen, shake)

        # 绘制所有单人
        for actor in self.actors:
            actor.draw(screen, shake)

        # 绘制特效（在观察区内）
        self.effects.draw(screen)

        # ---- 信息区（下方 1/6） ----
        self._draw_info_panel(screen)

        # ---- 暂停遮罩 ----
        if self.paused:
            self._draw_pause_overlay(screen)

        # ---- 游戏结束遮罩（在狂暴模式中显示） ----
        if self.game_over:
            self._draw_game_over(screen)

    def _draw_info_panel(self, screen):
        """绘制底部信息区"""
        missions = list(self.scoring.missions.values()) if self.scoring else []

        self.ui_renderer.draw_info_panel(
            screen,
            missions=missions,
            instruction_text=self.level_cfg.get("instruction", ""),
            warning_text=self.level_cfg.get("warning", ""),
            score=self.scoring.score if self.scoring else 0,
            combo=self.scoring.combo if self.scoring else 0,
            time_left=self.time_left,
            bonus_label=self.level_cfg.get("bonus_label", ""),
        )

    def _draw_pause_overlay(self, screen):
        """绘制暂停遮罩"""
        overlay = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

        font = self.game.asset_manager.get_font(None, 48)
        text = font.render("暂停中", True, Colors.WHITE)
        text_rect = text.get_rect(center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2 - 30))
        screen.blit(text, text_rect)

        hint = self.game.asset_manager.get_font(None, 20).render(
            "按 P 或 ESC 继续", True, Colors.LIGHT_GRAY
        )
        hint_rect = hint.get_rect(center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2 + 30))
        screen.blit(hint, hint_rect)

    def _draw_game_over(self, screen):
        """狂暴模式游戏结束"""
        overlay = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        font = self.game.asset_manager.get_font(None, 40)
        text = font.render("游戏结束", True, Colors.RED)
        text_rect = text.get_rect(center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2 - 50))
        screen.blit(text, text_rect)

        stats = self.scoring.get_stats_summary()
        info_font = self.game.asset_manager.get_font(None, 22)
        lines = [
            f"最终得分: {stats['score']}",
            f"最高连击: {stats['combo']}",
            f"正确纠治: {stats['correct_count']}",
            f"误纠次数: {stats['wrong_count']}",
            f"触雷次数: {stats['bomb_count']}",
        ]
        y = VIRTUAL_HEIGHT // 2
        for line in lines:
            s = info_font.render(line, True, Colors.TEXT_PRIMARY)
            r = s.get_rect(center=(VIRTUAL_WIDTH // 2, y))
            screen.blit(s, r)
            y += 30

        hint = info_font.render("按 ESC 返回主菜单", True, Colors.LIGHT_GRAY)
        hint_rect = hint.get_rect(center=(VIRTUAL_WIDTH // 2, y + 20))
        screen.blit(hint, hint_rect)

    def _end_game(self):
        """结束本局游戏，进入结算"""
        self.game_over = True

        # 保存游戏数据供结算使用
        self.game.shared_data["stats"] = self.scoring.get_stats_summary()
        self.game.shared_data["score"] = self.scoring.score
        self.game.shared_data["target_score"] = self.level_cfg.get("target_score", 1000)
        self.game.shared_data["level_cfg"] = self.level_cfg
        self.game.shared_data["game_mode"] = self.game_mode

        # 跳转到结算界面
        from src.scenes.result import ResultScene
        self.game.change_scene(ResultScene(self.game))

    def _go_to_menu(self):
        from src.scenes.main_menu import MainMenuScene
        self.game.change_scene(MainMenuScene(self.game))
