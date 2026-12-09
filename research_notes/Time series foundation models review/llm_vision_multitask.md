# LLM-based, vision-based, tabular-based and multi-task foundation models for time series (as of 2026-12-07)

Depth labels: (full text) means the arXiv HTML body was read through a summarizing fetch tool, usually only the first 100,000 characters. (abstract) means abstract or record page only. (snippet) means a search-result summary only, so verify before quoting. Peer-review labels are in `llm_vision_multitask_papers.md`.

## Which approaches exist and how do they differ from time-series-native forecasting models?

### Takeaway
There are four routes besides native forecasters: reuse a language model (as a digit-string predictor, a frozen or tuned backbone, or a reasoning model), reuse a vision model (series rendered as an image), reuse a tabular foundation model (time steps as table rows), and train one time-series model for many tasks. The first three borrow pretraining from another modality. The fourth is native pretraining with a broader task target.

### Cited Findings

#### Central papers (proposed set)

| Route | Paper | Status |
|---|---|---|
| LLM, prompting | Gruver et al., LLMTime | NeurIPS 2023 |
| LLM, backbone | Zhou et al., One Fits All (GPT4TS / OneFitsAll) | NeurIPS 2023 |
| LLM, reprogramming | Time-LLM | ICLR 2024 |
| LLM, critique | Tan et al., Are Language Models Actually Useful | NeurIPS 2024 spotlight |
| Vision | VisionTS | ICML 2025 |
| Tabular | TabPFN-TS | TMLR |
| Multi-task | MOMENT | ICML 2024 |
| Multi-task | UniTS | NeurIPS 2024 |
| Multi-task, tiny | TSPulse | ICLR 2026 |
| Non-forecasting critique | Zhu et al., When Foundation Models are One-Liners | ICLR 2026 |

Venue records: [LLMTime](https://openreview.net/forum?id=md68e8iZK1), [One Fits All](https://openreview.net/forum?id=gMS6FVZvmF), [Time-LLM](https://openreview.net/forum?id=Unb5CVPtae), [Tan](https://openreview.net/forum?id=DV15UbHCY1), [VisionTS](https://openreview.net/forum?id=5DSj3MfWrB), [TabPFN-TS](https://openreview.net/forum?id=KIkQj8VOUY), [MOMENT](https://openreview.net/forum?id=FVvf69a5rx), [UniTS](https://openreview.net/forum?id=nBOdYBptWW), [TSPulse](https://openreview.net/forum?id=Kw2mvnzCoc), [One-Liners](https://openreview.net/forum?id=H27kvyG4qf)

#### LLM reuse
- **Digit-string prompting (LLMTime):** series are encoded as strings of digits so forecasting becomes next-token prediction with GPT-3 or LLaMA-2, with no training. Authors report results comparable to or better than purpose-built trained models. GPT-4 did worse than GPT-3, which they attribute to number tokenization and poor calibration (abstract) — [arXiv 2310.07820](https://arxiv.org/abs/2310.07820)
- **LLM as backbone:** OneFitsAll uses GPT-2, Time-LLM uses LLaMA, CALF uses GPT-2, each with time-series input and output layers (as described by Tan et al., full text) — [arXiv 2406.16964](https://arxiv.org/html/2406.16964)
- **Time-series language models for reasoning:** OpenTSLM feeds series natively into pretrained LLMs and reports F1 69.88% on sleep staging and 67.64% on human activity recognition (HAR) (snippet) — [ICML 2026 poster](https://icml.cc/virtual/2026/poster/65261), [arXiv 2510.02410](https://arxiv.org/pdf/2510.02410)
- **Late-2026 coupling of an LLM with a time-series foundation model:** TimeOmni-o1 (snippet, preprint) — [arXiv 2611.12902](https://arxiv.org/html/2611.12902). A follow-up, OpenTSLM TeeMoE, claims one model for forecasting, context-conditioned prediction and reasoning (snippet, preprint) — [arXiv 2609.40265](https://arxiv.org/html/2609.40265v1)

#### Vision reuse
- **VisionTS:** a series is cut by its period into a 2D matrix, rendered as a grayscale image, and an ImageNet-pretrained masked autoencoder (MAE) reconstructs the masked "future" patches. No time-series training is needed for zero-shot use. Context length is tuned on validation sets (full text) — [arXiv 2408.17253](https://arxiv.org/html/2408.17253)
  - Long-term forecasting, zero/few-shot: best in 7 of 14 cases. Average MSE 0.309, about 6% below Moirai Small and Large and on par with Moirai Base
  - Periodicity matters: average MSE on ETT 0.559 with period 1 vs 0.344 with the frequency-based period
  - Limits: channel-independent, no probabilistic output, larger MAE variants do not help
  - GIFT-Eval first place on normalized MASE was only at the authors' leaderboard cutoff
- **VisionTS++:** continually pretrains the MAE on time series, adds multivariate colorization and quantile outputs, and claims 6% to 44% MSE reduction on long-term benchmarks vs other foundation models (snippet) — [arXiv 2508.04379](https://arxiv.org/html/2508.04379v2). Withdrawn from ICLR 2026 — [OpenReview](https://openreview.net/forum?id=sl7s5KRnyh)

#### Tabular reuse
- **TabPFN-TS:** each time step is a row with a running index, calendar features and top-5 FFT periodicities, plus known-future covariates. TabPFN-v2 (11M parameters) regresses the future rows. No lag features and no time-series pretraining (full text) — [arXiv 2501.02945v5](https://arxiv.org/html/2501.02945)
  - GIFT-Eval (97 univariate tasks, MASE and WQL): close behind TiRex, Toto-1.0 and Moirai-2, level with TimesFM-2.0 and Chronos-Bolt. Exact aggregates are only in figures, not read
  - fev-bench covariate tasks (28 of 30 eligible, 2 exceeded the 6-hour limit): best overall, ahead of TiRex, Chronos-Bolt, Toto-1.0, Moirai-2.0, Sundial
  - Costs: about 30 times the inference time of Chronos-Bolt-Base and TimesFM-2.0. Cannot extrapolate trends beyond the range of observed targets
- **Newer versions:** TabPFN-3 (May 2026) with a TabPFN-TS-3 pipeline is reported by a third-party electricity-price study (snippet) — [arXiv 2609.00089](https://arxiv.org/pdf/2609.00089). A TabPFN-3.5 technical report exists (title only) — [arXiv 2609.17895](https://arxiv.org/pdf/2609.17895)
- **Tabular models for classification:** random-convolution features fed to TabPFN (RocketPFN, MASHT). Results under the maturity question — [RocketPFN](https://arxiv.org/abs/2606.21786), [MASHT](https://arxiv.org/html/2607.19234)

#### Multi-task time-series models
- **MOMENT:** T5-style encoder pretrained by masked reconstruction on a mix of forecasting, classification and anomaly data (Time Series Pile, training splits only). Input fixed at 512 points (64 patches of 8), channel-independent. Sizes about 40M, 125M, 385M parameters. Tasks: forecasting, classification, anomaly detection, imputation, by zero-shot, linear probe or SVM on embeddings (full text) — [arXiv 2402.03885](https://arxiv.org/html/2402.03885)
- **UniTS:** one network with sample, prompt and task tokens. Generative tokens serve forecasting, imputation and anomaly detection, class tokens serve classification. Attention runs over both time and variables. Used as supervised multi-task, prompt-tuned or fully fine-tuned. Main focus is few-shot, not zero-shot (full text) — [arXiv 2403.00131](https://arxiv.org/html/2403.00131)
- **TSPulse:** about 1M parameters with disentangled representations, for anomaly detection, classification, imputation and similarity search (abstract) — [arXiv 2505.13033](https://arxiv.org/abs/2505.13033)
- **iAmTime (2026):** infers the task from in-context examples. Covers forecasting, imputation, reconstruction, classification, anomaly detection, source de-mixing (abstract, preprint) — [arXiv 2603.22586](https://arxiv.org/abs/2603.22586)
- **TS-ICL (June 2026):** another in-context time-series foundation model (title only, not read) — [arXiv 2606.05878](https://arxiv.org/pdf/2606.05878)

### Inferences
- The practical difference from native forecasters is where the prior comes from. LLM, vision and tabular routes need a transformation (digits, image, feature table) that carries much of the inductive bias. VisionTS's period sensitivity and TabPFN-TS's hand-built seasonal features show this.
- Tabular reuse has the clearest niche: known-future covariates. Its costs are inference time and trend extrapolation.
- Multi-task models trade forecasting strength for breadth. MOMENT trails PatchTST on forecasting by its own account.
- The direction in 2026 appears to be in-context task specification (iAmTime, TS-ICL, tabular-model pipelines) and LLM plus time-series-model coupling, not LLM-only backbones. This rests on titles, abstracts and snippets.

### Gaps
- One Fits All and Time-LLM were not read directly. Only their venue records and third-party descriptions were used.
- Vision models other than the VisionTS line (for example line-plot input to vision-language models) were not researched. A survey exists: "Harnessing Vision Models for Time Series Analysis" ([arXiv 2502.08869](https://arxiv.org/abs/2502.08869), title only).
- No independent replication of VisionTS or VisionTS++ results was found or searched for in depth.

## What is the evidence for and against LLM reuse?

### Takeaway
The strongest controlled evidence (NeurIPS 2024) says removing or replacing the LLM does not hurt, and usually helps, on standard forecasting benchmarks. A 2026 preprint disputes this at larger scale and under distribution shift, while another controlled study again finds the LLM backbone limited. For forecasting the case for LLM reuse is weak or conditional. Text-and-series reasoning is a separate, newer and still unsettled case.

### Cited Findings

#### Against
- **Tan et al.** ablate OneFitsAll, Time-LLM and CALF by removing the LLM, or replacing it with one random attention layer or transformer block. 13 datasets, forecasting only (full text) — [arXiv 2406.16964](https://arxiv.org/html/2406.16964)
  - Ablations beat Time-LLM in 26/26 dataset-metric cases, CALF in 22/26, OneFitsAll in 19/26
  - Time-LLM: 6642M parameters and 3003 minutes to train on Weather, vs 0.245M and 2.17 minutes on average for ablations. Inference 28.2 times slower (OneFitsAll 2.3 times, CALF 1.2 times)
  - Random initialization plus finetuning was best in 8 of 16 comparisons, pretrained plus finetuned in 3
  - LLM methods were no more sensitive to input shuffling than their ablations
  - Few-shot (10% data): LLaMA case tied 8 to 8. The fetch tool noted the GPT-2 count in the text does not clearly match its table
  - Limits stated: selected datasets, uniformly sampled series, no other tasks
- **MOMENT** reports that randomly initialized models can outperform models initialized from language-model weights, and that frozen MOMENT models image, text and binary sequences about as well as GPT-2 and Flan-T5 of similar scale (full text) — [arXiv 2402.03885](https://arxiv.org/html/2402.03885)
- **Controlled tokenizer study:** with identical architectures and different pretraining, the LLM backbone is limited in zero- and few-shot forecasting and does not consistently beat models trained on large time-series data (abstract) — [arXiv 2504.08818](https://arxiv.org/abs/2504.08818)
- **Zero-shot reasoning:** Merrill et al. find strong LLMs only slightly above random on identifying and answering questions about series, up to 30 percentage points below humans, with modest forecasting gains from text context (abstract; 2024 models) — [arXiv 2404.11757](https://arxiv.org/abs/2404.11757)

#### For
- **LLMTime:** zero-shot extrapolation comparable to or better than trained purpose-built models, plus handling of missing data and text side information (abstract) — [arXiv 2310.07820](https://arxiv.org/abs/2310.07820)
- **Qiu et al. 2026** argue earlier negative results come from limited settings. GPT-2 backbone, about 8 billion observations claimed, 10 in-domain and 7 out-of-domain datasets (counts were garbled in extraction), horizons 96 to 720, MSE and MAE (full text; preprint) — [arXiv 2602.14744](https://arxiv.org/html/2602.14744)
  - With "pre-align" tokenization, pretrained LLM weights beat random initialization on all 10 in-domain and all 7 out-of-domain datasets
  - With "post-align", pretrained won on 7/10 and 5/7
  - Largest gains under strong distribution shift. Small effects on weak-shift and low-data settings
  - Models generally beat Chronos, UniTS and Moirai zero-shot out of domain (as reported by the authors)
  - Counter-signals in the same paper: a random LLM often beats no LLM (architecture explains part of the gain), and a stronger backbone (Qwen-3) does not consistently help
  - No compute cost or contamination discussion found in the part read
- **Native input for reasoning:** OpenTSLM reports outperforming baselines on medical time-series question tasks (snippet) — [ICML 2026 poster](https://icml.cc/virtual/2026/poster/65261)

### Inferences
- Tan et al. and Qiu et al. are not directly comparable: different training regimes (per-dataset vs cross-dataset), datasets and architectures. They conflict in conclusion, not on matched numbers.
- A fair summary: "pretrained text knowledge helps forecasting" is unproven under standard per-dataset protocols, and has preliminary, non-peer-reviewed support under cross-domain training.
- MOMENT's comparison also suggests generic sequence-modeling ability, not language knowledge, may explain much of LLM transfer.
- LLMTime's 2023 positive result predates today's native forecasters, so its baselines are weak by current standards. This is judgment, not tested here.

### Gaps
- No peer-reviewed rebuttal of Tan et al. was found.
- Data contamination of LLM pretraining with forecasting benchmarks was not researched.
- Only a few Tan et al. citing papers were screened by title. Papers such as "Can LLMs Understand Time Series Anomalies?" ([arXiv 2410.05440](https://arxiv.org/abs/2410.05440)) were not read.
- Qiu et al.'s last third (49,540 characters) was not read.

## How mature are non-forecasting tasks?

### Takeaway
Immature compared with forecasting. Multi-task papers report wins against deep-learning baselines, but task-specific checks show general foundation models do not beat one-line baselines in anomaly detection, and trail random-convolution methods in classification. Imputation has positive claims but no independent TSFM benchmark was found.

### Cited Findings

#### Self-reported results of multi-task models (not comparable with each other)
- **MOMENT** (full text) — [arXiv 2402.03885](https://arxiv.org/html/2402.03885)

| Task | Data and metric | MOMENT | Comparison |
|---|---|---|---|
| Classification | 91 UCR datasets (length < 512), accuracy, SVM on embeddings | mean 0.794, median 0.815 | below TS2Vec 0.851, T-Loss 0.833, ResNet 0.825, FCN 0.809 |
| Anomaly detection | UCR Anomaly Archive, adjusted best F1 and VUS-ROC | F1 0.628, VUS-ROC 0.684 (linear probe) | beats TimesNet, GPT4TS, Anomaly Transformer on F1. kNN best VUS-ROC 0.706 |
| Imputation | ETT, Electricity, Weather, MSE | lowest on all ETT (ETTh1 0.139) | TimesNet 0.175. Zero-shot loses to linear interpolation |
| Forecasting | long-horizon MSE (Weather, h=96) | 0.154 | PatchTST 0.149 |

  - The paper gives 44 series in the text and 248 in a table caption for anomaly detection
- **UniTS** (full text) — [arXiv 2403.00131](https://arxiv.org/html/2403.00131)
  - Single-task: classification accuracy 75.0 vs TimesNet 73.6 (10 datasets). Anomaly F1 89.21 vs 85.26 (5 datasets). Imputation best on all 16 settings reported
  - Multi-task: forecasting MSE 0.439 vs iTransformer 0.466 (20 tasks). Classification 81.6% vs TimesNet 80.9% (18 tasks), where GPT4TS is slightly higher at 82.0% with 164.5M vs 3.4M parameters
- **TSPulse** claims up to +20% on TSB-AD anomaly detection, +25% similarity search, +50% imputation, +5% to +16% multivariate classification, over more than 75 datasets (abstract) — [arXiv 2505.13033](https://arxiv.org/abs/2505.13033)

#### Anomaly detection
- **Zhu et al. (ICLR 2026):** MOMENT, Chronos, TimesFM, Time-MoE and TSPulse, across sizes and context lengths, do no meaningfully better than moving-window variance or squared difference. Authors argue anomalies are not reliably harder to reconstruct or forecast (abstract) — [ICLR poster page](https://iclr.cc/virtual/2026/poster/10010437). This conflicts with TSPulse's claimed gain ([arXiv 2505.13033](https://arxiv.org/abs/2505.13033))
- **Proposed fixes:** Normality Constraint Learning adapts frozen foundation models using a few normal patches (abstract, preprint, Oct 2026) — [arXiv 2610.06453](https://arxiv.org/abs/2610.06453). TimeRCD is an anomaly-specific foundation model trained on synthetic data, claiming wins in most zero-shot settings (abstract) — [arXiv 2509.21190](https://arxiv.org/abs/2509.21190), [PMLR v306](https://proceedings.mlr.press/v306/lan26b.html)
- A comparative study of adaptation strategies reports foundation models outperforming traditional baselines even without task training (snippet) — [arXiv 2601.00446](https://arxiv.org/pdf/2601.00446)

#### Classification
- **RocketPFN** (Rocket features plus TabPFN v2.5): mean accuracy 0.900 on 92 UCR datasets over 30 resamples, equal to HIVE-COTE 2 (HC2) 0.900, Wilcoxon p=0.50. No significant gap to HC2 on 20 UEA datasets. Significantly better than MOMENT, Mantis and MantisV2 embeddings under the same downstream classifier (p<0.001), even where those encoders' pretraining included UCR training samples (abstract, June 2026) — [arXiv 2606.21786](https://arxiv.org/abs/2606.21786)
- **MASHT** (MultiRocket and Hydra features plus TabPFN-3): 112 univariate datasets, 30 resamples: 0.892 vs HC2 0.891 (not significant) vs MR-Hydra 0.884 (significant). 71 multivariate datasets: HC2 0.805, MR-Hydra 0.797, MASHT 0.795, no significant differences. It does not compare with time-series foundation models (full text, preprint) — [arXiv 2607.19234](https://arxiv.org/html/2607.19234)
- **FERRETS** (Nov 2026), a symbolic method, reports being significantly more accurate than five frozen foundation models on UCR (snippet) — [arXiv 2611.33249](https://arxiv.org/html/2611.33249)
- **MantisV2** (classification-focused encoder, synthetic pretraining in the Mantis+ variant) claims state-of-the-art zero-shot results among time-series foundation models on UCR, UEA, HAR and EEG (abstract) — [arXiv 2602.17868](https://arxiv.org/abs/2602.17868)

#### Representation and imputation
- MOMENT's embedding principal components reflect trend, amplitude, frequency and phase, but not vertical shift, because of normalization (full text) — [arXiv 2402.03885](https://arxiv.org/html/2402.03885)

### Inferences
- The frozen-embedding result is consistent across MOMENT's own table (below TS2Vec), RocketPFN and FERRETS: generic pretrained encoders are not yet state of the art for classification.
- Tabular foundation models help classification as a classifier head on good hand-designed features. The pretrained part is the classifier, not the time-series representation.
- UCR numbers here are not comparable: MOMENT uses 91 datasets, RocketPFN 92 with 30 resamples, MASHT 112 with 30 resamples.
- Older anomaly F1 numbers (UniTS "F1", MOMENT "adjusted best F1") should be treated with caution. UniTS's exact F1 protocol was not checked, and adjusted F1 is a different measure from VUS-ROC.
- Representation quality is mostly evaluated indirectly through classification.

### Gaps
- No independent benchmark of foundation models for imputation was found.
- No unified, independent benchmark covering classification, anomaly detection, imputation and representation for foundation models was found. The Time-Series-Library survey covers four tasks for deep models in general ([arXiv 2407.13278](https://arxiv.org/pdf/2407.13278), snippet).
- The One-Liners full text could not be read (OpenReview bot check, no arXiv copy found by title search), so no numbers or datasets are available.
- TSPulse body not read, so its baselines and protocol are unknown.
- References of central papers were not chased. Citation chasing covered MOMENT (first 500 citing papers) and Tan et al. (387). UniTS failed with HTTP 429.
