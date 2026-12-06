# Evidence graph update checks

Run `python -B verify.py` in this directory. Standard Python is sufficient. The script creates a temporary synthetic project, verifies artifact signatures, and tests a successful publication followed by a failed validation. It checks that the previous successful version remains current. The two modules `artifact_guard.py` and `transactional_replay.py` are byte-for-byte copies of the modules used in the study.

`snapshot_summary.json` contains counts and embedding digests from the server's archived outputs. Seven rows cover the baseline, five constructed update events and the separate frozen corpus. The digests are SHA-256 values of the saved array files. The verifier checks that a same-size correction changed the embeddings, while the unchanged-input scenarios retained the baseline bytes. It also checks the archived statuses for two injected failures and eleven answer-cache tests.

The five event names are new, modified, excluded after rescreening, unchanged and no incoming records. They use small constructed fixtures. The separate full-corpus check covered 6,074 articles, 5,933 findings and 89,236 RDF triples. The archive records that a retraction flag alone left the old finding in place. The cache tests used a control-flow stub in place of answer generation.

Running this compact example executes the study's two release-management modules against new local test files. The full-corpus rows report saved outputs. Rebuilding those indexes also requires the archived study tables, RDF construction code and original embedding weights.
