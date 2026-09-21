# Data and code

A knowledge graph for organising and updating evidence on COPD imaging

This distribution contains the data, saved predictions and code supporting the study. It is organised by research task.

## Quick start

Use a separate Python 3.12 environment for statistical reproduction.

    python -m pip install -r requirements-stats.txt
    python reproduce.py --check-only
    python reproduce.py

The last two commands require no network connection, model weights or GPU. They check file hashes and recompute four analyses from saved observations and model predictions. Calculated results are written to each component's recomputed directory. Verification logs are written to verification_output.

## Study components

| Folder | Contents |
| --- | --- |
| corpus | Search records, identifier matching, screening decisions, graph and retrieval evidence |
| question_answering | 30 questions, 150 evaluated answers, independent scores, final references and paired analyses |
| development_evaluation | 499 extraction references, 347 determinate items, grouped splits, 25 training runs and selection-method comparisons |
| independent_test | Article-disjoint screening and extraction samples, acquisition plan, raw ratings, final labels and all model predictions |
| answer_generation | Generator settings, prompts, input evidence and saved responses, including evidence/prompt sensitivity conditions |
| model_assessment | Matched-input Qwen judge evaluation and supporting model/retrieval runs |
| rule_assessment | Deterministic Rule-Sensitivity and Rule-Specificity outputs |
| study_objects | Sampled source passages, topic proposals, retrieval experiments and update simulations |
| implementation | Acquisition, extraction, graph, retrieval, topic and update implementations |
| protocols | Common rating rules, anchors and field schemas |

See DATA_DICTIONARY.md for sample definitions and ANALYSIS_INDEX.md for precise data-to-analysis paths.

## Reproduction scope

The statistical entry point covers QA, development extraction, independent screening/extraction, and corpus/full-text yield counts. It checks bootstrap intervals and paired comparisons against recorded outputs.

GPU training and generation code is included but is not run by reproduce.py. Each run_package has its own model settings and requirements. Supply the model weights separately and use the required environment for that module. Do not install all model-module requirements into the statistics environment. Consult MODEL_RUNS.md for entry points and weight identifiers.

Search and acquisition scripts access changing external databases. Source identifiers, acquisition times and sampling records describe the evaluated material. A fresh live search is not guaranteed to return an identical corpus.

## Interpretation

Development and independent-test samples are separate. Selection alternatives A/B/C/D were examined post hoc on development data; the independent-test methods were fixed before acquisition. The sampling plan was not publicly preregistered. All reported methods, uncertain labels, invalid outputs and diagnostic failures remain available.

QA reliability uses independent ratings matched to the evaluated question, answer and evidence. Final labels are human-confirmed adjudications, not additional independent ratings. AI-generated suggestions were used in adjudication and then checked by a human. Missing written reasons remain missing.

Some raw execution records retain stable source identifiers, timestamps and environment metadata. These fields document the actual observations and must not be interpreted as additional independent samples.

## Access and exclusions

This is a local distribution prepared for confidential editorial access. No public hosting or external access test is implied. It is not a licence to redistribute third-party text.

The distribution excludes model weights, full-text PDF/XML collections, expert identity sheets, signatures and unrelated manuscripts. Necessary source excerpts and evaluated answers are included for inspection; permissions for sharing them must be confirmed by the authors.

MANIFEST.json lists the delivered file hashes. Embedded execution-time digests identify the inputs used by the recorded runs; they are distinct from hashes of the distributed code.
