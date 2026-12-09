# Adaptation and post-training of time series foundation models (as of 2026-12-08)

Depth tags: (full text) = body read, often only the first 100k characters; (abstract) = abstract or arXiv listing only; (search) = search snippet only, low confidence. All pages were read through a summarizing fetch tool, so check numbers against the source before quoting. "Author comment" venues are not verified. Numbers from different papers are NOT comparable (different datasets, splits, metrics).

## When does adaptation help over zero-shot use, and by how much?

### Takeaway
On broad, multi-dataset forecasting tests, naive fine-tuning of a strong current model typically gains little (about 0 to 7% on average) and often loses, especially with small data. Large gains (about 10 to 30%) are reported mostly in single-domain studies with a clear shift from pretraining data.

### Cited Findings

**Broad test 1: Jerome and Simon, break-even study** (full text) - [arXiv 2607.04919](https://arxiv.org/html/2607.04919v2)
- Setup: 30 univariate datasets, chronological 60/20/20 split, MASE, 3 seeds. Models: Chronos-Bolt S/B, Moirai S/B/L, Lag-Llama (zero-shot only).
- LoRA vs zero-shot at full data: better on 16 of 30 datasets, median gain 0.6%. More than 5% better on 3 datasets, more than 5% worse on 11.
- LoRA worst degradations: M4-Weekly 52%, M4-Monthly-M 51%, M3-Quarterly 28%.
- Mean MASE zero-shot -> LoRA: Chronos-Bolt-S 0.88 -> 1.04, Chronos-Bolt-B 0.90 -> 1.00, Moirai-B 1.08 -> 1.14, Moirai-L 1.04 -> 1.12.
- Full fine-tuning beats zero-shot on only 9 of 30. At 5% data or less it can fail badly (Moirai-L MASE 20 to 26 on Hospital vs 1.22 zero-shot).
- Zero-shot beats fully trained classical methods (untuned) on 18 of 30.
- Rule proposed: with fewer than 700 training points and some seasonality, stay zero-shot. Otherwise run a 5-10% pilot. A classifier on cheap data features did worse (40.0%) than the majority baseline (53.3%) at predicting the regime.
- Limits: fixed recipe (rank 8, at most 300 steps), early-2026 models, univariate only.

**Broad test 2: Laglil et al.** (full text) - [arXiv 2607.23146](https://arxiv.org/html/2607.23146v1)
- Setup: Chronos 2 and TTM-R3-PT, GIFT-Eval train/test split, MWQL (CRPS approximation) normalized by Seasonal Naive, one fixed hyperparameter set, 3 seeds for tuned runs.
- Chronos 2, zero-shot / full FT / LoRA: small data 0.423 / 0.577 / 0.477; medium 0.364 / 0.387 / 0.357; large 0.310 / 0.322 / 0.301. So LoRA gains about 2-3% on medium and large, loses about 13% on small. Full FT loses at every size (about 36% on small).
- TTM-R3-PT: full FT changes are marginal (0.494 -> 0.492 small, 0.391 -> 0.391 medium, 0.355 -> 0.350 large).
- Zero-shot wins 5 of 15 configurations (Chronos 2, MWQL) and 4 of 15 (TTM).
- Limits: no significance tests, no cost reporting, both models pretrained on part of GIFT-Eval training data.

**Peer-reviewed gain with a different mechanism: in-context fine-tuning (Das et al., ICML 2025)** (full text of arXiv v1) - [arXiv 2410.24087](https://arxiv.org/html/2410.24087), [ICML record](https://openreview.net/forum?id=uxzgGLWPj2)
- Monash (18 datasets), geometric mean of scaled MAE: TimesFM zero-shot 0.694, linear probe 0.676, full per-dataset FT 0.663, in-context FT 0.643. That is about 7% over zero-shot and 3% over full FT.

**Single-domain studies reporting larger gains** (all abstract)
- Respiratory signals: fine-tuned RMSE 30.9%, 26.2%, 23.7% below zero-shot at three horizons - [arXiv 2612.02886](http://arxiv.org/abs/2612.02886)
- Glucose forecasting: fine-tuned Chronos-Bolt cuts RMSE 6.5-18.4% (type 1 diabetes) - [arXiv 2609.11872](http://arxiv.org/abs/2609.11872)
- Electrical load: rank-16 LoRA cuts NMAE 7.5% on average, keeping most of full FT's gain (author comment: PESS 2026) - [arXiv 2610.28200](http://arxiv.org/abs/2610.28200)
- Federated commodity prices: naive LoRA falls below zero-shot - [arXiv 2608.01290](http://arxiv.org/abs/2608.01290)
- Fine-tuning Chronos-2 improves some tasks and degrades others - [arXiv 2610.02058](http://arxiv.org/abs/2610.02058)

**Survey view** (full text, first 100k) - [Xie et al., TMLR](https://arxiv.org/html/2607.20002v4)
- Full FT is indicated under severe shift with enough target data, parameter-efficient FT (PEFT) under milder shift.
- Process-model forecasting study it cites: LoRA and full FT gains vary by dataset, are sometimes small, and can vanish on smaller or complex datasets.

### Inferences
- Default advice: use a strong zero-shot model first, then keep adaptation only if it wins on a time-ordered validation split.
- The two broad tests use one fixed training recipe each, so they show that untuned fine-tuning is unreliable, not that tuned fine-tuning cannot help.
- The gap between broad tests and domain studies may reflect real domain shift, weaker zero-shot baselines, or selective reporting. No source tested which.
- Gains shrink as the base model gets stronger is plausible (Chronos 2 gains of 2-3%), but no controlled test of this was found.

### Gaps
- No large, peer-reviewed, multi-model, tuned comparison of zero-shot vs fine-tuning with significance tests was found.
- Evidence is almost all forecasting. Classification and anomaly detection were not examined in depth. One preprint reports LoRA-type methods often matching full FT for anomaly detection (search) - [arXiv 2601.00446](https://arxiv.org/html/2601.00446)
- Nothing found on late-2026 flagship models (e.g. TimesFM 3.0, TiRex-2, Toto 2.0) under fine-tuning.
- Citation chasing (references and citing papers) was not done because of the tool budget.

## Which method families are strongest, and at what cost?

### Takeaway
No head-to-head comparison across families exists in what was read, so no family can be declared strongest. The practical reading: ensembling/selection and in-context methods avoid per-dataset training, LoRA is the cheap default for fine-tuning, retrieval gives small gains, and compression is mainly a speed play whose benefit depends on architecture.

### Cited Findings

**Cost by family (qualitative)** (full text) - [Xie et al.](https://arxiv.org/html/2607.20002v4)
- Full FT: highest offline cost, data-hungry. PEFT: low training cost. Test-time adaptation: low per-step cost, runs in deployment. Retrieval: index and latency overhead. Model selection: low inference cost. Adaptive fusion: several models per query. Compression: one-time cost, deployment savings.
- The survey states that inference cost is not reported consistently and compression efficiency metrics are not comparable.

**Fine-tuning and PEFT**
- Full FT vs LoRA: LoRA was safer in Laglil (Chronos 2, all sizes) (full text) - [arXiv 2607.23146](https://arxiv.org/html/2607.23146v1). In the break-even study seed standard deviation at low data was 0.058 (LoRA) vs 0.095 (full FT), and both often lose to zero-shot (full text) - [arXiv 2607.04919](https://arxiv.org/html/2607.04919v2)
- Compute: all foundation-model runs of the break-even study took about 4 GPU-hours on one RTX 5090 (full text) - [same](https://arxiv.org/html/2607.04919v2)
- In-context FT cost: per-dataset FT over Monash took about 207 min (full) or 115 min (linear probe); in-context inference took about 4 min on TPUv5e. The one-time continued-pretraining cost is not reported. Using 4 examples instead of 50 gives 0.675 vs 0.643. It is much worse than full FT on some datasets (full text) - [arXiv 2410.24087](https://arxiv.org/html/2410.24087)

**Retrieval augmentation: TS-RAG (NeurIPS 2025)** (full text) - [arXiv 2503.07649](https://arxiv.org/html/2503.07649), [NeurIPS record](https://openreview.net/forum?id=PymOnHw4Ty)
- Setup: Chronos-Bolt frozen, 7 datasets (4 ETT, Weather, Electricity, Exchange), context 512, horizon 64, normalized MSE/MAE.
- vs zero-shot: average MSE -3.54%, MAE -1.43%. Best single dataset: Exchange MSE -6.84%.
- Cost: about 1 hour training of a small mixing module on one A6000 (the paper's appendices disagree on step count), 2.8M-pair knowledge base, about 9.6 ms per query.
- The retrieval-baseline comparison shows internal inconsistency in one RAF number (0.2318 vs 0.2320), minor.
- Survey caveat: retrieval is least informative under the distribution shift it is meant to fix, and retrieved context competes with the target history for context length - [Xie et al.](https://arxiv.org/html/2607.20002v4)

**Model selection and ensembling**
- TimeCopilot reports that a foundation-model ensemble got the best overall GIFT-Eval result at about $24 of GPU inference. Margin over the best single model not retrieved (search) - [arXiv 2509.00616](https://arxiv.org/pdf/2509.00616); workshop paper - [OpenReview](https://openreview.net/forum?id=A11xyQvSmT)
- ZooCast (per-task selection) reports beating individual models and naive ensembles, no numbers retrieved (search) - [arXiv 2509.04208](https://arxiv.org/html/2509.04208v2)
- Generic leaderboard ranks may not transfer: FinVerse reports rank correlation r=0.43 with GIFT-Eval across 43 models (abstract) - [arXiv 2608.03259](http://arxiv.org/abs/2608.03259)

**Compression: structured pruning, Zhao et al. (NeurIPS 2025)** (full text, first 100k of 141k) - [arXiv 2505.23195](https://arxiv.org/html/2505.23195v3), [NeurIPS record](https://openreview.net/forum?id=jy4bBsr1Jc)
- Setup: 7 models, ETT x4, Weather, Electricity, horizons 96-720, MSE/MAE. Prune then fine-tune.
- Beats direct fine-tuning in 83% of tasks. Average error reduction by model about 1.0% to 4.4% (max 22.8%).
- CPU inference speedup (Weather, horizon 720): Moirai-L 7.4x, Chronos-Bolt-B 6.5x, Moirai-B 2.6x, but about 1.0-1.1x for Time-MoE, Timer-XL and TTM.
- Limits: no error bars, six common long-horizon datasets, baseline is fine-tuning (not zero-shot).
- Survey: truncated SVD shrinks Chronos attention matrices to about 24% without accuracy loss (secondhand) - [Xie et al.](https://arxiv.org/html/2607.20002v4)
- Distillation: DistilTS exists (arXiv 2601.12785), no numbers retrieved (search) - [arXiv](https://arxiv.org/html/2601.12785)

### Inferences
- Rough order of effort vs expected payoff for forecasting: (1) pick or ensemble zero-shot models, (2) LoRA with a validation gate, (3) retrieval or error-correction wrappers, (4) full FT only with large data and clear shift, (5) prune or distill when latency matters. This is my synthesis and is not tested head to head.
- Retrieval and pruning gains of 1-4% are the same size as typical between-model differences, and are measured on the heavily reused ETT/Weather/Electricity set, which risks benchmark overfitting and pretraining contamination.

### Gaps
- No verified number for ensemble gain over the best single model.
- No peer-reviewed distillation results retrieved with numbers.
- No common-budget comparison of retrieval vs LoRA vs ensembling.
- TS-RAG against plain fine-tuning: no direct comparison found in the text read.

## What is new since April 2026?

### Takeaway
New work moves toward adapting frozen models cheaply (error correction, wrappers, routing, per-instance tuning), new objectives (decision cost, RL), and more skeptical evaluation. Most claimed gains are single-paper abstracts that have not been independently checked.

### Cited Findings
All (abstract). Venue notes are author comments unless stated.

**Syntheses**
- Post-training survey accepted at TMLR, covers to April 2026 - [arXiv 2607.20002](https://arxiv.org/html/2607.20002v4)
- Skeptical broad tests: [break-even study](https://arxiv.org/html/2607.04919v2) (July), [Laglil et al.](https://arxiv.org/html/2607.23146v1) (July)

**Frozen-model correction and retrieval**
- ECHO (historical analogues and errors): MSE down in 45 of 45 model-dataset settings, 9.26% average (5 models, 9 datasets) - [arXiv 2610.16433](http://arxiv.org/abs/2610.16433)
- Align-RAG: 2.5-13.7% MSE gain on four frozen models, -3.75% vs a trained adapter - [arXiv 2608.05571](http://arxiv.org/abs/2608.05571)
- Black-box online adaptation from errors (NeurIPS 2026) - [arXiv 2606.14222](http://arxiv.org/abs/2606.14222)
- Paper arguing retrieval beats long context: MSE 0.379 with a 720-step window, while a 3,000-step window degraded performance by over 68% - [arXiv 2605.08217](http://arxiv.org/abs/2605.08217)
- Retrieval-based post-training for classification, 158 datasets (NeurIPS 2026) - [arXiv 2610.26114](http://arxiv.org/abs/2610.26114)

**Fine-tuning variants**
- SWIFT, per-instance fine-tuning: MASE -6.41%, WQL -4.83% over 24 combinations (baseline not stated in abstract) - [arXiv 2611.17915](http://arxiv.org/abs/2611.17915)
- Raw-routed mixture of adapters: reported to beat full FT by 12-79% (NeurIPS 2026) - [arXiv 2609.39445](http://arxiv.org/abs/2609.39445)
- Decision-aligned RL: decision cost -25.8% vs pretrained, compared with -7.0% for fine-tuning - [arXiv 2612.03928](http://arxiv.org/abs/2612.03928)
- Learned initial state for recurrent models: MASE 0.04-6.96% below zero-shot, 8-70% of full FT's gain (NeurIPS 2026 workshop) - [arXiv 2611.14357](http://arxiv.org/abs/2611.14357)

**Selection, ensembling, distillation**
- TimeRouter: GIFT-Eval leaderboard MASE 0.6765 - [arXiv 2606.11625](http://arxiv.org/abs/2606.11625)
- STRIDE ensembled with Synapse: GIFT-Eval MASE 0.625, CRPS 0.423, claimed rank 1 at time of writing - [arXiv 2605.08625](http://arxiv.org/abs/2605.08625)
- QUAL quantile alignment: member MASE -7.4%, CRPS -9.8% on GIFT-Eval (NeurIPS 2026 workshop) - [arXiv 2610.41100](http://arxiv.org/abs/2610.41100)
- CaFE: leaderboard-based selection underperforms structure-conditional selection - [arXiv 2610.26251](http://arxiv.org/abs/2610.26251)
- Guard, multi-teacher distillation (KDD 2026) - [arXiv 2606.19363](http://arxiv.org/abs/2606.19363)
- AnoMix: under-80k-parameter anomaly detection student (NeurIPS 2026) - [arXiv 2610.29063](http://arxiv.org/abs/2610.29063)

### Inferences
- Wrapper methods are attractive because they need no backbone training, but each paper picks its own baselines and datasets. Treat percentage gains as upper bounds until replicated.

### Gaps
- The arXiv listings were relevance-sorted and only partly read (40 of 46 and about the first 100k characters of 47), so recent work is missing.
- NeurIPS 2026 and KDD 2026 acceptances above were not checked against venue records.
