import pytest
import pandas as pd
import numpy as np
from football_analysis.metrics.xg import (
    calculate_distance,
    calculate_angle,
    build_features,
    xg_summary,
)


class TestCalculateDistance:

    def test_penalty_spot(self):
        """点球点距球门应为 12 米"""
        result = calculate_distance(108, 40)
        assert abs(result - 12.0) < 0.01

    def test_goal_line_center(self):
        """球门线中心距离应为 0"""
        result = calculate_distance(120, 40)
        assert result == 0.0

    def test_symmetry(self):
        """左右对称位置距离应该相等"""
        left  = calculate_distance(100, 20)
        right = calculate_distance(100, 60)
        assert abs(left - right) < 0.01

    def test_farther_is_larger(self):
        """更远的射门距离应该更大"""
        near = calculate_distance(110, 40)
        far  = calculate_distance(80,  40)
        assert far > near


class TestCalculateAngle:

    def test_center_larger_than_edge(self):
        """正面射门角度应该大于边路射门"""
        center = calculate_angle(100, 40)
        edge   = calculate_angle(100, 10)
        assert center > edge

    def test_angle_is_positive(self):
        """角度永远是正数"""
        angle = calculate_angle(90, 70)
        assert angle >= 0

    def test_closer_larger_angle(self):
        """同样正面位置，越近角度越大"""
        near = calculate_angle(115, 40)
        far  = calculate_angle(80,  40)
        assert near > far


class TestBuildFeatures:

    def _make_shots(self, locations, body_parts=None, shot_types=None):
        n = len(locations)
        return pd.DataFrame({
            "location":       locations,
            "shot_body_part": body_parts or ["Foot"] * n,
            "shot_type":      shot_types  or ["Open Play"] * n,
            "shot_outcome":   ["Saved"] * n,
        })

    def test_columns_added(self):
        """应该新增 distance、distance_sq、angle、is_header 列"""
        shots = self._make_shots([[108, 40]])
        open_play, _ = build_features(shots)
        for col in ["distance", "distance_sq", "angle", "is_header"]:
            assert col in open_play.columns, f"缺少列：{col}"

    def test_distance_sq_equals_distance_squared(self):
        """distance_sq 应该等于 distance 的平方"""
        shots = self._make_shots([[100, 40], [90, 30]])
        open_play, _ = build_features(shots)
        expected = open_play["distance"] ** 2
        pd.testing.assert_series_equal(
            open_play["distance_sq"].reset_index(drop=True),
            expected.reset_index(drop=True),
            check_names=False
        )

    def test_header_flag(self):
        """头球应该被正确标记为 1"""
        shots = self._make_shots(
            [[100, 40], [100, 40]],
            body_parts=["Head", "Foot"]
        )
        open_play, _ = build_features(shots)
        assert open_play["is_header"].tolist() == [1, 0]

    def test_penalty_separated(self):
        """点球应该被分离到 penalties，不混入 open_play"""
        shots = self._make_shots(
            [[108, 40], [105, 40]],
            shot_types=["Penalty", "Open Play"]
        )
        open_play, penalties = build_features(shots)
        assert len(open_play) == 1
        assert len(penalties) == 1


class TestXGSummary:

    def _make_result(self, xg_values, outcomes):
        return pd.DataFrame({
            "xg":           xg_values,
            "shot_outcome": outcomes,
        })

    def test_total_xg(self):
        """total_xg 应该等于所有 xg 的加总"""
        result  = self._make_result(
            [0.3, 0.1, 0.5],
            ["Saved", "Off T", "Goal"]
        )
        summary = xg_summary(result)
        assert abs(summary["total_xg"] - 0.9) < 0.001

    def test_goals_count(self):
        """goals 应该只统计 shot_outcome == Goal 的行"""
        result  = self._make_result(
            [0.3, 0.8, 0.1],
            ["Goal", "Goal", "Saved"]
        )
        summary = xg_summary(result)
        assert summary["goals"] == 2

    def test_overperformance(self):
        """实际进球 2，总 xG 0.9，overperformance 应为 1.1"""
        result  = self._make_result(
            [0.3, 0.5, 0.1],
            ["Goal", "Goal", "Saved"]
        )
        summary = xg_summary(result)
        assert abs(summary["overperformance"] - 1.1) < 0.001

    def test_no_goals(self):
        """没有进球时 goals 和 goals_xg 都应为 0"""
        result  = self._make_result(
            [0.2, 0.1],
            ["Saved", "Off T"]
        )
        summary = xg_summary(result)
        assert summary["goals"] == 0
        assert summary["goals_xg"] == 0.0