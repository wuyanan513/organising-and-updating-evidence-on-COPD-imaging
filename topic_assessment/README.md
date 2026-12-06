# Independent assessment of proposed research topics

Run `python analyze.py` with standard Python to print summary statistics. The input contains joint score frequencies for two independent reviewers. It excludes topic wording, source passages, reviewer identifiers and free-text explanations.

`population=unique_topics` counts each of 36 different proposal texts once per dimension. `graph_gap`, `recent_trend` and `random_cell` are the 15 selections in each method list. Eight texts belonged to more than one list, so these three descriptive populations overlap. Do not pool the three method lists to estimate agreement across different texts.

Six ratings used integer scores from one to five. The plausible-gap judgment used zero or one, and confidence used a five-point scale. The value U means the reviewer could not judge. Rates of exact agreement and kappa use pairs in which both reviewers provided a numeric score. Kappa uses squared distances for ordinal ratings and simple disagreements for the binary judgment. Confidence is descriptive. The individual reviewer medians use valid scores from that reviewer. The overall priority means for the three method lists average the two reviewers within each topic and then average the 15 list entries.

Check values: both reviewers' median overall priority was 3, and they assigned the same priority on 29 of 36 proposals. For 33 paired numeric gap judgments, both marked 29 as plausible gaps. The mean overall priorities were 3.20 for graph-gap, 3.37 for recent-trend and 3.00 for random-cell proposals. The scores describe the proposals in the study and do not establish a ranking of methods.
