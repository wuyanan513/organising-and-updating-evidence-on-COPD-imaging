# Reproducing the retrieval, answer and extraction analyses

This directory contains the coded inputs and analysis code for the 151-question, 1,711-sentence, and 124-record studies. Run the command below from this directory with Python and NumPy. The calculations were checked with Python 3.12.16 and NumPy 2.3.5.

```text
python replay.py --out calculated
```

The command calculates retrieval measures into `calculated/retrieval/` and writes answer, relation, field and agreement results to `calculated/results.json`. Choose an empty output directory to keep runs separate.

| Input under data/ | Unit and use |
|---|---|
| ranking_inputs/questions.json | Question identifiers, task roles and categories for 151 questions. |
| ranking_inputs/retrieval.json | Ranked passage identifiers for BM25, lexical–dense fusion and community retrieval. |
| ranking_inputs/qrels.json | 3,256 question–passage judgments. Grades 2 and 1 denote direct support and useful background, 0 denotes no relevance and U denotes an unjudgeable passage. |
| ranking_inputs/references.json and article_map.json | Confirmed core passage IDs for each question and integer codes for source articles. These preserve dependencies between questions sharing source material. |
| questions.json | Order and shared-source groups for the 119 answerable questions in the primary paired analysis. |
| answers.csv | Final assessments for 755 combinations of questions, models and retrieval methods. The code checks the joint success endpoint against coverage (3 is full), major factual and unsupported claims (0 means absent), and refusal. Minor issues do not by themselves preclude success. The 31 evidence-sufficiency tasks and one partly answerable question are summarised separately. |
| relations_random.csv | 189 eligible random-stratum sentences, 60 coded source families, one human reference, one Qwen prediction and 25 BioBERT procedure D predictions per sentence. Gold 1/0/−1 means present/absent/uncertain; a negative prediction code indicates no determinate model label. |
| relation_strata.csv | 1,711 sentences from 920 source groups. Includes sampling stratum, exclusions, human relation and type codes, Qwen result, the number of positive BioBERT predictions out of 25, and the cue-rule output. Types overlap. Type-specific sensitivity measures detecting the presence of a relation for sentences of that reference type. |
| fields.csv | Final assessments for 8 fields in each of 124 development-exposed sentences. The required flag is 1 if the reference contains the field and 0 if otherwise for E–K. For source alignment (L) this condition does not apply and the flag is blank. |
| agreement_counts.csv | Counts for each pair of independent grades for the joint QA endpoint and eight fields. These support agreement calculations without releasing individual expert assessments. |

The field codes E–L correspond to domain, method, measurement, outcome, relation, numeric attribution, necessary qualification and source alignment. The grade codes mean correct (C), omitted or incomplete (O), erroneous (E), inapplicable (NA), and uncertain (U).

### Interpretation and checks

- For primary retrieval precision at five using grades 1 and 2, the hybrid bounds are 0.71597–0.71765; the community bounds are 0.56303–0.56471. The bounds describe unjudgeable passages. Percentile uncertainty intervals for paired contrasts are separate. Recall is relative to the judged pool. See `macro_summary.json` for both relevance definitions.
- For the Qwen community-minus-hybrid answer comparison, 2 questions succeeded only with community retrieval and 6 only with hybrid. The paired difference is −0.03361 (shared-source interval −0.08333 to 0.00855); the two-sided exact McNemar P is 0.2890625. Holm adjustment applies separately to the three prespecified secondary comparisons.
- For relation detection, 136 random-stratum references are determinate. BioBERT D achieved mean run F1 0.63874 and Qwen F1 0.63636. Each bootstrap draw resamples the same source families for both methods and averages the 25 BioBERT F1 values within the draw. The D-minus-Qwen interval is −0.14983 to 0.17186.
- Among the 124 field records, 48 contain an erroneous field, 81 contain an omitted or incomplete field, and 27 contain both. Per-field denominators differ: 123 records required a qualification and 51 required numeric attribution. The field sample had informed development of the extractor.

The inputs cover analysis of the frozen predictions and human decisions. Model fitting, evidence retrieval from the full corpus, and answer generation require further materials, including licensed source text and model weights.

The `related_benchmarks` section of the output also covers three complementary analyses. `initial_qa.csv` supports descriptive abstention counts for the 30-question, five-method study. `stored_assertions.csv` and `stored_attributes.csv` support source matching, support for the recorded relation, and attribute counts in the 150-record representative and 50-record challenge samples. The two `article_sample_f1_*` files contain three point estimates and 5,000 paired article-bootstrap estimates for the separate 23-article relation assessment (110 determinate sentences). They reproduce the prespecified D-minus-cue and post hoc D-minus-Qwen contrasts from the saved draws. They do not regenerate those draws from the original articles.
