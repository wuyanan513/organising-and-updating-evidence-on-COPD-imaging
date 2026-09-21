# Data definitions

## Identifiers and missing values

PMID, PMCID, DOI, sentence IDs, question IDs and blind-answer IDs are identifiers, not numeric measures. Join by IDs, never by row position. Article/group IDs define clustered sampling. Blank and NA fields represent missing or inapplicable values, not zero.

Extraction references use Present, Absent and Uncertain. Uncertain is a third class in categorical analysis and is excluded from determinate binary training/evaluation. Invalid predictions and abstentions follow the stated endpoint rules and are not silently dropped.

## Corpus and graph

The merged source set contains 7,765 records. Identifier-safe matching retains 7,706. The graph used for the QA evaluation contains 6,074 articles and 5,933 findings. Identifier-matching sensitivity inputs are retained separately from that graph.

The full-text yield sample contains 150 articles and 2,959 findings, including nine articles with zero findings. Study_objects also holds the fixed snapshots needed for graph-development and update-simulation analyses. Their counts should not be substituted for the QA graph.

## Question answering

Question_answering/final_reference.json provides 150 answers to 30 questions across five methods, with evidence and final ratings. Analysis/rating_inputs.json provides both independent ratings. The zero-based column mapping is specified in recompute_QA150.py and protocols/rating_specification.json.

Ratings were collected in two material-matched batches: 100 items and 50 items. This is not 300 independent answers or a new independent question set. Reliability is computed before adjudication. Both batches contribute to the combined 150-answer analysis.

Preferred sets permit ties. Binary preferred/not-preferred accuracy across answer rows is not question-level preferred-answer agreement.

Statistical resampling uses 30 question clusters and keeps all five methods together. Holm correction covers 30 comparisons. Confidence intervals are pointwise; non-significance is not equivalence. The Qwen judge evaluation in model_assessment applies only to its own matched inputs, not automatically to these 150 answers.

## Development extraction

There are 499 final references, of which 347 are determinate: 61 Present and 286 Absent. SENT0114 is withheld. Fixed splits use article groups. Five split seeds and five initialisations produce 25 overlapping training runs, not 25 independent cohorts.

A/B/C/D selection alternatives are post-hoc development analyses. Per-run mean F1 and pooled F1 are different statistics. Diagnostic and fixed-threshold runs are retained.

## Independent test

There are 400 screening records issued, 394 in the primary sample, and six excluded records retained in all-400 sensitivity analysis. The primary sample has 39 Include, 328 Exclude and 27 Uncertain references.

Twenty-three eligible open-access articles provide 138 randomly selected sentences: 10 Present, 100 Absent and 28 Uncertain. Binary analysis uses 110 determinate sentences. Full categorical Qwen evaluation uses all 138.

The primary extraction endpoint is mean positive-class F1 across 25 fixed D predictors. Resampling is by article. D minus cue is the prespecified primary contrast; other methods and strata are descriptive. Training and selection use development data, not the independent reference labels.

Private_reference denotes the labels withheld from model execution; they are included here for statistical reproduction. These files distinguish independent A/B scores from final human-confirmed labels. Sampling records preserve the acquisition plan, exposure exclusions, candidate frame and sentence-selection procedure.

## Other analyses

Topic proposals are exploratory. The 45 rows include 36 distinct proposals and incomplete reviewer scores; they are not a complete independent validation. Update experiments are retrospective simulations, not prospective service performance. SimAI filenames in rule_assessment identify deterministic algorithms (Rule-Sensitivity and Rule-Specificity), not LLM or human evaluations.
