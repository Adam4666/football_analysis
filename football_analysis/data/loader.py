"""
数据加载模块 — 封装 StatsBomb 开放数据接口
所有函数都返回标准 pandas DataFrame，外部模块不需要直接接触 statsbombpy
"""

import pandas as pd
from statsbombpy import sb


def list_competitions() -> pd.DataFrame:
    """返回所有可用赛事列表"""
    return sb.competitions()


def load_match(competition_id: int, season_id: int) -> pd.DataFrame:
    """
    加载某赛季所有比赛
    示例：load_match(11, 1)  # La Liga 2005/06
    """
    return sb.matches(competition_id=competition_id, season_id=season_id)


def load_events(match_id: int) -> pd.DataFrame:
    """
    加载单场比赛的所有事件
    返回标准化的 DataFrame，包含位置列 location_x / location_y
    """
    events = sb.events(match_id=match_id)
    # 拆解 location 列表为两个独立列
    if "location" in events.columns:
        events["location_x"] = events["location"].apply(
            lambda loc: loc[0] if isinstance(loc, list) else None
        )
        events["location_y"] = events["location"].apply(
            lambda loc: loc[1] if isinstance(loc, list) else None
        )
    return events


def load_passes(match_id: int, team: str = None) -> pd.DataFrame:
    """
    加载传球事件，可按球队过滤
    """
    events = load_events(match_id)
    passes = events[events["type"] == "Pass"].copy()
    if team:
        passes = passes[passes["team"] == team]
    return passes


def load_shots(match_id: int, team: str = None) -> pd.DataFrame:
    """
    加载射门事件，可按球队过滤
    """
    events = load_events(match_id)
    shots = events[events["type"] == "Shot"].copy()
    if team:
        shots = shots[shots["team"] == team]
    return shots
