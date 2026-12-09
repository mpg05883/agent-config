# Surveys, reviews and benchmarks of time series foundation models (as of 2026-12-08)

Reading-depth tags: (full text) = body read, (abstract) = abstract or landing page only, (search result) = search snippet or index listing only, lower confidence. All pages were read through a fetch tool that summarizes them, so check exact wording and numbers against the source before quoting.

## Which surveys and reviews exist, and which are the newest and strongest?

### Takeaway
The strongest recent survey found is Xie et al., "A Survey of Post-Training in Time Series Foundation Models" (accepted by TMLR, coverage to April 2026), but it covers only post-training. No recent, peer-reviewed, time-series-only survey of the whole field with a stated cutoff was found. The standard broad map (Liang et al., KDD'24) dates from June 2024.

### Cited Findings
- Xie et al. review post-training methods publicly available up to April 2026, including venue papers and arXiv preprints (full text, first 100k of 127k characters) — [arXiv 2607.20002v4](https://arxiv.org/html/2607.20002v4)
- OpenReview lists it as "Accepted by TMLR" — [OpenReview API](https://api2.openreview.net/notes/search?term=A%20Survey%20of%20Post-Training%20in%20Time%20Series%20Foundation%20Models&limit=5). First posted 2026-07-22, v4 2026-11-08 (abstract) — [arXiv API](http://export.arxiv.org/api/query?search_query=ti:%22time+series%22+AND+ti:%22foundation+models%22+AND+(ti:survey+OR+ti:review)&sortBy=submittedDate&sortOrder=descending&max_results=30)
- Laglil et al., "Foundation Models and Fine-Tuning" (v1, 2026-07-25), reviews zero-shot forecasting foundation models and runs fine-tuning experiments. Its model selection was frozen on 9 April 2026 from the GIFT-Eval leaderboard (full text, first 100k of 118k characters) — [arXiv 2607.23146](https://arxiv.org/html/2607.23146v1)
- Cai, Jiang, Liu and Ye, "From Universal Prediction to Universal Workflows: A Survey of Foundation Models for Tabular and Time Series Data", Frontiers of Computer Science, received 2026-07-03, accepted 2026-09-18, online 2026-09-22. No coverage date on the page (abstract) — [journal page](https://journal.hep.com.cn/fcs/EN/10.1007/s11704-026-61367-2)
- **Check before citing Cai et al.:** the fetch tool reported change-history text on that page mentioning a retraction note and a correction. I could not tell whether it applies to this article or is page boilerplate. The Springer URL for the DOI returned 404 — [journal page](https://journal.hep.com.cn/fcs/EN/10.1007/s11704-026-61367-2)
- "A Survey on Foundation Models for Structured Data: Tabular, Time Series, and Graphs" is listed in IEEE TKDE, DOI 10.1109/TKDE.2026.3717198 (search result, not opened) — [Semantic Scholar citations list](https://api.semanticscholar.org/graph/v1/paper/arXiv:2403.14735/citations?fields=title,year,venue,externalIds,citationCount&limit=100)
- Liang et al., "Foundation Models for Time Series Analysis: A Tutorial and Survey", KDD'24 per the authors' arXiv comment, v3 2024-06-18. No stated literature cutoff (full text) — [arXiv 2403.14735](https://arxiv.org/html/2403.14735v3)
- Other time series surveys found, not read (search result) — [arXiv API](http://export.arxiv.org/api/query?search_query=ti:%22time+series%22+AND+ti:%22foundation+models%22+AND+(ti:survey+OR+ti:review)&sortBy=submittedDate&sortOrder=descending&max_results=30):
  - Ye et al., "Empowering Time Series Analysis with Foundation Models: A Comprehensive Survey", arXiv 2405.02358, v4 2025-09-17
  - Kottapalli et al., "Foundation Models for Time Series: A Survey", arXiv 2504.04011, 2025-04-05
  - Liu et al., "Empowering Time Series Analysis with Synthetic Data" (synthetic data angle), arXiv 2503.11411, 2025-03-14
  - Miller et al., "A Survey of Deep Learning and Foundation Models for Time Series Forecasting", arXiv 2401.13912, 2024-01-25
- Adjacent: Besher et al., "Beyond Point Forecasts" (probabilistic forecasting for time series and spatiotemporal data), noted as published in TMLR 11/2026, arXiv 2609.13345 (search result) — [arXiv API](http://export.arxiv.org/api/query?search_query=abs:%22time+series+foundation+models%22+AND+(ti:survey+OR+ti:review+OR+ti:overview+OR+ti:landscape)+AND+submittedDate:%5B202506010000+TO+202612080000%5D&sortBy=submittedDate&sortOrder=descending&max_results=40)
- Adjacent: a preprint surveying 45 articles on how these models are evaluated (search result, not opened) — [Zenodo](https://zenodo.org/records/24279625)

### Inferences
- "Newest good survey covers to April 2026" applies to post-training (Xie) and forecasting models (Laglil, a weaker preprint). Anything released from May to December 2026 is outside both stated windows.
- Laglil et al. is useful for its model table but weak as evidence. Its abstract says fine-tuning consistently improves accuracy, while its own tables show zero-shot winning in 5 of 15 (Chronos 2) and 4 of 15 (TTM-R3-PT) MWQL configurations.
- The report writer will need primary sources for late-2026 models. Names seen only in search results and vendor pages: TimesFM 3.0, t0-gamma, TimeH2O-v1, Timestral-209M, TiRex-2, Toto 2.0.

### Gaps
- No whole-field, time-series-only survey covering late 2026 was found. The searches were not exhaustive.
- Ye, Kottapalli, Miller, Liu and the TKDE survey were not read, so their taxonomies and cutoffs are unknown. The TKDE survey did not appear in an arXiv title query.
- Citation chasing covered only the first page (100) of citations of Liang et al. References and citations of Xie et al. and GIFT-Eval were not traversed.

## What taxonomy do they use to divide the field?

### Takeaway
Broad surveys divide by methodology: architecture, pre-training, adaptation, and data type or modality. Recent narrower work divides post-training by where it intervenes in the prediction pipeline.

### Cited Findings
**Liang et al. (2024), the broad methodology taxonomy** (full text) — [arXiv 2403.14735](https://arxiv.org/html/2403.14735v3)
- Data category: standard time series; spatial time series (spatio-temporal graph, raster); others (trajectories, event sequences).
- Architecture: Transformer-based (encoder-only e.g. Moirai; encoder-decoder e.g. Chronos, TimeGPT-1; decoder-only e.g. TimesFM, Lag-Llama; LLM-repurposed e.g. Time-LLM); non-Transformer (MLP e.g. TTM, CNN, RNN); diffusion-based.
- Pre-training: fully supervised; self-supervised (generative, contrastive, hybrid).
- Adaptation: direct use (zero-shot), fine-tuning, prompt engineering, tokenization, privacy-preserving adaptation.
- Modality: single or multi-modal. Also application domains.

**Xie et al. (2026), post-training by locus of intervention** (full text) — [arXiv 2607.20002](https://arxiv.org/html/2607.20002v4)
1. Parameter adaptation: full fine-tuning and continual pretraining; parameter-efficient adaptation; test-time and online adaptation.
2. Context augmentation: retrieval; memory; context transformation.
3. Model composition: model selection; adaptive fusion; sequential and agentic fusion.
4. Output processing and uncertainty control: forecast refinement; calibration; probabilistic output; anomaly detection.
5. Compression and specialization: distillation; pruning.
- Their TSFM definition: pretrained on multi-source time series (possibly other modalities) under a generic objective, usable zero-shot without per-dataset retraining. Pretraining objectives listed: forecasting, reconstruction, masked modeling, contrastive, in-context learning, sequence-to-sequence. Data: real, synthetic or mixed (full text) — [arXiv 2607.20002](https://arxiv.org/html/2607.20002v4)

**Laglil et al. (2026), forecasting models** (full text) — [arXiv 2607.23146](https://arxiv.org/html/2607.23146v1)
- Architecture: Transformer encoder-decoder (Chronos), decoder-only (TimesFM, Toto, Moirai 2.0, Timer-S1), encoder-only (Moirai, Chronos 2); recurrent (TiRex); MLP-Mixer (TTM).
- Loss: cross-entropy; mixture-distribution log-likelihood; quantile; composite.

**Cai et al. (2026), tabular plus time series** (abstract) — [journal page](https://journal.hep.com.cn/fcs/EN/10.1007/s11704-026-61367-2)
- Input encoding, architecture, pre-training strategy, adaptation technique. Covers native and LLM-adapted models, plus agentic workflow frameworks.

### Inferences
- A workable report taxonomy: (1) model origin (native time series vs LLM- or vision-repurposed), (2) architecture, (3) pre-training objective and data (real, synthetic, mixed), (4) output type (point, quantile, distribution, discrete tokens), (5) tasks, (6) adaptation or post-training using Xie's five loci. This is my synthesis, not any one survey's scheme.
- Liang's 2024 scheme predates the shift in the 2026 literature toward post-training and agentic composition.

### Gaps
- No survey read here gives a separate axis for covariate or multivariate support, or for tabular-model-based forecasters. Laglil mentions covariate support only as a model feature.

## Which benchmarks do they or others rely on?

### Takeaway
For forecasting, the main ones are GIFT-Eval, fev-bench and the newer leakage-focused TIME. The broad 2024 survey names no standard benchmark, and Xie et al. note that much post-training work is forecasting-only.

### Cited Findings
- **GIFT-Eval** (2024): 23 datasets, about 144,000 series, 177 million points, 7 domains, 10 frequencies; short to long horizons; a roughly 230-billion-point pretraining corpus built to avoid evaluation overlap; 17 baselines (abstract) — [arXiv 2410.10393](http://export.arxiv.org/api/query?search_query=ti:%22Foundation+Models+for+Structured+Data%22+OR+id:2403.14735+OR+id:2410.10393+OR+id:2509.26468&max_results=10)
- **fev-bench** (2025, v5 2026-11-04): 100 forecasting tasks in 7 domains, 46 with covariates; bootstrapped confidence intervals, win rates and skill scores. Authors' comment says published at NeurIPS 2026 Evaluations & Datasets track, not verified (abstract) — [arXiv 2509.26468](http://export.arxiv.org/api/query?search_query=ti:%22Foundation+Models+for+Structured+Data%22+OR+id:2403.14735+OR+id:2410.10393+OR+id:2509.26468&max_results=10)
- **TIME** (2026): 50 new datasets, 98 tasks, 12 models; MASE and CRPS normalized to Seasonal Naive, geometric mean (full text, v1, first 100k of 183k characters) — [arXiv 2602.12147](https://arxiv.org/html/2602.12147v1); proceedings entry: [PMLR v306](https://proceedings.mlr.press/v306/qiao26g.html)
- TIME argues that GIFT-Eval, TFB and fev-bench reuse legacy data, check data quality weakly, set tasks mechanically and analyze results rigidly, and that public datasets may already be in pretraining corpora (full text) — [arXiv 2602.12147](https://arxiv.org/html/2602.12147v1)
- TIME results (TIME datasets, task-level, v1): TimesFM-2.5 lowest normalized MASE, Chronos-2 best normalized CRPS; rankings change with aggregation level (full text) — [arXiv 2602.12147](https://arxiv.org/html/2602.12147v1)
- Contamination example: Chronos 2 and TTM-R3-PT were pre-trained on part of the GIFT-Eval training data (full text) — [arXiv 2607.23146](https://arxiv.org/html/2607.23146v1)
- Xie et al. cite GIFT-Eval and fev-bench, plus the UCR and UEA archives (classification) (full text, truncated) — [arXiv 2607.20002](https://arxiv.org/html/2607.20002v4)
- Related: "Deep Time Series Models: A Comprehensive Survey and Benchmark" (arXiv 2407.13278) reportedly includes six foundation models in its evaluation (search result) — [arXiv](https://arxiv.org/html/2407.13278)
- Late-2026 leaderboard leadership is claimed mostly by vendors and differs by benchmark and metric, e.g. [H2O.ai news](https://www.hpcwire.com/aiwire/2026/10/26/h2o-ai-releases-timeh2o-v1-foundation-model-for-time-series-forecasting/) and [The Forecasting Company](https://www.theforecastingcompany.com/blog/t0-gamma/) (search result)

### Inferences
- GIFT-Eval, fev-bench and TIME scores are not comparable with one another: datasets, splits and aggregation differ.
- Zero-shot rankings on GIFT-Eval need a contamination caveat. TIME is the better check for leakage, with its model set current only to about early 2026 in v1.

### Gaps
- Official live leaderboards were not opened, so no current ranking is verified.
- No benchmark source was retrieved for anomaly detection, classification or imputation beyond the UCR/UEA mention. TFB and TSFM-Bench primary papers were not opened. An OpenReview search shows "FoundTS" benchmarking paper as withdrawn from ICLR 2025 — [OpenReview API](https://api2.openreview.net/notes/search?term=A%20Survey%20of%20Post-Training%20in%20Time%20Series%20Foundation%20Models&limit=5)
