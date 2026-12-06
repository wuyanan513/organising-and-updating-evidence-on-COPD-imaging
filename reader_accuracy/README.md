# Reader accuracy on 20 fixed tasks

Run `python analyze.py` in this directory with standard Python. Results are printed as JSON.

Forty readers were assigned to four counterbalanced sequences, ten per sequence. Each reader saw four evidence-verification tasks, four change-identification tasks and two source-identification tasks per interface. Only the first two endpoints belonged to the primary comparison.

`paired_score_frequencies.csv` records the number of readers in each observed cell defined by sequence, task type, number correct with the graph, and number correct with the table. Each task type has its own frequency distribution. Counts cannot be linked across task types to recover any reader's responses. S1 and S2 form the first randomization block, and S3 and S4 the second. S2 and S4 used the graph first.

The script reproduces both interface totals, their percentage-point differences and the endpoints of the reported participant-bootstrap intervals. It enumerates the discrete distribution of within-sequence resampling, and the two-sided randomization distribution obtained by assigning ten of the twenty readers in each block to receive the graph first. Holm adjustment covers the two primary comparisons.

| Task | Graph | Table | Difference in percentage points | Pointwise interval |
|---|---:|---:|---:|---:|
| Evidence verification | 122/160 | 116/160 | 3.75 | −1.25 to 8.75 |
| Change identification | 129/160 | 127/160 | 1.25 | −7.50 to 9.375 |
| Source identification | 59/80 | 61/80 | −2.50 | −12.50 to 7.50 |

The study used 10,000 bootstrap draws and 100,000 randomized allocations. Re-running the study code on the retained private records reproduces its Monte Carlo P values, 0.26449 and 0.89191, and its Holm-adjusted P values, 0.52897 and 0.89191. The enumeration here removes Monte Carlo variation and yields 0.26320 and 0.89151 before adjustment. It returns the same bootstrap interval endpoints as the study run. These endpoints apply to readers on the fixed task set. They do not measure speed or effort.
