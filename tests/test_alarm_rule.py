"""One test for each point, on 9 readings worked out by hand."""
from pathlib import Path

import pandas as pd

from src.alarm_rule import by_machine, score_all, split, summary, usual

TINY = pd.read_csv(Path(__file__).parent / 'fixtures' / 'clean.csv')
TRAIN, TEST = split(TINY)


def test_ac1_split_by_date_with_nothing_lost():
    assert TRAIN['read_on'].max() < '2025-08-01' <= TEST['read_on'].min()
    assert sorted([*TRAIN['reading_id'], *TEST['reading_id']]) == sorted(TINY['reading_id'])


def test_ac2_usual_vibration_uses_calm_training_days():
    assert usual(TRAIN).set_index('machine_code').loc['M1', 'usual_vibration'] == 4.20


def test_ac3_score_of_the_rule():
    one = TEST[TEST['machine_code'] == 'M1']
    assert score_all(one) == {'readings': 4, 'alarms': 2, 'right_alarms': 1, 'false_alarms': 1, 'soon_days': 2,
                              'caught_pct': 50.0}
    assert list(by_machine(TEST).set_index('machine_code').loc['M2']) == [1, 0, 0, 0, 1]


def test_ac4_summary_names_both_machines_with_their_usual_vibration():
    text = summary(score_all(TEST), by_machine(TEST), usual(TRAIN), TINY[['machine_code', 'machine_name']].drop_duplicates())
    assert 'catches 1 of 3' in text and 'Filler (M1), 1 false' in text and '4.20' in text
    assert 'Washer (M2)' in text and '2.00' in text
