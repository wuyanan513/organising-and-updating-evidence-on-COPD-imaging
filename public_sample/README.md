# Public study sample

These examples show how a screened article is represented, how a finding is linked to its source and how the study scored retrieval, generated answers and structured records. Each table has ten records, except for the five constructed update scenarios. Screening and graph findings use different evaluation samples. QA and retrieval share ten questions by design.

| File | Rows | What one row represents |
| --- | ---: | --- |
| [screening.csv](data/screening.csv) | 10 | A human-included article with its stratum and automatic triage decision |
| [findings.csv](data/findings.csv) | 10 | An audited, source-matched graph finding with its article, span and assessed relation support |
| [qa.csv](data/qa.csv) | 10 | A team-authored question and the final rating for one generator–retrieval condition |
| [retrieval.csv](data/retrieval.csv) | 10 | The matching question and ranker, with top-five relevance counts and judged-pool recall |
| [relations.csv](data/relations.csv) | 10 | A source-located sentence with an adjudicated relation label and selected model or rule outputs |
| [fields.csv](data/fields.csv) | 10 | A development-sample sentence with eight final field ratings |
| [topics.csv](data/topics.csv) | 10 | A distinct research proposal, its selection methods and its mean priority rating |
| [reader_tasks.csv](data/reader_tasks.csv) | 10 | A reader task with counts assigned and correct under each display |
| [updates.csv](data/updates.csv) | 5 | A constructed update scenario with aggregate checks on graph and index contents |

The [field definitions and sampling rules](DATA_DICTIONARY.md) give the frame, unit and denominator for each table. Article identifiers allow readers to consult the original sources under their respective terms. Individual participants' responses and raters' worksheets are excluded. Selected rows illustrate multiple conditions and outcomes. They should not be used to estimate full-study accuracy or method differences.

## Run the examples

From the root of this repository, use Python 3.10 or newer:

```sh
python public_sample/code/analyse_sample.py --check
python public_sample/code/analyse_sample.py
python public_sample/code/export_graph.py --output sample_graph.ttl
```

The first command verifies the file checksums, recalculates the [saved sample results](sample_results.json) and checks the [50 RDF triples](graph/findings.ttl). The second prints descriptive results for the nine tables. The third writes the selected article, finding and passage links as Turtle. All three commands work offline without additional packages.

The article IRI, DOI normalisation and file hashing functions in [study_methods.py](code/study_methods.py) are taken from the study pipeline. [analyse_sample.py](code/analyse_sample.py) applies selected calculations to the published rows. For example, precision bounds at rank five depend on how unjudgeable passages are counted, and recall uses the question's judged pool. The public per-sentence BioBERT counts do not identify each run across sentences and cannot recover the paper's mean run-level F1. Reader totals by task likewise do not support participant-paired confidence intervals.
