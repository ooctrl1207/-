"""
纠察模拟器 - 动画系统
提供 Tween 补间动画、缓动函数、动画管理器
"""

import math
import random
import pygame
from enum import Enum, auto


# ================================================================
# 缓动函数
# ================================================================
class Easing:
    """缓动函数集合"""

    @staticmethod
    def linear(t):
        return t

    @staticmethod
    def ease_in_quad(t):
        return t * t

    @staticmethod
    def ease_out_quad(t):
        return 1 - (1 - t) * (1 - t)

    @staticmethod
    def ease_in_out_quad(t):
        if t < 0.5:
            return 2 * t * t
        return 1 - (-2 * t + 2) ** 2 / 2

    @staticmethod
    def ease_out_back(t):
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

    @staticmethod
    def ease_out_bounce(t):
        n1 = 7.5625
        d1 = 2.75
        if t < 1 / d1:
            return n1 * t * t
        elif t < 2 / d1:
            t -= 1.5 / d1
            return n1 * t * t + 0.75
        elif t < 2.5 / d1:
            t -= 2.25 / d1
            return n1 * t * t + 0.9375
        else:
            t -= 2.625 / d1
            return n1 * t * t + 0.984375

    @staticmethod
    def ease_in_out_back(t):
        c1 = 1.70158
        c2 = c1 * 1.525
        if t < 0.5:
            return ((2 * t) ** 2 * ((c2 + 1) * 2 * t - c2)) / 2
        return ((2 * t - 2) ** 2 * ((c2 + 1) * (t * 2 - 2) + c2) + 2) / 2


class LoopMode(Enum):
    ONCE = auto()       # 播放一次
    LOOP = auto()       # 循环
    PING_PONG = auto()  # 来回


# ================================================================
# Tween 补间动画
# ================================================================
class Tween:
    """
    通用补间动画
    在 duration 秒内将值从 start 过渡到 end
    """

    def __init__(self, start=0.0, end=1.0, duration=0.5,
                 easing=Easing.ease_out_quad, loop=LoopMode.ONCE,
                 on_complete=None):
        self.start = start
        self.end = end
        self.duration = max(0.001, duration)
        self.easing = easing
        self.loop = loop
        self.on_complete = on_complete

        self.time = 0.0
        self.value = start
        self.done = False
        self.forward = True  # ping-pong 方向

    def reset(self):
        """重置动画"""
        self.time = 0.0
        self.value = self.start
        self.done = False
        self.forward = True

    def update(self, dt):
        """更新动画，返回当前值"""
        if self.done:
            return self.value

        self.time += dt
        t = min(self.time / self.duration, 1.0)
        et = self.easing(t)

        if self.loop == LoopMode.PING_PONG and not self.forward:
            et = self.easing(1.0 - t)

        self.value = self.start + (self.end - self.start) * et

        if t >= 1.0:
            if self.loop == LoopMode.LOOP:
                self.time = 0.0
            elif self.loop == LoopMode.PING_PONG:
                self.time = 0.0
                self.forward = not self.forward
                if self.forward and self.on_complete:
                    self.on_complete()
            else:
                self.done = True
                if self.on_complete:
                    self.on_complete()

        return self.value


# ================================================================
# 动画管理器（全局单例风格）
# ================================================================
class Animator:
    """管理全局动画效果（浮动文字、粒子等）"""

    def __init__(self):
        self.active_tweens = []       # 活跃 Tween 列表
        self.floating_texts = []      # 浮动文字效果
        self.particles = []           # 粒子效果
        self.screen_shake = 0.0       # 震屏强度
        self.flash_alpha = 0.0        # 全屏闪屏透明度
        self.flash_color = (255, 255, 255)

    def update(self, dt):
        """更新所有动画"""
        # 更新 tweens
        for tw in self.active_tweens[:]:
            tw.update(dt)
            if tw.done:
                self.active_tweens.remove(tw)

        # 更新浮动文字
        for ft in self.floating_texts[:]:
            ft["time"] += dt
            ft["y"] -= ft["speed"] * dt
            ft["alpha"] = max(0, 255 * (1 - ft["time"] / ft["duration"]))
            if ft["time"] >= ft["duration"]:
                self.floating_texts.remove(ft)

        # 更新粒子
        for p in self.particles[:]:
            p["time"] += dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] += 200 * dt  # 重力
            p["alpha"] = max(0, 255 * (1 - p["time"] / p["duration"]))
            if p["time"] >= p["duration"]:
                self.particles.remove(p)

        # 衰减震屏
        if self.screen_shake > 0:
            self.screen_shake = max(0, self.screen_shake - 8 * dt)

        # 衰减闪屏
        if self.flash_alpha > 0:
            self.flash_alpha = max(0, self.flash_alpha - 3 * dt)

    def add_tween(self, start, end, duration, easing=Easing.ease_out_quad,
                  loop=LoopMode.ONCE, on_complete=None):
        """添加一个 Tween"""
        tw = Tween(start, end, duration, easing, loop, on_complete)
        self.active_tweens.append(tw)
        return tw

    def float_text(self, text, x, y, color=(255, 255, 255),
                   speed=80, duration=1.0, size=24):
        """添加浮动文字效果"""
        self.floating_texts.append({
            "text": text, "x": x, "y": y, "color": color,
            "speed": speed, "duration": duration, "time": 0,
            "alpha": 255, "size": size
        })

    def burst_particles(self, x, y, count=8, color=(255, 200, 50),
                        speed=150, duration=0.6):
        """添加爆发粒子效果"""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            spd = random.uniform(speed * 0.5, speed)
            self.particles.append({
                "x": x, "y": y,
                "vx": math.cos(angle) * spd,
                "vy": math.sin(angle) * spd,
                "color": color, "size": random.randint(2, 5),
                "duration": duration, "time": 0, "alpha": 255,
            })

    def shake_screen(self, intensity=8.0):
        """触发震屏效果"""
        self.screen_shake = max(self.screen_shake, intensity)

    def flash_screen(self, color=(255, 255, 255), alpha=0.5):
        """触发全屏闪屏"""
        self.flash_color = color
        self.flash_alpha = alpha

    def get_shake_offset(self):
        """获取震屏偏移量"""
        if self.screen_shake <= 0:
            return (0, 0)
        return (random.uniform(-s, s), random.uniform(-s, s))

    def draw_effects(self, screen):
        """绘制所有特效"""
        # 绘制粒子
        for p in self.particles:
            alpha = int(p["alpha"])
            if alpha <= 0:
                continue
            size = p["size"]
            surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*p["color"], alpha),
                               (size, size), size)
            screen.blit(surf, (int(p["x"] - size), int(p["y"] - size)))

        # 绘制浮动文字
        for ft in self.floating_texts:
            alpha = int(ft["alpha"])
            if alpha <= 0:
                continue
            font = pygame.font.Font(None, ft["size"])
            text_surf = font.render(ft["text"], True, ft["color"])
            text_surf.set_alpha(alpha)
            text_rect = text_surf.get_rect(center=(int(ft["x"]), int(ft["y"])))
            screen.blit(text_surf, text_rect)

        # 绘制闪屏
        if self.flash_alpha > 0.01:
            flash = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            flash.fill((*self.flash_color, int(self.flash_alpha * 255)))
            screen.blit(flash, (0, 0))
