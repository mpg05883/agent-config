## A Survey of Post-Training in Time Series Foundation Models
- Authors: Shifeng Xie, Ambroise Odonnat, Zehao Xiao, Lei Zan, Malik Tiomoko, Lujia Pan, Themis Palpanas, Boris N. Oreshkin, Chenghao Liu, Keli Zhang
- Year: 2026
- Venue: Transactions on Machine Learning Research
- Status: Peer-reviewed ([evidence](https://api2.openreview.net/notes/search?term=A%20Survey%20of%20Post-Training%20in%20Time%20Series%20Foundation%20Models&limit=5))
- Link: https://arxiv.org/abs/2607.20002
- Depth: full text (first 100k of 127k characters; the survey's own limitations section was not read)
- Type: survey
- Summary: Problem: adapting pretrained time series models to downstream tasks. Approach: five families by locus of intervention (parameters, context, model composition, output processing, compression). Coverage to April 2026. Main findings: each family has distinct costs, for example full fine-tuning can cause forgetting and retrieval adds latency. Limitation: post-training only, not a map of the models themselves.
- Found by: web search "time series foundation models survey 2026 arXiv"; arXiv API title query

## Foundation Models for Time Series Analysis: A Tutorial and Survey
- Authors: Yuxuan Liang, Haomin Wen, Yuqi Nie, Yushan Jiang, Ming Jin, Dongjin Song, Shirui Pan, Qingsong Wen
- Year: 2024
- Venue: KDD 2024 (authors' arXiv comment, DOI 10.1145/3637528.3671451)
- Status: Unverified ([paper](https://arxiv.org/abs/2403.14735))
- Link: https://arxiv.org/abs/2403.14735
- Depth: full text (all but the last 2.5k characters)
- Type: survey
- Summary: Problem: earlier surveys described applications more than mechanisms. Approach: methodology taxonomy over data category, architecture, pre-training, adaptation and modality. Main result: the standard broad map of the field. Limitation: no quantitative comparison, no stated cutoff, predates 2025-2026 models and benchmarks.
- Found by: arXiv API title query

## Foundation Models and Fine-Tuning: Toward a New Generation of Models for Time Series Forecasting
- Authors: Morad Laglil, Bertrand Pracca, Emilie Devijver, Eric Gaussier
- Year: 2026
- Venue: arXiv
- Status: Unverified ([paper](https://arxiv.org/abs/2607.23146)); arXiv page lists no journal reference, venue records not checked
- Link: https://arxiv.org/abs/2607.23146
- Depth: full text (first 100k of 118k characters)
- Type: survey
- Summary: Problem: map zero-shot forecasting models and test whether fine-tuning helps. Approach: review by architecture, corpus and loss, then fine-tune Chronos 2 and TTM-R3-PT on GIFT-Eval (MAPE and MWQL normalized to Seasonal Naive, 4,000 steps, three seeds; model selection frozen 2026-04-09). Results: Chronos 2 LoRA on full data best on medium and large dataset groups (MWQLn 0.357, 0.301); TTM-R3-PT full fine-tuning on large datasets 0.350 vs 0.355 zero-shot. Limitation: only two models; contamination from GIFT-Eval pretraining data; no per-dataset tuning; abstract's "consistently improves" is stronger than the tables (zero-shot wins 5/15 and 4/15 configurations).
- Found by: web search "time series foundation models survey 2026 arXiv"

## GIFT-Eval: A Benchmark For General Time Series Forecasting Model Evaluation
- Authors: Taha Aksu, Gerald Woo, Juncheng Liu, Xu Liu, Chenghao Liu, Silvio Savarese, Caiming Xiong, Doyen Sahoo
- Year: 2024
- Venue: arXiv (published version not checked)
- Status: Unverified ([paper](https://arxiv.org/abs/2410.10393))
- Link: https://arxiv.org/abs/2410.10393
- Depth: abstract only
- Type: benchmark
- Summary: Problem: no thorough benchmark for zero-shot forecasting. Approach: 23 datasets, about 144,000 series, 177M points, 7 domains, 10 frequencies, a non-overlapping pretraining corpus of about 230B points, 17 baselines. Result: widely used leaderboard. Limitation (per others): legacy data reuse (TIME) and models pretraining on parts of it (Laglil).
- Found by: cited by Xie et al. and Laglil et al.; arXiv API id query

## It's TIME: Towards the Next Generation of Time Series Forecasting Benchmarks
- Authors: Qiao et al. (full author list not retrieved)
- Year: 2026
- Venue: PMLR volume 306 (I take this to be ICML 2026; conference name not confirmed on the page)
- Status: Peer-reviewed ([evidence](https://proceedings.mlr.press/v306/qiao26g.html)); proceedings page seen as a search hit, not opened
- Link: https://arxiv.org/abs/2602.12147
- Depth: full text (arXiv v1, first 100k of 183k characters)
- Type: benchmark
- Summary: Problem: legacy data, leakage and coarse analysis in existing benchmarks. Approach: 50 new datasets, 98 tasks, pattern-level evaluation from STL-based features, 12 models, MASE and CRPS normalized to Seasonal Naive. Results: TimesFM-2.5 best MASE, Chronos-2 best CRPS; rankings shift with aggregation level. Limitation: pattern sparsity, no task-specific metrics, forecasting only.
- Found by: web search "time series forecasting foundation model benchmark leaderboard 2026"

## Search log
All on 2026-12-08.

| Query or lookup | Source | Worked |
|---|---|---|
| time series foundation models survey 2026 arXiv | web search | yes |
| ti:"time series" AND ti:"foundation models" AND (ti:survey OR ti:review) | arXiv API | yes, 6 entries |
| time series forecasting foundation model benchmark leaderboard 2026 | web search | yes |
| 2607.20002v4 body | arXiv HTML | yes, truncated |
| 2607.23146 abstract page | arXiv | yes |
| abs:"time series foundation models" AND survey-type titles, 2025-06 to 2026-12 | arXiv API | yes, 2 entries |
| 2607.23146v1 body | arXiv HTML | yes, truncated |
| foundation models time series survey 2026 journal (ACM CSUR, TPAMI, Information Fusion) | web search | yes, none confirmed in those journals |
| 2602.12147v1 body | arXiv HTML | yes, truncated |
| citations of arXiv:2403.14735, first 100 (offset 0 only) | Semantic Scholar API | yes |
| DOI 10.1007/s11704-026-61367-2 | journal.hep.com.cn | yes; retraction/correction text unresolved |
| titles and ids 2403.14735, 2410.10393, 2509.26468, "Foundation Models for Structured Data" | arXiv API | yes; no hit for the structured-data title |
| 2403.14735v3 body | arXiv HTML | yes |
| "A Survey of Post-Training in Time Series Foundation Models" | OpenReview API | yes |
| DOI 10.1007/s11704-026-61367-2 | link.springer.com | no, HTTP 404 |
