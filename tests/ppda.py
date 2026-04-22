"""
football_analysis/metrics/ppda.py

PPDA（Passes Allowed Per Defensive Action）压迫强度指标
公式：对手在压迫区域的传球次数 ÷ 我方防守动作次数
数字越小 = 压迫越强
"""

import pandas as pd


# 防守动作类型
DEFENSIVE_ACTIONS = [
    "Tackle",
    "Interception",
    "Challenge",
    "Foul Committed",
]

# 压迫区域：对手半场（StatsBomb x > 60）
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
        ppda               : PPDA 值（保留2位小数）
        opponent_passes    : 对手传球次数
        defensive_actions  : 我方防守动作次数
        pressing_zone      : 压迫区域定义（x > 60）
    """
    # 找到对手名字
    teams = events_df["team"].unique()
    opponents = [t for t in teams if t != team]

    if len(opponents) == 0:
        raise ValueError(f"找不到 {team} 的对手")

    opponent = opponents[0]

    # 只看压迫区域内的事件
    pressing_zone = events_df[
        events_df["location"].apply(
            lambda loc: loc[0] > PRESSING_ZONE_X
            if isinstance(loc, list) else False
        )
    ]

    # 分子：对手在压迫区域内的传球次数
    opponent_passes = pressing_zone[
        (pressing_zone["team"] == opponent) &
        (pressing_zone["type"] == "Pass")
    ]

    # 分母：我方在压迫区域内的防守动作
    defensive_actions = pressing_zone[
        (pressing_zone["team"] == team) &
        (pressing_zone["type"].isin(DEFENSIVE_ACTIONS))
    ]

    n_passes  = len(opponent_passes)
    n_defense = len(defensive_actions)

    # 防守动作为零时避免除以零
    if n_defense == 0:
        ppda_value = None
    else:
        ppda_value = round(n_passes / n_defense, 2)

    return {
        "ppda":              ppda_value,
        "opponent_passes":   n_passes,
        "defensive_actions": n_defense,
        "pressing_zone":     f"x > {PRESSING_ZONE_X}",
    }