# Early warning for factory machines

Cleans the daily readings of 10 machines, January to September 2025.

## Run it

```bash
make setup
make data
make test
```

`make data` writes the clean readings to `data/processed/readings.csv`, the bad ones with a reason to `data/processed/rejected_readings.csv` and the counts to `reports/data_quality.json`.

`make baseline` splits the readings by date and writes the score of today's alarm rule to `reports/warning/`.

`make train` compares two random forests on the training readings and scores the better one once on the test readings.

## How to rebuild

`make data baseline train` rebuilds every table and both charts from `data/raw/`. The plan is in `reports/alarm_plan.md`.
