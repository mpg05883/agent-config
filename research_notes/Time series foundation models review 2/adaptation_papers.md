# Adaptation and post-training: paper records

## When Do Foundation Models Pay Off? A Break-Even Analysis of Pretrained Time Series Forecasters
- Authors: Nicholas Tan Jerome, Frank Simon
- Year: 2026
- Venue: arXiv (author comment: ICDM 2026 LM4TED workshop)
- Status: Unverified ([paper](https://arxiv.org/abs/2607.04919); no OpenReview record found, venue record not checked)
- Link: https://arxiv.org/abs/2607.04919
- Depth: full text
- Type: benchmark
- Summary: Asks when zero-shot models beat classical methods and whether tuning helps. 30 univariate datasets, MASE. LoRA median gain 0.6%, >5% worse on 11 datasets; full FT beats zero-shot on 9. Limits: fixed recipe, untuned baselines, early-2026 models.
- Found by: arXiv API query "time series foundation models" + "fine-tuning", May-Dec 2026

## Foundation Models and Fine-Tuning: Toward a New Generation of Models for Time Series Forecasting
- Authors: Morad Laglil, Bertrand Pracca, Emilie Devijver, Eric Gaussier
- Year: 2026
- Venue: arXiv (text says extended version of an EGC 2026 paper)
- Status: Preprint ([paper](https://arxiv.org/abs/2607.23146); no OpenReview record found)
- Link: https://arxiv.org/abs/2607.23146
- Depth: full text (first 100k of 118k characters)
- Type: benchmark
- Summary: Zero-shot vs full FT vs LoRA for Chronos 2 and TTM-R3-PT on GIFT-Eval. LoRA gains 2-3% on medium/large data (Chronos 2), full FT hurts. Abstract's positive framing is stronger than its tables. Limits: two models, no tuning, no significance tests, partial pretraining overlap.
- Found by: surveys.md; web search

## In-Context Fine-Tuning for Time-Series Foundation Models
- Authors: Abhimanyu Das, Matthew Faw, Rajat Sen, Yichen Zhou
- Year: 2025
- Venue: ICML 2025 (poster). An earlier ICLR 2025 submission was withdrawn.
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=uxzgGLWPj2))
- Link: https://arxiv.org/abs/2410.24087
- Depth: full text (arXiv v1, not the camera-ready)
- Type: method
- Summary: Continued pretraining lets TimesFM use related series as in-context examples. Monash scaled MAE 0.643 vs 0.694 zero-shot and 0.663 full FT. Limits: one base model, depends on example count, mixed per dataset.
- Found by: prior knowledge of the title, confirmed by fetch and OpenReview

## TS-RAG: Retrieval-Augmented Generation based Time Series Foundation Models are Stronger Zero-Shot Forecaster
- Authors: Kanghui Ning, Zijie Pan, Yu Liu, Yushan Jiang, James Yiming Zhang, Kashif Rasul, Anderson Schneider, Lintao Ma, Yuriy Nevmyvaka, Dongjin Song
- Year: 2025
- Venue: NeurIPS 2025 (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=PymOnHw4Ty))
- Link: https://arxiv.org/abs/2503.07649
- Depth: full text (first 100k of 118k characters)
- Type: method
- Summary: Retrieval plus a small mixing module on frozen Chronos-Bolt. Average MSE -3.54%, MAE -1.43% over zero-shot on 7 datasets; about 9.6 ms per query. Limits: small gains, common benchmark set, fixed retrieval.
- Found by: survey notes taxonomy; Xie et al. method list

## Less is More: Unlocking Specialization of Time Series Foundation Models via Structured Pruning
- Authors: Lifan Zhao, Yanyan Shen, Zhaoyang Liu, Xue Wang, Jiaji Deng
- Year: 2025
- Venue: NeurIPS 2025 (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=jy4bBsr1Jc))
- Link: https://arxiv.org/abs/2505.23195
- Depth: full text (first 100k of 141k characters)
- Type: method
- Summary: Prune then fine-tune. Beats direct FT in 83% of tasks, average 1.0-4.4% error reduction, up to 7.4x CPU speedup but none for several models. Limits: no error bars, six datasets.
- Found by: web search on pruning/distillation; Xie et al.

## TimeCopilot
- Authors: Azul Garza, Renée Rosillo
- Year: 2025
- Venue: NeurIPS 2025 BERT2S workshop
- Status: Workshop ([evidence](https://openreview.net/forum?id=A11xyQvSmT))
- Link: https://arxiv.org/abs/2509.00616
- Depth: abstract only (claims taken from a search snippet; PDF body could not be read)
- Type: method
- Summary: Open agentic framework over many foundation models. Claims a model ensemble tops GIFT-Eval at about $24 inference cost. Limit: margin and member list not verified.
- Found by: web search on ensemble/selection

## Search log
All on 2026-12-08.

| Query or lookup | Source | Result |
|---|---|---|
| abs "time series foundation models" AND "fine-tuning", May-Dec 2026 | arXiv API | worked (40 of 46 shown) |
| when does fine-tuning help over zero-shot 2026 | web search | worked |
| 2607.20002v4 | arXiv HTML | worked (first 100k) |
| 2607.04919v2 | arXiv HTML | worked |
| PEFT/LoRA benchmark vs zero-shot | web search | worked |
| retrieval/ensemble/selection/distillation, May-Dec 2026 | arXiv API | worked (truncated) |
| 2410.24087 | arXiv HTML | worked |
| 2607.23146v1 | arXiv HTML | worked (first 100k) |
| distillation/pruning compression | web search | worked, few numbers |
| ensemble/selection GIFT-Eval | web search | worked, no margins |
| 2505.23195v3 | arXiv HTML | worked (first 100k) |
| 2503.07649 | arXiv HTML | worked (first 100k) |
| 2509.00616 PDF | arXiv | failed (unreadable; local PDF render also failed) |
| status of six titles | OpenReview API | worked; no record for break-even or Laglil |
| references/citations chasing | Semantic Scholar | not done (tool budget) |
