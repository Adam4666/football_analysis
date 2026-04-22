"""
football_analysis/utils/data_quality.py

数据质量检测模块
- check_quality()      : 运行完整质量检测，返回报告
- check_missing()      : 检测关键列的缺失情况
- check_coordinates()  : 检测坐标越界
- check_xg_range()     : 检测 xG 值是否在合理范围
- check_logic()        : 检测逻辑矛盾
- check_duration()     : 检测持续时间异常
"""

import pandas as pd
import numpy as np



# 关键列：这些列缺失是真正的数据问题
CRITICAL_COLUMNS = [
    "type", "team", "player", "location",
    "timestamp", "period", "minute", "second"
]

# 系统事件：这些事件类型没有 player 或 location 是正常的
SYSTEM_EVENT_TYPES = [
    "Half Start", "Half End", "Starting XI",
    "Tactical Shift", "Substitution",
    "Injury Stoppage", "Player Off", "Player On",
    "Bad Behaviour", "Referee Ball-Drop",
    "Error", "Video Resume", "50/50"
]

# 球场边界
PITCH_X_MIN, PITCH_X_MAX = 0, 120
PITCH_Y_MIN, PITCH_Y_MAX = 0, 80

# 持续时间阈值（秒）
MAX_CARRY_DURATION  = 15
MAX_PASS_DURATION   = 10
MAX_EVENT_DURATION  = 20


def check_missing(events_df):
    """
    检测关键列的缺失情况

    返回
    ----
    dict：
        critical_missing : 关键列缺失数量
        critical_rate    : 关键列缺失比例
        details          : 每列的缺失详情
    """
    total = len(events_df)
    details = {}

    # 排除系统事件，这些事件没有 player/location 是正常的
    non_system = events_df[
        ~events_df["type"].isin(SYSTEM_EVENT_TYPES)
    ] if "type" in events_df.columns else events_df
    total_ns = len(non_system)

    for col in CRITICAL_COLUMNS:
        if col not in events_df.columns:
            details[col] = {"missing": total, "rate": 1.0,
                           "status": "列不存在"}
            continue

        # player 和 location 只检测非系统事件
        if col in ["player", "location"]:
            missing = non_system[col].isna().sum()
            rate    = missing / total_ns if total_ns > 0 else 0
        else:
            missing = events_df[col].isna().sum()
            rate    = missing / total if total > 0 else 0

        status  = "正常" if missing == 0 else \
                  "警告" if rate < 0.05 else "严重"

        details[col] = {
            "missing": int(missing),
            "rate":    round(rate, 4),
            "status":  status
        }

    critical_missing = sum(
        v["missing"] for v in details.values()
    )

    return {
        "critical_missing": critical_missing,
        "critical_rate":    round(critical_missing /
                                  (total * len(CRITICAL_COLUMNS)), 4),
        "details":          details
    }


def check_coordinates(events_df):
    """
    检测坐标越界事件

    返回
    ----
    dict：
        total_with_location : 有坐标的事件数
        out_of_bounds       : 越界事件数
        out_of_bounds_rate  : 越界比例
        examples            : 越界事件样例
    """
    has_loc = events_df["location"].apply(
        lambda l: isinstance(l, list)
    )
    valid = events_df[has_loc].copy()
    valid["_x"] = valid["location"].apply(lambda l: l[0])
    valid["_y"] = valid["location"].apply(lambda l: l[1])

    oob = valid[
        (valid["_x"] < PITCH_X_MIN) |
        (valid["_x"] > PITCH_X_MAX) |
        (valid["_y"] < PITCH_Y_MIN) |
        (valid["_y"] > PITCH_Y_MAX)
    ]

    examples = []
    if len(oob) > 0:
        for _, row in oob.head(3).iterrows():
            examples.append({
                "type": row["type"],
                "x":    row["_x"],
                "y":    row["_y"],
                "team": row.get("team", "Unknown")
            })

    return {
        "total_with_location": int(has_loc.sum()),
        "out_of_bounds":       int(len(oob)),
        "out_of_bounds_rate":  round(len(oob) / len(valid), 4)
                               if len(valid) > 0 else 0,
        "examples":            examples
    }


def check_xg_range(events_df):
    """
    检测 xG 值是否在 [0, 1] 范围内

    返回
    ----
    dict：
        total_shots    : 总射门数
        xg_missing     : xG 缺失数
        xg_out_range   : xG 超出范围数
        xg_min / max   : xG 的实际范围
        status         : 正常 / 警告
    """
    shots = events_df[events_df["type"] == "Shot"].copy()

    if "shot_statsbomb_xg" not in shots.columns or len(shots) == 0:
        return {
            "total_shots":  0,
            "xg_missing":   0,
            "xg_out_range": 0,
            "status":       "无射门数据"
        }

    xg_missing   = shots["shot_statsbomb_xg"].isna().sum()
    xg_valid     = shots["shot_statsbomb_xg"].dropna()
    xg_out_range = int(((xg_valid < 0) | (xg_valid > 1)).sum())

    return {
        "total_shots":  int(len(shots)),
        "xg_missing":   int(xg_missing),
        "xg_out_range": xg_out_range,
        "xg_min":       round(float(xg_valid.min()), 4)
                        if len(xg_valid) > 0 else None,
        "xg_max":       round(float(xg_valid.max()), 4)
                        if len(xg_valid) > 0 else None,
        "status":       "正常" if xg_out_range == 0 else "警告"
    }


def check_logic(events_df):
    """
    检测逻辑矛盾

    检测项：
    1. 用 type==Goal 统计进球会漏掉所有进球
    2. 传球成功但没有接收者
    3. 射门进球但无坐标

    返回
    ----
    dict：各项逻辑检测结果
    """
    passes = events_df[events_df["type"] == "Pass"]
    shots  = events_df[events_df["type"] == "Shot"]

    # 检测1：type==Goal 是否存在
    type_goal_count = int(
        (events_df["type"] == "Goal").sum()
    )
    shot_goal_count = int(
        (shots["shot_outcome"] == "Goal").sum()
    ) if "shot_outcome" in shots.columns else 0

    # 检测2：传球成功但没有接收者
    completed_passes = passes[passes["pass_outcome"].isna()]
    no_recipient     = completed_passes[
        completed_passes["pass_recipient"].isna()
    ]

    # 检测3：射门进球但无坐标
    goals = shots[shots["shot_outcome"] == "Goal"] \
            if "shot_outcome" in shots.columns \
            else pd.DataFrame()
    goals_no_loc = goals[
        ~goals["location"].apply(lambda l: isinstance(l, list))
    ] if len(goals) > 0 else pd.DataFrame()

    return {
        "type_goal_exists":       type_goal_count > 0,
        "type_goal_count":        type_goal_count,
        "shot_goal_count":        shot_goal_count,
        "goal_count_warning":     type_goal_count != shot_goal_count,
        "completed_no_recipient": int(len(no_recipient)),
        "goals_no_location":      int(len(goals_no_loc)),
        "status": "正常" if (
            len(no_recipient) == 0 and len(goals_no_loc) == 0
        ) else "警告"
    }


def check_duration(events_df):
    """
    检测持续时间异常

    返回
    ----
    dict：各类事件的异常持续时间统计
    """
    if "duration" not in events_df.columns:
        return {"status": "无 duration 列"}

    results   = {}
    anomalies = []

    thresholds = {
        "Carry": MAX_CARRY_DURATION,
        "Pass":  MAX_PASS_DURATION,
    }

    for event_type, threshold in thresholds.items():
        subset = events_df[
            (events_df["type"] == event_type) &
            (events_df["duration"].notna())
        ]
        if len(subset) == 0:
            continue

        abnormal = subset[subset["duration"] > threshold]
        results[event_type] = {
            "total":      int(len(subset)),
            "abnormal":   int(len(abnormal)),
            "max_duration": round(float(subset["duration"].max()), 3),
            "threshold":  threshold
        }

        for _, row in abnormal.iterrows():
            anomalies.append({
                "type":     event_type,
                "duration": round(float(row["duration"]), 3),
                "player":   row.get("player", "Unknown"),
                "team":     row.get("team", "Unknown"),
                "minute":   row.get("minute", "?")
            })

    return {
        "results":   results,
        "anomalies": anomalies,
        "status":    "正常" if len(anomalies) == 0 else "警告"
    }


def check_quality(events_df, match_id=None):
    """
    运行完整质量检测

    参数
    ----
    events_df : pd.DataFrame，一场比赛的所有事件
    match_id  : int，比赛 ID（用于报告标题）

    返回
    ----
    dict：完整质量报告
    """
    report = {
        "match_id":   match_id,
        "total_events": len(events_df),
        "missing":    check_missing(events_df),
        "coordinates": check_coordinates(events_df),
        "xg_range":   check_xg_range(events_df),
        "logic":      check_logic(events_df),
        "duration":   check_duration(events_df),
    }

    # 整体状态
    statuses = [
        report["coordinates"]["out_of_bounds"] == 0,
        report["xg_range"].get("xg_out_range", 0) == 0,
        report["logic"]["status"] == "正常",
        report["duration"]["status"] == "正常",
        report["missing"]["critical_missing"] == 0,
    ]
    report["overall_status"] = "通过" if all(statuses) else "有警告"

    return report


def print_report(report):
    """格式化打印质量报告"""
    print(f"\n{'='*50}")
    print(f"比赛 ID：{report['match_id']}  "
          f"总事件数：{report['total_events']}  "
          f"整体状态：{report['overall_status']}")
    print(f"{'='*50}")

    # 缺失值
    crit = report["missing"]["critical_missing"]
    print(f"\n[缺失值]  关键列缺失：{crit} 个  "
          f"{'✓' if crit == 0 else '⚠'}")

    # 坐标
    oob = report["coordinates"]["out_of_bounds"]
    print(f"[坐标]    越界事件：{oob} 个  "
          f"{'✓' if oob == 0 else '⚠'}")
    if oob > 0:
        for ex in report["coordinates"]["examples"]:
            print(f"          → {ex['type']} x={ex['x']} y={ex['y']}")

    # xG
    xg = report["xg_range"]
    print(f"[xG]      射门 {xg.get('total_shots',0)} 次  "
          f"范围 [{xg.get('xg_min','?')} ~ {xg.get('xg_max','?')}]  "
          f"{'✓' if xg.get('xg_out_range',0)==0 else '⚠'}")

    # 逻辑
    logic = report["logic"]
    print(f"[逻辑]    进球数一致性："
          f"shot_outcome={logic['shot_goal_count']}  "
          f"type_goal={logic['type_goal_count']}  "
          f"{'✓' if not logic['goal_count_warning'] else '⚠'}")

    # 持续时间
    dur = report["duration"]
    anomaly_count = len(dur.get("anomalies", []))
    print(f"[时长]    异常事件：{anomaly_count} 个  "
          f"{'✓' if anomaly_count == 0 else '⚠'}")
    for a in dur.get("anomalies", []):
        print(f"          → {a['type']} {a['duration']}秒  "
              f"{a['player']}  第{a['minute']}分")
