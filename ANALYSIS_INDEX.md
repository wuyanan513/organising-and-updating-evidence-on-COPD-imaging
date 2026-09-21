# Analysis index

| Analysis | Reference/input | Saved results | Code |
| --- | --- | --- | --- |
| QA ratings and paired comparisons | question_answering/final_reference.json; analysis/rating_inputs.json | question_answering/statistics.json | question_answering/analysis/recompute_QA150.py |
| Development extraction | development_evaluation/reference; run_package/input | development_evaluation/paired_run/results; expected/paired_statistics.json | development_evaluation/recompute.py |
| Independent screening/extraction | independent_test/private_reference; data/screening400_materials.json | independent_test/server/results; expected/independent_test_results.json | independent_test/recompute.py |
| Corpus and full-text counts | corpus/source_objects; study_objects/annotations/fulltext_reference_sample.csv | corpus/source_objects/expected_counts.json | corpus/recompute_counts.py |
| Graph and retrieval | corpus/graph; corpus/run_package/data | corpus/server/results | corpus/run_package/run_check.py |
| Answer generation and input sensitivity | answer_generation/*/run_package/data and prompts | answer_generation/*/server/results | answer_generation/*/run_package/run_generate.py |
| Qwen judge agreement | model_assessment/qa_judge/server_input_qa.csv | model_assessment/qa_judge/predictions and qwen_vs_human_*.csv | Supporting matched-input records; not transferred to other answers |
| Topic exploration | study_objects/experiments/topic_discovery | same directory | implementation/pipeline/src/discover_topics.py |
| Update simulation | study_objects/experiments/updates and simulated_validation | same directories | implementation/pipeline/src/simulate_living_updates.py; simulate_12_week_prospective_proxy.py |

Paths within a row are relative to the component unless the full root folder is shown. The top-level reproduction command covers the first four rows. Other rows preserve implementation and recorded outputs; GPU and live acquisition stages require their own environments.
