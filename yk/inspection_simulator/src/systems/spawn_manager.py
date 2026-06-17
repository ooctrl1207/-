"""
纠察模拟器 - 生成管理器
按关卡配置控制人员和队列的生成时机、难度曲线、违规/炸弹分配
"""

import random
from src.constants import VIRTUAL_WIDTH, Z_DEPTHS
from src.entities.actor import Actor
from src.entities.formation import Formation


class SpawnManager:
    """管理游戏中实体（人员/队列）的生成"""

    def __init__(self, level_config, entities_config, asset_manager, game_mode="normal"):
        """
        :param level_config: 关卡配置字典
        :param entities_config: 实体配置字典
        :param asset_manager: AssetManager 实例
        :param game_mode: "normal" 或 "frenzy"
        """
        self.level_config = level_config
        self.entities_config = entities_config
        self.asset_manager = asset_manager
        self.game_mode = game_mode

        # 生成计时器
        self.spawn_timer = 0.0
        self.elapsed_time = 0.0

        # 人员类型池
        self.person_types = entities_config.get("person_types", [])
        self.bomb_types = entities_config.get("bomb_types", [])
        self.formation_configs = entities_config.get("formation_types", [])

        # 难度曲线参数
        if game_mode == "frenzy":
            # 狂暴模式：初始即高难度
            self.spawn_interval = 0.3
            self.speed_multiplier = 2.0
            self.violation_probability = 0.7
            self.bomb_probability = 0.20
            self.formation_probability = 0.4
        else:
            self.spawn_interval = level_config.get("spawn_rate_start", 1.5)
            self.spawn_interval_end = level_config.get("spawn_rate_end", 0.5)
            self.speed_multiplier = level_config.get("speed_multiplier_start", 1.0)
            self.speed_multiplier_end = level_config.get("speed_multiplier_end", 1.8)
            self.violation_probability = level_config.get("violation_prob_start", 0.35)
            self.violation_prob_end = level_config.get("violation_prob_end", 0.55)
            self.bomb_probability = level_config.get("bomb_prob_start", 0.05)
            self.bomb_prob_end = level_config.get("bomb_prob_end", 0.12)
            self.formation_probability = 0.35

        self.duration = level_config.get("duration", 60)

    def update(self, dt):
        """更新计时器，返回本帧应生成的新实体列表"""
        self.elapsed_time += dt

        # 难度插值（正常模式）
        if self.game_mode == "normal" and self.duration > 0:
            progress = min(1.0, self.elapsed_time / self.duration)
            cur_interval = self.spawn_interval + (self.spawn_interval_end - self.spawn_interval) * progress
            cur_speed_mult = self.speed_multiplier + (self.speed_multiplier_end - self.speed_multiplier) * progress
            cur_v_prob = self.violation_probability + (self.violation_prob_end - self.violation_probability) * progress
            cur_b_prob = self.bomb_probability + (self.bomb_prob_end - self.bomb_probability) * progress
        else:
            # 狂暴模式或无时长——恒定高难度
            cur_interval = self.spawn_interval
            cur_speed_mult = self.speed_multiplier
            cur_v_prob = self.violation_probability
            cur_b_prob = self.bomb_probability

        self.spawn_timer += dt
        new_entities = []

        while self.spawn_timer >= cur_interval:
            self.spawn_timer -= cur_interval

            # 决定生成队形还是单人
            if random.random() < self.formation_probability:
                entity = self._spawn_formation(cur_speed_mult, cur_v_prob, cur_b_prob)
            else:
                entity = self._spawn_single(cur_speed_mult, cur_v_prob, cur_b_prob)

            if entity:
                new_entities.append(entity)

        return new_entities

    def _spawn_single(self, speed_mult, v_prob, b_prob):
        """生成单个人员"""
        # 选人员类型
        person_type = random.choice(self.person_types)
        person = dict(person_type)  # 浅拷贝，以便修改

        is_violation = False
        violation_type = ""
        is_bomb = False
        bomb_type = ""

        # 判断是否为炸弹
        if random.random() < b_prob and self.bomb_types:
            is_bomb = True
            bomb_cfg = random.choice(self.bomb_types)
            bomb_type = bomb_cfg.get("type", "")
            # 炸弹基于正常人员外观但标记为炸弹
            person["violation"] = False
        elif random.random() < v_prob:
            # 正常违规
            is_violation = True
            violation_type = person.get("violation_type", "")

        # 移动方向
        direction = random.choice([1, -1])

        # Z深度
        z_depth = random.choice(["far", "mid", "near"])

        # 应用速度倍率
        person["speed"] = [
            s * speed_mult for s in person.get("speed", [120, 180])
        ]

        actor = Actor(
            person_config=person,
            direction=direction,
            z_depth=z_depth,
            is_violation=is_violation,
            violation_type=violation_type,
            is_bomb=is_bomb,
            bomb_type=bomb_type,
            asset_manager=self.asset_manager,
        )
        return actor

    def _spawn_formation(self, speed_mult, v_prob, b_prob):
        """生成队列（2人/3人/4+人）"""
        # 选队列类型
        ft_cfg = random.choice(self.formation_configs)
        ft = ft_cfg.get("type", "single")
        member_count = ft_cfg.get("member_count", 2)

        # 选人员类型作为成员
        normal_types = [p for p in self.person_types
                        if not p.get("violation", False) and not p.get("is_bomb", False)]
        if not normal_types:
            normal_types = self.person_types

        person_type = random.choice(normal_types)
        person = dict(person_type)

        direction = random.choice([1, -1])
        z_depth = random.choice(["far", "mid", "near"])

        person["speed"] = [
            s * speed_mult for s in person.get("speed", [120, 180])
        ]

        # 生成成员
        members = []
        for i in range(member_count):
            # 每个成员可独立拥有违规
            is_v = random.random() < (v_prob * 0.4)  # 队列成员违规概率较低
            vt = person.get("violation_type", "") if is_v else ""

            member = Actor(
                person_config=dict(person),
                direction=direction,
                z_depth=z_depth,
                is_violation=is_v,
                violation_type=vt,
                is_bomb=False,
                bomb_type="",
                asset_manager=self.asset_manager,
            )
            members.append(member)

        formation = Formation(
            formation_config=ft_cfg,
            members=members,
            direction=direction,
            z_depth=z_depth,
            asset_manager=self.asset_manager,
        )

        # 如果是四人及以上队列，生成值班员
        if ft == "squad":
            leader_cfg = {
                "short_label": "值班员",
                "placeholder_color": [50, 80, 140],
                "speed": person["speed"],
                "violation": False,
                "violation_type": "",
            }
            leader = Actor(
                person_config=leader_cfg,
                direction=direction,
                z_depth=z_depth,
                is_violation=False,
                violation_type="",
                is_bomb=False,
                bomb_type="",
                asset_manager=self.asset_manager,
            )
            # 值班员站在左侧
            leader.x = members[0].x - int(60 * members[0].scale_factor)
            leader.y = members[0].y
            formation.leader = leader

        return formation

    def reset(self):
        """重置生成器"""
        self.spawn_timer = 0.0
        self.elapsed_time = 0.0
