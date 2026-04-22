"""
数据预处理工具
"""

import pandas as pd


def flatten_location_cols(df: pd.DataFrame) -> pd.DataFrame:
    """
    把 StatsBomb 的 list 型位置列拆解成 _x / _y 数值列
    处理 location, pass_end_location, carry_end_location 等
    """
    df = df.copy()
    list_cols = [c for c in df.columns if df[c].dropna().apply(lambda v: isinstance(v, list)).any()]
    for col in list_cols:
        df[col + "_x"] = df[col].apply(lambda v: v[0] if isinstance(v, list) and len(v) >= 2 else None)
        df[col + "_y"] = df[col].apply(lambda v: v[1] if isinstance(v, list) and len(v) >= 2 else None)
        df.drop(columns=[col], inplace=True)
    return df


def filter_by_period(events: pd.DataFrame, period: int) -> pd.DataFrame:
    """按比赛时段筛选（1=上半场, 2=下半场, 5=点球大战）"""
    if "period" not in events.columns:
        raise ValueError("events 中没有 period 列")
    return events[events["period"] == period].copy()


def validate_events(events: pd.DataFrame) -> dict:
    """
    数据质量检测：返回常见问题的统计摘要
    """
    report = {}
    report["total_rows"] = len(events)
    report["missing_location"] = events["location_x"].isna().sum() if "location_x" in events.columns else "location_x列不存在"
    report["event_type_counts"] = events["type"].value_counts().to_dict() if "type" in events.columns else {}
    report["teams"] = events["team"].unique().tolist() if "team" in events.columns else []
    report["periods"] = sorted(events["period"].unique().tolist()) if "period" in events.columns else []

    # 检测异常坐标
    if "location_x" in events.columns:
        out_of_bounds = (
            (events["location_x"] < 0) | (events["location_x"] > 120) |
            (events["location_y"] < 0) | (events["location_y"] > 80)
        ).sum()
        report["out_of_bounds_locations"] = int(out_of_bounds)

    return report
