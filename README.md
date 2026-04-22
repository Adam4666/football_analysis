# football_analysis

足球数据分析工具库 — 基于 StatsBomb 开放数据

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 运行单场比赛分析
python scripts/run_analysis.py --match_id 3788741 --team "Barcelona"

# 运行测试
pytest tests/ -v
```

## 项目结构

```
football_analysis/
├── football_analysis/      # 核心包
│   ├── data/               # 数据加载（封装 statsbombpy）
│   │   └── loader.py       # load_events / load_passes / load_shots
│   ├── metrics/            # 指标计算
│   │   ├── xg.py           # Expected Goals
│   │   ├── ppda.py         # PPDA 压迫强度
│   │   └── xt.py           # Expected Threat
│   ├── viz/                # 可视化模板
│   │   └── plots.py        # pass_map / shot_map / heatmap / pass_network
│   └── utils/              # 工具函数
│       └── preprocessing.py
├── data/
│   ├── raw/                # 原始数据（git 忽略）
│   ├── processed/          # 处理后数据（git 忽略）
│   └── outputs/            # 图表输出（git 忽略）
├── notebooks/
│   └── 01_exploration.ipynb
├── scripts/
│   └── run_analysis.py     # 命令行入口
└── tests/
    └── test_metrics.py
```

## 核心模块

### 数据加载
```python
from football_analysis.data import load_events, load_passes, load_shots

events = load_events(match_id=3788741)
passes = load_passes(match_id=3788741, team="Barcelona")
shots  = load_shots(match_id=3788741, team="Barcelona")
```

### 指标计算
```python
from football_analysis.metrics import calculate_xg, xg_summary, calculate_ppda

shots   = calculate_xg(shots)        # 添加 xg 列
summary = xg_summary(shots)          # {'total_xg': 2.3, 'goals': 2, ...}
ppda    = calculate_ppda(events, "Barcelona")  # {'ppda': 6.2, ...}
```

### 可视化（一行生成）
```python
from football_analysis.viz import pass_map, shot_map, heatmap, pass_network

pass_map(passes, team="Barcelona", save_path="data/outputs/pass_map.png")
shot_map(shots,  team="Barcelona", save_path="data/outputs/shot_map.png")
heatmap(events,  team="Barcelona", save_path="data/outputs/heatmap.png")
pass_network(passes, team="Barcelona", save_path="data/outputs/network.png")
```

## 数据来源

StatsBomb 开放数据（免费）：https://github.com/statsbomb/open-data


