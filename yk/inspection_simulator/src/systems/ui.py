"""
纠察模拟器 - UI 系统
绘制游戏画面下方的信息区（任务区、班长指示、分值区）
以及通用按钮、弹窗组件
"""

import pygame
from src.constants import (
    VIRTUAL_WIDTH, VIRTUAL_HEIGHT, INFO_PANEL_Y, INFO_PANEL_HEIGHT,
    Colors
)


class UIRenderer:
    """游戏界面 UI 渲染器"""

    def __init__(self, asset_manager):
        self.asset_manager = asset_manager
        self.font_small = asset_manager.get_font(None, 14)
        self.font_normal = asset_manager.get_font(None, 16)
        self.font_medium = asset_manager.get_font(None, 20)
        self.font_large = asset_manager.get_font(None, 28)
        self.font_huge = asset_manager.get_font(None, 36)

    def draw_info_panel(self, screen, missions, instruction_text,
                        warning_text, score, combo, time_left,
                        bonus_label=""):
        """绘制游戏下方信息区"""
        # 背景面板
        panel = pygame.Surface((VIRTUAL_WIDTH, INFO_PANEL_HEIGHT), pygame.SRCALPHA)
        panel.fill((15, 18, 25, 235))
        screen.blit(panel, (0, INFO_PANEL_Y))

        # 顶部边框线
        pygame.draw.line(screen, Colors.PANEL_BORDER,
                         (0, INFO_PANEL_Y), (VIRTUAL_WIDTH, INFO_PANEL_Y), 2)

        # 三个区域分界线
        left_w = VIRTUAL_WIDTH * 0.35
        center_w = VIRTUAL_WIDTH * 0.30
        pygame.draw.line(screen, Colors.DARK_GRAY,
                         (left_w, INFO_PANEL_Y + 8),
                         (left_w, VIRTUAL_HEIGHT - 8), 1)
        pygame.draw.line(screen, Colors.DARK_GRAY,
                         (left_w + center_w, INFO_PANEL_Y + 8),
                         (left_w + center_w, VIRTUAL_HEIGHT - 8), 1)

        # ---- 左侧：任务区 ----
        self._draw_mission_zone(screen, missions, 8, INFO_PANEL_Y + 8,
                                left_w - 16, INFO_PANEL_HEIGHT - 16)

        # ---- 中间：班长指示区 ----
        self._draw_instruction_zone(screen, instruction_text, warning_text,
                                    bonus_label,
                                    left_w + 8, INFO_PANEL_Y + 8,
                                    center_w - 16, INFO_PANEL_HEIGHT - 16)

        # ---- 右侧：分值区 ----
        self._draw_score_zone(screen, score, combo, time_left,
                              left_w + center_w + 8, INFO_PANEL_Y + 8,
                              VIRTUAL_WIDTH - left_w - center_w - 16,
                              INFO_PANEL_HEIGHT - 16)

    def _draw_mission_zone(self, screen, missions, x, y, w, h):
        """绘制任务区"""
        # 标题
        title = self.font_medium.render("任务区", True, Colors.TEXT_ACCENT)
        screen.blit(title, (x + w // 2 - title.get_width() // 2, y))

        yy = y + 28
        if not missions:
            no_mission = self.font_small.render("暂无任务", True, Colors.TEXT_SECONDARY)
            screen.blit(no_mission, (x + 5, yy))
            return

        for m in missions[:5]:  # 最多显示5条
            name = m.get("name", "???")
            current = m.get("current", 0)
            target = m.get("target", 0)
            completed = m.get("completed", False)

            # 进度文字
            color = Colors.GREEN if completed else Colors.TEXT_PRIMARY
            progress_text = f"{name} ({current}/{target})"
            text_surf = self.font_small.render(progress_text, True, color)
            screen.blit(text_surf, (x + 5, yy))

            # 进度条
            bar_y = yy + 14
            bar_w = w - 10
            bar_h = 4
            pygame.draw.rect(screen, Colors.DARK_GRAY,
                             (x + 5, bar_y, bar_w, bar_h))
            if target > 0:
                fill_w = int(bar_w * min(1.0, current / target))
                bar_color = Colors.GREEN if completed else Colors.BLUE
                pygame.draw.rect(screen, bar_color,
                                 (x + 5, bar_y, fill_w, bar_h))

            yy += 22

    def _draw_instruction_zone(self, screen, instruction, warning,
                               bonus_label, x, y, w, h):
        """绘制班长指示区"""
        title = self.font_medium.render("班长的指示", True, Colors.CYAN)
        title_rect = title.get_rect(centerx=x + w // 2, y=y)
        screen.blit(title, title_rect)

        yy = y + 28

        # 指示内容
        if instruction:
            inst_surf = self.font_small.render(instruction, True, Colors.YELLOW)
            screen.blit(inst_surf, (x + 5, yy))
            yy += 18

        # 额外加分标签
        if bonus_label:
            bonus_surf = self.font_small.render(
                f"重点加分: {bonus_label}", True, Colors.GOLD
            )
            screen.blit(bonus_surf, (x + 5, yy))
            yy += 18

        # 提醒内容
        if warning:
            warn_surf = self.font_small.render(warning, True, Colors.PINK)
            screen.blit(warn_surf, (x + 5, yy))
            yy += 18

    def _draw_score_zone(self, screen, score, combo, time_left, x, y, w, h):
        """绘制分值区"""
        title = self.font_medium.render("分值区", True, Colors.TEXT_ACCENT)
        title_rect = title.get_rect(centerx=x + w // 2, y=y)
        screen.blit(title, title_rect)

        yy = y + 28

        # 分数
        score_color = Colors.GOLD if score >= 0 else Colors.RED
        score_text = self.font_large.render(f"分数: {score}", True, score_color)
        screen.blit(score_text, (x + 8, yy))
        yy += 32

        # 连击
        if combo > 1:
            combo_color = Colors.ORANGE if combo >= 10 else Colors.TEXT_PRIMARY
            combo_text = self.font_medium.render(f"连击: {combo}", True, combo_color)
            screen.blit(combo_text, (x + 8, yy))
            yy += 26

        # 时间 / 进度条
        time_text = self.font_medium.render(
            f"剩余: {max(0, int(time_left))}秒", True,
            Colors.CYAN if time_left > 10 else Colors.RED
        )
        screen.blit(time_text, (x + 8, yy))
        yy += 30

        # 时间进度条
        bar_w = w - 16
        bar_h = 8
        pygame.draw.rect(screen, Colors.DARK_GRAY,
                         (x + 8, yy, bar_w, bar_h), border_radius=3)
        time_ratio = min(1.0, max(0, time_left / 60)) if time_left > 0 else 0
        fill_w = int(bar_w * time_ratio)
        bar_color = Colors.GREEN if time_ratio > 0.3 else Colors.RED
        pygame.draw.rect(screen, bar_color,
                         (x + 8, yy, fill_w, bar_h), border_radius=3)


def draw_button(screen, text, rect, font, hover=False, pressed=False,
                normal_color=Colors.BUTTON_NORMAL,
                hover_color=Colors.BUTTON_HOVER,
                press_color=Colors.BUTTON_PRESS):
    """通用按钮绘制"""
    r = pygame.Rect(rect)

    if pressed:
        color = press_color
    elif hover:
        color = hover_color
    else:
        color = normal_color

    pygame.draw.rect(screen, color, r, border_radius=6)
    pygame.draw.rect(screen, Colors.PANEL_BORDER, r, width=2, border_radius=6)

    text_surf = font.render(text, True, Colors.TEXT_PRIMARY)
    text_rect = text_surf.get_rect(center=r.center)
    screen.blit(text_surf, text_rect)


class Popup:
    """通用弹窗组件"""

    def __init__(self, title, content_lines, width=500, height=300):
        self.title = title
        self.content_lines = content_lines
        self.rect = pygame.Rect(
            (VIRTUAL_WIDTH - width) // 2,
            (VIRTUAL_HEIGHT - height) // 2,
            width, height
        )
        self.visible = False
        self.alpha = 0

    def show(self):
        self.visible = True
        self.alpha = 0

    def hide(self):
        self.visible = False

    def update(self, dt):
        if self.visible and self.alpha < 255:
            self.alpha = min(255, self.alpha + 400 * dt)
        elif not self.visible and self.alpha > 0:
            self.alpha = max(0, self.alpha - 400 * dt)

    def draw(self, screen, asset_manager):
        if self.alpha <= 0:
            return

        # 遮罩层
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, int(self.alpha * 0.6)))
        screen.blit(overlay, (0, 0))

        # 弹窗主体
        popup = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        popup.fill((30, 35, 45, min(255, int(self.alpha))))
        pygame.draw.rect(popup, Colors.PANEL_BORDER,
                         (0, 0, self.rect.w, self.rect.h),
                         width=2, border_radius=10)

        # 标题
        font_title = asset_manager.get_font(None, 28)
        title_surf = font_title.render(self.title, True, Colors.GOLD)
        title_rect = title_surf.get_rect(
            centerx=self.rect.w // 2, y=15
        )
        popup.blit(title_surf, title_rect)

        # 内容
        font_content = asset_manager.get_font(None, 18)
        y = 55
        for line in self.content_lines:
            line_surf = font_content.render(line, True, Colors.TEXT_PRIMARY)
            popup.blit(line_surf, (30, y))
            y += 28

        popup.set_alpha(min(255, int(self.alpha)))
        screen.blit(popup, self.rect)
