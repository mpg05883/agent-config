# Time-series-native pretrained foundation models for forecasting, as of 2026-12-07

Depth labels: (full text) means the arXiv HTML body was read through a summarizing fetch tool, often only the first 100,000 characters. (abstract) means abstract or record page only. (snippet) means a search-result summary only, so verify before quoting. (repo) and (blog) are developer pages. Check any number against the paper before quoting it in a final report. Peer-review labels are in `native_models_papers.md`.

## What are the key design choices?

### Takeaway
By late 2026 the common recipe is a patched Transformer that mixes along time and across variates, predicts quantiles, forecasts the horizon in one pass, and trains on heavy synthetic data. The main outliers are TiRex (recurrent xLSTM), TTM (small mixer), Sundial (flow-matching sample generator) and TabPFN-TS (tabular model).

### Cited Findings

#### Design table: first generation (2023-2024)

| Model | Backbone | Input | Output | Pretraining data |
|---|---|---|---|---|
| TimeGPT-1 | Not stated in abstract | Not stated | Zero-shot forecasts | Not stated |
| Lag-Llama | Decoder-only Transformer, lags as covariates | Lags, univariate | Probabilistic | Multi-domain corpus |
| TimesFM | Decoder-only, patched | Input patch 32, output patch 128 | Point (MSE) | Real plus synthetic |
| Moirai | Masked encoder | Multi-patch | Mixture distribution | LOTSA, 27B+ observations |
| Chronos | T5, 20M-710M | Scaled values quantized to a vocabulary | Probabilistic (cross-entropy) | Public plus Gaussian-process synthetic |
| Timer | GPT-style decoder | Single-series sequences | Generative | Up to 1B points |
| TTM | TSMixer, from 1M parameters | Adaptive patching | Zero/few-shot forecasts | Public datasets |

- TimeGPT-1's abstract gives no architecture, data or numbers (abstract) — [arXiv 2310.03589](https://arxiv.org/abs/2310.03589)
- Lag-Llama is univariate, probabilistic, decoder-only (abstract) — [arXiv 2310.08278](https://arxiv.org/abs/2310.08278)
- TimesFM (200M model: 20 layers, width 1280) forecasts autoregressively in 128-step patches, scales by the first patch's mean and standard deviation, and uses point MSE loss. Training mix is 80% real (Google Trends, Wikipedia pageviews, public sets) and 20% synthetic (about 3M series from trends, ARMA, sinusoids). Removing synthetic data hurt (full text) — [arXiv 2310.10688v4](https://arxiv.org/html/2310.10688v4)
- Moirai: masked encoder trained on LOTSA (abstract) — [arXiv 2402.02592](https://arxiv.org/abs/2402.02592). Multi-patch inputs and mixture outputs are as described by its successor (full text) — [arXiv 2511.11698v3](https://arxiv.org/html/2511.11698v3)
- Chronos quantizes values into a fixed vocabulary and trains T5 models on public data plus Gaussian-process synthetic data (abstract) — [arXiv 2403.07815](https://arxiv.org/abs/2403.07815)
- Timer treats forecasting, imputation and anomaly detection as one generative task (abstract) — [arXiv 2402.02368](https://arxiv.org/abs/2402.02368)
- TTM is a lightweight mixer that runs on CPU (abstract) — [arXiv 2401.03955](https://arxiv.org/abs/2401.03955)

#### 2024-2025 shifts
- **Long context:** Timer-XL uses a decoder-only Transformer with TimeAttention over flattened patches, covering univariate, multivariate and covariate cases (abstract) — [arXiv 2410.04803](https://arxiv.org/abs/2410.04803)
- **Sundial:** continuous patches (no quantization), decoder-only, multi-patch prediction, and a flow-matching "TimeFlow Loss" that generates sample paths with no assumed distribution. Trained on TimeBench (over 1 trillion points, about 0.05% synthetic). Univariate pretraining, no explicit covariate support described (full text, partial) — [arXiv 2502.00816v4](https://arxiv.org/html/2502.00816v4)
- **TiRex:** xLSTM recurrent model with contiguous patch masking (CPM) for short and long horizons (abstract) — [arXiv 2505.23719](https://arxiv.org/abs/2505.23719)
- **TabPFN-TS:** 11M-parameter tabular model (TabPFN-v2) with temporal features and no time-series-specific pretraining. Supports covariates (abstract) — [arXiv 2501.02945](https://arxiv.org/abs/2501.02945)
- **TimesFM 2.5 (Sept 2025):** 200M (down from 500M in 2.0), context up to 16k, optional 30M quantile head up to 1k horizon, covariates through XReg (added Oct 2025), Apache-2.0 (repo) — [google-research/timesfm](https://github.com/google-research/timesfm)
- **Moirai 2.0:** switched to decoder-only, single patch size, 9 quantiles with recursive multi-quantile decoding. About 36M series (about 295B observations), mostly synthetic by series count (30M Chronos-Mixup plus 1M KernelSynth). Sizes 11.4M, 87.1M, 305M, and the small one was best (full text) — [arXiv 2511.11698v3](https://arxiv.org/html/2511.11698v3)

#### Synthetic data in 2026 models
- Chronos-2: real and synthetic univariate data plus synthetic multivariate coupling (mixing matrices, random MLPs, causal-graph VAR, random RNNs) (full text) — [arXiv 2610.41956](https://arxiv.org/html/2610.41956v1)
- TiRex-2: univariate corpora coupled on the fly by seven mechanisms (including linear and nonlinear structural causal models and cointegration). Removing any one costs about 2-3 fev-bench SQL skill points (full text, partial) — [arXiv 2607.01204](https://arxiv.org/html/2607.01204v2)
- Toto 2.0: 57.5% synthetic, 42.5% Datadog internal observability metrics, no public forecasting data. Up to 5.04T points (full text) — [arXiv 2605.20119](https://arxiv.org/html/2605.20119v2)
- Timestral: pretraining is entirely synthetic (context 8,192), then post-training on real plus synthetic (context 32,768). Real sources not detailed (full text) — [arXiv 2610.37585](https://arxiv.org/html/2610.37585v1)
- Timer-M1: synthetic "primitives" (periodicity, trend, delays, shared drivers, cointegration, event effects) plus real data (full text) — [arXiv 2610.11734](https://arxiv.org/html/2610.11734)
- Tabby: GIFT-Eval-Pretrain+, BLAST, and KernelSynth plus causal-model synthetic data, released with its full recipe (abstract) — [arXiv 2609.13956](https://arxiv.org/abs/2609.13956)

#### Output type
- Quantile heads: Chronos-2 (21 quantiles, 0.01-0.99) (full text) — [arXiv 2610.41956](https://arxiv.org/html/2610.41956v1); Toto 2.0 (9) (full text) — [arXiv 2605.20119](https://arxiv.org/html/2605.20119v2); Timestral (21, built to avoid crossing) (full text) — [arXiv 2610.37585](https://arxiv.org/html/2610.37585v1); TimesFM-3 (point plus 9) (blog) — [Google Research](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/); Timer-M1 (9) (full text) — [arXiv 2610.11734](https://arxiv.org/html/2610.11734); TiRex-2 (pinball loss at every step) (full text) — [arXiv 2607.01204](https://arxiv.org/html/2607.01204v2)

### Inferences
- Trend across these papers: point or discrete-token output gave way to direct quantile heads. Autoregressive decoding gave way to single-pass horizon masking (CPM and similar).
- Quantile heads give marginal quantiles per step, not joint sample paths. Sundial's generative output is the main exception here. UseCast (see surveys notes) criticizes quantile-only models on this kind of use.
- Synthetic data moved from a supplement (TimesFM, Chronos, Sundial) to the main source of cross-variate structure, or of all pretraining (Timestral).

### Gaps
- TimesFM paper data size is unclear in the fetched summary ("O(100B)" total versus about 300B Wikipedia points). Check the paper.
- Chronos-Bolt, Moirai-MoE, TSPulse, FlowState, Time-MoE and MOMENT were not researched.
- Chronos-2 corpus sizes fell outside the text read.
- Sundial Small and Large parameter counts were not retrieved.

## What changed in 2026, including multivariate and covariate support?

### Takeaway
The main change is native joint multivariate and covariate forecasting through attention across variates with explicit variate roles (target, past-only, known-future). Also new: scaling to billions of parameters (Toto 2.0, Timer-S1), streaming (TiRex-2), and several new entrants, while evidence that models really use past covariates remains weak.

### Cited Findings

#### Multivariate and covariate mechanisms

| Model (date) | Size | Cross-variate mechanism | Covariates |
|---|---|---|---|
| Chronos-2 (Oct 2025, extended Oct 2026) | 120M | Alternating time and "group" attention | Past and known-future |
| TiRex-2 (Jul 2026) | 38.4M univariate, 82.5M multivariate | Asymmetric group attention over xLSTM | Past and known-future |
| TimesFM-3 (Aug 2026) | 330M | Alternating causal time and variate attention | Past and known-future |
| Timestral (Oct 2026) | 5.2M-209M | Variate attention every fourth block | Past and known-future |
| Timer-M1 (Oct 2026) | 121M | Gated variate attention | Past and known-future |
| t0 (Sept 2026) | 102M, 256M | Alternating time and variate attention | Past and known-future |
| Toto 2.0 (May 2026) | 4M-2.5B | Alternating time and variate attention | No exogenous covariate support described |
| Moirai 2.0 (Nov 2025) | 11.4M-305M | None | None |

- **Chronos-2:** encoder-only, patch 16, context 8,192, horizon 1,024 in one pass. Group membership decides which series attend to each other. Stated limits: no static metadata, no text inputs (full text) — [arXiv 2610.41956](https://arxiv.org/html/2610.41956v1). First version posted Oct 2025 (abstract) — [arXiv 2510.15821](https://arxiv.org/abs/2510.15821)
- **TiRex-2:** targets can read covariates but not the reverse. Known-future covariates also get a reverse pass. Streaming costs about 15.5 ms per patch at any context length (full text) — [arXiv 2607.01204](https://arxiv.org/html/2607.01204v2)
- **TimesFM-3:** released 31 Aug 2026. Patch 32, single-pass masking, known-future covariate tokens carry a look-ahead patch, more than 1 trillion real plus synthetic points. No paper found, only blog and repo (blog) — [Google Research](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)
- TimesFM-3 weights are non-commercial. Commercial use goes through Google Cloud services (repo) — [google-research/timesfm](https://github.com/google-research/timesfm)
- **Timestral** (fetch summary says Mistral AI): causal encoder-only, patch 32, per-series roles, block-by-block beyond 1,024 steps (full text) — [arXiv 2610.37585](https://arxiv.org/html/2610.37585v1)
- **Timer-M1:** 12-layer 2D Transformer, patch 16, learned gates on variate attention (full text) — [arXiv 2610.11734](https://arxiv.org/html/2610.11734)
- **t0:** open weights, conditions on past and known-future covariates (abstract) — [arXiv 2609.24559](https://arxiv.org/abs/2609.24559)
- **Toto 2.0:** decoder-only, patch 32, single-pass masking, five sizes. Each size generally beats the smaller one on BOOM and GIFT-Eval ranks, but 313M edges 1B on TIME ranks (full text) — [arXiv 2605.20119](https://arxiv.org/html/2605.20119v2)
- **Moirai 2.0:** dropped covariates (minimal benefit) and cross-variate forecasting. Scaling up did not help (full text) — [arXiv 2511.11698v3](https://arxiv.org/html/2511.11698v3)

#### Scaling and objectives
- **Timer-S1** (Mar 2026): mixture-of-experts, 8.3B total and 0.75B active parameters, "Serial-Token Prediction" objective, TimeBench 1 trillion points, context 11.5K (abstract) — [arXiv 2603.04791](https://arxiv.org/abs/2603.04791)

#### Other 2026 entrants, found but not read in depth
- Falcon-X, heterogeneous multivariate modeling (snippet) — [arXiv 2605.27286](https://arxiv.org/html/2605.27286v1)
- Latent-space pretraining instead of value-space forecasting (abstract) — [arXiv 2611.41588](https://arxiv.org/abs/2611.41588)
- Mamba-3-based "ci-proto" family (abstract) — [arXiv 2611.16934](https://arxiv.org/abs/2611.16934)
- HART, 36M attention plus RWKV hybrid (abstract) — [arXiv 2610.12883](https://arxiv.org/abs/2610.12883)
- Fracast-0, 85K-parameter probabilistic model (abstract) — [arXiv 2609.32209](https://arxiv.org/abs/2609.32209)
- FlexCast, flexible context-target masking (abstract) — [arXiv 2611.17862](https://arxiv.org/abs/2611.17862)
- Listed as citing Chronos-2, titles only: CITRAS-FM (tiny, covariate-informed), TS-ICL, EXAONE Finance 1.0, time-aware prior-fitted networks with exogenous variables — [Semantic Scholar citations](https://api.semanticscholar.org/graph/v1/paper/arXiv:2510.15821/citations?fields=title,year,externalIds&limit=1000)

#### Evidence on whether covariates and variates help
- Removing group attention costs TiRex-2 9.67 fev-bench SQL skill points. Removing the asymmetric mask costs 4.35, removing known-future covariates 1.87 (full text) — [arXiv 2607.01204](https://arxiv.org/html/2607.01204v2)
- Chronos-2's group attention adds about 4.1 skill points and 10.7 win-rate points on fev-bench (full text) — [arXiv 2610.41956](https://arxiv.org/html/2610.41956v1)
- Known-future covariates raise t0-alpha's skill by 6.3 points across 30 tasks (abstract) — [arXiv 2609.24559](https://arxiv.org/abs/2609.24559)
- Independent test (Layer6) of Chronos-2, Moirai, Toto: Chronos-2 uses future covariates almost perfectly, but a perfect leading past covariate gave negligible gain (relMAElast 1.02 to 0.98 on random walks). On GIFT-Eval multivariate input moved Chronos-2 MASE 0.81 to 0.77, left Moirai unchanged at 0.93, and gave Toto about 1.2%. An 840-parameter DLinear with covariates beat Chronos-2 on two real examples (one with a synthetic covariate) (full text) — [arXiv 2610.02058](https://arxiv.org/html/2610.02058)
- Another 2026 audit, title only: "Forecasting Associations, Not Interventions" on covariate-aware TSFMs — [arXiv 2610.31869](https://arxiv.org/abs/2610.31869)

### Inferences
- Known-future covariates have more consistent support than past-only covariates. The Layer6 test is small (three models, which predate TimesFM-3, Timestral, TiRex-2 for this purpose), so it does not settle the newer ones.
- Whether bigger is better is disputed: Toto 2.0 says yes with 5T points, Moirai 2.0 said no with about 295B and blamed limited data. Different data and settings, so not a controlled comparison.

### Gaps
- TimeGPT's 2026 versions and Timer-S1's body were not checked.
- No TTM successor from 2026 was searched.
- The layer6 paper's Toto and Moirai versions were not confirmed.

## What evidence do the authors give, and on which benchmarks?

### Takeaway
Authors have converged on GIFT-Eval, fev-bench and (in 2026) TIME, all reporting their own model at or near the top. Margins among the leading 2026 models are small, the evidence is author-run, and pretraining exposure is not matched.

### Cited Findings

#### Early evidence (older benchmarks, not comparable with the 2026 table)
- TimesFM, scaled MAE, geometric mean: Monash (18 datasets) 0.685 vs N-BEATS 0.701, DeepAR 0.748 (within significance of N-BEATS). ETT horizons 96/192 average MAE 0.36 vs supervised PatchTST 0.37. On Darts, llmtime 0.488 and ARIMA 0.522 beat TimesFM 0.577 (full text) — [arXiv 2310.10688v4](https://arxiv.org/html/2310.10688v4)
- Chronos: 42 datasets, strong in-corpus, "comparable or occasionally superior" zero-shot (abstract) — [arXiv 2403.07815](https://arxiv.org/abs/2403.07815)
- Moirai: competitive or better than full-shot models (abstract) — [arXiv 2402.02592](https://arxiv.org/abs/2402.02592)
- Lag-Llama: best average after fine-tuning on small data fractions (abstract) — [arXiv 2310.08278](https://arxiv.org/abs/2310.08278)
- TTM: claims 4-40% over existing benchmarks (abstract) — [arXiv 2401.03955](https://arxiv.org/abs/2401.03955)
- TiRex: claims best on GIFT-Eval and Chronos-ZS over TabPFN-TS, Chronos-Bolt, TimesFM, Moirai (abstract) — [arXiv 2505.23719](https://arxiv.org/abs/2505.23719)
- Sundial: reports GIFT-Eval MASE 0.673, CRPS 0.472. Reports 7.57% lower MSE and 4.71% lower MAE than Time-MoE on TSLib (full text, partial). Its GIFT-Eval figures may use a different snapshot or aggregation, so do not place them in the table below — [arXiv 2502.00816v4](https://arxiv.org/html/2502.00816v4)

#### 2025-2026 head-to-head numbers
GIFT-Eval and TIME: normalized MASE / CRPS, lower is better. fev-bench: skill over seasonal naive for MASE / SQL (scaled quantile loss), higher is better. Each row is as reported by the paper in the last column.

| Model | GIFT-Eval | TIME | fev-bench | Reported in |
|---|---|---|---|---|
| Timestral-209M | 0.6575 / 0.4460 | 0.6262 / 0.5223 | 39.49 / 50.39 | Timestral |
| t0-gamma | 0.6608 / 0.4520 | 0.6370 / 0.5340 | 37.99 / 49.42 | Timestral |
| TimesFM-3 | 0.6668 / 0.4557 | 0.6398 / 0.5363 | 37.82 / 48.99 (Timer-M1 gives 37.42 / 48.66) | Timestral, Timer-M1 |
| Timer-M1 | 0.6806 / 0.4688 | 0.6372 / 0.5363 | 37.71 / 48.87 | Timer-M1 |
| TiRex-2 (zero-shot) | 0.697 / 0.478 | not read | 33.7 / 45.5 | TiRex-2 |
| Chronos-2 | 0.698 / 0.485 | 0.6620 / 0.5563 | 35.5 / 47.3 | Timer-M1, TiRex-2 |
| Moirai 2.0 small | 0.728 / 0.516 | not read | not read | Moirai 2.0 |

- Sources (all full text): [Timestral](https://arxiv.org/html/2610.37585v1), [Timer-M1](https://arxiv.org/html/2610.11734), [TiRex-2](https://arxiv.org/html/2607.01204v2), [Moirai 2.0](https://arxiv.org/html/2511.11698v3)
- Timer-M1 says its TIME margin over TimesFM-3 is not statistically established, and training-data exposure is not matched across methods. It also does much worse than TiRex-2 and TimesFM-3 on a target-corruption test (MSE 12.09 vs 0.226 and 2.61) (full text) — [arXiv 2610.11734](https://arxiv.org/html/2610.11734)
- TiRex-2 beats Chronos-2 on GIFT-Eval with a matched corpus (0.678 / 0.467) but trails it on fev-bench skill. Pairwise SQL win rate is 51% (CI 41-60), so not a clear difference. TiRex-2 removes overlapping datasets per benchmark to limit leakage (full text) — [arXiv 2607.01204](https://arxiv.org/html/2607.01204v2)
- Chronos-2 reports leading or tying on fev-bench, GIFT-Eval and Chronos Benchmark II, best calibration on 23 of 24 metric-interval pairs, and case studies (epidemiology, CPI, carbon flux, hydrology). Zero-shot hydrology (median NSE 0.68) trails an LSTM ensemble (0.90) until fine-tuned (full text) — [arXiv 2610.41956](https://arxiv.org/html/2610.41956v1)
- Toto 2.0, GIFT-Eval CRPS rank (lower is better): 2.5B 20.3, 1B 21.1, 313M 21.4, PatchTST-FM r1 23.1, Chronos-2 23.5. TIME 2.5B CRPS rank 3.43 vs Chronos-2 4.03. BOOM (Datadog's own observability benchmark) 3.88 vs 7.39 (full text) — [arXiv 2605.20119](https://arxiv.org/html/2605.20119v2)
- t0-beta: GIFT-Eval MASE 0.6865, CRPS 0.4738, fev-bench skill 46.7, third on GIFT-Eval at its Sept 2026 posting (abstract) — [arXiv 2609.24559](https://arxiv.org/abs/2609.24559)
- Timer-S1 claimed best MASE and CRPS among pretrained models on GIFT-Eval at March 2026 (abstract) — [arXiv 2603.04791](https://arxiv.org/abs/2603.04791)
- TimesFM-3 claims first on point and probabilistic metrics on all three benchmarks. No numbers in the page text (blog) — [Google Research](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)

### Inferences
- "First place" claims are dated snapshots. Within three months TimesFM-3, then Timer-M1, t0 and Timestral each claimed leading positions.
- TimesFM-3 figures match across the Timestral and Timer-M1 papers on GIFT-Eval and TIME, which supports comparing those two columns. The fev-bench figures differ slightly, likely a different snapshot (cause not verified).
- Toto 2.0 ranks cannot be compared with the normalized scores in the table.
- Benchmarks pretraining on GIFT-Eval-Pretrain, TimeBench or private data have unequal exposure. See the leakage findings in `surveys.md`.

### Gaps
- Live leaderboards were not checked.
- Split definitions inside GIFT-Eval, TIME and fev-bench were not re-read here (see `surveys.md` for scope).
- Timestral does not describe a benchmark contamination check for its real post-training data (full text) — [arXiv 2610.37585](https://arxiv.org/html/2610.37585v1)
- No independent, peer-reviewed head-to-head of the 2026 models was found.
- Citation chasing is partial (see search log).
