"""Turn the risks into a plan: one machine to check each day, its score, two charts and the days of notice."""
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

from src.alarm_rule import CLEAN, OUT, SPLIT

BREAKDOWNS = Path('data/raw/breakdowns.csv')
CHARTS = Path('reports/charts')
CHECK = ['read_on', 'machine_code', 'machine_name', 'risk_pct', 'stop_soon']


def daily_check(rows):
    """The machine with the highest risk on each day. With equal risks the first machine_code wins."""
    order = rows.sort_values(['read_on', 'risk_pct', 'machine_code'], ascending=[True, False, True])
    return order.drop_duplicates('read_on')[CHECK].reset_index(drop=True)


def plan_score(check):
    right = int((check['stop_soon'] == 'Yes').sum())
    return {'days': len(check), 'right_days': right, 'right_pct': round(100 * right / len(check), 1)}


def days_before(check, breakdowns):
    """For each breakdown with a check in the 5 days before it: how many days before the first check came."""
    found = []
    for machine, stopped in breakdowns.sort_values(['stopped_on', 'machine_code'])[['machine_code', 'stopped_on']].values:
        days = pd.to_datetime(check.loc[check['machine_code'] == machine, 'read_on'])
        notice = (pd.Timestamp(stopped) - days).dt.days
        notice = notice[notice.between(1, 5)]
        if len(notice):
            found.append({'machine_code': machine, 'stopped_on': stopped, 'days_before': int(notice.max())})
    return pd.DataFrame(found, columns=['machine_code', 'stopped_on', 'days_before'])


def chart_machine(readings, usual, breakdowns, machine):
    rows = readings[(readings['machine_code'] == machine) & (readings['read_on'] >= '2025-06-01')]
    stops = pd.to_datetime(breakdowns.loc[(breakdowns['machine_code'] == machine) &
                                          (breakdowns['stopped_on'] >= '2025-06-01'), 'stopped_on'])
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(pd.to_datetime(rows['read_on']), rows['vibration_mm_s'], label='Vibration')
    ax.axhline(usual, color='grey', linestyle='--', label=f'Usual value ({usual:.2f})')
    for i, day in enumerate(stops):
        ax.axvline(day, color='red', label='Breakdown' if i == 0 else None)
    ax.set(title=f"{rows['machine_name'].iloc[0]} shakes more in the days before most breakdowns", xlabel='Day, 2025',
           ylabel='Vibration (mm/s)')
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / 'one_machine.png', dpi=120)
    plt.close(fig)


def chart_scores(scores):
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.bar_label(ax.bar(['Rule: above 7.0 mm/s', 'Model'], scores['caught_pct']), fmt='%.1f%%')
    ax.set(title=f"With {scores['alarms'].iloc[0]} alarms each, the model catches more", ylabel='Days before a breakdown caught (%)',
           ylim=(0, 100))
    fig.tight_layout()
    fig.savefig(CHARTS / 'rule_and_model.png', dpi=120)
    plt.close(fig)


def main():
    readings, breakdowns = pd.read_csv(CLEAN), pd.read_csv(BREAKDOWNS)
    risks = pd.read_csv(OUT / 'predictions.csv')[['reading_id', 'risk_pct']]
    check = daily_check(risks.merge(readings, on='reading_id', validate='one_to_one'))
    score = plan_score(check)
    tested = breakdowns[breakdowns['stopped_on'].between(SPLIT, check['read_on'].max())]
    notice = days_before(check, tested)
    CHARTS.mkdir(parents=True, exist_ok=True)
    check.to_csv(OUT / 'daily_check.csv', index=False)
    pd.DataFrame([score]).to_csv(OUT / 'plan_score.csv', index=False)
    average = round(notice['days_before'].mean(), 1)
    pd.concat([notice.astype(object), pd.DataFrame([{'machine_code': 'average', 'stopped_on': '', 'days_before': average}])]).to_csv(
        OUT / 'days_before.csv', index=False)
    usual = pd.read_csv(OUT / 'usual_by_machine.csv').set_index('machine_code')['usual_vibration']
    machine = 'M12'
    chart_machine(readings, usual[machine], breakdowns, machine)
    chart_scores(pd.read_csv(OUT / 'model_scores.csv'))
    print(score, f'{len(notice)} of {len(tested)} breakdowns had a check, {average} days before on average')
    print(check['machine_code'].value_counts().to_dict(), notice.groupby('machine_code').size().to_dict())


if __name__ == '__main__':
    main()
