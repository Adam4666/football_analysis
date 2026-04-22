import math
import numpy as np
import pandas as pd
import pytest

from football_analysis.metrics.ppda import calculate_ppda, PRESSING_ZONE_X


def _row(team, type_, x, y=40.0):
    return {"team": team, "type": type_, "location": [x, y]}

def _nan_row(team, type_):
    return {"team": team, "type": type_, "location": float("nan")}

def _make_df(rows):
    return pd.DataFrame(rows)


class TestNormalCalculation:

    def test_basic_ppda(self):
        events = _make_df([
            _row("B", "Pass",         70),
            _row("B", "Pass",         80),
            _row("B", "Pass",         90),
            _row("B", "Pass",         75),
            _row("B", "Pass",         85),
            _row("B", "Pass",         65),
            _row("A", "Pressure",     70),
            _row("A", "Tackle",       80),
            _row("A", "Interception", 90),
        ])
        result = calculate_ppda(events, "A")
        assert result["ppda"] == 2.0

    def test_ppda_rounds_to_two_decimal_places(self):
        events = _make_df(
            [_row("B", "Pass",     70 + i) for i in range(10)] +
            [_row("A", "Pressure", 70 + i) for i in range(3)]
        )
        result = calculate_ppda(events, "A")
        assert result["ppda"] == round(10 / 3, 2)

    def test_return_keys_present(self):
        events = _make_df([
            _row("B", "Pass",     70),
            _row("A", "Pressure", 75),
        ])
        result = calculate_ppda(events, "A")
        assert set(result.keys()) == {
            "team", "ppda", "opponent_passes_allowed",
            "defensive_actions", "pressing_zone"
        }

    def test_counts_match_ppda(self):
        events = _make_df([
            _row("B", "Pass",   70),
            _row("B", "Pass",   80),
            _row("A", "Tackle", 75),
        ])
        result = calculate_ppda(events, "A")
        assert result["opponent_passes_allowed"] == 2
        assert result["defensive_actions"] == 1
        assert result["ppda"] == 2.0

    def test_all_defensive_action_types_counted(self):
        defensive_rows = [
            _row("A", "Pressure",       70),
            _row("A", "Tackle",         72),
            _row("A", "Interception",   74),
            _row("A", "Block",          76),
            _row("A", "Foul Committed", 78),
            _row("A", "Challenge",      80),
        ]
        events = _make_df(
            [_row("B", "Pass", 70)] * 6 + defensive_rows
        )
        result = calculate_ppda(events, "A")
        assert result["defensive_actions"] == 6
        assert result["ppda"] == 1.0


class TestZeroDefensiveActions:

    def test_returns_none_not_zero_division(self):
        events = _make_df([
            _row("B", "Pass", 70),
            _row("B", "Pass", 80),
        ])
        result = calculate_ppda(events, "A")
        assert result["ppda"] is None

    def test_zero_defense_counts_still_correct(self):
        events = _make_df([
            _row("B", "Pass", 70),
            _row("B", "Pass", 90),
        ])
        result = calculate_ppda(events, "A")
        assert result["opponent_passes_allowed"] == 2
        assert result["defensive_actions"] == 0

    def test_zero_passes_and_zero_defense(self):
        events = _make_df([
            _row("B", "Pass",     50),
            _row("A", "Pressure", 40),
        ])
        result = calculate_ppda(events, "A")
        assert result["ppda"] is None
        assert result["opponent_passes_allowed"] == 0
        assert result["defensive_actions"] == 0


class TestOpponentIdentification:

    def test_correct_opponent_passes_counted(self):
        events = _make_df([
            _row("B", "Pass",     70),
            _row("A", "Pass",     70),
            _row("A", "Pressure", 75),
        ])
        result = calculate_ppda(events, "A")
        assert result["opponent_passes_allowed"] == 1

    def test_no_opponent_raises_value_error(self):
        events = _make_df([
            _row("A", "Pass",     70),
            _row("A", "Pressure", 75),
        ])
        with pytest.raises(ValueError):
            calculate_ppda(events, "A")

    def test_opponent_non_pass_events_not_counted(self):
        events = _make_df([
            _row("B", "Pass",     70),
            _row("B", "Shot",     75),
            _row("B", "Tackle",   80),
            _row("A", "Pressure", 70),
        ])
        result = calculate_ppda(events, "A")
        assert result["opponent_passes_allowed"] == 1


class TestPressingZoneFilter:

    def test_passes_outside_zone_excluded(self):
        events = _make_df([
            _row("B", "Pass",     60),
            _row("B", "Pass",     50),
            _row("B", "Pass",     61),
            _row("A", "Pressure", 75),
        ])
        result = calculate_ppda(events, "A")
        assert result["opponent_passes_allowed"] == 1

    def test_defensive_actions_outside_zone_excluded(self):
        events = _make_df([
            _row("B", "Pass",     70),
            _row("A", "Pressure", 60),
            _row("A", "Pressure", 61),
        ])
        result = calculate_ppda(events, "A")
        assert result["defensive_actions"] == 1

    def test_pressing_zone_boundary_exactly_60(self):
        events = _make_df([
            _row("B", "Pass",     PRESSING_ZONE_X),
            _row("A", "Pressure", PRESSING_ZONE_X),
        ])
        result = calculate_ppda(events, "A")
        assert result["opponent_passes_allowed"] == 0
        assert result["defensive_actions"] == 0
        assert result["ppda"] is None

    def test_pressing_zone_label_in_result(self):
        events = _make_df([
            _row("B", "Pass",     70),
            _row("A", "Pressure", 70),
        ])
        result = calculate_ppda(events, "A")
        assert "60" in result["pressing_zone"]
        assert ">" in result["pressing_zone"]


class TestNaNLocationFilter:

    def test_nan_rows_not_counted(self):
        events = _make_df([
            _nan_row("B", "Pass"),
            _row("B",    "Pass", 70),
            _row("A",    "Pressure", 75),
        ])
        result = calculate_ppda(events, "A")
        assert result["opponent_passes_allowed"] == 1

    def test_nan_defense_rows_not_counted(self):
        events = _make_df([
            _row("B",    "Pass",     70),
            _nan_row("A", "Pressure"),
            _row("A",    "Tackle",   80),
        ])
        result = calculate_ppda(events, "A")
        assert result["defensive_actions"] == 1

    def test_all_nan_location_rows(self):
        events = _make_df([
            _nan_row("B", "Pass"),
            _nan_row("A", "Pressure"),
        ])
        result = calculate_ppda(events, "A")
        assert result["opponent_passes_allowed"] == 0
        assert result["defensive_actions"] == 0
        assert result["ppda"] is None

    def test_none_location_also_filtered(self):
        events = _make_df([
            {"team": "B", "type": "Pass",     "location": None},
            _row("B", "Pass", 70),
            _row("A", "Pressure", 75),
        ])
        result = calculate_ppda(events, "A")
        assert result["opponent_passes_allowed"] == 1