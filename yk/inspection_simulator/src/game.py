"""
纠察模拟器 - 游戏主控制器
管理场景切换、主循环、时钟
"""

import sys
import pygame
from src.constants import VIRTUAL_WIDTH, VIRTUAL_HEIGHT, FPS, Colors
from src.scenes.loading import LoadingScene
from src.systems.asset_manager import AssetManager
from src.systems.animation import Animator


class Game:
    """游戏主控制器，管理场景栈和主循环"""

    def __init__(self):
        """初始化 pygame 和游戏窗口"""
        pygame.init()
        pygame.mixer.init()

        # 创建窗口（虚拟分辨率，允许缩放）
        self.screen = pygame.display.set_mode(
            (VIRTUAL_WIDTH, VIRTUAL_HEIGHT),
            pygame.RESIZABLE
        )
        pygame.display.set_caption("纠察模拟器 - Inspector Simulator")

        # 内部虚拟画布——所有场景绘制到此 surface，再缩放显示
        self.canvas = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT))

        self.clock = pygame.time.Clock()
        self.running = True
        self.fullscreen = False
        self.muted = False

        # 场景栈：用于管理场景切换（push/pop）
        self.scene_stack = []

        # 全局系统实例
        self.asset_manager = AssetManager()
        self.animator = Animator()

        # 游戏数据（在场景间传递）
        self.shared_data = {
            "current_level": None,
            "game_mode": None,
            "scene_id": None,
            "score": 0,
            "stats": {},
        }

        # 启动载入场景
        self.change_scene(LoadingScene(self))

    def change_scene(self, scene, push=False):
        """
        切换场景
        :param scene: 新场景实例
        :param push: 是否压栈（保留当前场景，用于弹窗叠加）
        """
        if not push and self.scene_stack:
            old = self.scene_stack.pop()
            if hasattr(old, 'on_exit'):
                old.on_exit()
        self.scene_stack.append(scene)
        # 调用场景的 on_enter 进行初始化
        if hasattr(scene, 'on_enter'):
            scene.on_enter()

    def push_scene(self, scene):
        """叠加场景（如弹窗），保留下层场景"""
        self.scene_stack.append(scene)

    def pop_scene(self):
        """弹出当前场景，回到上一层"""
        if len(self.scene_stack) > 1:
            self.scene_stack.pop()

    @property
    def current_scene(self):
        """当前活动场景"""
        return self.scene_stack[-1] if self.scene_stack else None

    def toggle_fullscreen(self):
        """切换全屏"""
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(
                (VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.RESIZABLE
            )

    def _scale_mouse_pos(self, screen_pos):
        """将屏幕坐标转换为虚拟画布坐标（1280x720）"""
        sw, sh = self.screen.get_size()
        vx = int(screen_pos[0] * VIRTUAL_WIDTH / sw)
        vy = int(screen_pos[1] * VIRTUAL_HEIGHT / sh)
        return (vx, vy)

    def run(self):
        """主游戏循环"""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # 秒为单位的时间增量

            # ---- 事件处理 ----
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                # 全局快捷键
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F11:
                        self.toggle_fullscreen()
                    elif event.key == pygame.K_m:
                        self.muted = not self.muted
                        if self.muted:
                            pygame.mixer.pause()
                        else:
                            pygame.mixer.unpause()

                # 将鼠标事件的屏幕坐标转换为虚拟画布坐标
                if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN,
                                  pygame.MOUSEBUTTONUP):
                    event = pygame.event.Event(
                        event.type,
                        pos=self._scale_mouse_pos(event.pos),
                        button=getattr(event, 'button', 0),
                        touch=getattr(event, 'touch', False),
                        window=getattr(event, 'window', None),
                    )

                # 传递给当前场景
                if self.current_scene:
                    self.current_scene.handle_event(event)

            # ---- 更新 ----
            if self.current_scene:
                self.current_scene.update(dt)

            # 更新全局动画系统
            self.animator.update(dt)

            # ---- 绘制 ----
            self.canvas.fill(Colors.BLACK)

            if self.current_scene:
                self.current_scene.draw(self.canvas)

            # 缩放画布到实际窗口大小
            scaled = pygame.transform.scale(
                self.canvas, self.screen.get_size()
            )
            self.screen.blit(scaled, (0, 0))
            pygame.display.flip()

        # 退出
        pygame.quit()
        sys.exit()
