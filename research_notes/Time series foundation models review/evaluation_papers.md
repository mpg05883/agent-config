# Paper records: evaluation of time series foundation models (checked 2026-12-07)

"Full text" means the arXiv HTML read through a summarizing fetch tool. "Partial" notes where the page was cut off at 100,000 characters.

## GIFT-Eval: A Benchmark For General Time Series Forecasting Model Evaluation
- Authors: Taha Aksu, Gerald Woo, Juncheng Liu, Xu Liu, Chenghao Liu, Silvio Savarese, Caiming Xiong, Doyen Sahoo
- Year: 2024
- Venue: NeurIPS 2024 TSALM workshop (rejected at ICLR 2025)
- Status: Workshop ([evidence](https://api2.openreview.net/notes/search?term=GIFT-Eval%3A%20A%20Benchmark%20For%20General%20Time%20Series%20Forecasting%20Model%20Evaluation&limit=10), checked in surveys notes)
- Link: https://arxiv.org/abs/2410.10393
- Depth: full text (partial; appendix F.2 table not seen)
- Type: benchmark
- Summary: Zero-shot forecasting benchmark with 23 datasets and a non-leaking pretraining set. PatchTST best overall, TSFMs lead short horizons. Limitation: some TSFM entries have partial leakage, no covariates, 2024 models.
- Found by: surveys notes

## fev-bench: A Realistic Benchmark for Time Series Forecasting
- Authors: Oleksandr Shchur, Abdul Fatir Ansari, Caner Turkmen, Lorenzo Stella, Nick Erickson, Pablo Guerron, Michael Bohlke-Schneider, Yuyang Wang
- Year: 2026
- Venue: NeurIPS 2026 Evaluations and Datasets
- Status: Peer-reviewed ([evidence](https://api2.openreview.net/notes/search?term=fev-bench%3A%20A%20Realistic%20Benchmark%20for%20Time%20Series%20Forecasting&limit=10), checked in surveys notes)
- Link: https://arxiv.org/abs/2509.26468
- Depth: full text (partial; later appendix unread)
- Type: benchmark
- Summary: 100 tasks with covariates, bootstrap intervals. Chronos-2 leads, TSFMs beat statistical and task-specific models. Limitation: self-reported leakage, no sub-minute data.
- Found by: surveys notes

## It's TIME: Towards the Next Generation of Time Series Forecasting Benchmarks
- Authors: Zhongzheng Qiao, Sheng Pan, Anni Wang, Viktoriya Zhukova, Yong Liu, Xudong Jiang, Qingsong Wen, Mingsheng Long, Ming Jin, Chenghao Liu
- Year: 2026
- Venue: ICML 2026 (regular)
- Status: Peer-reviewed ([evidence](https://api2.openreview.net/notes/search?term=It%27s%20TIME%3A%20Towards%20the%20Next%20Generation%20of%20Time%20Series%20Forecasting%20Benchmarks&limit=5))
- Link: https://arxiv.org/abs/2602.12147
- Depth: full text (partial; about first half)
- Type: benchmark
- Summary: 50 new datasets, 98 tasks, pattern-level analysis, 12 TSFMs. Chronos-2, TimesFM-2.5, TiRex lead. Limitation: only Seasonal Naive baseline seen.
- Found by: surveys notes

## TFB: Towards Comprehensive and Fair Benchmarking of Time Series Forecasting Methods
- Authors: Xiangfei Qiu, Jilin Hu, Lekui Zhou, Xingjian Wu, Junyang Du, Buang Zhang, Chenjuan Guo, Aoying Zhou, Christian S. Jensen, Zhenli Sheng, Bin Yang
- Year: 2024
- Venue: PVLDB 17(9), as stated in the paper
- Status: Unverified ([paper header only](https://arxiv.org/abs/2403.20150))
- Link: https://arxiv.org/abs/2403.20150
- Depth: full text
- Type: benchmark
- Summary: Fair pipeline across statistical, ML and deep methods. Documents drop-last and baseline bias. Limitation: no foundation models.
- Found by: surveys notes

## Rethinking Evaluation in the Era of Time Series Foundation Models: (Un)known Information Leakage Challenges
- Authors: Marcel Meyer, Sascha Kaltenpoth, Kevin Zalipski, Oliver Müller
- Year: 2025 (v3 read)
- Venue: arXiv
- Status: Unverified (surveys notes record it as a preprint) ([arXiv](https://arxiv.org/abs/2510.13654))
- Link: https://arxiv.org/abs/2510.13654
- Depth: full text (partial)
- Type: position
- Summary: Direct and temporal leakage; 6% of 401 datasets untouched by any of 22 TSFMs. Limitation: effect shown on small models and isolated cases.
- Found by: surveys notes

## TSFMAudit: Data Contamination Auditing in Forecasting Time Series Foundation Models
- Authors: Hongkai Li, Shifeng Xie, Lefei Shen, Zhuo Li, Mouxiang Chen, Xiaobin Zhang, Han Fu, Jianling Sun, Xiaoxue Ren, Chenghao Liu
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2605.26161))
- Link: https://arxiv.org/abs/2605.26161
- Depth: full text (partial)
- Type: method
- Summary: Contamination audit from fine-tuning dynamics. Beats baselines but MCC only about 0.125. Limitation: proxy labels; 187 vs 137 dataset inconsistency.
- Found by: surveys notes

## How much does pretraining contamination help time series foundation models?
- Authors: Runshi Yang, Jyotsna Sehgal, Khashayar Bayati
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2611.35071))
- Link: https://arxiv.org/abs/2611.35071
- Depth: full text
- Type: analysis
- Summary: Bounds the contamination gap on rain gauges at about 5-6% of cross-entropy. Limitation: one family, one variable, observational, metric chosen after seeing MASE/WQL.
- Found by: arXiv API leakage query

## A Later Test Set Is Not a New Domain: Pretraining Familiarity Survives a Contamination-Free Hold-Out
- Authors: Mahdi Naser Moghadasi, Faezeh Ghaderi
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2609.10357))
- Link: https://arxiv.org/abs/2609.10357
- Depth: full text
- Type: analysis
- Summary: Post-release evaluation of 13 forecasters. TSFMs top 5 of 7 groups; domain familiarity suggested. Limitation: one forecast origin, association only.
- Found by: cites Meyer et al.

## Beyond Accuracy: Are Time Series Foundation Models Well-Calibrated?
- Authors: Coen Adler, Yuxin Chang, Felix Draxler, Samar Abdi, Padhraic Smyth
- Year: 2026
- Venue: ICLR 2026 (arXiv comment and surveys notes)
- Status: Unverified here; check surveys_papers.md for a venue record ([arXiv](https://arxiv.org/abs/2510.16060))
- Link: https://arxiv.org/abs/2510.16060
- Depth: full text (partial)
- Type: analysis
- Summary: Five TSFMs better calibrated than ARIMA and N-BEATS. Limitation: six datasets, zero-shot univariate, pooled metric.
- Found by: surveys notes

## Evaluating Uncertainty Calibration in Probabilistic Time Series Foundation Models
- Authors: Thomas Decker, Volker Tresp
- Year: 2026
- Venue: NeurIPS 2026 Evaluations and Datasets
- Status: Peer-reviewed ([evidence](https://api2.openreview.net/notes/search?term=GIFT-Eval%3A%20A%20Benchmark%20For%20General%20Time%20Series%20Forecasting%20Model%20Evaluation&limit=10), record seen in surveys notes; arXiv comment agrees)
- Link: https://arxiv.org/abs/2611.03592
- Depth: full text (partial; about first half)
- Type: analysis
- Summary: Horizon-wise and conditional miscalibration hidden by pooled metrics; recalibration only partly fixes it. Limitation: short-term GIFT-Eval configurations only.
- Found by: arXiv API calibration query

## Are Time Series Foundation Models Ready for Real-World Deployment? A Benchmark of Real-World Laws, Paths and Events
- Authors: Xihao Piao, Zheng Chen, Yasuko Matsubara, Yasushi Sakurai
- Year: 2026
- Venue: arXiv (posted 2026-12-04)
- Status: Unverified ([arXiv](https://arxiv.org/abs/2612.07139))
- Link: https://arxiv.org/abs/2612.07139
- Depth: full text (partial; about first half)
- Type: benchmark
- Summary: UseCast pass/fail deployment criteria. Low WQL does not translate to success. Limitation: authors' own thresholds, post hoc fix, default settings only.
- Found by: surveys notes

## LiveHouse-TS: An Open-world Living Benchmark for Time Series Foundation Models
- Authors: Haomin Wen, Ziyu Zhou, Qingxiang Liu, Siru Zhong, Yuxuan Liang
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2608.17299))
- Link: https://arxiv.org/abs/2608.17299
- Depth: full text (partial)
- Type: benchmark
- Summary: Live prequential evaluation reshuffles rankings. Limitation: short window, 10 datasets, no uncertainty; headline claim only partly matches its table.
- Found by: arXiv API leakage query

## Evaluating Time Series Foundation Models for Electricity Price Forecasting: Contamination Risk, Distributional Shifts, and Covariate Dependence
- Authors: Zhenghua Pan, Ahmed Aziz Ezzat
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2607.02623))
- Link: https://arxiv.org/abs/2607.02623
- Depth: full text
- Type: analysis
- Summary: TSFMs with covariates competitive with domain models; ensemble best. Limitation: one market and year.
- Found by: arXiv API leakage query

## When Do Foundation Models Pay Off? A Break-Even Analysis of Pretrained Time Series Forecasters
- Authors: Nicholas Tan Jerome, Frank Simon
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2607.04919))
- Link: https://arxiv.org/abs/2607.04919
- Depth: full text
- Type: analysis
- Summary: TSFMs dominate on 16 of 30 datasets; LoRA rarely helps. Limitation: untuned baselines, univariate, early-2026 models.
- Found by: web search, supervised baselines

## Performance of Zero-Shot Time Series Foundation Models on Cloud Data
- Authors: William Toner, Thomas L. Lee, Artjom Joosen, Rajkarn Singh, Martin Asenov
- Year: 2025
- Venue: arXiv page; venue not checked
- Status: Unverified ([arXiv](https://arxiv.org/abs/2502.12944))
- Link: https://arxiv.org/abs/2502.12944
- Depth: full text
- Type: analysis
- Summary: Seasonal naive and online linear model beat zero-shot TSFMs on cloud data. Limitation: one provider, small model variants.
- Found by: web search, simple baselines

## Are We Really Benchmarking Forecasting Models? The Impact of Preprocessing on Time Series Performance
- Authors: Guilherme Afonso Galindo Padilha, Paulo S. G. de Mattos Neto, Rafael M. O. Cruz
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2610.09096))
- Link: https://arxiv.org/abs/2610.09096
- Depth: full text (partial)
- Type: analysis
- Summary: Preprocessing choice changes errors and rankings. Limitation: M4 only, one TSFM, oracle upper bound.
- Found by: cites Meyer et al.

## TS-Arena -- A Live Forecast Pre-Registration Platform
- Authors: not captured
- Year: 2025
- Venue: Semantic Scholar lists KDD (lead only)
- Status: Unverified ([arXiv](https://arxiv.org/abs/2512.20761))
- Link: https://arxiv.org/abs/2512.20761
- Depth: abstract only
- Type: benchmark
- Summary: Pre-registered live forecasts prevent contamination; TSFMs stay robust on energy data. Limitation: not read.
- Found by: arXiv API leakage query

## TempusBench: An Evaluation Framework for Time-Series Forecasting
- Authors: not captured
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2604.11529))
- Link: https://arxiv.org/abs/2604.11529
- Depth: abstract only
- Type: benchmark
- Summary: Datasets outside pretraining corpora, standardized tuning, live leaderboard. Limitation: not read.
- Found by: arXiv API leakage query

## Zero-shot time-series foundation models against the Khepri v1.5 baselines for 96-hour carbon-intensity forecasts in nine Nordic bidding zones: a preregistered comparison
- Authors: not captured
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2611.02895))
- Link: https://arxiv.org/abs/2611.02895
- Depth: abstract only
- Type: analysis
- Summary: TSFMs beat SARIMA and GBM in 2025; 2026 holdout inconclusive. Limitation: not read.
- Found by: arXiv API leakage query

## FedChronos: Federated Fine-Tuning of Time-Series Foundation Models for Privacy-Preserving Commodity Price Forecasting
- Authors: not captured
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2608.01290))
- Link: https://arxiv.org/abs/2608.01290
- Depth: abstract only
- Type: method
- Summary: Private federated LoRA cuts MAPE vs zero-shot. Limitation: not read.
- Found by: arXiv API leakage query

## Beyond Static Leaderboards: Capability-Focused Evaluation with Structural Diversity for Time Series Foundation Models
- Authors: not captured
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2610.26251))
- Link: https://arxiv.org/abs/2610.26251
- Depth: abstract only
- Type: benchmark
- Summary: Structure-aware evaluation exposes strengths hidden by aggregates. Limitation: not read.
- Found by: arXiv API leakage query

## Position: Universal Time Series Foundation Models Rest on a Category Error
- Authors: not captured
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2602.05287))
- Link: https://arxiv.org/abs/2602.05287
- Depth: abstract only (title and search summary)
- Type: position
- Summary: Argues against universal TSFMs. Limitation: not read.
- Found by: web search, simple baselines

## Search log
All on 2026-12-07.

| Query or lookup | Source | Result |
|---|---|---|
| surveys.md | local notes | worked |
| arXiv HTML 2509.26468, 2410.10393, 2602.12147, 2510.13654 | arxiv.org | worked, truncated at 100k |
| "time series foundation models vs simple baselines critique 2026 arXiv" | web search (extended) | worked |
| abs "time series foundation models" AND (leakage OR contamination OR leaderboard) | arXiv API | worked, up to 40 results |
| arXiv HTML 2611.35071, 2510.16060, 2612.07139, 2608.17299, 2403.20150, 2607.02623, 2502.12944 | arxiv.org | worked |
| ti calibration AND "time series" AND "foundation models" | arXiv API | worked, 3 results |
| arXiv HTML 2611.03592, 2605.26161 | arxiv.org | worked, truncated |
| GIFT-Eval HTML, offset 100000 (appendix F.2) | arxiv.org | partial: results table not visible |
| Citations of 2510.13654 | Semantic Scholar | worked, 24 results, one page |
| Citations of 2410.10393 | Semantic Scholar | failed, HTTP 429 |
| "time series foundation models outperformed by gradient boosting fine-tuned supervised comparison 2026" | web search | worked |
| arXiv HTML 2609.10357, 2607.04919, 2610.09096 | arxiv.org | worked |
| "It's TIME" title | OpenReview API | worked, ICML 2026 record |

Not done (30-call budget): reference lists of central papers; citations of fev-bench, TIME, TFB; venue checks for most 2026 preprints.
