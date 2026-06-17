"""
纠察模拟器 - 计分系统
处理得分、扣分、连击、任务进度追踪
"""

from src.constants import Colors


class ScoringSystem:
    """计分与任务追踪"""

    def __init__(self, scoring_config=None, missions=None, bonus_category=None):
        """
        :param scoring_config: 计分配置字典
        :param missions: 任务列表
        :param bonus_category: 班长指示的重点加分类别
        """
        cfg = scoring_config or {}

        # 分值配置
        self.correct_base = cfg.get("correct_base", 100)
        self.correct_formation = cfg.get("correct_formation", 150)
        self.bonus_extra = cfg.get("bonus_extra", 50)      # 班长指示额外加分
        self.wrong_penalty = cfg.get("wrong_penalty", -50)
        self.miss_penalty = cfg.get("miss_penalty", 0)     # 离开屏幕未处理
        self.empty_click_cost = cfg.get("empty_click_cost", 0)

        # 炸弹惩罚
        self.bomb_penalties = cfg.get("bomb_penalties", {
            "senior_leader": -300,
            "old_squad_leader": -250,
            "dog_leader": -200,
            "hajimi": -150,
            "cleaner": -150,
        })

        # 连击系统
        self.combo_threshold = cfg.get("combo_threshold", 5)
        self.combo_bonus = cfg.get("combo_bonus", 50)

        # 评级阈值
        self.rating_thresholds = cfg.get("rating_thresholds", {
            "S": 0.95, "A": 0.85, "B": 0.70, "C": 0.55,
            "D": 0.40, "E": 0.25,
        })
        self.rating_comments = cfg.get("rating_comments", {
            "S": "无冕之王！但记得退伍时提前一天走",
            "A": "你就是纠察界冉冉升起的新星！",
            "B": "眼神不错，手速还可以再练。",
            "C": "基本完成任务，但漏网之鱼有点多。",
            "D": "今天的纠察压力确实不小。",
            "E": "班长沉默了，但还愿意再给你一次机会。",
            "F": "别纠了，先把条令背熟。",
        })

        # 班长指示
        self.bonus_category = bonus_category

        # 任务系统
        self.missions = {}
        if missions:
            for m in missions:
                self.missions[m["type"]] = {
                    "name": m.get("name", m["type"]),
                    "target": m.get("target", 5),
                    "current": 0,
                    "completed": False,
                }

        # 统计数据
        self.reset()

    def reset(self):
        """重置本局数据"""
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.correct_count = 0
        self.wrong_count = 0
        self.bomb_count = 0
        self.miss_count = 0
        self.empty_clicks = 0
        self.total_violations = 0   # 本局生成的违规总数

        # 各类别纠治计数
        self.category_counts = {}

        # 重置任务
        for m in self.missions.values():
            m["current"] = 0
            m["completed"] = False

    def on_correct(self, violation_type="", is_formation=False):
        """
        正确点击违规目标
        :param violation_type: 违规类型
        :param is_formation: 是否为队列违规
        :return: (score_change, is_bonus)
        """
        self.combo += 1
        self.max_combo = max(self.max_combo, self.combo)
        self.correct_count += 1

        # 基础分
        if is_formation:
            base = self.correct_formation
        else:
            base = self.correct_base

        # 班长指示额外加分
        is_bonus = False
        if self.bonus_category and violation_type == self.bonus_category:
            base += self.bonus_extra
            is_bonus = True

        # 连击加成
        combo_add = 0
        if self.combo > 0 and self.combo % self.combo_threshold == 0:
            combo_add = self.combo_bonus
            base += combo_add

        self.score += base

        # 更新任务进度
        if violation_type and violation_type in self.missions:
            m = self.missions[violation_type]
            if m["current"] < m["target"]:
                m["current"] += 1
                if m["current"] >= m["target"]:
                    m["completed"] = True

        # 更新类别计数
        cat = violation_type if violation_type else "unknown"
        self.category_counts[cat] = self.category_counts.get(cat, 0) + 1

        return base, is_bonus

    def on_wrong(self):
        """误纠正常人员"""
        self.combo = 0
        self.wrong_count += 1
        self.score += self.wrong_penalty
        return self.wrong_penalty

    def on_bomb(self, bomb_type=""):
        """
        点击炸弹人员
        :return: penalty_score
        """
        self.combo = 0
        self.bomb_count += 1
        penalty = self.bomb_penalties.get(bomb_type, -200)
        self.score += penalty
        return penalty

    def on_miss(self):
        """违规人员离开屏幕未处理"""
        self.miss_count += 1
        self.score += self.miss_penalty
        return self.miss_penalty

    def on_empty_click(self):
        """点击空白区域"""
        self.empty_clicks += 1
        self.score += self.empty_click_cost
        return self.empty_click_cost

    def get_rating(self, target_score=1000):
        """
        根据目标分数计算评级
        :param target_score: 关卡目标分
        :return: (rating_letter, comment)
        """
        if target_score <= 0:
            ratio = 0
        else:
            ratio = max(0, self.score / target_score)

        rating = "F"
        for letter, threshold in sorted(self.rating_thresholds.items(),
                                        key=lambda x: x[1], reverse=True):
            if ratio >= threshold:
                rating = letter
                break

        # 降级条件：误纠过多
        total_clicks = self.correct_count + self.wrong_count + self.bomb_count
        if total_clicks > 0:
            error_rate = (self.wrong_count + self.bomb_count) / total_clicks
            if error_rate > 0.3 and rating in ("S", "A"):
                # 降一级
                downgrade = {"S": "A", "A": "B", "B": "C"}
                rating = downgrade.get(rating, rating)

        comment = self.rating_comments.get(rating, "任务完成。")
        return rating, comment

    def get_stats_summary(self):
        """获取统计数据摘要"""
        return {
            "score": self.score,
            "combo": self.max_combo,
            "correct_count": self.correct_count,
            "wrong_count": self.wrong_count,
            "bomb_count": self.bomb_count,
            "miss_count": self.miss_count,
            "empty_clicks": self.empty_clicks,
            "category_counts": dict(self.category_counts),
        }
