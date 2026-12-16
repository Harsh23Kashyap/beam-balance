# Beam Balance

A saved-data audit of duplicate voting in CHSER, with a local five-hypothesis reranker and a numerical case-review desk.

On all **26,687 released test rows**, distinct-vote medoid produced **24.690% corpus WER**, compared with **25.049%** for duplicate-counted medoid. The registered difference is **−0.359 percentage points**, or 1,106 fewer word edits across 308,101 reference words: 718 cases improved, 118 worsened and 25,851 tied. The first-hypothesis control had 30.813% under this audit’s exact saved-token scoring. This is a fixed-file result, not a population inference, new ASR architecture or matched win over a learned corrector.

- [Interactive review and local reranker](https://harsh23kashyap.github.io/beam-balance/)
- [Source paper](https://www.isca-archive.org/interspeech_2025/balajishankar25_interspeech.html): Balaji Shankar, Wang, Zhang, Shi and Alwan, Interspeech 2025.
- [Author repository](https://github.com/balaji1312/CHSER), pinned at `2fcf8a3a27623d4f590561a184e6c41dd88fa5b3`.
- [Frozen protocol](PROTOCOL.md), [findings and limitations](FINDINGS.md), [reading ledger](SOURCE_READING.md).

The source generator can pad short lists by copying candidates. This audit does not establish the cause of any individual duplicate or reconstruct ASR probabilities. Generic medoids, consensus and deduplication are established operations. The rank-weight control `[16,8,4,2,1]` structurally equals the first hypothesis; it is explicitly a sanity control. No weights were replaced after scoring.

The separate oracle audit includes all 632 zero-overlap test rows. The order-free compositional bound is 9.298% on all records versus 8.683% under an explicitly source-code-like nonempty filter. These have different reference-word denominators. Oracles use the reference and are not deployable speech decoders; this does not establish how the paper’s published table was produced.

## What is in this repository?

Independently written algorithms, the prospective protocol/input hashes, numerical per-row evidence, first complete outputs, verification receipts and the website. **No child transcript strings, upstream code, paper figures, audio or weights are republished.** No explicit license was identified in the pinned upstream tree; visibility is not presented as a redistribution grant. The locally editable example is separately authored and clearly labeled.

The public history is a curated release. The prospective private freeze commit was `0786995`, before source scoring; `FREEZE.json` binds those bytes. All 48,084 development/test rows were independently checked using a separate full-matrix edit-distance implementation. A separate Decimal check covers all cohort summaries and oracle denominators. See `first-results/independent-validation.json` and `qa/postrun-numeric-check.json`.

## Verify saved numerical evidence

Python 3.12+ and Node 20+; no package installation or model account is required.

```sh
python3 validate_release.py
python3 check_browser_core.py
```

The original Decimal-check CLI preserves its receipt and refuses to overwrite it. For a read-only recheck use this instead of its CLI:

```sh
python3 -c "from postrun_numeric_check import main; print(main())"
```

Browser reranking parity covers 1,024 authored lists and three malformed-input cases. The public release validator binds all 26,687 numerical case projections and 54 shards to the preserved outputs. That check does not itself regenerate word distances from hidden source text.

For the full independent source-distance verification, acquire the pinned public files locally and preserve the original receipt:

```sh
python3 download_inputs.py
python3 -c "from pathlib import Path; from verify import verify_all; print(verify_all(Path('first-results')))"
```

`download_inputs.py` checks exact sizes and SHA-256 values. It does not accept terms, upload transcripts, fetch audio or execute upstream code. The raw files stay under ignored `sources/`.

For a fresh execution, use a new output directory; original outputs are never replaced:

```sh
python3 study.py fresh-results
python3 verify.py fresh-results
```

No reference reaches the selector. Reference tokens are used only afterward for scoring. Development data is descriptive corroboration, not a parameter-selection set.

## Website

```sh
python3 build_site_data.py
python3 scripts/build_site.py
python3 -m http.server 4715 --bind 127.0.0.1 --directory site
```

The saved review checks overview and shard hashes, and blocks export when evidence is unavailable or altered. The local reranker performs token-distance arithmetic in the browser, with five nonempty candidates and a 200-word limit per candidate. It does not upload inputs, hear speech, use references or predict accuracy. Notes stay in local storage unless exported. Page editing is a presentation preview; it never updates saved research or GitHub. Cancel restores the page and resets the local example.

The site’s text-scale control was checked at 200% on desktop and phone after an overflow repair. This is distinct from real browser zoom or a real device. Spoken-reader, OS reduced-motion, denied-storage and complete contrast/performance audits remain explicit gaps in `qa/UI_REVIEW.md`. No school, author or lab affiliation/endorsement is implied.
