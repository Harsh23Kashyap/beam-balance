# Beam Balance — prospective hypothesis-vote and coverage audit

Freeze this protocol, independently implemented algorithms, pinned input hashes, authored fixtures and analysis before evaluating released dev/test hypothesis lists. Reading schema counts and the first record's shape/length is preflight, not a blind source intake. No error-rate or selection outcome on these files has been computed.

## Question and source boundary

Does counting each distinct candidate once, instead of counting duplicate entries as separate votes, improve a fixed consensus selector on the released CHSER test file? The source generator may pad short candidate lists by copying hypotheses. Duplication is observable; its cause and posterior probability are not. Equal distinct-candidate mass is an assumption, not a reconstruction of beam probabilities. Generic medoids, consensus and deduplication are established operations; this is a saved-data sensitivity audit, not a new ASR model or reproduction of the paper's learned GenSEC tables.

## Fixed source cohort

Use every row of pinned CHSER dev21397/test26687 JSON at commit2fcf8a3a27623d4f590561a184e6c41dd88fa5b3, hashes in DATA_INPUTS.json. No train file, source audio, model training or external inference. The test file is the primary fixed census; dev is a separate descriptive corroboration, never used to select a favorable policy or threshold. No truncation/common prefix. Exact whitespace-split tokens as saved, case and punctuation retained. Empty reference or malformed input fails the full primary, not survivor filtering. Require exactlyfive nonempty string candidates per row. Report actual schema failures without silently correcting inputs. There are no speaker/age/source IDs in released rows; do not infer them.

## Reference-blind policies

Distance is unit-cost token Levenshtein. Rank order is preserved. Four fixed arms:
1. First: input[0].
2. Multiset medoid: among allfive candidate indices, minimize sum of distances to allfive entries; lowest original index breaks ties.
3. Distinct medoid: collect first-occurrence unique token tuples. Choose a candidate minimizing summed distance to those unique candidates; break ties by original index. No weighting by output/reference.
4. Rank-weighted medoid: minimize distance sum to allfive candidates with fixed rankweights[16,8,4,2,1]; originalindex tie break. These arbitrary weights are a declared sensitivity control, not calibrated ASR scores.

Selectors receive only candidate token sequences, never reference tokens. References are used after choices for scoring. Preserve every row's5x5distance matrix, selected indices, candidate-reference error counts, reference-word count, duplicate/unique counts, adjacent-repeat counts and predictions' hashes, but no source transcript text in public numerical outputs. Duplicate-only/all-identical rows remain in every denominator.

## Primary and secondary endpoints

Primary on ALL26687 test rows: corpus WER percentage-point difference, distinct medoid minus multiset medoid, 100*sum(per-row edit-count difference)/sum(reference lengths). Lower is better. Also show each arm's exact edits/reference words, corpus WER, mean utterance edit-rate, exact-match count, changed-choice count, gains/losses/ties versusfirst andversusmultiset, duplicate-containing and unique-only cohorts, and bins by uniquehypothesiscount1..5. These are a fixed released-file census, not population/speaker inference. No confidence interval without independent speaker clusters. No claim of general improvement if first-copy or rank-weighted control erases the benefit.

Additional diagnostics, kept separate from deployable arms:
- N-best oracle: minimum reference edit distance across thefive candidates (reference-aware).
- Union-multiset compositional oracle: count tokens across allfive candidates; match each reference token to one available occurrence, allowing arbitrary order. Missing-token count is an attainable deletion-only bound under this order-free multiset contract, not an actual speech decoder or ordered-lattice result.
- Compute the compositional bound over ALL records, including zero-overlap rows (all reference tokens missing). Separately show an explicitly labelled source-code-like empty-composition-filtered aggregate and its retained reference-word denominator. Do not infer the published paper used the same branch or claim author error. Retain zero-overlap counts even whenzero.
- Distinct-vs-multiset selection costs and adjacent-identical-token retention are lexical diagnostics, not human-annotated disfluencies or child-development claims.

No parameter/normalization changes after scoring. Report both primary and all strong controls, regardless of direction. Preserve first outputs/failures. No automatic rerun on failure or new favorable subset.

## Verification and application

Before the source workload, exhaust short authored token strings against an independent edit-distance implementation, test duplicate-induced vote examples, first-index ties, all-identical candidates, zero-overlap oracle denominators and malformed inputs. Authored resource smoke does not touch released rows. Freeze in Git before one complete execution. An independent verifier will recompute distance matrices/scoring/selection with a separate dynamic-programming implementation and reaggregate all metrics. A tampered rehashed fixture must fail arithmetic checks.

Public outputs contain numerical counts and row indices/hashes only; no raw child transcripts, speaker IDs, source code or weights. The app explains voting with separately authored examples and offers a numerical saved-case review/export workflow. Any examples are labelled authored demonstrations, not observed utterances or evidence of measured improvement. No clinical, classroom-assessment, production, fairness or learned-corrector superiority claim. Source PDFs/figures stay private. No Gmail or outreach.
