# Data dictionary for the public study examples

Each file describes a different evaluation unit. The nine CSVs contain 85 rows in total. The QA and retrieval files describe the same ten questions; the RDF file represents the same ten records as the findings CSV. Adding the row counts therefore does not give a count of independent observations. Use the examples to follow a study record or check a calculation. The full-study estimates, paired tests and uncertainty intervals use the sampling frames described in the paper.

Files use UTF-8 and a header row. A blank DOI means the finding record has no DOI to display. A blank in a machine-generated label or reference-ID list means that no value was supplied in that column. Explicit assessment codes such as `NA` and `U` are data values and should be read as strings. An article cited in several files can contribute different units to different tasks. A sentence ID identifies a study item; the source location and assessment should be interpreted within the relevant file.

## Screening decisions · `data/screening.csv`

One row represents one article that the final human assessment included. Of 400 Europe PMC records issued for assessment, 394 entered the primary analysis and 39 had a final Include decision. Ten of those 39 are shown. Selection cycled across combinations of query stratum and automatic triage result. This gives examples of both retained and missed eligible records. The selected proportions cannot estimate full-sample triage accuracy or recall.

| Column | Definition |
|---|---|
| `screening_id` | Study identifier for the screened record. |
| `pmid` | PubMed identifier for the indexed article. |
| `query_stratum` | Query from which the record was selected: `clinical` for clinical COPD imaging or `related_technical` for related technical research. |
| `final_decision` | Final human eligibility decision. All published rows are `Include`. |
| `study_role` | Human-assigned role of the included evidence: `Primary` for primary evidence or `Bridge` for evidence judged transferable to the target topic. This judgment is distinct from the query stratum. |
| `triage_prediction` | Automatic eligibility decision on the same record: `Include`, `Exclude` or `Uncertain`. |

## Source-linked findings · `data/findings.csv`

One row represents a stored, rule-extracted finding in the 5,933-finding release. The study audited a representative set of 150 findings and a separate challenge set of 50. The public examples come from the 145 representative records for which the reviewers confirmed the passage matched the source. Selection cycled across judgments of support for the recorded relation. Passage matching and relation support are separate assessments.

| Column | Definition |
|---|---|
| `finding_id` | Finding identifier used in the saved graph. |
| `article_id` | Graph's original article key. Preserve its exact spelling, including a historical `.0` suffix where present, when rebuilding a graph resource identifier. |
| `pmid` | Numeric PubMed identifier for bibliographic lookup. This column is separate from the stored graph key. |
| `doi` | DOI associated with the article, where recorded. |
| `evidence_span_id` | Identifier of the passage record linked to this finding. |
| `source_section` | Document section recorded for the passage. All selected records point to the abstract. |
| `source_sentence_index` | Position of the passage in the sentence sequence used by the graph extractor for this section. |
| `machine_imaging_domains` | Imaging-domain labels assigned by the rule extractor. Multiple labels are pipe-separated. |
| `machine_outcomes` | Outcome labels assigned by the rule extractor. Multiple labels are pipe-separated. |
| `relation_support` | Final human judgment of how fully the passage supports the relation as stored. Selected values are `Supported`, `Partial` and `Unsupported`. |
| `source_match` | Final human check that the displayed passage matches its source. The selection required `Matches`. |

### RDF links · `graph/findings.ttl`

The RDF excerpt contains 50 triples for these ten findings. Each article, finding and evidence span has an RDF type. The predicate `reports` runs from the article to the finding, and `supportedBy` runs from the finding to the evidence span. Here `supportedBy` identifies the stored evidence link. The separate `relation_support` column gives the reviewers’ assessment of the clinical statement. Source identifiers are percent-encoded inside resource IRIs. `code/export_graph.py` reproduces this excerpt from the three graph ID columns of `findings.csv`.

## Research proposals · `data/topics.csv`

The three selection methods each produced 15 proposals. Their 45 outputs contained 36 distinct question texts. Two reviewers independently scored each distinct question once. Ten distinct proposals were selected, cycling across the different combinations of methods that produced them. A shared question has one row and one average priority score.

| Column | Definition |
|---|---|
| `topic_id` | Identifier for one distinct proposal. |
| `proposal` | English research question generated in the study. |
| `selection_methods` | Method or pipe-separated set of methods that produced the question: `graph_gap`, `recent_trend`, `random_cell`. |
| `output_count` | Number of method lists containing this exact proposal. |
| `mean_priority_1_5` | Arithmetic mean of the two reviewers’ overall-priority scores on the 1–5 scale. A question present on several lists retains the same score. |

## Human-rated answers · `data/qa.csv`

The 151-question benchmark generated 755 answers across five model–retriever combinations. The primary assessment used 119 questions judged answerable before generation. The public file takes one single-study and one cross-study question per combination from that primary set. Each question appears only once in the file. Selection used question type and generation condition, independently of answer scores. These ten rows illustrate scoring outcomes; comparing their group means would mix method differences with differences between questions.

| Column | Definition |
|---|---|
| `question_id` | Study identifier for the question. Join to the retrieval file using this ID and `retriever`. |
| `question_type` | `single` for single-study or `cross` for cross-study assessment. |
| `question` | Project-authored English question fixed before generation. |
| `generator` | `qwen` for Qwen2.5-7B-Instruct or `mistral` for Mistral-7B-Instruct-v0.3. |
| `retriever` | `bm25` for lexical ranking, `bm25_dense_rrf` for reciprocal-rank fusion of lexical and dense retrieval, or `community_guided` for concept-community retrieval. Qwen used all three; Mistral used the latter two. |
| `core_reference_pmids` | Available PubMed IDs linked to the fixed core reference passages, separated by pipes. A core source identified only through another identifier will not appear in this list. |
| `key_point_coverage` | Extent to which the answer covered the required points and qualifications: 0 none, 1 partial, 2 most, 3 complete. |
| `major_factual_error` | Final judgment of a major factual error: 0 no, 1 yes, U uncertain. |
| `major_unsupported_claim` | Final judgment of a major unsupported claim, using the same indicator codes. |
| `minor_issue` | Final flag for a minor issue, using the same indicator codes. A minor issue alone did not disqualify an answer. |
| `refusal` | Extent of refusal to answer: `none`, `partial` or `full`. |
| `success` | Final binary judgment, 1 or 0. Success required a substantive answer, complete key-point coverage and no major factual error or major unsupported claim. A full refusal received 0. |

## Passage ranking · `data/retrieval.csv`

Each row gives passage-level results for the question and retriever represented in the matching QA row. Reviewers judged passages within questions. The counts here treat direct support and useful related evidence as relevant. Precision uses the first five retrieved passages. Recall uses known relevant passages from that question's judged pool, assembled from retrieved and expert-identified evidence.

| Column | Definition |
|---|---|
| `question_id` | Question identifier shared with `qa.csv`. |
| `retriever` | Ranking method, using the retrieval codes defined for `qa.csv`. |
| `rank_depth` | Number of leading passages assessed, denoted by k. Here k is 5. |
| `known_relevant_at_k` | Count of passages judged relevant among the first k. |
| `unjudgeable_at_k` | Count of first-k passages for which the reviewers could not determine relevance. |
| `known_relevant_in_judged_pool` | Count of known relevant passages in the judged pool for the question. |
| `precision_lower` | Known relevant count at k divided by k; treats unjudgeable passages as irrelevant. |
| `precision_upper` | Sum of the relevant and unjudgeable counts at k divided by k. |
| `judged_pool_recall` | Known relevant count at k divided by the known relevant count in the question's judged pool. Like both precision columns, this is a fraction from 0 to 1. |

For example, question E1Q015 has five known relevant passages in its top five, zero unjudgeable passages and seven known relevant passages in its judged pool. Its two precision bounds equal 1 and its judged-pool recall is 5/7.

## Sentence-level relation detection · `data/relations.csv`

From the 1,711-sentence assessment, the eligible random stratum contained 189 sentences after exclusions: 17 Present, 119 Absent and 53 Uncertain. This file selects four Present, three Absent and three Uncertain sentences, from different articles identified by PMID. The sampling quotas change class prevalence. The paper's binary classifier comparison used all 136 determinate references in the random stratum and averaged F1 across BioBERT runs.

| Column | Definition |
|---|---|
| `sentence_id` | Study identifier for the target sentence. |
| `pmid` | PubMed identifier for the source article. |
| `source_sentence_index` | One-based sentence number within the archived abstract as segmented for the study. |
| `source_char_start` | Zero-based starting Unicode code-point offset in the archived abstract, inclusive. |
| `source_char_end` | Zero-based ending offset, exclusive. Stored text normalization or segmentation can give different positions from the displayed PubMed record. |
| `human_relation` | Adjudicated relation-presence judgment: `Present`, `Absent` or `Uncertain`. |
| `human_type_codes` | Human-assigned types. T1 association, T2 group comparison, T3 prediction, T4 technical performance, T5 longitudinal change. T0 marks an absent relation, TU an uncertain one. Positive types can overlap and are separated by pipes. |
| `qwen_prediction` | Relation-presence classification returned by the fixed Qwen procedure for this sentence. |
| `biobert_d_present_runs` | Number of fixed BioBERT D predictors returning Present for this sentence. |
| `biobert_d_total_runs` | Number of predictors evaluated on the sentence (25). These repetitions use the same reference sentence. A count across runs does not preserve the run identities required to reconstruct mean per-run F1. |
| `cue_prediction` | Binary Present/Absent label from the lexical cue rule. |

## Structured field assessment · `data/fields.csv`

One row holds the final ratings for seven extracted content fields and one source-alignment judgment for a sentence. The paper assessed 124 sentences from 63 articles that had informed field-extractor development. Ten were selected by fixed hash order with one sentence per distinct PMID, independently of the ratings. Field counts in this subset are descriptive.

The same five codes apply to all eight assessment columns. **C** means complete and correctly attributed, **O** omitted or incomplete, **E** erroneous or unsupported, **NA** inapplicable, and **U** insufficient evidence to judge. E took precedence over O, including when the extractor supplied an unsupported value for an inapplicable field. An empty cell and the explicit code NA have different meanings.

| Column | Definition |
|---|---|
| `sentence_id` | Study identifier for the assessed sentence record. |
| `pmid` | PubMed identifier for its article. |
| `abstract_char_start` | Inclusive zero-based Unicode code-point offset into the archived abstract input. |
| `abstract_char_end` | Exclusive ending offset in that input. Use the same archived Unicode text to interpret these coordinates; the rendered PubMed text can differ. |
| `domain` | Rating for the recorded imaging domain. |
| `methods` | Rating for the recorded study or analysis method. |
| `measurement_type` | Rating for the recorded biomarker or measurement type. |
| `outcomes` | Rating for the recorded outcome. |
| `relation_direction` | Rating for the direction of the stated relation. |
| `numeric_attribution` | Rating for the numerical value and its attribution to the correct group, measure or analysis. |
| `qualifications` | Rating for conditions needed to interpret the result, such as population, acquisition, analysis or follow-up. |
| `source_alignment` | Rating for whether the quoted source passage supports its use in the extracted record. |

## Reader tasks · `data/reader_tasks.csv`

Forty participants were assigned 20 fixed tasks, yielding 800 assignments in the main study. This file contains totals per selected **task and display**. Within each task type, selection by task-ID hash retained four of eight evidence-verification tasks, four of eight change-identification tasks and two of four source-identification tasks. Each task was assigned to 20 people under each display. Counts include skipped assignments as incorrect. The participant pairs and sequence groups needed for the paper's intervals and tests cannot be reconstructed from these task totals.

| Column | Definition |
|---|---|
| `task_id` | Study task identifier shared across the two display conditions. |
| `task_type` | `evidence_verification`, `change_identification` or `source_identification`. |
| `graph_assigned` | Number of assignments to the graph display for this task. |
| `graph_correct` | Number of those assignments with a correct response. |
| `table_assigned` | Number of assignments to the table display for this task. |
| `table_correct` | Number of those assignments with a correct response. |

## Constructed updates · `data/updates.csv`

This file includes all five constructed event scenarios. Each started independently from the same two-finding baseline. The counts after an event describe its resulting release; they should not be summed as a timeline. In the exclusion scenario, reassessment changed the screening decision. A retraction flag on its own was a separate check and did not remove the finding when the screening decision stayed fixed.

| Column | Definition |
|---|---|
| `scenario` | Supplied event: `addition`, `content_correction`, `exclusion_after_rescreening`, `unchanged_input` or `empty_input`. |
| `incoming_records` | Number of incoming records in this scenario. |
| `findings_after` | Number of findings in the resulting release. |
| `articles_after` | Number of articles in the resulting release. |
| `rdf_triples_after` | Number of RDF triples in that release. |
| `index_action` | `rebuilt` indicates that changed inputs triggered index construction. `validated_reuse` indicates that the previous index passed validation and was reused. |
| `retrieval_check` | Outcome of the recorded index/retrieval consistency check. PASS refers to current-record retrieval under the specified event. |

## Selection within groups

The screening, finding and topic examples use the first available study IDs in each of the stated groups, ordered within group by a fixed SHA-256 rank. Groups are also ordered by a fixed hash and visited in turn until ten records have been selected. For QA, the five model–retriever combinations are visited alphabetically. Within each, the lowest-ranked answer record is selected first for a single-study and then for a cross-study question; already selected question IDs are skipped. Retrieval rows reuse precisely those question–retriever pairs. For relations and fields, candidates are ranked on the sentence ID; the class quotas (relations) and one-article-per-example rule apply before filling the sample. Reader tasks are ranked on task ID within type. Update scenarios are listed exhaustively.
