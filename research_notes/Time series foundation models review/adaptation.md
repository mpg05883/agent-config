# Adaptation and post-training of time series foundation models (TSFMs), as of 2026-12-07

Depth labels: (full text) means the arXiv HTML body was read through a summarizing fetch tool, often only the first 100,000 characters. (abstract) means abstract or record only. (snippet) means a search-result summary only, so verify before quoting. (title) means only the title and metadata were seen. Peer-review labels are in `adaptation_papers.md`. Metrics: MASE (mean absolute scaled error), WQL / MWQL (weighted quantile loss), MSE, MAE. Lower is better for all.

## When does adaptation help over zero-shot use, and by how much?

### Takeaway
Gains over a strong zero-shot model are usually small (about 0 to 7%) and often negative, especially with dataset-level fine-tuning on small or short data. Larger gains appear when the base model is weaker, or the task has a real mismatch (domain signals, covariate response, decision cost).

### Cited Findings

#### Independent fine-tuning studies
- **Break-even study** (30 univariate datasets, chronological 60/20/20 split, MASE, rank-8 LoRA; Chronos-Bolt and Moirai fine-tuned, Lag-Llama zero-shot only) (full text) — [arXiv 2607.04919](https://arxiv.org/html/2607.04919)
  - LoRA at full data: median improvement over zero-shot 0.6%. More than 5% worse on 11 datasets, worst case 52% worse (M4-Weekly).
  - LoRA beats the best zero-shot model by more than 5% on only 3 of 30 datasets (snippet) — [arXiv 2607.04919](https://arxiv.org/abs/2607.04919)
  - Full fine-tuning beats zero-shot on only 9 of 30, and was unstable at low data fractions.
  - Zero-shot beats fully trained classical methods on 18 of 30 (classical baselines untuned).
  - Rule offered: with under 700 training samples and non-negligible seasonality (strength at least 0.05), use zero-shot. Otherwise pilot on 5–10% of data. Cheap dataset features did not predict the outcome (40.0% accuracy vs 53.3% majority baseline).
- **Laglil et al.** (GIFT-Eval train/test split, metric normalized by seasonal naive, 3 seeds, one hyperparameter set for all datasets) (full text) — [arXiv 2607.23146](https://arxiv.org/html/2607.23146v1)

| Model, MWQL | Dataset size | Zero-shot | Full fine-tune | LoRA, all data | LoRA, 20% data |
|---|---|---|---|---|---|
| Chronos-2 (120M) | Small | **0.423** | 0.577 | 0.477 | 0.471 |
| Chronos-2 | Medium | 0.364 | 0.387 | **0.357** | 0.394 |
| Chronos-2 | Large | 0.310 | 0.322 | **0.301** | 0.330 |
| TTM-R3-PT (1M–36M) | Small | 0.494 | **0.492** | 0.531 | 0.533 |
| TTM-R3-PT | Medium | **0.391** | **0.391** | 0.398 | 0.402 |
| TTM-R3-PT | Large | 0.355 | **0.350** | 0.352 | 0.351 |

  - Authors say fine-tuning usually helps, and that zero-shot still wins in 5 of 15 Chronos-2 configurations and 4 of 15 TTM configurations (MWQL).
  - Their conclusion that gains are strongest at long horizons is only partly supported: their own per-horizon table is mixed (reader's assessment of Table 5).
  - Both models were pretrained on part of the GIFT-Eval training data.
- **Electrical load** (zero-shot vs full vs LoRA, four aggregation levels): rank-16 LoRA cuts normalized MAE 7.5% on average on Moirai Large while updating about 1% of parameters. Chronos-2 started with lower error and gained less (abstract/snippet) — [arXiv 2610.28200](https://arxiv.org/abs/2610.28200)
- **Dataset-level LoRA often hurts** on long-history series: it beat zero-shot in only 50% of MASE and 20.8% of WQL comparisons (6 Chronos Benchmark II tasks × 4 backbones: Chronos-2, TimesFM-2.5, Moirai-2, TiRex). This is a baseline inside a method paper (full text) — [arXiv 2611.17915](https://arxiv.org/html/2611.17915)
- The post-training survey states that LoRA or full fine-tuning gains are dataset-dependent, sometimes small, and may vanish on smaller or more complex datasets (full text, partial) — [arXiv 2607.20002v4](https://arxiv.org/html/2607.20002v4)

#### Cases with larger reported gains
- A fine-tuned Chronos-2 had the lowest RMSE of 12 methods on respiratory signal prediction, and with 22 patients beat a GRU by 10.2–13.9% (baseline is GRU, not zero-shot) (abstract) — [arXiv 2612.02886](https://arxiv.org/abs/2612.02886)
- Chronos-2 predicted input effects at 0.33–0.80 of the true effect. A 26-minute fine-tune on synthetic forced systems raised this to 0.83–0.96 (abstract) — [arXiv 2610.08118](https://arxiv.org/abs/2610.08118)
- Post-training on downstream decision cost (DARL) cut decision cost 25.8% vs the pretrained model, against 7.0% for ordinary fine-tuning (abstract) — [arXiv 2612.03928](https://arxiv.org/abs/2612.03928)

### Inferences
- The stronger the zero-shot base, the less adaptation adds. This is consistent across Laglil et al. (Chronos-2 vs TTM), the load study (Chronos-2 vs Moirai Large) and the survey, but none of them isolates it in a controlled way.
- Always report zero-shot as a baseline and choose the adaptation method on a validation split. Negative transfer is common enough that adaptation should not be the default.
- The studies disagree in tone ("usually helps" vs "rarely helps"). They use different models, datasets and metrics, so their numbers are not comparable.

### Gaps
- No peer-reviewed, controlled study across current top models (Chronos-2, TimesFM-2.5, Moirai-2, TiRex, Toto) with tuned fine-tuning was found.
- No reliable evidence on a data-size threshold beyond the single 700-sample heuristic.
- Little evidence for classification, anomaly detection or imputation. The findings above are mostly forecasting.

## Which method families are strongest, and at what cost?

### Takeaway
No family wins on a common benchmark. Selection or ensembling and in-context fine-tuning give the most dependable gains without per-dataset training. LoRA is the cheap default when fine-tuning is justified. Retrieval gains are small, and compression mostly buys speed.

### Cited Findings

#### Overview (rows are NOT comparable: datasets, splits and metrics differ)

| Family | Representative result | Cost | Evidence |
|---|---|---|---|
| Full fine-tuning | Often below zero-shot for Chronos-2 | 4,000 steps; wall-clock not reported | Independent, preprint |
| LoRA / PEFT | 0.6% median (30 datasets); 7.5% (load, Moirai) | About 1% of parameters | Independent, preprints |
| In-context fine-tuning | Monash scaled MAE 0.694 → 0.643 | One-off continued pretraining; no per-dataset training | Peer-reviewed |
| Retrieval augmentation | Average MSE 0.2008 → 0.1940 | Mixer training about 1 GPU-hour; 9.6 ms per query | Peer-reviewed |
| Instance-level fine-tuning | 6.41% MASE; 1.25% on GIFT-Eval | About 6.8 s per configuration | Preprint |
| Routing / ensembling | LB MASE 0.6978 → 0.6765 | 9.9 ms routing per series, plus running pool models | Preprint |
| Prune then fine-tune | 1.0–4.4% lower MSE than fine-tuning | Up to 7.4× CPU speedup | Peer-reviewed |
| Distillation | Student comparable to teacher | Up to 1/150 parameters, 6000× faster (authors) | Unverified venue |

#### Fine-tuning and parameter-efficient adaptation
- For Chronos-2, full fine-tuning did worse than LoRA in every dataset-size group. For the small TTM model, full fine-tuning was generally best (full text) — [arXiv 2607.23146](https://arxiv.org/html/2607.23146v1)
- On building energy data, LoRA matched or beat full fine-tuning and cut training time about 2.3× (snippet) — [arXiv 2506.00630](https://arxiv.org/abs/2506.00630)
- TRACE keeps only the most important LoRA modules; the survey reports it cuts forecasting-head parameters by more than 70% (full text of survey) — [arXiv 2503.16991](https://arxiv.org/abs/2503.16991), [survey](https://arxiv.org/html/2607.20002v4)
- Other PEFT directions named by the survey: multi-scale (MSFT), covariate adapters (ChronosX, UniCA, CoRA), test-time and online (ELF, TAFAS) (full text) — [arXiv 2607.20002v4](https://arxiv.org/html/2607.20002v4)

#### In-context learning
- **In-context fine-tuning (TimesFM-ICF, ICML 2025)**: continue pretraining TimesFM (about 200M parameters) so it can read up to 50 related example series at inference (full text of arXiv v1) — [arXiv 2410.24087](https://arxiv.org/html/2410.24087), [PMLR](https://proceedings.mlr.press/v267/faw25b.html)
  - Monash, 18 datasets, geometric-mean scaled MAE: ICF 0.643, per-dataset full fine-tune 0.663, linear probe 0.676, base 0.694.
  - Inference over all Monash sets about 4.1 minutes, vs about 207 minutes per-dataset full fine-tuning (TPUv5e).
  - Not uniform: worse than the base model on some datasets. Needs related series. Only one base model.
- Peer-review note: an ICLR 2025 submission of this paper was withdrawn; it was later published at ICML 2025 — [OpenReview](https://api2.openreview.net/notes/search?term=In-Context%20Fine-Tuning%20for%20Time-Series%20Foundation%20Models&limit=5), [PMLR](https://proceedings.mlr.press/v267/faw25b.html)

#### Retrieval and context augmentation
- **TS-RAG (NeurIPS 2025)**: frozen Chronos-Bolt and retrieval encoder, only a projector and mixer trained; knowledge base from part of Chronos pretraining data. Zero-shot on ETTh1/h2/m1/m2, Weather, Electricity, Exchange; context 512, horizon 64 (full text, partial) — [arXiv 2503.07649](https://arxiv.org/html/2503.07649)
  - Average MSE/MAE: TS-RAG 0.1940/0.2492 vs Chronos-Bolt 0.2008/0.2525 (about 3.4% MSE, 1.3% MAE, which is small). Best case 6.84% MSE (Exchange).
  - Inference about 9.62 ms per query on ETTh (9.2 ms is retrieval). Authors report RAF as over 360× slower.
- **R2R** retrieves instance-level knowledge for classification and reports consistent gains across 158 datasets (abstract; authors say NeurIPS 2026) — [arXiv 2610.26114](https://arxiv.org/abs/2610.26114)
- The survey lists handling harmful or irrelevant retrieved context as an open problem (full text) — [arXiv 2607.20002v4](https://arxiv.org/html/2607.20002v4)

#### Ensembling and model selection
- **TimeRouter**: XGBoost router over frozen Chronos-2, FlowState, PatchTST-FM, Sundial, with a weighted-ensemble fallback. Trained on the GIFT-Eval training split (full text) — [arXiv 2606.11625](https://arxiv.org/html/2606.11625)
  - GIFT-Eval LB MASE: router 0.6765, best single model (Chronos-2) 0.6978, about 3% better. LLM-based TSOrchestra 0.6768.
  - Router training about 110 s CPU; 9.9 ms routing per series, excluding forecasting time. No median-ensemble baseline reported. Leans heavily on Chronos-2.
- **TimeCopilot**: plain median of Moirai, Sundial and Toto; authors report best CRPS and second-best MASE among non-leaking GIFT-Eval models at that time (September 2025), for about $24 of GPU inference. Numeric scores were only in a figure (full text) — [arXiv 2509.00616](https://arxiv.org/html/2509.00616v2)
- Toto 2.0 ensembles per-window weights over ten foundation models (snippet) — [arXiv 2605.20119](https://arxiv.org/abs/2605.20119)

#### Compression
- **Prune-then-finetune (NeurIPS 2025)**: 7 TSFMs, 6 datasets (ETT×4, Weather, Electricity), horizons 96–720 (full text, partial) — [arXiv 2505.23195](https://arxiv.org/html/2505.23195)
  - Beats plain fine-tuning in 83% of tasks; average MSE reduction per model 1.0% to 4.4% (largest single 22.8%).
  - Authors state up to 90% of parameters can be removed while improving accuracy.
  - CPU speedup (Weather, horizon 720): 7.4× Moirai-Large, 6.5× Chronos-Bolt-Base, about 1.0–1.1× for Time-MoE, Timer-XL, TTM. No error bars.
- **DistilTS**: distills TSFMs into DLinear or iTransformer students; ETT and Weather, horizons 96 and 192 only. Total average MSE/MAE: DLinear student 0.278/0.332; Chronos row 0.302/0.318 (so MAE is mixed). "Up to 1/150" parameters and "up to 6000×" faster are best-case author claims; the data split is not stated (full text) — [arXiv 2601.12785](https://arxiv.org/html/2601.12785)
- The survey notes compression work uses mismatched efficiency metrics, so methods cannot be compared on one budget (full text) — [arXiv 2607.20002v4](https://arxiv.org/html/2607.20002v4)

### Inferences
- With many datasets and no training budget: try a median ensemble or a cheap router first.
- With related series available at inference: in-context models avoid per-dataset training.
- With ample target data and a clear domain shift: LoRA on a validation split, compared against zero-shot.
- Compression results on long-horizon ETT/Weather are for narrow domain specialization. They do not show that a pruned or distilled model keeps broad zero-shot ability.
- Several headline results come from the same few small benchmarks (ETT, Weather), where 1–5% differences are within what hyperparameter choices can move.

### Gaps
- No head-to-head comparison of all six families on one benchmark was found.
- The ICF paper's ETT table as returned by the fetch tool (0.207 vs 0.348) conflicts with its ablation values (0.411 → 0.345). Those ETT numbers are omitted; check the PDF before quoting any ETT result.
- No distillation or pruning evaluation on GIFT-Eval or fev-bench was found.
- RAF (Tire et al.) was not read directly.
- Per-series latency and memory are mostly unreported.

## What is new since April 2026?

### Takeaway
Work after the survey's April 2026 cutoff moves toward testing whether adaptation is worth it, adapting per instance or on frozen backbones, cheap routing, and post-training for goals other than average error (decisions, covariate and causal response, classification). Most of it is unreviewed preprints.

### Cited Findings

#### Whether and when to adapt
- Break-even analysis (July 2026): LoRA median gain 0.6% (full text) — [arXiv 2607.04919](https://arxiv.org/html/2607.04919)
- Chronos-2 vs TTM-R3 fine-tuning study (July 2026) (full text) — [arXiv 2607.23146](https://arxiv.org/html/2607.23146v1)
- "When Does Retrieval Help Time-Series Forecasting?" (September 2026) (title only, findings not read) — [arXiv 2609.20193](https://arxiv.org/abs/2609.20193)
- TSRBench, benchmarking time series retrieval (KDD 2026 lead) (title) — [DOI](https://doi.org/10.1145/3770855.3817598)

#### Finer-grained and frozen-backbone adaptation
- **SWIFT** (November 2026): LoRA fine-tuned per forecast window on the series' own history plus self-retrieved windows, blended with zero-shot. Average 6.41% MASE and 4.83% WQL over zero-shot (24 backbone-dataset pairs), but only 2.14% MASE on fev-bench and 1.25% on GIFT-Eval (Chronos-2). Needs history of at least 2048 points; single seed; per-sample latency not reported (full text) — [arXiv 2611.17915](https://arxiv.org/html/2611.17915)
- **AdaCast** generates input-specific low-rank updates for a frozen TSFM (abstract, no numbers) — [arXiv 2610.12240](https://arxiv.org/abs/2610.12240)
- **MORA**, a residual adapter on frozen forecasters using coarse future signals: 7.2% (long-term) and 28.1% (short-term) average MSE reduction. It uses extra future information, so it is not comparable to history-only methods (abstract) — [arXiv 2611.15413](https://arxiv.org/abs/2611.15413)
- Writing a learned context vector into frozen TiRex's initial state lowers mean GIFT-Eval MASE by only 0.175% (abstract; authors say NeurIPS 2026 workshop) — [arXiv 2611.14357](https://arxiv.org/abs/2611.14357)
- An adaptive rollout-schedule selector on frozen Chronos-2 improves MASE on fev-bench, recovering about 6–8% of the oracle gain (abstract) — [arXiv 2610.34409](https://arxiv.org/abs/2610.34409)

#### Retrieval and memory
- Many new variants, titles only: ROAR (zero-shot refinement) [2605.24911](https://arxiv.org/abs/2605.24911), Align-RAG [2608.05571](https://arxiv.org/abs/2608.05571), ECHO [2610.16433](https://arxiv.org/abs/2610.16433), "Retrieval Is Not Enough" [2610.07834](https://arxiv.org/abs/2610.07834), MEMTS (retrieval-free memory, KDD 2026 lead) [2602.13783](https://arxiv.org/abs/2602.13783) (first posted before April) — list from [Semantic Scholar citations of TS-RAG](https://api.semanticscholar.org/graph/v1/paper/arXiv:2503.07649/citations?fields=title,year,venue,externalIds,citationCount&limit=100)

#### Selection
- TimeRouter (June 2026), see above (full text) — [arXiv 2606.11625](https://arxiv.org/html/2606.11625)
- TimeRSI, an agentic deployment loop, reports beating all submissions on six metrics across 198 TIME and fev-bench tasks (abstract; author claim) — [arXiv 2610.19725](https://arxiv.org/abs/2610.19725)

#### New objectives
- Decision-cost reinforcement learning (DARL, December 2026) (abstract) — [arXiv 2612.03928](https://arxiv.org/abs/2612.03928)
- Interventional post-training cuts a covariate confounding gap by up to 83% (abstract) — [arXiv 2610.31869](https://arxiv.org/abs/2610.31869)
- R2R classification post-training (abstract; authors say NeurIPS 2026) — [arXiv 2610.26114](https://arxiv.org/abs/2610.26114)
- Anlu, in-context anomaly detection: mean VUS-PR 0.542 → 0.607 on 350 TSB-AD-U sequences (abstract) — [arXiv 2610.06180](https://arxiv.org/abs/2610.06180)
- Continual adaptation across recurring domains (PACT): macro-F1 above 0.95 on a bearing-fault stream with 5% labels (abstract) — [arXiv 2611.24075](https://arxiv.org/abs/2611.24075)

### Inferences
- New gains on broad benchmarks are mostly 0.2–3%. Larger numbers come from narrow settings or extra information.
- Retrieval is the most crowded subarea by paper count in this search, but crowding is not evidence of effect.
- A review should frame "does adaptation pay off, and how would a user know in advance" as the open question for late 2026.

### Gaps
- No search found new (post-April 2026) distillation or pruning work for forecasting TSFMs that was read in detail. One synthetic-data distillation paper addresses pretraining cost, not model compression ([arXiv 2609.09586](https://arxiv.org/abs/2609.09586), snippet).
- The arXiv listing read covered only the 40 newest matches (about early October to early December 2026). April to September 2026 coverage relies on web search and two citation lists, so it is patchy.
- Citation chasing was limited to citing papers of two works (ICF and TS-RAG, one page each, no next offset shown). Reference lists and the other central papers were not chased.
- NeurIPS 2026 and ICML 2026 acceptance records were not checked for the new papers.
