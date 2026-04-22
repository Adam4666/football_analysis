"""
football_analysis/metrics/ppda.py

PPDA（Passes Allowed Per Defensive Action）压迫强度指标
公式：对手在压迫区域的传球次数 ÷ 我方防守动作次数
数字越小 = 压迫越强
"""

import pandas as pd

DEFENSIVE_ACTIONS = [
    "Pressure",
    "Tackle",
    "Interception",
    "Block",
    "Foul Committed",
    "Challenge",
]

PRESSING_ZONE_X = 60


def calculate_ppda(events_df, team):
    """
    计算某球队的 PPDA

    参数
    ----
    events_df : pd.DataFrame，一场比赛的所有事件
    team      : str，要计算 PPDA 的球队名

    返回
    ----
    dict：
        team                   : 球队名
        ppda                   : PPDA 值（None 表示防守动作为零）
        opponent_passes_allowed: 对手传球次数
        defensive_actions      : 我方防守动作次数
        pressing_zone          : 压迫区域定义
    """
    teams     = events_df["team"].dropna().unique()
    opponents = [t for t in teams if t != team]

    if len(opponents) == 0:
        raise ValueError(f"找不到 {team} 的对手")

    opponent = opponents[0]

    # 只保留 location 是列表的行（过滤 NaN）
    has_location = events_df["location"].apply(
        lambda loc: isinstance(loc, list)
    )
    valid_events = events_df[has_location].copy()

    # 提取 x 坐标
    valid_events["loc_x"] = valid_events["location"].apply(
        lambda loc: loc[0]
    )

    # 压迫区域：x > 60
    pressing = valid_events[valid_events["loc_x"] > PRESSING_ZONE_X]

    # 分子：对手传球
    opponent_passes = pressing[
        (pressing["team"] == opponent) &
        (pressing["type"] == "Pass")
    ]

    # 分母：我方防守动作
    defensive_actions = pressing[
        (pressing["team"] == team) &
        (pressing["type"].isin(DEFENSIVE_ACTIONS))
    ]

    n_passes  = len(opponent_passes)
    n_defense = len(defensive_actions)

    ppda_value = round(n_passes / n_defense, 2) if n_defense > 0 else None

    return {
        "team":                    team,
        "ppda":                    ppda_value,
        "opponent_passes_allowed": n_passes,
        "defensive_actions":       n_defense,
        "pressing_zone":           f"x > {PRESSING_ZONE_X}",
    }
