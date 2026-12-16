# Abeer Alwan / CHSER source-reading ledger

Current UCLA ECE role verified from https://www.ee.ucla.edu/abeer-alwan/ on2026-12-16. No fullname/surname matches among original294 owner/sheet-contacted or prior181campaign identities. This is an additional ECE research fit, not a claim of CS-program advising or recruitment.

Read the complete5-page published ISCA2025paper,398layoutlines in ranges1–150,151–280,281–398, including all references. Visually inspected physicalpages2/3/4: Tables1–6 and Figures1–3. PDFsource/hash is in SOURCE_INTAKE.json; originalPDF/plots stay private. No separately linked supplement identified on the published article page; that is not proof none exists.

The paper compares traditional reranking, T5/Llama correction, prompting and oracles across child-speech datasets. Error types, POS and disfluency analysis are already source contributions; no novelty claim for finding child ASR difficult or treating repetitions carefully. Source reports corpus WER and utterance-level error analysis; our new numerical audit must distinguish corpus weighting from averages over utterance rates and must not claim a model-table reproduction.

Pinned author repository2fcf8a3a27623d4f590561a184e6c41dd88fa5b3 tree, README and attributes inspected. Full files read: code/analysis/compute_comp_wer.py; code/dataset_gen/gen_data.py; code/gensec/t5/config/flan_t5_large_lora_infer.yaml; code/gensec/t5/infer_flanec_lora.py. Other repository source and weights are not claimed read/executed. No explicit LICENSE/COPYING/terms path; README offers citation, not a license. Public redistribution will exclude source data/code/weights and originaltranscripts. Local numerical analysis uses pinnedpublicdev/testfiles; no modelAPIupload or audio acquisition.

Relevant implementation observations, established BEFORE outcome scoring:
- Generator normalizes with Whisper tokenizer and number-to-word conversion. It keeps unique hypotheses untilfive, then pads by random copying if needed. This does not prove that each duplicate in the released files was generated that way.
- Released rows have only input/output, not dataset/speaker/age IDs or probabilities. Do not invent source-domain/speaker subgroups or posterior probabilities.
- compute_comp_wer uses a reference-aware union token multiset, allows arbitrary ordering and skips records when its composed string is empty. Inspecting source establishes a possible denominator difference; it does not establish how many actual records are affected, or that the paper used that exact implementation path.
- Its N-best oracle uses the reference to choose the best candidate. Oracles are diagnostic bounds, not deployable decoders.
- The inference script loads external model checkpoints and emits both corpus WER and mean utterance edit-rate. We do not run/reproduce those T5 systems in this audit.

Proposed bounded extension: predeclare a reference-blind distinct-vote medoid comparison against multiset medoid, first hypothesis and fixed rank-weighted medoid on the full held-out file. Separately audit all-record oracle denominators. Generic medoid/deduplication are established operations, not a new ASR architecture. A benefit must survive the first-hypothesis control; negative results remain visible.
