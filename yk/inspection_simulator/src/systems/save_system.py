"""
纠察模拟器 - 存档系统
JSON 文件读写，自动创建，损坏容错
"""

import os
import json
from datetime import datetime


class SaveSystem:
    """存档管理器"""

    DEFAULT_SAVE = {
        "version": 1,
        "career_progress": {
            "highest_level": 1,
            "completed_levels": [],
        },
        "best_scores": {},
        "achievements": {},       # {id: {"unlocked": bool, "unlock_time": str}}
        "stats": {                # 累计统计数据
            "total_score": 0,
            "total_correct": 0,
            "total_wrong": 0,
            "total_bombs": 0,
            "total_games": 0,
            "highest_combo": 0,
            "highest_score": 0,
            "best_rating": "",
            "frenzy_best_score": 0,
            "frenzy_best_time": 0,
            "frenzy_games": 0,
            "formation_corrections": 0,
            "backpack_cup_corrections": 0,
            "scenes_played": {},
        },
        "settings": {
            "music_volume": 0.7,
            "sfx_volume": 1.0,
            "fullscreen": False,
        },
    }

    def __init__(self, save_dir):
        self.save_dir = save_dir
        self.save_path = os.path.join(save_dir, "save.json")
        self.data = None

    def load(self):
        """加载存档，不存在则创建"""
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir, exist_ok=True)

        if os.path.exists(self.save_path):
            try:
                with open(self.save_path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
                # 合并缺失的默认字段
                self._merge_defaults()
                return True
            except (json.JSONDecodeError, IOError):
                # 存档损坏——备份并创建新存档
                corrupt_path = os.path.join(self.save_dir, "save_corrupt.json")
                try:
                    os.rename(self.save_path, corrupt_path)
                except OSError:
                    pass

        # 创建默认存档
        self.data = json.loads(json.dumps(self.DEFAULT_SAVE))
        self.save()
        return False

    def _merge_defaults(self):
        """合并默认值，确保新版本字段存在"""
        def merge(default, current):
            if isinstance(default, dict):
                for k, v in default.items():
                    if k not in current:
                        current[k] = v
                    elif isinstance(v, dict):
                        merge(v, current[k])
            return current
        self.data = merge(self.DEFAULT_SAVE, self.data)

    def save(self):
        """保存存档"""
        if self.data is None:
            return
        try:
            with open(self.save_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except IOError:
            pass

    def get_achievement(self, ach_id):
        """获取成就状态"""
        return self.data.get("achievements", {}).get(ach_id, {"unlocked": False})

    def unlock_achievement(self, ach_id):
        """解锁成就并保存"""
        if ach_id not in self.data["achievements"]:
            self.data["achievements"][ach_id] = {"unlocked": False}

        if not self.data["achievements"][ach_id]["unlocked"]:
            self.data["achievements"][ach_id] = {
                "unlocked": True,
                "unlock_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
            self.save()
            return True  # 新解锁
        return False  # 已解锁

    def update_stats(self, stats_dict):
        """更新累计统计数据"""
        s = self.data["stats"]
        for key, value in stats_dict.items():
            if key in s:
                if isinstance(s[key], (int, float)):
                    s[key] += value
                elif isinstance(s[key], dict) and isinstance(value, dict):
                    s[key].update(value)
                else:
                    s[key] = max(s[key], value) if "best" in key or "highest" in key else value

        self.save()

    def get_stats(self):
        """获取统计数据"""
        return self.data.get("stats", {})

    def get_all_achievements(self):
        """获取所有成就"""
        return self.data.get("achievements", {})

    def is_achievement_unlocked(self, ach_id):
        """检查成就是否解锁"""
        ach = self.data.get("achievements", {}).get(ach_id, {})
        return ach.get("unlocked", False)
