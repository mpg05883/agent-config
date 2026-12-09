## Rethinking Evaluation in the Era of Time Series Foundation Models: (Un)known Information Leakage Challenges
- Authors: Marcel Meyer, Sascha Kaltenpoth, Kevin Zalipski, Oliver Müller
- Year: 2025 (v3 2026-02-25)
- Venue: arXiv
- Status: Preprint ([evidence](https://arxiv.org/abs/2510.13654); OpenReview title search returned no matching record)
- Link: https://arxiv.org/html/2510.13654v3
- Depth: full text
- Type: position
- Summary: Time-based splits no longer guarantee unseen test data for globally pretrained models. Audit of 22 TSFMs and 401 datasets finds about 6% never used in any pretraining or fine-tuning. Shows direct leakage (Moirai ablation from GIFT-Eval) and indirect temporal-correlation leakage. Recommends test periods after every model's latest pretraining timestamp. Limitation: indirect experiment uses a small from-scratch model and one target, and lineage tracing may miss undocumented data.
- Found by: web search "time series foundation models evaluation information leakage critique"

## fev-bench: A Realistic Benchmark for Time Series Forecasting
- Authors: not captured in the fetch
- Year: 2026 (first posted 2025)
- Venue: NeurIPS 2026 Evaluations and Datasets Track (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=JaKyxCJpoV))
- Link: https://arxiv.org/html/2509.26468
- Depth: full text (first 100k of 131k characters)
- Type: benchmark
- Summary: 100 forecasting tasks in 7 domains with covariate coverage, win rates, skill scores and bootstrap intervals. Chronos-2, TiRex and TimesFM-2.5 lead statistical and task-specific baselines. Limitation: leakage control is self-reported, sub-minute data excluded.
- Found by: survey notes

## Beyond Accuracy: Are Time Series Foundation Models Well-Calibrated?
- Authors: Coen Adler, Yuxin Chang, Felix Draxler, Samar Abdi, Padhraic Smyth
- Year: 2026
- Venue: ICLR 2026 (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=nGBN7UjHcy))
- Link: https://arxiv.org/html/2510.16060
- Depth: full text (first 100k of 117k characters)
- Type: analysis
- Summary: Calibration of 5 TSFMs vs ARIMA and N-BEATS on 6 univariate datasets. TSFMs are better calibrated and not systematically over- or underconfident at short horizons. Autoregressive long-horizon method matters. Limitation: zero-shot univariate only, quantiles 0.1-0.9, two baselines.
- Found by: cited by Decker & Tresp

## Evaluating Uncertainty Calibration in Probabilistic Time Series Foundation Models
- Authors: Thomas Decker, Volker Tresp
- Year: 2026
- Venue: NeurIPS 2026 Evaluations and Datasets Track (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=t3VdYykgSV))
- Link: https://arxiv.org/html/2611.03592
- Depth: full text (first 100k of 193k characters)
- Type: analysis
- Summary: Separates pooled, horizon-wise and conditional calibration for 14 TSFMs on 55 GIFT-Eval configurations. Miscalibration is common and hidden by pooling. Simple recalibration helps partly. Limitation: horizon-wise marginal calibration only, simple recalibrators, GIFT-Eval data carries contamination risk (my note).
- Found by: web search "time series foundation models calibration uncertainty evaluation"

## A Later Test Set Is Not a New Domain: Pretraining Familiarity Survives a Contamination-Free Hold-Out
- Authors: Mahdi Naser Moghadasi, Faezeh Ghaderi
- Year: 2026
- Venue: arXiv
- Status: Unverified ([paper](https://arxiv.org/abs/2609.10357))
- Link: https://arxiv.org/abs/2609.10357
- Depth: abstract only
- Type: benchmark
- Summary: 13 forecasters on 7 post-release data groups. Pretrained models win 5, lose 1 to Theta, tie seasonal naive on exchange rates. Wins track pretraining domain familiarity. Limitation: small number of groups, and the familiarity link is associational.
- Found by: cites Meyer et al. and fev-bench

## How much does pretraining contamination help time series foundation models?
- Authors: Runshi Yang, Jyotsna Sehgal, Khashayar Bayati
- Year: 2026
- Venue: arXiv
- Status: Unverified ([paper](https://arxiv.org/abs/2611.35071))
- Link: https://arxiv.org/abs/2611.35071
- Depth: abstract only
- Type: analysis
- Summary: Verified-membership comparison on rain gauges plus planted-copy continued-training experiments. Membership-associated gap is small (below about 5-6% of token cross-entropy). Limitation: one auditable benchmark, one data type, mainly Chronos for the membership test.
- Found by: cites Meyer et al.

## Search log
All lookups 2026-12-08.

| Query or lookup | Source | Worked |
|---|---|---|
| time series foundation models evaluation information leakage critique arXiv 2026 | Web search | Yes |
| time series foundation models calibration uncertainty evaluation arXiv | Web search | Yes |
| foundation models fail to beat statistical supervised baselines forecasting study 2026 | Web search | Yes |
| live prospective benchmark time series foundation models arXiv 2026 leaderboard contamination-free | Web search | Yes |
| arXiv 2510.13654v3 (two parts) | arxiv.org/html | Yes |
| arXiv 2611.03592 | arxiv.org/html | Yes, truncated |
| arXiv 2509.26468 | arxiv.org/html | Yes, truncated |
| arXiv 2612.08361 | arxiv.org/html | Yes, truncated |
| arXiv 2510.16060 | arxiv.org/html | Yes, truncated |
| arXiv 2603.08707 | arxiv.org/html | Yes |
| arXiv 2605.26161 | arxiv.org/html | Yes, truncated |
| Title search for 6 papers, then a corrected fev-bench title | OpenReview API | Yes. Records found for fev-bench, Decker & Tresp, Adler, Impermanent (TSALM workshop). No match for Meyer or the retail cost paper |
| Citations of 2510.13654 (25, complete) | Semantic Scholar | Yes, titles filtered by keyword |
| References of 2510.13654 (56, complete) | Semantic Scholar | Yes, titles filtered by keyword |
| Citations of 2509.26468 (94, complete) | Semantic Scholar | Yes, titles filtered by keyword |
| References of 2509.26468 (86, complete) | Semantic Scholar | Yes, titles filtered by keyword |
| Citations of 2510.16060 (10, complete) | Semantic Scholar | Yes, titles filtered by keyword |
| Abstracts for 2611.35071, 2609.10357, 2607.02623, 2606.18367, 2612.07139, 2608.17299, 2610.09096 | arXiv API | Yes |

Seen but not read (possible follow-ups): EnergyBench live benchmark (arXiv 2611.07784), CovNovBench (2611.33732), TempusBench (2604.11529), cherry-picking study (2412.14435), "Position: Current Benchmarking Hinders Real Progress" (2512.22702).
