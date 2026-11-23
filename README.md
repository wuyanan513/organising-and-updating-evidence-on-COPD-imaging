# A finding-level knowledge graph for organizing and updating COPD imaging evidence

The [public sample](public_sample/README.md) contains selected records from the study and Python code for working with them. Nine CSV tables cover literature screening, graph findings, passage retrieval, question answering, sentence-level relation detection, structured fields, research proposals, reader tasks and graph updates. The graph excerpt links ten findings to their articles and evidence spans.

Run the public examples from the repository root with Python 3.10 or later:

```sh
python public_sample/code/analyse_sample.py --check
python public_sample/code/analyse_sample.py
```

The commands run offline using the Python standard library. The [data dictionary](public_sample/DATA_DICTIONARY.md) describes how the examples were chosen and how to interpret the fields. The numbers printed by the example code describe the released subset.

## Full-study documentation

The repository's [analysis index](https://github.com/wuyanan513/organising-and-updating-evidence-on-COPD-imaging/blob/main/ANALYSIS_INDEX.md), [full-distribution data dictionary](https://github.com/wuyanan513/organising-and-updating-evidence-on-COPD-imaging/blob/main/DATA_DICTIONARY.md) and [model-run notes](https://github.com/wuyanan513/organising-and-updating-evidence-on-COPD-imaging/blob/main/MODEL_RUNS.md) describe the larger study. File paths in those documents and the root manifest refer to the full working distribution. The full corpus, item-level answer collections and individual reader trials are outside this public sample. The root `reproduce.py` entry point requires the full distribution.
