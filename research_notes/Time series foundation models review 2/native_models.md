# Time-series-native pretrained foundation models for forecasting (as of 2026-12-08)

Depth tags: (full text) = body read, (abstract) = abstract only, (vendor page) = official blog or repo, (search result) = search snippet only, lowest confidence. All pages were read through a fetch tool that summarizes them, so check exact wording and numbers against the source before quoting.

## What are the key design choices (architecture, pretraining data, point vs probabilistic output, multivariate and covariate support)?

### Takeaway
The strongest 2025-2026 models mostly share a recipe: patches, quantile outputs, one-pass multi-step decoding and, increasingly, a second "variate" mixing axis for multivariate and covariate inputs. They still differ on backbone (Transformer encoder, Transformer decoder, xLSTM, MLP-Mixer, MoE), size (about 1M to billions of parameters) and pretraining data (real, mixed or largely synthetic).

### Cited Findings

#### Model families

| Family (maker) | Backbone | Output | Multivariate / covariates | Size |
|---|---|---|---|---|
| Chronos, then Chronos-2 (Amazon) | T5 on value tokens, then encoder-only with time + group attention | Token distribution, then 21 quantiles | Univariate, then multivariate + past, known-future, categorical | 20M-710M, then 28M and 120M |
| TimesFM 1.0-3.0 (Google) | Patched decoder-only | 3.0: 9 quantiles | 3.0 adds native multivariate + past and past-future covariates | 2.5: 200M, 3.0: 330M |
| Moirai 1.0 / 2.0 (Salesforce) | Masked encoder, then decoder-only | Mixture distribution, then quantiles | 1.0 handles any number of variates | 2.0 is 30x smaller than 1.0-Large |
| TiRex / TiRex-2 (NXAI/JKU) | xLSTM (recurrent) | Quantiles | TiRex-2 adds multivariate + past and future covariates | 38.4M univariate, 82.5M multivariate |
| Toto / Toto 2.0 (Datadog) | Decoder-only, time + variate attention | Student-T mixture, then 9 quantiles | Variate attention, covariates not discussed | 4M to 2.5B |
| Timer / Sundial / Timer-S1 / Timer-M1 (Tsinghua) | Transformer, S1 is MoE | Sundial: flow-matching samples | M1: multivariate + covariates | S1: 8.3B total, 0.75B active |
| TTM (IBM) | TSMixer (MLP) | not checked | Channel mixing and exogenous inputs at fine-tuning | from about 1M |
| Timestral (Mistral) | Causal architecture | Probabilistic | Known-future covariates | 5M, 28M, 123M, 209M |

Sources are given per family below.

- **Chronos (2024):** scales and quantizes values into a fixed vocabulary and trains T5 models (20M-710M) with cross-entropy, on public datasets plus Gaussian-process synthetic data (abstract) — [arXiv 2403.07815](https://arxiv.org/abs/2403.07815)
- **Chronos-2:** encoder-only, close to the T5 encoder. Non-overlapping patches. Blocks alternate time attention and "group attention" across related series and covariates. Direct multi-step head with 21 quantiles (0.01 to 0.99), pinball loss, standardization plus arcsinh. 120M base, 28M small. Context 2,048 in pretraining, 8,192 after long-context post-training (full text) — [arXiv 2510.15821](https://arxiv.org/html/2510.15821)
- **Chronos-2 data and inputs:** real univariate data (Chronos and GIFT-Eval pretraining corpora) plus synthetic. All multivariate and covariate training data is synthetic. Supports multiple targets, past-only, known-future and categorical covariates (full text) — [arXiv 2510.15821](https://arxiv.org/html/2510.15821)
- **TimesFM (original):** patched decoder-only model pretrained on a large time series corpus, with zero-shot accuracy approaching per-dataset supervised models (abstract) — [arXiv 2310.10688](https://arxiv.org/abs/2310.10688)
- **TimesFM 2.5 (Sep 2025):** 200M, context up to 16k, optional 30M quantile head up to horizon 1k. Covariates through "XReg" added Oct 2025. Apache-2.0 (vendor page) — [GitHub](https://github.com/google-research/timesfm)
- **TimesFM 3.0 (31 Aug 2026):** 330M decoder-only, patches of 32, alternating causal temporal attention and full variate attention, Contiguous Patch Masking (CPM) so the horizon is filled in one pass, 9 quantiles (0.1-0.9). Multiple targets, past covariates and past-future covariates. Over 1 trillion real and synthetic time points (vendor page) — [Google Research blog](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)
- **TimesFM 3.0 licence:** weights are non-commercial and non-production, with commercial use only through authorized Google Cloud services (vendor page) — [GitHub](https://github.com/google-research/timesfm)
- **Moirai 1.0:** masked-encoder Transformer for any number of variates and mixed frequencies, trained on LOTSA (over 27 billion observations, nine domains) (abstract) — [arXiv 2402.02592](https://arxiv.org/abs/2402.02592)
- **Moirai 2.0:** replaces masked encoder, multi-patch inputs and mixture outputs with a decoder-only backbone, single patch size and quantile loss. 36M-series corpus. Ablations credit most gains to the decoder-only backbone and recursive multi-quantile decoding (abstract) — [arXiv 2511.11698](https://arxiv.org/abs/2511.11698)
- **TiRex (NeurIPS 2025):** xLSTM backbone chosen to keep state tracking, trained with CPM (abstract) — [arXiv 2505.23719](https://arxiv.org/abs/2505.23719); [OpenReview record](https://api2.openreview.net/notes/search?term=TiRex-2%3A%20Generalizing%20TiRex%20to%20Multivariate%20Data%20and%20Streaming&limit=5)
- **TiRex-2:** 12 alternating mLSTM/sLSTM blocks, patch 32, arcsinh scaler. Known-future covariates also get a reverse pass with the same weights. Group attention across variates with an asymmetric mask (targets read covariates, not the reverse). Quantile outputs with pinball loss (full text, first 100k of 169k characters) — [arXiv 2607.01204](https://arxiv.org/html/2607.01204v2)
- **TiRex-2 data:** mostly univariate corpora, coupled on the fly into synthetic multivariate samples (linear mixing, cointegration, structural causal models, functional coupling) (full text) — [arXiv 2607.01204](https://arxiv.org/html/2607.01204v2)
- **Toto 2.0:** decoder-only, patch 32, causal time attention and full variate attention, CPM instead of autoregressive decoding, 9 quantiles replacing Toto 1.0's Student-T mixture (motivated by numerical instability). Context 4,096 (full text) — [arXiv 2605.20119](https://arxiv.org/html/2605.20119v2)
- **Toto 2.0 data:** 42.5% internal Datadog observability metrics (no customer data) and 57.5% synthetic. No public data in base pretraining. 5.04T points for the three largest sizes (full text) — [arXiv 2605.20119](https://arxiv.org/html/2605.20119v2)
- **Sundial:** predicts the next-patch distribution with a flow-matching loss, no discrete tokens or assumed distribution. TimeBench corpus of 1 trillion mostly real points (abstract) — [arXiv 2502.00816](https://arxiv.org/abs/2502.00816)
- **TTM:** compact TSMixer-based model from about 1M parameters, trained on public data only, runs on CPU. Authors report 4-40% gains on zero/few-shot benchmarks (abstract) — [arXiv 2401.03955](https://arxiv.org/abs/2401.03955)
- **Boundary case, not time-series-native:** TabPFN-TS (11M) reuses a tabular foundation model with temporal features and no time series pretraining. Authors report state-of-the-art covariate-informed forecasting (abstract, Nov 2026 revision) — [arXiv 2501.02945](https://arxiv.org/abs/2501.02945)

### Inferences
- Output type has largely converged on fixed quantile levels (Chronos-2, TimesFM 3.0, Moirai 2.0, TiRex-2, Toto 2.0). Sampling-based or token-based output is the minority (Sundial, original Chronos). Quantiles give marginal, per-step uncertainty, not joint trajectories.
- Point forecasts are normally the median or derived from the quantile model. I did not verify this for every family.
- "Alternate time attention and variate attention" is now the common multivariate design (Chronos-2, TimesFM 3.0, Toto 2.0). TiRex-2 uses the same split with a recurrent time mixer.
- Several families moved to simpler designs than their first version (Moirai 2.0, Toto 2.0 output head, Chronos-2 away from value tokens).
- Because public multivariate and covariate data is thin, synthetic coupling is how at least Chronos-2, TiRex-2 and Timer-M1 teach cross-variate structure.

### Gaps
- Not covered from primary sources: TimeGPT, Lag-Llama, MOMENT, FlowState, PatchTST-FM, Cisco's model, Moirai-MoE, TimeH2O, t0.
- Static covariate and irregular-sampling support was not established for most models.
- Chronos-2 patch size, layer count and hidden size were not in the text read.
- No TimesFM 3.0 technical report was found, so its training mix is unknown beyond the blog.

## What changed in 2026?

### Takeaway
Multivariate and covariate support became standard in new flagship releases, one-pass decoding and heavy synthetic pretraining spread, and models were pushed much larger (billions of parameters). Whether scale is what drives accuracy is disputed.

### Cited Findings

#### Release timeline

| Date (2026) | Release | Main change |
|---|---|---|
| Mar | Timer-S1 | 8.3B MoE, serial-token prediction |
| May | Toto 2.0 | 4M-2.5B scaling study, open weights |
| Jul | TiRex-2 | Multivariate, covariates, streaming |
| Aug 31 | TimesFM 3.0 | Native multivariate and covariates, non-commercial weights |
| Sep | t0 (The Forecasting Company) | Forecasting with context |
| Oct 8 | Timer-M1 | Multivariate, primitive-based synthetic data |
| Oct 27 | Timestral | Synthetic pretraining, then real plus synthetic post-training |
| Oct 30 | Chronos-2 extended report | Adds scientific case studies |

- **Timer-S1:** MoE with 8.3B total and 0.75B active parameters, 11.5K context. Serial-Token Prediction targets long horizons without rolling inference. 1T-point corpus plus continued pretraining and long-context post-training (abstract) — [arXiv 2603.04791](https://arxiv.org/abs/2603.04791)
- **Scaling claim:** Toto 2.0 reports accuracy improving with size from 4M to 2.5B on BOOM, GIFT-Eval and TIME, with minor inversions on TIME ranks. Hyperparameters were tuned once on a 10M proxy and transferred (u-muP) (full text) — [arXiv 2605.20119](https://arxiv.org/html/2605.20119v2)
- **Counter-evidence:** Moirai 2.0 (Nov 2025, revised Feb 2026) reports performance plateauing as parameters grow and declining at longer horizons (abstract) — [arXiv 2511.11698](https://arxiv.org/abs/2511.11698)
- **Third-party scaling law:** a preprint fits one law over capacity, history length and horizon on 21 checkpoints, and predicts held-out Toto 2.0 curves with 1.09-1.50% mean absolute percentage error (abstract) — [arXiv 2610.05269](https://arxiv.org/abs/2610.05269)
- **Streaming:** TiRex-2 updates at constant cost per patch, about 15.5 ms. Streamed error stayed stable over 32M steps. At 1.05M steps it is reported about 133x faster than recomputing TiRex-2 and about 1,830x faster than Chronos-2. Limits: patch-level (32 steps) updates, and revised future covariates force recomputation (full text) — [arXiv 2607.01204](https://arxiv.org/html/2607.01204v2)
- **Timestral:** four probabilistic models (5M-209M). "Decoupled Horizon Forecasting" separates prediction tokens from causally encoded context, plus known-future covariates in a causal architecture. Weights and inference code released (abstract) — [arXiv 2610.37585](https://arxiv.org/abs/2610.37585)
- **Timer-M1:** synthesizes series from temporal and relational "primitives", assigns channels as targets, past-only or known-future covariates, and gates cross-variate attention by layer (abstract) — [arXiv 2610.11734](https://arxiv.org/abs/2610.11734)
- **t0:** arXiv report titled as forecasting with context. The HTML page returned 404, so only the search listing was seen (search result) — [arXiv 2609.24559](https://arxiv.org/pdf/2609.24559)
- **Chronos-2 extended report** posted 2026-10-30 with added scientific case studies (search/API listing, not read) — [arXiv 2610.41956](https://arxiv.org/abs/2610.41956)
- **Long-horizon limit persists:** even Toto 2.0 2.5B loses structure at 8,192 steps on synthetic sinusoid mixtures. Authors say classical methods keep advantages on tails, regime shifts and out-of-distribution cases (full text) — [arXiv 2605.20119](https://arxiv.org/html/2605.20119v2)
- **Failure mode reported:** "forecast collapse", near-flat forecasts that rank poorly across series, on hourly returns of 1,000 US equities (abstract) — [arXiv 2608.14106](https://arxiv.org/abs/2608.14106)
- **Classical comparison:** a simulation study over nine data-generating processes finds neither TimesFM-3 nor classical methods such as ARIMA consistently wins (abstract) — [arXiv 2610.00589](https://arxiv.org/abs/2610.00589)

### Inferences
- Leadership turned over several times within 2026 (Timer-S1, Toto 2.0, TiRex-2, TimesFM 3.0, Timer-M1, Timestral). Any "state of the art" sentence needs a date.
- The scaling disagreement is not a controlled contradiction: Moirai 2.0 and Toto 2.0 differ in data, recipe and tuning.
- Releases after April 2026 (the survey cutoff) include Toto 2.0, TiRex-2, TimesFM 3.0, t0, Timer-M1 and Timestral.

### Gaps
- Releases between 2026-11-01 and 2026-12-08 were not searched exhaustively. TimeH2O-v1 was seen only in the survey notes.
- The licences of Timestral, Toto 2.0 and TiRex-2 weights were not checked.

## What evidence do the authors give, on which benchmarks?

### Takeaway
Nearly all evidence is self-reported on GIFT-Eval, fev-bench and TIME, with several models each claiming first place at their release date. Contamination handling differs between papers, and ablations of multivariate benefit show it is uneven.

### Cited Findings

#### Chronos-2 paper (fev-bench 100 tasks, GIFT-Eval 97 tasks, skill relative to Seasonal Naive; win rate / skill score) (full text) — [arXiv 2510.15821](https://arxiv.org/html/2510.15821)

| Benchmark, metric | Chronos-2 | Next best |
|---|---|---|
| fev-bench, SQL | 90.7% / 47.3% | TiRex 80.8% / 42.6% |
| fev-bench, MASE | 87.9% / 35.5% | TiRex 75.1% / 30.0% |
| GIFT-Eval, WQL | 81.9% / 51.4% | TimesFM-2.5 77.5% / 51.0% |
| GIFT-Eval, MASE | 83.8% / 30.2% | TimesFM-2.5 77.7% / 29.5% |
| Chronos Benchmark II (27 tasks), WQL | 79.8% / 46.6% | TiRex 70.4% / 41.7% |

- On fev-bench's 26 multivariate tasks, in-context cross-series learning gives only modest gains. Gains are largest on the 42 covariate tasks (full text) — [arXiv 2510.15821](https://arxiv.org/html/2510.15821)
- A synthetic-only Chronos-2 is only slightly behind on GIFT-Eval and Chronos Benchmark II, with a larger gap on fev-bench. The 28M model trails the 120M by about 1 skill point on GIFT-Eval (full text) — [arXiv 2510.15821](https://arxiv.org/html/2510.15821)
- The pretraining corpus does not overlap GIFT-Eval test portions but partly overlaps its training portions. Only the synthetic-only variant is strictly zero-shot there (full text) — [arXiv 2510.15821](https://arxiv.org/html/2510.15821)

#### TiRex-2 paper (full text, first 100k of 169k characters) — [arXiv 2607.01204](https://arxiv.org/html/2607.01204v2)

- fev-bench skill vs Seasonal Naive: SQL 45.5 (Chronos-2 47.3), MASE 33.7 (Chronos-2 35.5). So Chronos-2 stays ahead on skill. Pairwise SQL win rate vs Chronos-2 is 51.0% (CI 41-60), a tie.
- Separate checkpoints per benchmark, with overlapping datasets removed.

| GIFT-Eval (lower is better) | MASE | CRPS |
|---|---|---|
| TiRex-2, zero-shot | 0.697 | 0.478 |
| Chronos-2-Synth, zero-shot | 0.720 | 0.496 |
| TiRex-2, matched corpus | 0.678 | 0.467 |
| Chronos-2, trained on GIFT-Eval pretrain splits | 0.698 | 0.485 |

- Ablations, change in fev-bench SQL skill over six seeds: no group attention -9.67, no asymmetric mask -4.35, no future covariates -1.87, forward-only time mixer -1.37, 2k instead of 8k context -0.12.
- Removing any single synthetic coupler costs about 2-3 skill points on fev-bench. On GIFT-Eval the effects are mostly within seed variance.

#### Toto 2.0 paper (ranks, lower is better) (full text) — [arXiv 2605.20119](https://arxiv.org/html/2605.20119v2)

| Benchmark | Toto 2.0 2.5B | Comparators |
|---|---|---|
| BOOM (Datadog's own), CRPS rank | 3.88 | Toto 1.0 6.94, Chronos-2 7.39 |
| GIFT-Eval, CRPS rank | 20.3 | PatchTST-FM r1 23.1, Chronos-2 23.5 |
| TIME, CRPS rank | 3.43 | Chronos-2 4.03 |

- A fine-tuned variant and a 10-model ensemble are reported separately and do not support the zero-shot claim. No formal ablation tables, and no multivariate benchmark results.

#### Other claims
- **TimesFM 3.0:** claims first place among pretrained models on GIFT-Eval, fev-bench and TIME, point and probabilistic, against Chronos-2, Toto 2.0 and TimesFM-2.5. The blog shows average-rank charts with no numeric scores (vendor page) — [Google Research blog](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)
- **Third-party table from a competitor (t0 report):** GIFT-Eval, univariate evaluation: TimesFM-3.0 CRPS 0.4557 and MASE 0.6668, Toto-2.0-2.5B CRPS 0.4759, TiRex-2 CRPS 0.4781 (search result, verify before use) — [arXiv 2609.24559](https://arxiv.org/pdf/2609.24559)
- **Timestral:** claims its 209M and 123M models take the top two places on every metric on GIFT-Eval, TIME and fev-bench (abstract) — [arXiv 2610.37585](https://arxiv.org/abs/2610.37585)
- **Timer-M1:** claims first on fev-bench and TIME, second on GIFT-Eval (abstract) — [arXiv 2610.11734](https://arxiv.org/abs/2610.11734)
- **Timer-S1:** claims best MASE and CRPS among pretrained models on GIFT-Eval (abstract) — [arXiv 2603.04791](https://arxiv.org/abs/2603.04791)
- **Original Chronos:** on 42 datasets, large wins on datasets in its training corpus, and comparable to or occasionally better than trained baselines on unseen ones (abstract) — [arXiv 2403.07815](https://arxiv.org/abs/2403.07815)
- **Benchmark blind spot:** GIFT-Eval's multivariate configurations are reportedly flattened to univariate before scoring (43 of 97 configurations) (search result, source attribution within the snippet unclear) — [arXiv 2609.24559](https://arxiv.org/pdf/2609.24559). An industrial benchmark preprint reports a source-level multivariate share of 75% for itself vs 21% for GIFT-Eval, with TimesFM-3 leading (search result) — [arXiv 2610.16652](https://arxiv.org/pdf/2610.16652v1)

### Inferences
- Comparable numbers: Chronos-2's fev-bench skill (47.3 SQL, 35.5 MASE) is identical in the Chronos-2 and TiRex-2 papers. TiRex-2's GIFT-Eval CRPS (0.478) matches the t0 snippet (0.4781). Leaderboard versions were not verified beyond that.
- Not comparable: Toto 2.0 ranks (depend on the model set), TiRex-2 raw GIFT-Eval scores vs Chronos-2 skill scores, and zero-shot vs matched-corpus rows. Runtime figures differ across papers (Chronos-2 3.6 s in its own paper, 0.838 s in TiRex-2's), likely hardware or protocol.
- The "first place" claims from TimesFM 3.0, Timestral, Timer-M1, Toto 2.0 and Timer-S1 are time-stamped snapshots and cannot all hold at once today.
- Gaps between top models are often small (for example GIFT-Eval WQL skill 51.4 vs 51.0), so size, speed, licence and covariate support matter in model choice.
- The multivariate evidence conflicts in strength: TiRex-2's ablation shows group attention matters a lot, while Chronos-2 reports modest multivariate gains. These measure different things (removing a trained module vs switching on cross-series inference).

### Gaps
- Live GIFT-Eval, fev-bench and TIME leaderboards were not opened. No current ranking is verified.
- No independent, peer-reviewed head-to-head covering the post-August 2026 models was found.
- Numeric benchmark tables for TimesFM 3.0, Timestral, Timer-M1, Timer-S1 and Moirai 2.0 were not read.
- Citation chasing (references and citing papers) was not done because of the tool budget.
