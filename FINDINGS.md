# Beam Balance — distinct hypotheses, unequal votes

The full released CHSER test file contains26,687rows and308,101reference words. Distinct-vote medoid incurred76,070word edits (24.68996%corpus WER), compared with77,176 (25.04893%)for multiset medoid. The registered primary difference is−1,106edits, or−0.358973percentage points. There were718gains,118losses and25,851ties. This is a conditional census of the pinned file, not a speaker-population effect or an ASR-model training result.

Against the first hypothesis, distinct medoid removed18,865net edits (−6.12299points;8,199gains,3,032losses,15,456ties). The first hypothesis had30.81295%WER under exact saved whitespace tokenization. The source paper reports30.5%; normalization/version/scoring provenance is not established as identical, so this is not an exact table reproduction. The source's learned T5system was not run or beaten in a matched comparison.

3,374test rows contain duplicate token sequences. Distinct versus multiset selection changes879indices; not every changed selection changes reference error. Unique-only rows have exactly equal choices. The source generator can pad candidates by copying existing hypotheses, but the audit does not prove the cause of any individual duplicate or recover missing ASR probabilities. Counting each distinct string equally is a sensitivity assumption; neither candidate count is a calibrated posterior.

The separate development file corroborates direction:21,397rows,259,189words,−613edits/−0.236507points versus multiset (486gains,98losses,20,813ties). No threshold, arm, normalization or cohort was chosen using those outcomes.

The fixed rank-weighted control[16,8,4,2,1] equals the first hypothesis. This is structural: by the triangle inequality, first-rank weight16exceeds the remaining total15, so no distinct candidate can lower its weighted distance. It is a dominant-rank sanity control, not evidence from an independent competitive decoder. This limitation was recognized after first scoring and is recorded without replacing the registered weights or rerunning the experiment.

## Oracle denominator audit

The reference-aware N-best bound is54,593edits/17.71919%. The order-free union-token-multiset compositional bound counts28,646missing tokens across all308,101reference words:9.29760%. There are632zero-overlap rows with2,074reference words. The explicitly source-code-like nonempty-composition filter leaves26,055rows/306,027words,26,572missing tokens and8.68289%. These are different denominators. The inspected author script skips empty compositions; this does not establish the paper used that exact branch, nor assert the published result is wrong. Both oracle operations use the reference and are not deployable decoders; the compositional operation also permits arbitrary token reordering.

## Verification and limits

Private prospective commit0786995bound the protocol, algorithms, input hashes and authored checks before released-data scoring. The first execution completed without schema failures or a rerun. Independent verification recomputed48,084full candidate distance matrices, all candidate/reference edit distances, reference-blind choices, repetition counts and oracle missing tokens. A separate45-digit Decimal check covered all16overall/cohort/bin summaries, gains/losses and both oracle denominators.

No source transcript, reference code, checkpoint or audio will be republished. Released rows lack source-domain, speaker and age IDs; no invented subgroup comparison or speaker-bootstrap interval is reported. Adjacent repeated tokens are a lexical count, not annotated disfluency accuracy. No clinical, student-assessment, fairness, production or learned-corrector superiority claim follows.

The application will combine a numerical saved-row review with a local five-hypothesis reranker. Its editable examples are separately authored and must be labelled demonstrations. It can make vote sensitivity inspectable; it does not hear speech or estimate confidence. A useful unrun follow-up would compare non-dominating calibrated posterior weights, actual learned correction outputs and speaker-aware evaluation under cleared data permissions.
