# Which model and why

I chose **V2**, the forest that compares each reading with what is usual for that machine.

In 5-fold cross-validation on the training readings, V2 caught 52.8% of the days before a breakdown and V1 caught 46.4%, with the same share of alarms. V1 sees 6.5 mm/s as the same number for every machine. V2 sees that it is a quiet day for the Compressor and a bad sign for the Labeller.

On the test readings, V2 and the old rule both give 56 alarms. The rule catches 14.6% of the days before a breakdown and the model 56.1%, so 41.5 percentage points more. False alarms fall from 44 to 10.

I used the test readings one time, after the choice was final.
