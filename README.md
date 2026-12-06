# COPD imaging evidence graph: coded analysis materials

These study-level materials support statistical reproduction from frozen identifiers, decisions, ratings or predictions. Use Python 3.12 and the dependencies in requirements.txt (NumPy 2.3.5 and pandas 3.0.1). Run `python run_checks.py --out ../analysis_results_local` from this directory. Each component explains its inputs, unit of analysis and scope.

| Directory | What it supports |
|---|---|
| corpus_identifiers | Candidate records and source identifiers, article/finding/passage joins, and the acquisition queries. |
| graph_builder | The graph writer used in the study and a constructed example of the article–finding–passage relationships. |
| evidence_benchmarks | Recalculate ranked-passage and question-level metrics; paired answer comparisons; sentence classification; structured field ratings; and stored-assertion checks. |
| reader_accuracy | Recalculate accuracy and intervals for the 40-reader comparison using grouped paired scores; the README distinguishes enumerated and Monte Carlo tests. |
| topic_assessment | Ratings for the 36 distinct topics summarized as frequencies. A proposal selected by multiple methods contributes to each applicable method. |
| update_checks | Frozen update and cache summaries, two actual release-management modules and a local success/failure test. |
| figure_data | Weekly input counts and the source code for Figure 3, plus the statistical inputs to Figure 5. |
| component_evaluation | Coded data and evaluation measures from the earlier development and independent components. |

The companion examples package contains the ontology, eligibility rules and worked examples. The coded inputs allow the tests documented in each directory. End-to-end model training, regeneration of answer text, re-annotation of the source literature, and operation of a live literature service require additional inputs and separate evaluation.
