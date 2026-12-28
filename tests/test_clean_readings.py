"""One test for each point, on 10 readings worked out by hand."""
from pathlib import Path

import pandas as pd

from src.clean_readings import build

F = Path(__file__).parent / 'fixtures'
CLEAN, REJECTED, COUNTS = build(*(pd.read_csv(F / f'{f}.csv') for f in ('readings', 'machines', 'breakdowns')))


def test_ac1_a_repeat_is_kept_once():
    assert (CLEAN['reading_id'] == 'R2').sum() == 1 and COUNTS['repeats_removed'] == 1


def test_ac2_bad_readings_have_a_reason():
    assert REJECTED.set_index('reading_id')['reason'].to_dict() == {
        'R5': 'unknown_machine', 'R6': 'sensor_off', 'R7': 'sensor_off', 'R8': 'bad_vibration', 'R9': 'bad_vibration'}


def test_ac3_stop_soon_is_yes_for_the_5_days_before():
    assert CLEAN.set_index('read_on')['stop_soon'].to_dict() == {'2025-03-04': 'No', '2025-03-05': 'Yes',
                                                                 '2025-03-09': 'Yes', '2025-03-10': 'No'}
    assert (CLEAN['machine_name'] == 'Filler 1').all()


def test_ac4_the_counts_add_up():
    assert COUNTS['readings_read'] == COUNTS['repeats_removed'] + COUNTS['rejected'] + COUNTS['kept'] == 10
