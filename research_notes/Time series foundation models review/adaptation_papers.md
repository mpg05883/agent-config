# Paper records: adaptation and post-training of TSFMs (compiled 2026-12-07)

Records 1–11 are the central set. The post-training survey (Xie et al., TMLR) is recorded in `surveys_papers.md`.

## In-Context Fine-Tuning for Time-Series Foundation Models
- Authors: Matthew Faw, Rajat Sen, Yichen Zhou, Abhimanyu Das (PMLR order, from search result; arXiv v1 lists Das first)
- Year: 2025
- Venue: ICML 2025 (PMLR 267:16355-16374)
- Status: Peer-reviewed ([evidence](https://proceedings.mlr.press/v267/faw25b.html), seen as a search result; earlier ICLR 2025 submission withdrawn)
- Link: https://arxiv.org/abs/2410.24087
- Depth: full text (arXiv v1, may differ from published version)
- Type: method
- Summary: Adapt without per-dataset training by continuing TimesFM pretraining to read related example series. Monash scaled MAE 0.643 vs 0.694 base and 0.663 per-dataset fine-tuning. Limits: one base model, needs related series, worse than base on some datasets.
- Found by: "Chronos-2 TimesFM-ICF in-context fine-tuning few-shot ICML"

## TS-RAG: Retrieval-Augmented Generation based Time Series Foundation Models are Stronger Zero-Shot Forecaster
- Authors: Kanghui Ning, Zijie Pan, Yu Liu, Yushan Jiang, James Yiming Zhang, Kashif Rasul, Anderson Schneider, Lintao Ma, Yuriy Nevmyvaka, Dongjin Song
- Year: 2025
- Venue: NeurIPS 2025 (poster)
- Status: Peer-reviewed ([evidence](https://api2.openreview.net/notes/search?term=TS-RAG%3A%20Retrieval-Augmented%20Generation%20based%20Time%20Series%20Foundation%20Models%20are%20Stronger%20Zero-Shot%20Forecaster&limit=5); earlier ICML 2025 rejection)
- Link: https://arxiv.org/abs/2503.07649
- Depth: full text (first 100,000 characters)
- Type: method
- Summary: Retrieval plus a trained mixer on frozen Chronos-Bolt. Average MSE 0.1940 vs 0.2008 on seven datasets. Limits: small gain, narrow datasets, inconsistent training-step and RAF figures in the text.
- Found by: "retrieval-augmented time series foundation model forecasting 2026 zero-shot improvement"

## Less is More: Unlocking Specialization of Time Series Foundation Models via Structured Pruning
- Authors: Lifan Zhao, Yanyan Shen, Zhaoyang Liu, Xue Wang, Jiaji Deng
- Year: 2025
- Venue: NeurIPS 2025 (poster)
- Status: Peer-reviewed ([evidence](https://api2.openreview.net/notes/search?term=Less%20is%20More%3A%20Unlocking%20Specialization%20of%20Time%20Series%20Foundation%20Models%20via%20Structured%20Pruning&limit=5))
- Link: https://arxiv.org/abs/2505.23195
- Depth: full text (first 100,000 characters)
- Type: method
- Summary: Prune then fine-tune beats fine-tuning in 83% of tasks (1.0–4.4% average MSE), up to 7.4× CPU speedup. Limits: no error bars, six standard datasets, speedup near zero for several models.
- Found by: "Less is More pruning time series foundation models"

## Distilling Time Series Foundation Models for Efficient Forecasting
- Authors: Yuqi Li, Kuiye Ding, Chuanguang Yang, Szu-Yu Chen, Yingli Tian
- Year: 2026
- Venue: ICASSP 2026 (lead only, from repository label and search summary)
- Status: Unverified ([arXiv](https://arxiv.org/abs/2601.12785))
- Link: https://arxiv.org/abs/2601.12785
- Depth: full text
- Type: method
- Summary: Distill TSFMs into small students; claims up to 1/150 parameters and 6000× faster with comparable accuracy. Limits: horizons 96 and 192 only, five datasets, split not stated.
- Found by: "distillation compression time series foundation models 2026"

## TimeRouter: Efficient and Adaptive Routing of Time-Series Foundation Models
- Authors: Kanghui Ning, Yushan Jiang, Dongjin Song, Kashif Rasul, Anderson Schneider, Yuriy Nevmyvaka
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2606.11625))
- Link: https://arxiv.org/abs/2606.11625
- Depth: full text
- Type: method
- Summary: Per-input XGBoost routing with ensemble fallback; GIFT-Eval LB MASE 0.6765 vs 0.6978 best single. Limits: tiny margin over TSOrchestra, depends on Chronos-2, no median-ensemble baseline.
- Found by: "ensembling time series foundation models model selection TimeCopilot 2026 GIFT-Eval"

## TimeCopilot
- Authors: Azul Garza, Reneé Rosillo
- Year: 2025
- Venue: arXiv (an OpenReview PDF exists, venue not checked)
- Status: Unverified ([arXiv](https://arxiv.org/abs/2509.00616))
- Link: https://arxiv.org/abs/2509.00616
- Depth: full text
- Type: method
- Summary: Agentic forecasting framework; median ensemble of Moirai, Sundial, Toto reported best CRPS among non-leaking GIFT-Eval models. Limits: scores only in a figure, leaderboard claim is dated.
- Found by: same query as TimeRouter

## When Do Foundation Models Pay Off? A Break-Even Analysis of Pretrained Time Series Forecasters
- Authors: Nicholas Tan Jerome, Frank Simon
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2607.04919))
- Link: https://arxiv.org/abs/2607.04919
- Depth: full text
- Type: analysis
- Summary: 30 datasets; LoRA median gain 0.6%, zero-shot beats trained classical methods on 18. Limits: older models, untuned classical baselines, univariate, full fine-tuning left out of main tables.
- Found by: "when does fine-tuning time series foundation models help over zero-shot study 2026"

## Foundation Models and Fine-Tuning: Toward a New Generation of Models for Time Series Forecasting
- Authors: Morad Laglil, Bertrand Pracca, Emilie Devijver, Eric Gaussier
- Year: 2026
- Venue: arXiv (extends a version presented at EGC 2026)
- Status: Unverified ([arXiv](https://arxiv.org/abs/2607.23146))
- Link: https://arxiv.org/abs/2607.23146
- Depth: full text (first 100,000 characters)
- Type: analysis
- Summary: Full vs LoRA fine-tuning of Chronos-2 and TTM-R3-PT on GIFT-Eval; best strategy depends on model, zero-shot often competitive. Limits: two models, one hyperparameter set, pretraining overlap with GIFT-Eval training data.
- Found by: same query as the break-even paper

## SWIFT: Sample-Wise Instance Fine-Tuning of Time-Series Foundation Models for Forecasting
- Authors: Yang Chen, Feifan Tian, Cong Wang, Cheng Feng, Wenbin Li, Yang Gao
- Year: 2026
- Venue: submitted to Neural Networks
- Status: Preprint ([evidence](https://arxiv.org/abs/2611.17915), submission note on page)
- Link: https://arxiv.org/abs/2611.17915
- Depth: full text
- Type: method
- Summary: Per-window LoRA with self-retrieval; 6.41% MASE gain on six tasks, 1.25% on GIFT-Eval. Limits: long histories only, one seed, unmatched compute budgets.
- Found by: arXiv API listing (adaptation terms)

## Parameter-Efficient Adaptation of Time Series Foundation Models for Electrical Load Forecasting
- Authors: Aliullah, Julian Oelhaf, Edouard Fouché, et al.
- Year: 2026
- Venue: PESS 2026 (authors' comment)
- Status: Unverified ([arXiv](https://arxiv.org/abs/2610.28200))
- Link: https://arxiv.org/abs/2610.28200
- Depth: abstract only
- Type: analysis
- Summary: Rank-16 LoRA cuts Moirai-Large NMAE 7.5% updating about 1% of parameters; smaller gains for Chronos-2. Limit: one domain.
- Found by: arXiv API listing; PEFT web search

## From Retrieval to Recognition: Knowledge-Enhanced Post-training of Time Series Foundation Models for Classification
- Authors: Zhen Liu, Yucheng Wang, Yingpeng Du, et al.
- Year: 2026
- Venue: NeurIPS 2026 (authors' comment)
- Status: Unverified ([arXiv](https://arxiv.org/abs/2610.26114))
- Link: https://arxiv.org/abs/2610.26114
- Depth: abstract only
- Type: method
- Summary: Retrieval-based post-training for classification, consistent gains over 158 datasets (no figures read).
- Found by: arXiv API listing

## Decision-Aligned Reinforcement Learning for Time-Series Foundation Models
- Authors: Yifan Bao, Jun Hao Liew, Yihao Ang, et al.
- Year: 2026
- Venue: arXiv
- Status: Unverified ([arXiv](https://arxiv.org/abs/2612.03928))
- Link: https://arxiv.org/abs/2612.03928
- Depth: abstract only
- Type: method
- Summary: Post-trains quantile forecasters on decision cost; 25.8% cost reduction vs 7.0% for fine-tuning.
- Found by: arXiv API listing

## Supporting papers (all Unverified status; evidence is the arXiv link)

Authors are "first three, et al." where only the arXiv listing was seen, and "not captured" where only a search result or title was seen. Year is 2026 unless shown.

| Exact title (or short form where marked *) | Authors | Venue lead | Link | Depth | Type | Note | Found by |
|---|---|---|---|---|---|---|---|
| TRACE: Time SeRies PArameter EffiCient FinE-tuning (2025) | not captured | arXiv | https://arxiv.org/abs/2503.16991 | snippet | method | Importance-based LoRA module selection | PEFT search |
| Probabilistic Forecasting for Building Energy Systems using Time-Series Foundation Models (2025) | not captured | arXiv | https://arxiv.org/abs/2506.00630 | snippet | analysis | LoRA about 2.3× faster than full fine-tuning | PEFT search |
| Toto 2.0: Time Series Forecasting Enters the Scaling Era | not captured | arXiv | https://arxiv.org/abs/2605.20119 | snippet | method | Per-window ensemble weights | ensemble search |
| Leveraging a fine-tuned time-series foundation model for respiratory signal prediction* | Changhwan Kim, Min Cheol Han, Chae-Seon Hong, et al. | arXiv | https://arxiv.org/abs/2612.02886 | abstract | analysis | Domain fine-tuning gain | arXiv listing |
| Attenuated in-context identification in time-series foundation models: diagnosis under counterfactual inputs and repair by synthetic forced-system fine-tuning | Hong-In Won | arXiv | https://arxiv.org/abs/2610.08118 | abstract | analysis | Synthetic fine-tune restores input sensitivity | arXiv listing |
| Forecasting Associations, Not Interventions* | Zong-Han Bai | arXiv | https://arxiv.org/abs/2610.31869 | abstract | analysis | Interventional post-training | arXiv listing |
| AdaCast: Conditional Parameter Generation for Adaptive Time Series Forecasting | Darahaas Nallagatla, Darryl Cherian Jacob, Pan He, et al. | arXiv | https://arxiv.org/abs/2610.12240 | abstract | method | Input-specific low-rank updates | arXiv listing |
| MORA: Correcting Time Series Forecasts with Coarse Future Signals | Hu Li, Kenan Li, Haonan Xu, et al. | arXiv | https://arxiv.org/abs/2611.15413 | abstract | method | Residual adapter | arXiv listing |
| The Unused Input: The Initial State as a Conditioning Interface for Recurrent TSFMs | Bernhard Voggenberger, Christian Ganhör, Levente Zólyomi, et al. | NeurIPS 2026 FMTS workshop (authors) | https://arxiv.org/abs/2611.14357 | abstract | method | Tiny GIFT-Eval gain | arXiv listing |
| Dynamic Multi-Step Decoding for Time-Series Foundation Models | Birmjune Kim, Hyungju Lee, Hyun Oh Song, et al. | arXiv | https://arxiv.org/abs/2610.34409 | abstract | method | Rollout-schedule selection | arXiv listing |
| TimeRSI: Towards Self-Improved Agentic Deployment for Time-Series Foundation Models | Haoxin Liu, Deqing Fu, Lucheng Fu, et al. | arXiv | https://arxiv.org/abs/2610.19725 | abstract | method | Agentic selection | arXiv listing |
| Anlu: Enabling In-Context Time Series Anomaly Detection in Foundation Models via Counterfactual Supervision | Tian Lan, Yifei Gao, Yimeng Lu, et al. | arXiv | https://arxiv.org/abs/2610.06180 | abstract | method | In-context anomaly detection | arXiv listing |
| Recurrent Domain Incremental Adaptation of Time-Series Foundation Models | Sachith Abeywickrama, Peiliang Gong, Emadeldeen Eldele, et al. | under review | https://arxiv.org/abs/2611.24075 | abstract | method | Continual adaptation | arXiv listing |
| When Does Retrieval Help Time-Series Forecasting? | not captured | arXiv | https://arxiv.org/abs/2609.20193 | title only | analysis | Priority to read | cites TS-RAG |
| TSRBench: Benchmarking Time-Series Retrieval* | not captured | KDD 2026 lead | https://doi.org/10.1145/3770855.3817598 | title only | benchmark | | cites ICF |
| ROAR: Retrieval Opportunity-Aware Refinement for Zero-Shot TSF* | not captured | arXiv | https://arxiv.org/abs/2605.24911 | title only | method | | retrieval search |
| Align-RAG: Alignment Is All You Need for TSFM In-Context Learning | not captured | arXiv | https://arxiv.org/abs/2608.05571 | title only | method | | cites ICF and TS-RAG |
| ECHO: Correcting TSFM Forecasts with Historical Analogues* | not captured | arXiv | https://arxiv.org/abs/2610.16433 | title only | method | | cites ICF and TS-RAG |
| Retrieval Is Not Enough: Refreshing Memory for Frozen TS Forecasters* | not captured | arXiv | https://arxiv.org/abs/2610.07834 | title only | method | | cites TS-RAG |
| MEMTS: Parameterized Memory for Retrieval-Free Domain Adaptation of TSFMs* | not captured | KDD 2026 lead | https://arxiv.org/abs/2602.13783 | title only | method | | cites TS-RAG |
| Distillation of Synthetic Data for Time Series Foundation Models | not captured | arXiv | https://arxiv.org/abs/2609.09586 | snippet | method | Pretraining-cost distillation | compression search |

## Search log
All on 2026-12-07.

| # | Query or lookup | Source | Worked |
|---|---|---|---|
| 1 | abs:"time series foundation" AND (fine-tuning OR LoRA OR adaptation), newest 40 | arXiv API | Yes (last entry truncated) |
| 2 | Post-training survey 2607.20002v4 | arXiv HTML | Yes, first 100,000 characters |
| 3 | when does fine-tuning ... help over zero-shot study 2026 | Web search | Yes |
| 4 | 2607.04919 | arXiv HTML | Yes |
| 5 | 2607.23146v1 | arXiv HTML | Yes, partial |
| 6 | retrieval-augmented time series foundation model forecasting 2026 | Web search | Yes |
| 7 | Chronos-2 TimesFM-ICF in-context fine-tuning few-shot ICML | Web search | Yes |
| 8 | ensembling ... model selection TimeCopilot 2026 GIFT-Eval | Web search | Yes |
| 9 | distillation compression time series foundation models 2026 | Web search | Yes |
| 10 | 2410.24087 | arXiv HTML | Yes |
| 11 | parameter-efficient fine-tuning comparison LoRA ... ICLR 2025 2026 | Web search | Yes, no comparative benchmark found |
| 12 | "Less is More" pruning time series foundation models | Web search | Yes |
| 13 | 2606.11625 | arXiv HTML | Yes |
| 14 | 2503.07649 | arXiv HTML | Yes, partial |
| 15 | In-Context Fine-Tuning title | OpenReview API | Yes (only withdrawn ICLR 2025 records) |
| 16 | TS-RAG title | OpenReview API | Yes |
| 17 | Less is More title | OpenReview API | Yes |
| 18 | 2505.23195 | arXiv HTML | Yes, partial |
| 19 | 2601.12785 | arXiv HTML | Yes |
| 20 | 2611.17915 | arXiv HTML | Yes |
| 21 | Citations of arXiv:2410.24087 | Semantic Scholar | Yes, one page |
| 22 | "In-Context Fine-Tuning ..." PMLR 267 | Web search | Yes |
| 23 | 2509.00616v2 | arXiv HTML | Yes |
| 24 | Citations of arXiv:2503.07649 | Semantic Scholar | Yes, one page (73 entries) |

Stopped at the 30-tool-call budget.
