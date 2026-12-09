## Chronos: Learning the Language of Time Series
- Authors: Abdul Fatir Ansari, Lorenzo Stella, Caner Turkmen, Xiyuan Zhang, Pedro Mercado, Huibin Shen, Oleksandr Shchur, Syama Sundar Rangapuram, Sebastian Pineda Arango, Shubham Kapoor, Jasper Zschiegner, Danielle C. Maddix, Hao Wang, Michael W. Mahoney, Kari Torkkola, Andrew Gordon Wilson, Michael Bohlke-Schneider, Yuyang Wang
- Year: 2024
- Venue: arXiv (published version not checked)
- Status: Unverified ([paper](https://arxiv.org/abs/2403.07815))
- Link: https://arxiv.org/abs/2403.07815
- Depth: abstract only
- Type: method
- Summary: Zero-shot forecasting by quantizing scaled values into a vocabulary and training T5 models (20M-710M) with cross-entropy on public plus Gaussian-process data. On 42 datasets it wins clearly on data in its training corpus and is comparable to trained baselines on unseen data. Limitation: univariate, token-based design later replaced in Chronos-2.
- Found by: arXiv id_list lookup (known foundational work)

## A decoder-only foundation model for time-series forecasting
- Authors: Abhimanyu Das, Weihao Kong, Rajat Sen, Yichen Zhou
- Year: 2024 (arXiv v4; first posted 2023)
- Venue: ICML 2024 according to the authors' GitHub page, not confirmed on a venue record
- Status: Unverified ([paper](https://arxiv.org/abs/2310.10688))
- Link: https://arxiv.org/abs/2310.10688
- Depth: abstract only
- Type: method
- Summary: The original TimesFM. A patched decoder-only attention model pretrained on a large time series corpus, with zero-shot accuracy approaching per-dataset supervised models. Limitation: later versions (2.5, 3.0) changed size, outputs and inputs and have no report read here.
- Found by: arXiv id_list lookup; GitHub google-research/timesfm

## Chronos-2: From Univariate to Universal Forecasting
- Authors: Abdul Fatir Ansari and co-authors (full list not captured)
- Year: 2025
- Venue: arXiv (extended version arXiv 2610.41956, titled "Chronos-2: A foundation model for multivariate time series forecasting", October 2026)
- Status: Unverified ([paper](https://arxiv.org/abs/2510.15821))
- Link: https://arxiv.org/abs/2510.15821
- Depth: full text
- Type: method
- Summary: Encoder-only transformer with alternating time and group attention and 21-quantile output, handling univariate, multivariate and covariate-informed forecasting. Leads fev-bench, GIFT-Eval and Chronos Benchmark II at release. Limitations: partial overlap with GIFT-Eval training portions, modest multivariate gains, numeric and categorical covariates only. Note: the title of 2510.15821 is from prior knowledge and was not returned by the fetch, so check it before citing.
- Found by: surveys notes; arXiv API title query

## TiRex-2: Generalizing TiRex to Multivariate Data and Streaming
- Authors: Patrick Podest and co-authors (full list not captured)
- Year: 2026
- Venue: NeurIPS 2026 (oral)
- Status: Peer-reviewed ([evidence](https://api2.openreview.net/notes/search?term=TiRex-2%3A%20Generalizing%20TiRex%20to%20Multivariate%20Data%20and%20Streaming&limit=5))
- Link: https://arxiv.org/abs/2607.01204
- Depth: full text (first 100k of 169k characters)
- Type: method
- Summary: Extends the xLSTM forecaster to multivariate data and covariates with constant-cost streaming, using synthetic coupling for multivariate training data. Close to Chronos-2 on fev-bench (slightly lower skill) and ahead on GIFT-Eval under matched training conditions. Limitations: patch-level streaming, recomputation when future covariates are revised.
- Found by: web search "TiRex-2 Toto 2.0 technical report"

## Toto 2.0: Time Series Forecasting Enters the Scaling Era
- Authors: Emaad Khwaja and co-authors (full list not captured)
- Year: 2026
- Venue: arXiv
- Status: Unverified ([paper](https://arxiv.org/abs/2605.20119))
- Link: https://arxiv.org/abs/2605.20119
- Depth: full text
- Type: method
- Summary: Five open-weight sizes (4M-2.5B) trained on observability and synthetic data. Accuracy rises with size on BOOM, GIFT-Eval and TIME. Limitations: no formal ablations, no multivariate benchmark results, weak very long horizons, BOOM is the authors' own benchmark.
- Found by: web search "TiRex-2 Toto 2.0 technical report"

## Timestral
- Authors: Adrien Petralia, Alexandre Gavaudan, Artjom Joosen, Etienne Goffinet, Richard Kurle, Yassine El Ouahidi, and many others
- Year: 2026
- Venue: arXiv
- Status: Unverified ([paper](https://arxiv.org/abs/2610.37585))
- Link: https://arxiv.org/abs/2610.37585
- Depth: abstract only
- Type: method
- Summary: Four probabilistic models (5M-209M) with decoupled horizon forecasting, known-future covariates and synthetic pretraining followed by real plus synthetic post-training. Claims the top two places on every metric of GIFT-Eval, TIME and fev-bench. Limitation: numbers and leakage handling not read.
- Found by: web search "Google Research blog TimesFM-3"; arXiv id_list lookup

## Search log

All lookups 2026-12-08.

| Query or lookup | Source | Worked |
|---|---|---|
| Read survey notes (surveys.md) | local file | yes |
| "TimesFM 3.0 release 2026" | web search | yes |
| "arXiv 2026 TiRex-2 Toto 2.0 time series foundation model technical report" | web search | yes |
| abs:"time series foundation model" AND forecasting AND model-name titles, newest first | arXiv API | yes |
| arXiv 2510.15821 HTML | arXiv | yes |
| arXiv 2607.01204v2 HTML | arXiv | yes, truncated at 100k characters |
| arXiv 2605.20119v2 HTML | arXiv | yes |
| google-research/timesfm | GitHub | yes |
| "Google Research blog TimesFM-3 multivariate forecasting architecture benchmark GIFT-Eval" | web search | yes |
| TimesFM-3 blog post | research.google | yes |
| arXiv 2609.24559 HTML (t0) | arXiv | no, 404 |
| id_list of 13 papers (abstracts) | arXiv API | yes |
| TiRex-2 title | OpenReview API | yes, NeurIPS 2026 oral |
| Moirai title | OpenReview API | only a CoRR import, no venue record |
| TimesFM title | OpenReview API | no matching record |

Not done (tool budget): citation and reference chasing on any paper, proceedings checks for Chronos, TimesFM, Moirai and TTM, and venue checks for Chronos-2, Toto 2.0 and Timestral.
