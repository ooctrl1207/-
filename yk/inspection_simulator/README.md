# 纠察模拟器 — Inspector Simulator

> 2D 伪第一人称点击找茬小游戏 | Python + pygame-ce

你是一名部队纠察，站在营区道路旁观察快速经过的人流与队列。你的任务是在移动人群中精准识别违规行为，同时避开不能纠的"炸弹"人员。

---

## 快速开始

### 1. 安装 Python

确保已安装 **Python 3.10 或以上版本**。下载地址：https://www.python.org/downloads/

安装时勾选 **"Add Python to PATH"**。

### 2. 安装依赖

打开终端（cmd 或 PowerShell），进入项目目录，执行：

```bash
pip install -r requirements.txt
```

### 3. 运行游戏

```bash
python main.py
```

---

## 操作说明

| 操作 | 按键 |
|------|------|
| 点击违规人员/队列 | 鼠标左键 |
| 暂停/继续 | P 或 ESC |
| 全屏切换 | F11 |
| 静音切换 | M |
| 返回上一级 | ESC |

---

## 游戏流程

```
载入动画 → 主菜单 → 场景选择 → 班长指示弹窗 → 游戏过程 → 结算评级 → 荣誉室
```

### 主菜单
- **开始生涯**：选择场景，按顺序闯关
- **狂暴模式**：无限高强度挑战
- **荣誉室**：查看已解锁和未解锁成就

### 游戏界面
- 上方 5/6 区域：道路观察区，人员和队列从左右经过
- 下方 1/6 区域：信息区（任务区 | 班长的指示 | 分值区）

---

## 违规类型

| 违规 | 描述 | 分值 |
|------|------|------|
| 头发过长 | 头顶黑色区域明显扩大 | +100 |
| 右手提包 | 包出现在右手侧 | +100 |
| 书包放水杯 | 背包上显示水杯 | +120 |
| 军衔掉落 | 肩章/军衔缺失 | +100 |
| 禁骑骑车 | 禁骑时间段骑自行车 | +120 |
| 队列错误 | 未"两人成列三人成路" | +150 |
| 背包占位错误 | 背包人员未站队列最后 | +150 |

## 炸弹类型（不可点击！）

| 炸弹 | 惩罚 | 触发成就 |
|------|------|----------|
| 大首长/少将 | -300 | "什么叫你把肩上带麦穗的纠了？" |
| 六期老班长 | -250 | "亲切的问候" |
| 狗班长 | -200 | "人畜不分" |
| 哈吉米 | -150 | — |
| 环卫工人 | -150 | — |

---

## 评级系统

| 评级 | 条件 | 评语 |
|------|------|------|
| S | ≥95% 目标分 | 无冕之王！但记得退伍时提前一天走 |
| A | ≥85% 目标分 | 你就是纠察界冉冉升起的新星！ |
| B | ≥70% 目标分 | 眼神不错，手速还可以再练。 |
| C | ≥55% 目标分 | 基本完成任务，但漏网之鱼有点多。 |
| D | ≥40% 目标分 | 今天的纠察压力确实不小。 |
| E | ≥25% 目标分 | 班长沉默了，但还愿意再给你一次机会。 |
| F | <25% 目标分 | 别纠了，先把条令背熟。 |

---

## 项目结构

```
inspection_simulator/
├── main.py                 # 入口文件
├── requirements.txt        # Python 依赖
├── README.md              # 本文件
├── build.bat              # PyInstaller 打包脚本
├── config/                # JSON 配置文件
│   ├── settings.json      # 窗口/音频/调试设置
│   ├── levels.json        # 关卡配置（3 个正常关卡 + 狂暴模式）
│   ├── entities.json      # 人员/炸弹/队列类型定义
│   ├── achievements.json  # 成就定义
│   └── scoring.json       # 分值/评级配置
├── saves/                 # 存档目录（首次运行自动创建）
│   └── save.json          # 游戏存档
├── assets/                # 素材文件夹（正式素材由开发组上传）
│   ├── images/
│   │   ├── loading/       # 载入动画图片
│   │   ├── backgrounds/   # 场景背景图
│   │   ├── characters/    # 人物精灵
│   │   ├── formations/    # 队列相关
│   │   ├── ui/            # 按钮/面板/图标
│   │   └── achievements/  # 成就勋章
│   ├── audio/
│   │   ├── sfx/           # 音效 (.wav)
│   │   └── music/         # 背景音乐 (.ogg)
│   └── fonts/             # 中文字体 (.ttf)
└── src/                   # 源代码
    ├── constants.py       # 常量定义
    ├── game.py            # 游戏主控制器
    ├── scenes/            # 场景模块
    │   ├── base.py        # 场景基类
    │   ├── loading.py     # 载入场景
    │   ├── main_menu.py   # 主菜单
    │   ├── scene_select.py # 场景选择
    │   ├── briefing.py    # 班长指示弹窗
    │   ├── gameplay.py    # 核心游戏
    │   └── result.py      # 结算界面
    ├── entities/          # 实体模块
    │   ├── actor.py       # 单个人员
    │   ├── formation.py   # 队列
    │   └── effects.py     # 视觉特效
    ├── systems/           # 系统模块
    │   ├── asset_manager.py  # 素材管理（占位图生成）
    │   ├── animation.py      # 动画系统
    │   ├── spawn_manager.py  # 实体生成管理
    │   ├── scoring.py        # 计分系统
    │   ├── save_system.py    # 存档系统
    │   ├── achievement.py    # 成就系统
    │   └── ui.py             # UI 渲染
    └── honor_room.py      # 荣誉室场景
```

---

## 配置文件说明

所有游戏数值都可以通过 `config/` 目录下的 JSON 文件修改，**无需改代码**：

- **settings.json**: 窗口大小、音量、调试开关
- **levels.json**: 关卡时长、目标分数、难度曲线、任务、班长指示
- **entities.json**: 人员/炸弹类型、速度、颜色、图片路径
- **achievements.json**: 成就名称、描述、解锁条件
- **scoring.json**: 各类得分/扣分值、连击奖励、评级阈值

---

## 素材替换指南

1. 将正式图片放入 `assets/images/` 对应子文件夹
2. **文件名**需与 `config/entities.json` 中 `"image"` 字段一致
3. 放好图片后重启游戏即可自动使用
4. **如果没有正式素材，游戏会自动生成像素占位图，不影响运行**

### 图片命名规范

| 文件夹 | 建议文件 | 建议尺寸 |
|--------|----------|----------|
| loading/ | truck_1.png, truck_2.png | 1280×720 |
| backgrounds/ | canteen.png, statue.png, teaching_building.png, menu.png | 1280×600 |
| characters/ | 见 entities.json 中 image 字段 | 48×96 |
| ui/ | button.png, panel.png | 任意 |
| achievements/ | 各成就勋章图标 | 64×64 |

---

## 打包为 exe

### 方法一：使用 build.bat（推荐）

双击 `build.bat` 或在终端执行：

```bash
build.bat
```

### 方法二：手动打包

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "纠察模拟器" main.py
```

打包后把 `config/`、`assets/`、`saves/` 文件夹复制到 exe 同级目录。

---

## 常见问题

### Q: 中文显示方块？
A: 将任意中文字体（如 simhei.ttf）放入 `assets/fonts/` 文件夹，或安装系统字体。

### Q: 提示 `ModuleNotFoundError: No module named 'pygame'`？
A: 先执行 `pip install pygame-ce`。如果之前安装过普通 pygame，先卸载：`pip uninstall pygame && pip install pygame-ce`

### Q: 没有图片素材怎么办？
A: 游戏会自动生成像素风占位图，无需任何外部图片即可完整运行。

### Q: 如何修改游戏数值？
A: 直接编辑 `config/` 目录下的 JSON 文件，重启游戏即可生效。

---

## 技术栈

- **语言**: Python 3.10+
- **引擎**: pygame-ce 2.5+
- **存档**: JSON
- **配置**: JSON
- **打包**: PyInstaller

---

## 开发组信息

- 版本：v1.0
- 目标平台：Windows PC
- 开发环境：VS Code + ClaudeCode

---

*—— 认真履职，严格执纪 ——*
