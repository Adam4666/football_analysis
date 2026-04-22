import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.preprocessing import StandardScaler

MODEL_PATH = Path(__file__).parent.parent.parent / "models" / "xg_model.pkl"
FEATURES   = ["distance", "distance_sq", "angle", "is_header"]
PENALTY_XG = 0.76


def calculate_distance(x, y):
    """射门点到球门中心的距离"""
    return np.sqrt((x - 120)**2 + (y - 40)**2)


def calculate_angle(x, y):
    """射门张角（弧度）"""
    angle = np.arctan2(
        7.32 * (120 - x),
        (120 - x)**2 + (y - 40)**2 - (7.32 / 2)**2
    )
    return abs(angle)


def build_features(shots_df):
    """构建特征矩阵，返回 (open_play_df, penalties_df)"""
    df = shots_df.copy()
    df["x"] = df["location"].apply(lambda l: l[0])
    df["y"] = df["location"].apply(lambda l: l[1])
    df["distance"]    = df.apply(lambda r: calculate_distance(r["x"], r["y"]), axis=1)
    df["distance_sq"] = df["distance"] ** 2
    df["angle"]       = df.apply(lambda r: calculate_angle(r["x"], r["y"]), axis=1)
    df["is_header"]   = (df["shot_body_part"] == "Head").astype(int)
    if "shot_outcome" in df.columns:
        df["goal"] = (df["shot_outcome"] == "Goal").astype(int)
    is_penalty = df["shot_type"] == "Penalty"
    open_play  = df[~is_penalty].dropna(subset=["distance", "angle"])
    penalties  = df[is_penalty].copy()
    return open_play, penalties


def calculate_xg(shots_df, model_path=MODEL_PATH):
    """给射门数据打 xG 分数"""
    saved    = joblib.load(model_path)
    model    = saved["model"]
    scaler   = saved["scaler"]
    features = saved["features"]
    open_play, penalties = build_features(shots_df)
    if len(open_play) > 0:
        X_scaled = scaler.transform(open_play[features])
        open_play = open_play.copy()
        open_play["xg"] = model.predict_proba(X_scaled)[:, 1]
        open_play["xg"] = open_play["xg"].clip(0.01, 0.99)
    if len(penalties) > 0:
        penalties = penalties.copy()
        penalties["xg"] = PENALTY_XG
    return pd.concat([open_play, penalties])


def xg_summary(shots_df):
    """汇总一场比赛的 xG 统计"""
    goals = shots_df[shots_df["shot_outcome"] == "Goal"]
    return {
        "total_xg":        round(shots_df["xg"].sum(), 3),
        "total_shots":     len(shots_df),
        "goals":           len(goals),
        "goals_xg":        round(goals["xg"].sum(), 3),
        "overperformance": round(len(goals) - shots_df["xg"].sum(), 3),
        "avg_xg":          round(shots_df["xg"].mean(), 3),
    }


def train_xg_model(match_ids, save_path=MODEL_PATH):
    """用多场比赛数据训练 xG 模型"""
    from statsbombpy import sb
    all_shots = []
    for mid in match_ids:
        events = sb.events(match_id=mid)
        shots  = events[events["type"] == "Shot"].copy()
        all_shots.append(shots)
    all_shots    = pd.concat(all_shots, ignore_index=True)
    open_play, _ = build_features(all_shots)
    X = open_play[FEATURES]
    y = open_play["goal"]
    scaler   = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model    = LogisticRegression(max_iter=1000)
    model.fit(X_scaled, y)
    proba = model.predict_proba(X_scaled)[:, 1]
    auc   = roc_auc_score(y, proba)
    brier = brier_score_loss(y, proba)
    Path(save_path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "scaler": scaler, "features": FEATURES}, save_path)
    return {"auc": auc, "brier_score": brier}
