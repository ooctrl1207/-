"""
纠察模拟器 - 视觉特效
粒子、浮动文字、震屏、闪屏、印章等
"""

import pygame
import random
import math
from src.constants import Colors


class EffectManager:
    """管理游戏中的视觉特效"""

    def __init__(self):
        self.floating_texts = []
        self.particles = []
        self.stamps = []         # 印章效果
        self.flash_alpha = 0.0
        self.flash_color = (255, 255, 255)
        self.shake_intensity = 0.0
        self.shake_duration = 0.0

    def update(self, dt):
        """更新所有特效"""
        # 浮动文字
        for ft in self.floating_texts[:]:
            ft["life"] -= dt
            ft["y"] -= ft["speed"] * dt
            if ft["life"] <= 0:
                self.floating_texts.remove(ft)

        # 粒子
        for p in self.particles[:]:
            p["life"] -= dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] += 300 * dt  # 重力
            if p["life"] <= 0:
                self.particles.remove(p)

        # 印章
        for s in self.stamps[:]:
            s["life"] -= dt
            s["scale"] += 3 * dt  # 逐渐放大
            if s["life"] <= 0:
                self.stamps.remove(s)

        # 闪屏衰减
        if self.flash_alpha > 0:
            self.flash_alpha = max(0, self.flash_alpha - 4 * dt)

        # 震屏衰减
        if self.shake_intensity > 0:
            self.shake_intensity = max(0, self.shake_intensity - 15 * dt)

    def add_float_text(self, text, x, y, color=(255, 255, 255),
                       speed=100, duration=1.0, size=28):
        """添加浮动文字"""
        self.floating_texts.append({
            "text": text, "x": x, "y": y, "color": color,
            "speed": speed, "life": duration, "size": size,
        })

    def add_particles(self, x, y, count=12, color=(255, 200, 50),
                      speed=200, duration=0.5):
        """添加爆发粒子"""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            spd = random.uniform(speed * 0.3, speed)
            self.particles.append({
                "x": x, "y": y,
                "vx": math.cos(angle) * spd,
                "vy": math.sin(angle) * spd,
                "color": color,
                "size": random.randint(2, 6),
                "life": duration,
            })

    def add_stamp(self, x, y, text="纠！"):
        """添加红色印章"""
        self.stamps.append({
            "text": text, "x": x, "y": y,
            "scale": 0.3, "life": 0.8,
        })

    def add_wrong_mark(self, x, y):
        """添加灰色叉号"""
        self.floating_texts.append({
            "text": "✗", "x": x, "y": y, "color": Colors.RED,
            "speed": 40, "life": 0.8, "size": 40,
        })

    def flash(self, color=(255, 255, 255), alpha=0.4):
        """触发全屏闪屏"""
        self.flash_color = color
        self.flash_alpha = alpha

    def shake(self, intensity=10.0):
        """触发震屏"""
        self.shake_intensity = max(self.shake_intensity, intensity)

    def get_shake_offset(self):
        """获取震屏偏移量"""
        if self.shake_intensity <= 0.1:
            return (0, 0)
        s = self.shake_intensity
        return (random.uniform(-s, s), random.uniform(-s, s))

    def draw(self, screen):
        """绘制所有特效"""
        shake = self.get_shake_offset()

        # 粒子
        for p in self.particles:
            alpha = max(0, min(255, int(255 * p["life"] / 0.5)))
            if alpha <= 0:
                continue
            size = int(p["size"])
            px = int(p["x"] + shake[0])
            py = int(p["y"] + shake[1])
            if size > 1:
                pygame.draw.circle(screen, (*p["color"], alpha),
                                   (px, py), size)
            else:
                screen.set_at((px, py), p["color"])

        # 浮动文字
        font_cache = {}
        for ft in self.floating_texts:
            alpha = max(0, min(255, int(255 * ft["life"])))
            if alpha <= 0:
                continue

            size = ft["size"]
            if size not in font_cache:
                font_cache[size] = pygame.font.Font(None, size)

            font = font_cache[size]
            text_surf = font.render(ft["text"], True, ft["color"])
            text_surf.set_alpha(alpha)
            text_rect = text_surf.get_rect(
                center=(int(ft["x"] + shake[0]), int(ft["y"] + shake[1]))
            )
            screen.blit(text_surf, text_rect)

        # 印章
        for s in self.stamps:
            alpha = max(0, min(255, int(255 * s["life"] / 0.8)))
            if alpha <= 0:
                continue
            font = pygame.font.Font(None, int(36 * s["scale"]))
            stamp_surf = font.render(s["text"], True, Colors.RED)
            stamp_surf.set_alpha(alpha)
            # 旋转
            rotated = pygame.transform.rotate(stamp_surf, -15)
            stamp_rect = rotated.get_rect(
                center=(int(s["x"] + shake[0]), int(s["y"] + shake[1]))
            )
            screen.blit(rotated, stamp_rect)

        # 闪屏
        if self.flash_alpha > 0.01:
            flash = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            flash.fill((*self.flash_color, int(self.flash_alpha * 255)))
            screen.blit(flash, (0, 0))
