"""Clean the machine readings and mark the days just before a breakdown."""
import json
from pathlib import Path

import pandas as pd

RAW = Path('data/raw')
OUT = Path('data/processed')
REPORT = Path('reports/data_quality.json')
WARN_DAYS = 5
MAX_VIBRATION = 50


def reasons(rows, machines):
    reason = pd.Series('', index=rows.index)
    vibration = rows['vibration_mm_s']
    reason[~((vibration > 0) & (vibration <= MAX_VIBRATION))] = 'bad_vibration'
    reason[rows['temperature_c'].isna() | (rows['temperature_c'] == 0)] = 'sensor_off'
    reason[~rows['machine_code'].isin(machines['machine_code'])] = 'unknown_machine'
    return reason


def days_before(breakdowns):
    """The 1 to 5 days before each breakdown, one row per machine and day."""
    stopped = pd.to_datetime(breakdowns['stopped_on'])
    days = [pd.DataFrame({'machine_code': breakdowns['machine_code'],
                          'read_on': (stopped - pd.Timedelta(days=d)).dt.strftime('%Y-%m-%d')})
            for d in range(1, WARN_DAYS + 1)]
    return pd.concat(days).drop_duplicates()


def build(readings, machines, breakdowns):
    once = readings.drop_duplicates('reading_id')
    reason = reasons(once, machines)
    rejected = once[reason != ''].assign(reason=reason[reason != ''])
    clean = once[reason == ''].merge(machines, on='machine_code', how='left', validate='many_to_one')
    clean = clean.merge(days_before(breakdowns).assign(stop_soon='Yes'), on=['machine_code', 'read_on'], how='left',
                        validate='many_to_one')
    clean['stop_soon'] = clean['stop_soon'].fillna('No')
    counts = {'readings_read': len(readings), 'repeats_removed': len(readings) - len(once), 'rejected': len(rejected),
              'kept': len(clean)}
    return clean, rejected, counts


def main():
    clean, rejected, counts = build(*(pd.read_csv(RAW / f'{f}.csv') for f in ('readings', 'machines', 'breakdowns')))
    OUT.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUT / 'readings.csv', index=False)
    rejected.to_csv(OUT / 'rejected_readings.csv', index=False)
    REPORT.write_text(json.dumps(counts, indent=2) + '\n', encoding='utf-8')
    print(counts, rejected['reason'].value_counts().to_dict(), clean['stop_soon'].value_counts().to_dict())


if __name__ == '__main__':
    main()
