from pathlib import Path

import pandas as pd

from src.alarm_plan import daily_check, days_before, plan_score

ROWS = pd.read_csv(Path(__file__).parent / 'fixtures' / 'risks.csv')
CHECK = daily_check(ROWS)


def test_ac1_highest_risk_of_the_day_and_first_code_on_a_tie():
    assert list(CHECK['read_on']) == ['2025-08-01', '2025-08-02', '2025-08-03']
    assert list(CHECK['machine_code']) == ['M2', 'M1', 'M1']      # 2 August is a tie
    assert (CHECK['risk_pct'] == ROWS.groupby('read_on')['risk_pct'].max().to_numpy()).all()


def test_ac2_score_of_three_days():
    assert plan_score(CHECK) == {'days': 3, 'right_days': 2, 'right_pct': 66.7}


def test_h1_days_from_the_first_check_to_the_breakdown():
    stops = pd.DataFrame({'machine_code': ['M1', 'M2'], 'stopped_on': ['2025-08-05', '2025-08-20']})
    assert days_before(CHECK, stops).values.tolist() == [['M1', '2025-08-05', 3]]     # M2 had no check in its 5 days
