"""
football_analysis/metrics/xt.py

Expected Threat (xT) 计算模块
- build_xt_grid()  : 用历史数据构建 xT 网格（只需跑一次）
- calculate_xt()   : 给传球和带球打 xT 分数
- xt_summary()     : 汇总球员或球队的 xT 贡献
"""

import numpy as np
import pandas as pd
from pathlib import Path

GRID_X     = 16
GRID_Y     = 12
GRID_PATH  = Path(__file__).parent.parent.parent / "models" / "xt_grid.npy"


def get_cell(x, y):
    """坐标转网格位置"""
    cx = min(int(x / 120 * GRID_X), GRID_X - 1)
    cy = min(int(y / 80  * GRID_Y), GRID_Y - 1)
    return cx, cy


def build_xt_grid(match_ids, save_path=GRID_PATH, iterations=10):
    """
    用多场比赛数据构建 xT 网格（只需运行一次）

    参数
    ----
    match_ids  : list[int]，StatsBomb 比赛 ID 列表
    save_path  : 网格保存路径
    iterations : 迭代次数（默认 10，第5次后通常已收敛）

    返回
    ----
    np.ndarray，shape (GRID_X, GRID_Y)
    """
    from statsbombpy import sb

    print(f"加载 {len(match_ids)} 场比赛...")
    all_events = []
    for mid in match_ids:
        all_events.append(sb.events(match_id=mid))
    events = pd.concat(all_events, ignore_index=True)
    print(f"总事件数：{len(events)}")

    # 过滤有坐标的事件
    has_loc = events["location"].apply(lambda l: isinstance(l, list))
    events  = events[has_loc].copy()
    events["x"] = events["location"].apply(lambda l: l[0])
    events["y"] = events["location"].apply(lambda l: l[1])
    events["cx"], events["cy"] = zip(*events.apply(
        lambda r: get_cell(r["x"], r["y"]), axis=1
    ))

    # 总触球次数
    touch_counts = np.zeros((GRID_X, GRID_Y))
    for _, row in events.iterrows():
        touch_counts[row["cx"], row["cy"]] += 1

    # 射门统计
    shots = events[events["type"] == "Shot"].copy()
    shots["goal"] = (shots["shot_outcome"] == "Goal").astype(int)

    shot_counts = np.zeros((GRID_X, GRID_Y))
    goal_counts = np.zeros((GRID_X, GRID_Y))
    for _, row in shots.iterrows():
        shot_counts[row["cx"], row["cy"]] += 1
        goal_counts[row["cx"], row["cy"]] += row["goal"]

    shot_prob    = np.where(touch_counts > 0, shot_counts / touch_counts, 0)
    shot_success = np.where(shot_counts  > 0, goal_counts / shot_counts,  0)

    # 移动统计（传球 + 带球）
    moves = events[events["type"].isin(["Pass", "Carry"])].copy()

    def get_end_loc(row):
        loc = row.get("pass_end_location") if row["type"] == "Pass" \
              else row.get("carry_end_location")
        return loc if isinstance(loc, list) else None

    moves["end_loc"] = moves.apply(get_end_loc, axis=1)
    moves = moves[moves["end_loc"].notna()].copy()
    moves["end_x"] = moves["end_loc"].apply(lambda l: l[0])
    moves["end_y"] = moves["end_loc"].apply(lambda l: l[1])
    moves["end_cx"], moves["end_cy"] = zip(*moves.apply(
        lambda r: get_cell(r["end_x"], r["end_y"]), axis=1
    ))

    move_counts = np.zeros((GRID_X, GRID_Y))
    for _, row in moves.iterrows():
        move_counts[row["cx"], row["cy"]] += 1

    move_prob = np.where(touch_counts > 0, move_counts / touch_counts, 0)

    # 转移矩阵
    transition = np.zeros((GRID_X, GRID_Y, GRID_X, GRID_Y))
    for _, row in moves.iterrows():
        transition[row["cx"], row["cy"],
                   row["end_cx"], row["end_cy"]] += 1

    for cx in range(GRID_X):
        for cy in range(GRID_Y):
            total = transition[cx, cy].sum()
            if total > 0:
                transition[cx, cy] /= total

    # 迭代求解
    xt_grid = np.zeros((GRID_X, GRID_Y))
    for i in range(iterations):
        new_grid = np.zeros((GRID_X, GRID_Y))
        for cx in range(GRID_X):
            for cy in range(GRID_Y):
                shoot_val = shot_prob[cx, cy] * shot_success[cx, cy]
                move_val  = move_prob[cx, cy] * np.sum(
                    transition[cx, cy] * xt_grid
                )
                new_grid[cx, cy] = shoot_val + move_val
        xt_grid = new_grid
        print(f"迭代 {i+1}/{iterations}，最大 xT = {xt_grid.max():.4f}")

    Path(save_path).parent.mkdir(parents=True, exist_ok=True)
    np.save(save_path, xt_grid)
    print(f"xT 网格已保存到 {save_path}")
    return xt_grid


def calculate_xt(actions_df, grid_path=GRID_PATH):
    """
    给传球或带球数据打 xT 分数

    参数
    ----
    actions_df : pd.DataFrame，包含 location 和
                 pass_end_location 或 carry_end_location 的事件
    grid_path  : xT 网格文件路径

    返回
    ----
    pd.DataFrame，新增 xt 列
    """
    xt_grid = np.load(grid_path)
    df      = actions_df.copy()

    # 起点坐标
    has_loc = df["location"].apply(lambda l: isinstance(l, list))
    df      = df[has_loc].copy()
    df["x"] = df["location"].apply(lambda l: l[0])
    df["y"] = df["location"].apply(lambda l: l[1])

    # 终点坐标
    def get_end_loc(row):
        if row.get("type") == "Pass":
            loc = row.get("pass_end_location")
        else:
            loc = row.get("carry_end_location")
        return loc if isinstance(loc, list) else None

    df["end_loc"] = df.apply(get_end_loc, axis=1)
    df = df[df["end_loc"].notna()].copy()
    df["end_x"] = df["end_loc"].apply(lambda l: l[0])
    df["end_y"] = df["end_loc"].apply(lambda l: l[1])

    # 计算 xT
    def single_xt(row):
        cx,     cy     = get_cell(row["x"],     row["y"])
        end_cx, end_cy = get_cell(row["end_x"], row["end_y"])
        return xt_grid[end_cx, end_cy] - xt_grid[cx, cy]

    df["xt"] = df.apply(single_xt, axis=1)
    return df


def xt_summary(actions_df):
    """
    汇总球员 xT 贡献排名

    参数
    ----
    actions_df : pd.DataFrame，必须已经包含 xt 和 player 列

    返回
    ----
    pd.DataFrame，按 xT 总量排名的球员列表
    """
    return (
        actions_df.groupby("player")["xt"]
        .agg(
            total_xt="sum",
            actions="count",
            avg_xt="mean"
        )
        .round(4)
        .sort_values("total_xt", ascending=False)
        .reset_index()
    )
