# Evaluation of time series foundation models (TSFMs) and its critiques, as of 2026-12-07

Depth labels: (full text) means the arXiv HTML body was read through a summarizing fetch tool, often only the first 100,000 characters. (abstract) means an abstract, often as summarized in an arXiv API listing. Peer-review status is in `evaluation_papers.md`. Verify numbers against the paper's tables before quoting them in print.

Comparability rule: numbers from different papers below are NOT comparable. Dataset pools, splits and metrics differ. Compare only within one bullet or one table.

## Do foundation models beat strong statistical and supervised baselines, and under which conditions?

### Takeaway
On the broad 2025-26 leaderboards, the newest TSFMs usually beat statistical baselines and the supervised baselines run there. The win is not universal: it weakens or reverses on high-frequency and long-horizon data (2024-era models), cloud workloads, some electricity price and load settings, and tasks where covariates matter and the TSFM cannot use them.

### Cited Findings

#### fev-bench (2025; 100 tasks, rolling windows, SQL and MASE, skill relative to Seasonal Naive)
- Probabilistic results, win rate % / skill % (full text): Chronos-2 91.4/47.3, TiRex 83.3/42.6, TimesFM-2.5 79.6/42.2, TabPFN-TS 69.7/41.5, Chronos-Bolt 67.0/38.9, TFT 51.4/32.2, statistical ensemble 45.5/20.7, CatBoost 34.4/23.0, Seasonal Naive 19.6/0.0 — [fev-bench](https://arxiv.org/html/2509.26468)
- Point results (MASE), win rate / skill (full text): Chronos-2 87.2/35.5, TiRex 77.0/30.0, CatBoost 52.4/23.7, statistical ensemble 47.7/16.4, TFT 45.7/20.5 — [fev-bench](https://arxiv.org/html/2509.26468)
- Chronos-2's lead is significant under paired bootstrap over tasks. TiRex and TimesFM-2.5 are not clearly separated (full text) — [fev-bench](https://arxiv.org/html/2509.26468)
- With dynamic covariates (42 tasks), Chronos-2 skill goes from 40.9% to 47.0% and TabPFN-TS from 34.1% to 42.5%. Most pretrained models ignore covariates. Multivariate gains are small (35 tasks: Chronos-2 54.4% to 55.0%) (full text) — [fev-bench](https://arxiv.org/html/2509.26468)

#### GIFT-Eval (2024; 23 datasets, last 10% as test, CRPS and median MAPE normalized to Seasonal Naive, lower is better)
- A supervised model was best overall: PatchTST CRPS 0.563, ahead of Moirai-Large 0.593, TFT 0.596, iTransformer 0.626, Chronos-Large 0.629. Auto_ARIMA 0.811 (full text) — [GIFT-Eval](https://arxiv.org/html/2410.10393)
- TSFMs led at short horizons and at daily-to-yearly frequencies. PatchTST led medium (CRPS 0.519) and long (0.437) horizons. Deep models led minutely and hourly data and multivariate data. Auto_Theta led at secondly frequency (full text) — [GIFT-Eval](https://arxiv.org/html/2410.10393)
- By domain, TSFMs won economics/finance, energy, healthcare and nature. TFT won sales and PatchTST won web/CloudOps (full text) — [GIFT-Eval](https://arxiv.org/html/2410.10393)

#### TIME (2026; 50 new datasets, 98 tasks, MASE and CRPS)
- Chronos-2, TimesFM-2.5 and TiRex rank top three. The only baseline found in the text read is Seasonal Naive, so TIME (as read) does not test TSFMs against strong statistical or supervised baselines (full text, first half) — [TIME](https://arxiv.org/html/2602.12147)
- Models often give near-flat, conservative forecasts on highly variable series that still score competitively on MASE or CRPS. Rankings change with aggregation level (task or variate) (full text, first half) — [TIME](https://arxiv.org/html/2602.12147)

#### Targeted and post-April-2026 comparisons
- **Post-release data, 13 forecasters** (forecast origin 2026-01-01; 4 classical, 3 trained per dataset including LightGBM and N-BEATS, 6 pretrained): pretrained models top 5 of 7 groups. Theta ranks first on Danish electricity. On ECB exchange rates no method is distinguishable. Largest gain is weekly Wikipedia, MASE 1.073 (TimesFM 3.0) vs 1.499 (Theta) (full text) — [Moghadasi and Ghaderi](https://arxiv.org/html/2609.10357)
- **Data-volume break-even** (30 datasets, chronological 60/20/20, MASE; seasonal naive, ETS, ARIMA, XGBoost): zero-shot TSFMs win at every training fraction on 16 datasets. Classical methods break even on the other 14 (6 at 5% of data or less, 8 needing 20% or more). LoRA beats zero-shot by more than 5% on 3 datasets and is more than 5% worse on 11. Classical baselines were untuned (full text) — [Tan Jerome and Simon](https://arxiv.org/html/2607.04919)
  - An August 2026 listing reports a contrary fine-tuning case: federated LoRA with differential privacy cuts MAPE 31% vs zero-shot on commodity prices, while non-private tuning overfits (abstract) — [FedChronos](https://arxiv.org/abs/2608.01290)
- **Electricity price, CAISO, 2025 test year** (GridStatus2025): Chronos-2 with covariates MAE 4.105, the domain model CING-LEAR 4.202, Auto-ARIMA 4.638, covariate-free Chronos-2 4.698. A plain average of Chronos-2 and CING-LEAR is best at 3.922. On the older GEFCom2014-P benchmark no TSFM reaches the top 5 (full text) — [Pan and Ezzat](https://arxiv.org/html/2607.02623v2)
- **Cloud serverless load** (4 Huawei datasets, 5-minute data, MASE): seasonal naive beats every zero-shot TSFM tested at all datasets and horizons, and an online ridge model is often best. Only small or early variants (VisionTS, TTM, TimesFM, Chronos tiny, Moirai small, Mamba4Cast), no significance tests (full text) — [Toner et al.](https://arxiv.org/html/2502.12944)
- **Nordic carbon intensity, preregistered**: three zero-shot TSFMs beat SARIMA and gradient boosting on 2025 MAPE, but 2026 holdout differences are below the minimum detectable effect (abstract) — [Khepri comparison](https://arxiv.org/abs/2611.02895)
- **Live forward evaluation (LiveHouse-TS, mid-2026)**: the authors say TSFMs outperform classical methods, but their table as read shows ARIMA with better CRPS average rank (8.70) than TimesFM-2.5 (9.20), and better RMSE rank (7.45) than Toto (10.70). Chronos-2's CRPS rank (7.25) is better than ARIMA's (full text, first half) — [LiveHouse-TS](https://arxiv.org/html/2608.17299v1)
- **Before TSFMs (TFB, 2024; no foundation models included)**: simple methods are often competitive. VAR MAE 0.462 on NASDAQ vs 0.522-0.745 for recent deep models, linear regression 0.583 on Wind vs 0.590-0.697. No multivariate method dominates (full text) — [TFB](https://arxiv.org/html/2403.20150)

### Inferences
- Defensible one-line answer: "Recent TSFMs are the strongest zero-config default on broad benchmarks, but not a guaranteed win on a specific series family. Run seasonal naive, a statistical ensemble and a tuned domain or supervised model as a check."
- Seasonal Naive is a weak yardstick. Large skill scores against it overstate the margin over the best alternative (compare fev-bench TSFM skill with TFT, CatBoost and the statistical ensemble).
- GIFT-Eval's PatchTST-first result and fev-bench's TSFM-first result differ in model generation, tasks, splits and tuning. Do not read them as a direct contradiction or as proof of progress alone.
- Supervised baselines in broad benchmarks are mostly run at default or lightly searched settings, so "beats supervised models" means "beats these configurations". This is only partly documented (TFB caps search at 8 settings, the break-even study did not tune).

### Gaps
- No study found that compares fine-tuned TSFMs with carefully tuned gradient boosting or deep models across a broad benchmark.
- Live GIFT-Eval, fev-bench and TIME leaderboards were not checked. Rankings above are paper snapshots and do not include models released after each paper.
- fev-bench appendix (per-task and per-domain tables, PatchTST/LightGBM/DeepAR rows) was not read.

## What leakage, contamination or protocol problems are documented?

### Takeaway
Train-test overlap is documented and widespread, but its effect size is disputed and model-dependent. Detection tools are weak, so benchmarks rely on self-report, new data or live forecasting, and none of these fully solves it.

### Cited Findings

#### Overlap
- Meyer et al. analyze 401 datasets used across 22 TSFMs and report only 6% were never used in any model's pretraining or fine-tuning (full text) — [Meyer et al.](https://arxiv.org/html/2510.13654)
- They separate direct sample overlap from indirect temporal leakage (correlated series over the same period), add frequency-variant leakage as a contested position, and note renamed or resampled datasets hide overlaps (full text) — [Meyer et al.](https://arxiv.org/html/2510.13654)
- Examples: Australian Electricity Demand and parts of ETT were used in some models' pretraining but treated as zero-shot elsewhere. A possible TimesFM Traffic-hourly overlap is called anecdotal by the authors (full text) — [Meyer et al.](https://arxiv.org/html/2510.13654)
- GIFT-Eval states that TimesFM, Chronos and Moirai pretraining data partially leak into it. The authors retrained Moirai on a non-leaking corpus (about 230 billion points) for the main comparison (full text) — [GIFT-Eval](https://arxiv.org/html/2410.10393)
- fev-bench self-reported leakage share by model: Chronos-2 0%, TiRex 1%, TimesFM-2.5 10%, Moirai-2.0 28%. Leaked task results are replaced with Chronos-Bolt scores (full text) — [fev-bench](https://arxiv.org/html/2509.26468)
- TSFMAudit proxy labels over 137 datasets: documented as used in pretraining for 13.9% (Chronos, TiRex), 8.8% (TimesFM 2.0), 85.4% (Kairos, Moirai 2) and 96.4% (Moirai 1). Label 0 means no documented evidence, not proven absence (full text) — [TSFMAudit](https://arxiv.org/html/2605.26161v1)

#### Effect size
- GIFT-Eval: comparing leaked and non-leaked Moirai, leakage usually improves test performance, more at longer horizons. The per-dataset table was not read (full text, appendix F.2 prose) — [GIFT-Eval](https://arxiv.org/html/2410.10393)
- Meyer et al. temporal-leakage experiment (small transformer trained from scratch, S&P 500, MAE): about 190 with leaked 2020 data vs about 217 clean up to May 1, then 108.3 vs 108.7. Leaked won in 8 of 10 seeds. The leaked series were 7 of 484 (full text) — [Meyer et al.](https://arxiv.org/html/2510.13654)
- Meyer et al. also cite a Madrid transport case, MAE 248.24 with correlated temporal overlap vs 439.14 properly split (full text, secondary citation) — [Meyer et al.](https://arxiv.org/html/2510.13654)
- Yang et al. (Nov 2026), rain gauges inside vs outside the Chronos corpus: the membership-associated gap is bounded at about 5-6% of token cross-entropy. The minimum detectable gap at 80% power was about 11.5%. One model family and one variable, observational (full text) — [Yang et al.](https://arxiv.org/html/2611.35071v1)
- Same paper, planted copies: detectability varies by model. TimesFM at 10 exposures, Chronos 709M about 10, Lag-Llama 80-320, Moirai none at tested doses (full text) — [Yang et al.](https://arxiv.org/html/2611.35071v1)
- fev-bench: dropping the 10 flagged tasks does not change the ranking of the remaining models (Moirai-2.0 excluded from that check) (full text) — [fev-bench](https://arxiv.org/html/2509.26468)

#### Detection
- TSFMAudit's best detector is weak in absolute terms: MCC 0.125, balanced accuracy 0.603 (raw loss: MCC 0.044). The paper also says 187 datasets in the abstract and 137 in the body (full text) — [TSFMAudit](https://arxiv.org/html/2605.26161v1)
- On the rain-gauge benchmark, loss-based membership scores give AUROC 0.48-0.50, about chance (full text) — [Yang et al.](https://arxiv.org/html/2611.35071v1)
- TSFMAudit's check of TIME finds 92-100% non-leak rates per model, which rests on that same weak detector (full text) — [TSFMAudit](https://arxiv.org/html/2605.26161v1)

#### Other protocol problems
- **Domain familiarity:** a post-release test set removes memorized observations but not domain familiarity. TimesFM ranks 0.53 places better than Chronos on Wikipedia vs 0.09 elsewhere (1,500 vs 754 series, rank-biserial -0.13, small effect). Authors call corpus overlap a hypothesis (full text) — [Moghadasi and Ghaderi](https://arxiv.org/html/2609.10357)
- **Drop-last:** discarding the last incomplete test batch changes results. PatchTST on ETTh2 moves from 0.4203 (batch 1) to 0.3483 (batch 512) (full text) — [TFB](https://arxiv.org/html/2403.20150)
- **Baseline omission and pipeline inconsistency** in splits, normalization and tuning (full text) — [TFB](https://arxiv.org/html/2403.20150)
- **Preprocessing bias** (11 models, about 29,000 M4 series): per-series oracle preprocessing improves every model by about 27-87% and changes rankings under MASE. The oracle is an optimistic upper bound (full text) — [Padilha et al.](https://arxiv.org/html/2610.09096)
- **Cherry-picking:** with four chosen test datasets, 46% of models could appear state of the art (full text, secondary citation of Roque et al. 2025) — [Meyer et al.](https://arxiv.org/html/2510.13654)
- **Benchmark design:** fev-bench criticizes GIFT-Eval for no covariates, correlated tasks from reusing datasets at several horizons, and reliance on disclosed pretraining data (full text) — [fev-bench](https://arxiv.org/html/2509.26468)
- TIME criticizes legacy-data reuse, skipped quality checks, one-size horizons, fixed split ratios and domain/frequency-only analysis (full text) — [TIME](https://arxiv.org/html/2602.12147)
- Two TIME authors work at Datadog, which develops Toto, an evaluated model (full text) — [TIME](https://arxiv.org/html/2602.12147). fev-bench authors include Amazon staff, the developer of Chronos, which tops it (full text) — [fev-bench](https://arxiv.org/html/2509.26468)
- GIFT-Eval's text gives inconsistent corpus sizes (177M vs about 158M test points; 230B vs 240B pretraining) (full text) — [GIFT-Eval](https://arxiv.org/html/2410.10393)

#### Proposed fixes
- Meyer et al.: benchmarks should guarantee novel test series, and all test data should postdate the latest pretraining timestamp of every compared model (full text) — [Meyer et al.](https://arxiv.org/html/2510.13654)
- Live or pre-registered forecasting: TS-Arena (abstract) — [TS-Arena](https://arxiv.org/abs/2512.20761); LiveHouse-TS (full text) — [LiveHouse-TS](https://arxiv.org/html/2608.17299v1); TempusBench offers datasets outside pretraining corpora with standardized tuning (abstract) — [TempusBench](https://arxiv.org/abs/2604.11529)

### Inferences
- "Contamination exists" is well supported. "Contamination explains TSFM leaderboard gains" is not supported by anything read here.
- The vendor-affiliation notes are conflict-of-interest context, not evidence of biased results.

### Gaps
- No study read measures contamination effects on released TSFM rankings across a whole benchmark with a controlled retrain, apart from GIFT-Eval's Moirai comparison.
- TimeCanary (training data attribution, Dec 2026) was found in citations but not read — [arXiv 2612.00890](https://arxiv.org/abs/2612.00890)

## How well calibrated are they, and are they ready for deployment?

### Takeaway
TSFMs often look well calibrated on pooled metrics, but finer horizon-wise and conditional tests find systematic miscalibration. Deployment evidence is thin and very new.

### Cited Findings
- **Adler et al.** (6 datasets, zero-shot univariate, 64-step; PCE = quantile coverage gap): five TSFMs are consistently better calibrated than ARIMA and N-BEATS. Example on Reviews: TSFM PCE about 0.012-0.015, N-BEATS 0.061, ARIMA 0.176 (full text) — [Adler et al.](https://arxiv.org/html/2510.16060)
- Same paper: all models are overconfident on Patents (PCE about 0.15-0.26). Autoregressive long-horizon (256-step) forecasting makes TSFMs overconfident. TSFMs can be calibrated yet inaccurate (Glucose MASE above 5.8). M5 may overlap two models' training data (full text) — [Adler et al.](https://arxiv.org/html/2510.16060)
- **Decker and Tresp** (14 probabilistic TSFMs, 55 short-term GIFT-Eval configurations): per-horizon calibration error exceeds pooled error in 98% of model-dataset pairs, by about 40% on average. Horizon gaps are significant in 86% of pairs and conditioning gaps in 69% (full text, first half) — [Decker and Tresp](https://arxiv.org/html/2611.03592v1)
- Same paper: average pooled PCE ranges from about 0.048 (Moirai-Large) to 0.147 (Sundial), and Sundial's nominal 80% interval covers about 40%. Isotonic recalibration cuts pooled error about 37% and per-horizon error about 19%, leaves conditional gaps unchanged and raises the horizon gap about 24% (full text, first half) — [Decker and Tresp](https://arxiv.org/html/2611.03592v1)
- On post-release 2026 data, every pretrained model's 80% interval covered less than 80%, while classical methods were conservative (full text) — [Moghadasi and Ghaderi](https://arxiv.org/html/2609.10357)
- **UseCast** (posted 2026-12-04; 54 scored tasks with all windows in 2026): a window succeeds only if required facts, relations, threshold calls and path realism pass and WQL is at most 1.1x seasonal naive. Quantile-only TSFMs have relative WQL 0.48-0.59 but succeed on 15-21% of windows, vs 21% for seasonal naive and 30% for a block bootstrap. Sample-path TSFMs succeed on 0-8%, ETS 5%, ARIMA 6% (full text, first half) — [UseCast](https://arxiv.org/html/2612.07139v1)
- A rule-based fix (bounds, integer counts, monotone totals, sums) raises quantile-only TSFM success to 33-41%. The authors added it after first results, so it is post hoc. Thresholds and the 1.1 guard are their own choices (full text, first half) — [UseCast](https://arxiv.org/html/2612.07139v1)
- Runtime favors several TSFMs: AutoARIMA's median per-series time is about 308x Chronos-Bolt Small (full text) — [Moghadasi and Ghaderi](https://arxiv.org/html/2609.10357). On fev-bench, median seconds per 100 series range from under 1 (TiRex, Chronos-2) to 109 (TabPFN-TS) and 829 (TFT) (full text) — [fev-bench](https://arxiv.org/html/2509.26468)

### Inferences
- UseCast shows that low quantile loss does not imply usable output under its criteria. It does not show TSFMs are worse than statistical methods for deployment: they beat ETS and ARIMA on its success rate.
- Calibration claims should state the metric level (pooled, per-horizon, conditional).

### Gaps
- No peer-reviewed study of TSFMs in production (monitoring, drift, cost over time) was found. No targeted search for industrial case studies was done.
- Statistical-baseline comparisons in Decker and Tresp, if any, were not in the part read.
- Conformal-prediction wrappers for TSFMs were not researched.

## Where do papers disagree?

### Takeaway
The main disputes are over how much leakage matters, whether TSFMs are calibrated, whether static leaderboards predict forward performance, and whether average error is the right target.

### Cited Findings

| Question | One side | Other side | Why they may differ (inference) |
|---|---|---|---|
| Supervised vs TSFM | PatchTST best overall ([GIFT-Eval](https://arxiv.org/html/2410.10393), full text) | TSFMs well ahead of TFT and CatBoost ([fev-bench](https://arxiv.org/html/2509.26468), full text) | Model generation, tasks, tuning |
| Size of leakage effect | Leakage usually helps ([GIFT-Eval](https://arxiv.org/html/2410.10393)); large effects in isolated cases ([Meyer et al.](https://arxiv.org/html/2510.13654)) | Small, about 5-6% bound ([Yang et al.](https://arxiv.org/html/2611.35071v1)); ranking unchanged ([fev-bench](https://arxiv.org/html/2509.26468)) | Metric, model, dose, direct vs temporal leakage |
| Is a later test set enough? | Strict post-training test period ([Meyer et al.](https://arxiv.org/html/2510.13654), one of two requirements) | Domain familiarity survives it ([Moghadasi and Ghaderi](https://arxiv.org/html/2609.10357)) | Meyer also requires novel series, so this extends rather than refutes |
| Calibration | Better than baselines, no systematic bias ([Adler et al.](https://arxiv.org/html/2510.16060)) | Systematic miscalibration hidden by pooling ([Decker and Tresp](https://arxiv.org/html/2611.03592v1)); 80% intervals under-cover ([Moghadasi and Ghaderi](https://arxiv.org/html/2609.10357)) | Pooled vs finer metrics, datasets. Relative-to-baseline and absolute claims can both hold |
| Do static rankings carry forward? | Live ranking inverts GIFT-Eval/fev-bench/TIME order ([LiveHouse-TS](https://arxiv.org/html/2608.17299v1), full text) | TSFMs keep robust scores over a year of live energy forecasts ([TS-Arena](https://arxiv.org/abs/2512.20761), abstract) | LiveHouse window is short, 10 datasets, no uncertainty estimates. TS-Arena claim is about scores, not the same ranking test |
| Is average loss enough? | Leaderboards use MASE, CRPS, SQL | Pass/fail usability picks a different winner on 33% of system pairs ([UseCast](https://arxiv.org/html/2612.07139v1)); flat forecasts score well ([TIME](https://arxiv.org/html/2602.12147)) | Different definitions of a good forecast |

- Aggregate leaderboards hide structure-specific strengths, per two further papers: TIME (full text) — [TIME](https://arxiv.org/html/2602.12147); and a capability-focused evaluation (abstract) — [arXiv 2610.26251](https://arxiv.org/abs/2610.26251)
- A position paper argues that universal TSFMs rest on a category error (title and search summary only) — [arXiv 2602.05287](https://arxiv.org/abs/2602.05287)

### Inferences
- Suggested review framing: evaluation has moved in three steps, from fair pipelines (TFB), to broad zero-shot leaderboards (GIFT-Eval, fev-bench), to freshness and usability (TIME, live benchmarks, calibration, UseCast).
- Several 2026 counter-results are single-author-team preprints weeks old. Weight them below fev-bench, TIME and Decker and Tresp.

### Gaps
- Citation chasing was done only for Meyer et al. (24 citing papers). The GIFT-Eval citation request returned HTTP 429. fev-bench, TIME and TFB were not chased.
- Unread but likely relevant, found in Meyer's citations: [EnergyBench](https://arxiv.org/abs/2611.07784), [preregistered causal audit of covariate-aware TSFMs](https://arxiv.org/abs/2610.31869), [zero-shot evidence audit framework](https://arxiv.org/abs/2609.21425), [TimesFM-3 vs classical simulation](https://arxiv.org/abs/2610.00589).
- Anomaly detection, classification and imputation evaluation were not researched here (forecasting only).
