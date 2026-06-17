"""
纠察模拟器 - 场景基类
所有场景都必须继承 Scene 并实现三个核心方法
"""

from abc import ABC, abstractmethod


class Scene(ABC):
    """场景抽象基类"""

    def __init__(self, game):
        """
        :param game: Game 实例，用于访问全局资源和切换场景
        """
        self.game = game
        self.next_scene = None  # 设置此值表示请求切换场景
        self.ready = False       # 场景是否已准备好

    @abstractmethod
    def handle_event(self, event):
        """处理 pygame 事件"""
        pass

    @abstractmethod
    def update(self, dt):
        """每帧更新逻辑
        :param dt: 帧间隔时间（秒）
        """
        pass

    @abstractmethod
    def draw(self, screen):
        """绘制场景
        :param screen: pygame Surface（虚拟画布）
        """
        pass

    def on_enter(self):
        """场景进入时调用（可选覆盖）"""
        self.ready = True

    def on_exit(self):
        """场景离开时调用（可选覆盖）"""
        pass
