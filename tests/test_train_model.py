import numpy as np
import pandas as pd
import pytest

from src.train_model import caught, cross_validate, features, top_alarms, usual_values

ROWS = pd.DataFrame({'machine_code': ['M1', 'M1', 'M1'], 'temperature_c': [50.0, 50.0, 60.0],
                     'vibration_mm_s': [3.0, 5.0, 5.0], 'current_a': [10.0, 10.0, 10.0], 'stop_soon': ['No', 'No', 'Yes']})


def machine_days(n=80):
    rng = np.random.default_rng(3)
    soon = rng.random(n) < 0.3
    return pd.DataFrame({'machine_code': np.where(np.arange(n) % 2, 'M1', 'M2'), 'temperature_c': rng.normal(50, 2, n),
                         'vibration_mm_s': rng.normal(4, 0.3, n) + soon, 'current_a': rng.normal(10, 1, n),
                         'stop_soon': np.where(soon, 'Yes', 'No')})


def test_v2_compares_with_the_usual_value():
    v2 = features(ROWS, 'V2', usual_values(ROWS))       # usual vibration 4.0, today 5.0
    assert v2['vibration_mm_s_above_usual_pct'].iloc[2] == pytest.approx(25)


def test_ac2_model_gives_exactly_the_given_number_of_alarms():
    alarm = top_alarms([0.1, 0.9, 0.5, 0.9], 2)
    assert list(alarm) == [False, True, False, True]
    assert caught(alarm, np.array([True, True, False, False])) == 50


def test_ac1_ac3_same_scores_on_every_run():
    rows = machine_days()
    assert cross_validate(rows, 'V2', 0.2) == cross_validate(rows, 'V2', 0.2)
