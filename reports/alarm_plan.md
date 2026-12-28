# One machine to check each day

**The plan.** Every morning the model gives each machine a risk, and the team checks the machine with the highest risk.

**What it brings.** In August and September 2025 this gives 61 checks. In 32 of them (52.5%) the machine really stopped within the next 5 days. The rule of today, an alarm above 7.0 mm/s, was right in 12 of its 56 alarms (21.4%).

**How often a check is for nothing.** In 29 of 61 checks (47.5%), so almost every second one. With the rule it was 44 of 56 (78.6%).

**How much time there is.** 12 of the 17 breakdowns had a check in the 5 days before. The first check came 3.2 days before the breakdown on average, from 1 to 5 days.

**Recommendation.** Use the daily check for one month next to the rule of today. Write down what the mechanic finds each time. Then compare both.

**Limit.** 5 of the 17 breakdowns had no check, because only one machine is chosen each day and two machines can be in danger together. A machine whose sensor was off on a day cannot be chosen on that day.

Charts: `reports/charts/one_machine.png` and `reports/charts/rule_and_model.png`. Data: `reports/warning/daily_check.csv`.
