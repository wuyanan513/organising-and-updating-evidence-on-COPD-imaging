# Model and pipeline code

Statistical reproduction requires no weights. Model inference and training are separate operations.

## Model specifications

Model identities, tokenizer settings and expected files are recorded in:

- development_evaluation/run_package/protocol/expected_models.json
- independent_test/run_package/protocol/expected_models.json
- independent_test/run_package/protocol/expected_extraction_model.json
- answer_generation/evidence_sensitivity/run_package/config.json
- answer_generation/standard_batch/run_package/config.json
- implementation/model_workflows/config.json

Use the recorded identities and local files. Do not substitute a similarly named model. Environment records under server/results and reference_runs describe the versions used for the stored predictions.

## Model entry points

Run each command from its corresponding folder.

| Folder | Entry point | Local inputs |
| --- | --- | --- |
| development_evaluation/run_package | python run_next.py --data-only | Included labels and fixed splits |
| development_evaluation/paired_package | python run_paired.py --data-only --source-dir ../run_package | Included development run_package |
| independent_test/run_package | python run_independent_test.py --data-only | Included development training data and label-free test inputs |
| corpus/run_package | python run_check.py --data-only | Included graph variants and questions |
| answer_generation/evidence_sensitivity/run_package | python run_generate.py --data-only | Included evidence and generation conditions |
| answer_generation/standard_batch/run_package | python run_generate.py --data-only | Included answer-generation inputs |

Use each program's --help for model-directory options. The Bash launchers and GPU code target Linux; statistical reproduction also runs on Windows. Install a compatible PyTorch/CUDA build and the module's requirements separately. Some tools require extra packages such as sentence-transformers, python-louvain, networkx and rdflib. Do not infer GPU readiness from a CPU file check.

The raw results retain model state/checkpoint digests and full prediction records where produced. Weights are not redistributed in this archive. New runs may differ with hardware or software changes.

Implementation/pipeline contains acquisition and graph-building source. Its configuration and source-data paths must be set for the local machine before running live collection. No data collection or model execution is performed automatically by this distribution.
