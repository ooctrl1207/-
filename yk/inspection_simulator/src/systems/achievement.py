"""
纠察模拟器 - 成就系统
监听统计数据并解锁成就，管理成就弹窗队列
"""

import pygame
from src.constants import VIRTUAL_WIDTH, Colors


# 成就定义（默认配置）
DEFAULT_ACHIEVEMENTS = [
    {
        "id": "old_squad_leader",
        "name": "亲切的问候",
        "desc": "你成功收获了一次来自老班长的亲切问候。",
        "hint": "误纠六期老班长 1 次",
        "icon_color": [180, 60, 40],
    },
    {
        "id": "senior_leader",
        "name": "什么叫你把肩上带麦穗的纠了？",
        "desc": "有些肩章，真的不能乱点。",
        "hint": "误纠大首长/少将 1 次",
        "icon_color": [200, 170, 40],
    },
    {
        "id": "dog_leader",
        "name": "人畜不分",
        "desc": "纠察的眼神，需要重新校准。",
        "hint": "点击路过的狗班长 1 次",
        "icon_color": [180, 140, 80],
    },
    {
        "id": "s_rank",
        "name": "纠察之王",
        "desc": "无冕之王，正式登上荣誉墙。",
        "hint": "首次在任意正常关卡获得S级评价",
        "icon_color": [255, 200, 50],
    },
    {
        "id": "combo_20",
        "name": "火眼金睛",
        "desc": "没有一个违规能逃过你的眼睛。",
        "hint": "单局连续正确点击 20 次",
        "icon_color": [255, 100, 50],
    },
    {
        "id": "formation_50",
        "name": "队列克星",
        "desc": "两人成列，三人成路，记牢了。",
        "hint": "累计纠治 50 次队列问题",
        "icon_color": [60, 120, 200],
    },
    {
        "id": "backpack_cup_30",
        "name": "包上别放杯",
        "desc": "水杯有水杯该待的地方。",
        "hint": "累计纠治 30 次书包水杯问题",
        "icon_color": [80, 180, 200],
    },
    {
        "id": "frenzy_first",
        "name": "狂暴初体验",
        "desc": "欢迎来到真正的人流高峰。",
        "hint": "首次进入狂暴模式并完成一局",
        "icon_color": [200, 80, 200],
    },
]


class AchievementSystem:
    """成就系统——检查解锁条件并管理弹窗"""

    def __init__(self, save_system, achievements_def=None):
        self.save = save_system
        self.definitions = achievements_def or DEFAULT_ACHIEVEMENTS
        self.popup_queue = []  # 待显示的成就弹窗
        self.current_popup = None
        self.popup_timer = 0.0
        self.POPUP_DURATION = 4.0

    def check_unlocks(self, game_stats, game_mode="normal"):
        """
        检查并解锁成就
        :param game_stats: 本局统计数据
        :param game_mode: 游戏模式
        :return: 新解锁的成就列表
        """
        newly_unlocked = []
        stats = self.save.get_stats()

        # 检查每个成就条件
        for ach in self.definitions:
            ach_id = ach["id"]
            if self.save.is_achievement_unlocked(ach_id):
                continue

            unlocked = False

            if ach_id == "old_squad_leader":
                unlocked = stats.get("total_bombs", 0) >= 1
            elif ach_id == "senior_leader":
                unlocked = stats.get("total_bombs", 0) >= 1
            elif ach_id == "dog_leader":
                unlocked = stats.get("total_bombs", 0) >= 1
            elif ach_id == "s_rank":
                unlocked = stats.get("best_rating", "") == "S"
            elif ach_id == "combo_20":
                unlocked = game_stats.get("combo", 0) >= 20
            elif ach_id == "formation_50":
                unlocked = stats.get("formation_corrections", 0) >= 50
            elif ach_id == "backpack_cup_30":
                unlocked = stats.get("backpack_cup_corrections", 0) >= 30
            elif ach_id == "frenzy_first":
                unlocked = game_mode == "frenzy" and stats.get("frenzy_games", 0) >= 1

            if unlocked:
                self.save.unlock_achievement(ach_id)
                newly_unlocked.append(ach)

        # 加入弹窗队列
        for ach in newly_unlocked:
            self.popup_queue.append(ach)

        return newly_unlocked

    def update(self, dt):
        """更新弹窗计时"""
        if self.current_popup:
            self.popup_timer -= dt
            if self.popup_timer <= 0:
                self.current_popup = None

        # 显示下一个弹窗
        if self.current_popup is None and self.popup_queue:
            self.current_popup = self.popup_queue.pop(0)
            self.popup_timer = self.POPUP_DURATION

    def draw_popup(self, screen):
        """绘制成就弹窗（右上角滑入）"""
        if self.current_popup is None:
            return

        ach = self.current_popup
        w, h = 320, 100
        x = VIRTUAL_WIDTH - w - 20
        y = 20

        # 卡片背景
        card = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(card, (20, 25, 35, 240), (0, 0, w, h), border_radius=10)
        pygame.draw.rect(card, Colors.GOLD, (0, 0, w, h), width=2, border_radius=10)

        # 成就图标（彩色方块）
        icon_color = ach.get("icon_color", [200, 200, 50])
        pygame.draw.rect(card, icon_color, (15, 15, 50, 50), border_radius=5)
        pygame.draw.rect(card, Colors.GOLD, (15, 15, 50, 50), width=1, border_radius=5)

        # 图标内文字
        icon_font = pygame.font.Font(None, 24)
        icon_text = icon_font.render("★", True, Colors.GOLD)
        card.blit(icon_text, (28, 28))

        # 成就名称
        name_font = pygame.font.Font(None, 22)
        name = name_font.render(ach["name"], True, Colors.GOLD)
        card.blit(name, (80, 18))

        # 描述
        desc_font = pygame.font.Font(None, 14)
        desc = desc_font.render(ach["desc"], True, Colors.TEXT_SECONDARY)
        card.blit(desc, (80, 44))

        # "成就解锁!" 标签
        unlock_font = pygame.font.Font(None, 16)
        unlock = unlock_font.render("成就解锁!", True, Colors.GREEN)
        card.blit(unlock, (80, 65))

        screen.blit(card, (x, y))
