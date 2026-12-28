"""Compare two random forests on the training readings, then use the better one once on the test readings."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import KFold

from src.alarm_rule import DATA, OUT, score_all

MODEL = Path('models/warning_model.joblib')
READINGS = ['temperature_c', 'vibration_mm_s', 'current_a']


def usual_values(train):
    """Average of each reading per machine, on calm training days only."""
    return train[train['stop_soon'] == 'No'].groupby('machine_code')[READINGS].mean()


def features(rows, version, usual):
    if version == 'V1':
        return rows[READINGS]
    normal = usual.loc[rows['machine_code']].set_axis(rows.index)
    return (100 * (rows[READINGS] / normal - 1)).rename(columns=lambda c: c + '_above_usual_pct')


def forest():
    return RandomForestClassifier(n_estimators=200, min_samples_leaf=10, random_state=1)


def risk(model, x):
    return model.predict_proba(x)[:, list(model.classes_).index('Yes')]


def top_alarms(risks, n):
    """True for the n readings with the highest risk."""
    order = np.argsort(-np.asarray(risks), kind='stable')
    alarm = np.zeros(len(order), dtype=bool)
    alarm[order[:n]] = True
    return alarm


def caught(alarm, soon):
    return 100 * (alarm & soon).sum() / soon.sum()


def cross_validate(train, version, share):
    """Each part is scored by a forest that has not seen it. The usual values come from the other four parts too."""
    risks = np.zeros(len(train))
    for learn, held in KFold(5, shuffle=True, random_state=1).split(train):
        part, rest = train.iloc[learn], train.iloc[held]
        usual = usual_values(part)
        model = forest().fit(features(part, version, usual), part['stop_soon'])
        risks[held] = risk(model, features(rest, version, usual))
    soon = (train['stop_soon'] == 'Yes').to_numpy()
    return round(caught(top_alarms(risks, round(share * len(train))), soon), 1)


def main():
    train, test = pd.read_csv(DATA / 'train.csv'), pd.read_csv(DATA / 'test.csv')
    rule = score_all(test)
    share = rule['alarms'] / rule['readings']
    cv = pd.DataFrame({'version': ['V1', 'V2']})
    cv['cv_caught_pct'] = [cross_validate(train, v, share) for v in cv['version']]
    best = cv.loc[cv['cv_caught_pct'].idxmax(), 'version']

    usual = usual_values(train)
    model = forest().fit(features(train, best, usual), train['stop_soon'])
    risks = risk(model, features(test, best, usual))
    alarm, soon = top_alarms(risks, rule['alarms']), (test['stop_soon'] == 'Yes').to_numpy()
    scores = pd.DataFrame([
        {'name': 'rule', 'alarms': rule['alarms'], 'caught_pct': rule['caught_pct'], 'false_alarms': rule['false_alarms']},
        {'name': 'model', 'alarms': int(alarm.sum()), 'caught_pct': round(caught(alarm, soon), 1),
         'false_alarms': int((alarm & ~soon).sum())}])

    MODEL.parent.mkdir(exist_ok=True)
    joblib.dump({'model': model, 'version': best, 'usual': usual}, MODEL)
    cv.to_csv(OUT / 'cv_scores.csv', index=False)
    test[['reading_id', 'vibration_mm_s', 'stop_soon']].assign(risk_pct=(100 * risks).round(1)).to_csv(
        OUT / 'predictions.csv', index=False)
    scores.to_csv(OUT / 'model_scores.csv', index=False)
    print(cv, scores, sep='\n')


if __name__ == '__main__':
    main()
