import numpy as np
import pandas as pd
from statsbombpy import sb


def calculate_distance(x, y):
    """计算射门点到球门中心的距离"""
    goal_x = 120
    goal_y = 40          # fix1: 38 → 40，球门中心正确坐标
    distance = np.sqrt((x - goal_x)**2 + (y - goal_y)**2)
    return distance


def calculate_angle(x, y):
    """计算射门张角（弧度），角度越大说明在门前越正"""
    angle = np.arctan2(
        7.32 * (120 - x),
        (120 - x)**2 + (y - 40)**2 - (7.32 / 2)**2   # fix2: + → -
    )
    return abs(angle)


def calculate_xg(shots_df):
    """用距离和角度计算 xG（逻辑回归简化版）"""
    shots_df = shots_df.copy()

    shots_df["x"] = shots_df["location"].apply(lambda loc: loc[0])
    shots_df["y"] = shots_df["location"].apply(lambda loc: loc[1])

    shots_df["distance"] = shots_df.apply(
        lambda row: calculate_distance(row["x"], row["y"]), axis=1
    )
    shots_df["angle"] = shots_df.apply(
        lambda row: calculate_angle(row["x"], row["y"]), axis=1
    )

    # fix3: 加上负号，距离越远 xG 越低；加入简单权重
    w_dist  = 0.08
    w_angle = 2.1
    bias    = 0.5
    log_odds = bias - w_dist * shots_df["distance"] + w_angle * shots_df["angle"]
    shots_df["xg"] = 1 / (1 + np.exp(-log_odds))

    # fix4: 裁剪到合法范围
    shots_df["xg"] = shots_df["xg"].clip(0.01, 0.99)

    return shots_df[["x", "y", "distance", "angle", "xg"]]


if __name__ == "__main__":
    # 验证：点球(108, 40) xG 应接近 0.75
    test = pd.DataFrame({
        "location": [[108, 40], [90, 40], [115, 20], [100, 55]],
    })
    result = calculate_xg(test)
    result["label"] = ["点球", "中距离正面", "底线边角", "肋部"]
    print(result[["label", "x", "y", "distance", "angle", "xg"]].to_string(index=False))
    print(f"\n点球 xG：{result['xg'].iloc[0]:.3f}  (预期 ≈ 0.75)")

    # 真实比赛数据
    events = sb.events(match_id=9924)
    shots  = events[events["type"] == "Shot"].copy()
    real   = calculate_xg(shots)
    print(f"\n比赛 9924 共 {len(real)} 次射门，总 xG = {real['xg'].sum():.2f}")
    print(real[["x", "y", "distance", "angle", "xg"]].head(10))
