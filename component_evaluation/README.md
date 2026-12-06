# Reference labels and numerical predictions for component evaluations

These tables contain study-record labels, method predictions and adjudicated scores. They contain no document titles, source passages, generated answer texts, reviewer comments or participant records. Data are in UTF-8 CSV format. Run `python run.py` with Python 3.12 and NumPy 2.3.5 from this directory. The program prints the selected results as JSON and does not modify the data.

## Independent article assessment

* `independent_screening.csv` contains the 400 issued abstracts. `primary_included=1` identifies the 394 independent primary records. The `clinical` and `bridge` query strata are separate from the final eligibility judgment. The adjudicated label and rule prediction both take the values Include, Exclude, or Uncertain. `final_role` is Primary, Bridge or NA. `source_group` is a pseudonymous cluster ID. Further review includes both Include and Uncertain.
* `independent_relations.csv` contains one reference per sentence, identified by `item_id`, with 138 sentences in 23 article clusters. `gold` and `Qwen` are three-class labels. `all_positive`, `dictionary` and `cue` are the predictions of the binary baselines (1 = Present). The 28 Uncertain references stay in the three-class analysis, leaving 110 sentences for binary comparisons.
* `independent_biobert.csv` contains 138 predictions for each of 25 fixed split/initialisation pairs. Columns A, B, C and D correspond to the original procedure, threshold selection, average-precision epoch selection, and the combined epoch/threshold procedure. `run.py` resamples all 23 article clusters before filtering for determinate references. It recomputes each predictor’s F1 in each draw, averages the 25 D values, then subtracts the cue F1. The 5,000-draw 95% interval is conditional on the fixed models and sample. The shared source-group ordering is preserved in the pseudonyms.

## Development references and deterministic policies

* `development_extraction.csv` has 499 evaluable adjudicated labels from the 500 sampled identifiers. `qwen_label` refers to the corresponding full-sample model assessment. `PARSE_FAILURE` counts as an incorrect response. An item withheld from the adjudicated reference remains present in the separate 500-item deterministic policy files.
* `development_screening_policies.csv`, `development_extraction_policies.csv`, `development_qa_policies.csv` and `development_topics_policies.csv` contain two deterministic outputs per item, respectively for 800 records, 500 sentences, 150 answer slots and 45 topic proposals. `policy` identifies Rule-Sensitivity or Rule-Specificity. For screening, `decision` is the rule's triage output. Extraction `relation_present`, QA `preferred_for_question_0_1`, `hallucination_present_0_1` and topic `plausible_gap_0_1` are binary. `correctness_1_5` and `overall_priority_1_5` use five levels. The QA and topic IDs in these four files refer to policy materials. Agreement counts measure the deterministic policies' agreement with each other; they do not measure human agreement, LLM performance or correctness.

## Adjudicated 30-question comparison

* `final_qa_ratings.csv` contains final reference scores for five answer conditions per question across 30 questions, all based on the corrected corpus. Rows are keyed by `question_id` and `method`. The `*_1_5` fields are ordinal scores. The `*_0_1` fields are flags for the named behaviour or error (1 = present). `NA` denotes structural non-applicability for the indicated conditional fields. For citation support the applicability flag determines the proper denominator.
* `final_qa_preferences.csv` contains one row per question. `preferred_methods` contains all method names receiving a top preference, with multiple names separated by a vertical bar. The author-defined information about ties is preserved. Mean correctness, correctness at least 4 and hallucination yield ten paired contrasts each. Holm adjustment uses all 30 paired tests together. The minimum adjusted P is 0.37634.

## Historical LLM judging on matched answer materials

* `historical_judge_scores.csv` concerns answers generated before correction of the corpus. Each row is a parsed response for one question, method and repeat. The `judge_` scores come from Qwen, and the `reference_` scores come from human assessments matched to the same question, answer and evidence. Five ratings are retained. The first two repeats each contain 150 scores; the third contains 145, with one entire question unavailable.
* `historical_judge_preferences.csv` contains one valid choice per question and repeat. `selected_in_top_set` is 1 when Qwen’s single choice belongs to the matched human top set. To check exact agreement where the human choice was unique, filter to `human_top_set_size=1`. The three top-set hit counts were 7/30, 8/30 and 13/29. The corresponding unique-choice hit counts were 2/19, 3/19 and 6/18. These repeats evaluate different presentations of the same benchmark questions. They do not provide scores for the regenerated 150 answers.

## Scope of the checks

The script checks denominators and reports selected statistical results. Source text, prompts, human reasons, individual rater histories, model probabilities, training data and model weights are outside this component. These numerical inputs do not regenerate answers, train a new classifier, or establish how a reviewer reached an individual decision.
