"""Score today's rule, "alarm above 7.0 mm/s", on the last two months."""
from pathlib import Path

import pandas as pd

CLEAN = Path('data/processed/readings.csv')
DATA = Path('data/processed')
OUT = Path('reports/warning')
SPLIT = '2025-08-01'
LIMIT = 7.0
COUNTS = ['readings', 'alarms', 'right_alarms', 'false_alarms', 'soon_days']


def split(rows):
    return rows[rows['read_on'] < SPLIT], rows[rows['read_on'] >= SPLIT]


def usual(train):
    calm = train[train['stop_soon'] == 'No']
    return calm.groupby('machine_code')['vibration_mm_s'].mean().round(2).rename('usual_vibration').reset_index()


def score(rows):
    alarm, soon = rows['vibration_mm_s'] > LIMIT, rows['stop_soon'] == 'Yes'
    return dict(zip(COUNTS, (len(rows), int(alarm.sum()), int((alarm & soon).sum()), int((alarm & ~soon).sum()),
                             int(soon.sum()))))


def score_all(rows):
    s = score(rows)
    return {**s, 'caught_pct': round(100 * s['right_alarms'] / s['soon_days'], 1)}


def by_machine(rows):
    return pd.DataFrame([{'machine_code': m, **score(g)} for m, g in rows.groupby('machine_code')])


def summary(total, machines, usuals, names):
    m = machines.merge(usuals, on='machine_code').merge(names, on='machine_code')
    noisy = m[m['right_alarms'] == 0].sort_values('false_alarms').iloc[-1] if (m['right_alarms'] == 0).any() else None
    if noisy is None or noisy['false_alarms'] == 0:
        noisy = m.loc[m['false_alarms'].idxmax()]
    silent = m[(m['alarms'] == 0)].sort_values('soon_days').iloc[-1]
    return '\n'.join(['# The alarm rule of today, August and September 2025', '',
                      f"- The rule catches {total['right_alarms']} of {total['soon_days']} days before a breakdown "
                      f"({total['caught_pct']:.1f}%), and {total['false_alarms']} of its {total['alarms']} alarms are for nothing.",
                      f"- **Rings for nothing:** {noisy['machine_name']} ({noisy['machine_code']}), {noisy['false_alarms']} false alarms. "
                      f"Its usual vibration is {noisy['usual_vibration']:.2f} mm/s.",
                      f"- **Never rings:** {silent['machine_name']} ({silent['machine_code']}), with {silent['soon_days']} days before "
                      f"a breakdown. Its usual vibration is only {silent['usual_vibration']:.2f} mm/s.", ''])


def main():
    rows = pd.read_csv(CLEAN)
    train, test = split(rows)
    train.to_csv(DATA / 'train.csv', index=False)
    test.to_csv(DATA / 'test.csv', index=False)
    OUT.mkdir(parents=True, exist_ok=True)
    usuals, machines, total = usual(train), by_machine(test), score_all(test)
    usuals.to_csv(OUT / 'usual_by_machine.csv', index=False)
    machines.to_csv(OUT / 'rule_by_machine.csv', index=False)
    pd.DataFrame([total]).to_csv(OUT / 'rule_score.csv', index=False)
    text = summary(total, machines, usuals, rows[['machine_code', 'machine_name']].drop_duplicates())
    (OUT / 'summary.md').write_text(text, encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main()
