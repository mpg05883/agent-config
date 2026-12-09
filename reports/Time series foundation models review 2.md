# Literature review: time series foundation models

**Date:** 2026-12-08 · **Papers included:** 25 (13 peer-reviewed, 0 workshop, 1 preprint, 11 unverified)

> † Preprint, workshop paper or unchecked status: no confirmed full peer review. Read these results with caution.

## Summary

Pretrained forecasters are now strong zero-shot defaults, but the evidence does not support treating any one of them as an automatic or permanent winner.

| Finding | Confidence |
|---|---|
| Zero-shot forecasters often beat statistical and task-specific baselines on broad benchmarks | **Moderate.** Benchmark overlap, author interests and domain familiarity qualify it |
| Newer designs lean toward patches or direct quantile outputs and add multivariate and covariate inputs | **Moderate to high** for the models read here |
| Fine-tuning with a fixed recipe often gains little and sometimes hurts | **Low to moderate.** The two broad tests are not confirmed peer-reviewed |
| Pretraining data overlaps test data widely | **Moderate.** How much this inflates scores is unresolved |
| Classification, anomaly detection and imputation are far less settled than forecasting | **Moderate** |

No current leaderboard was opened, so this review names no state-of-the-art model.

## Existing surveys

| Survey | Status | Covers work up to | Organizes well | Misses |
|---|---|---|---|---|
| Post-training survey ([xie2026survey](https://arxiv.org/abs/2607.20002)) | Peer-reviewed (TMLR) | April 2026 | Adaptation, by where it intervenes | The base models themselves |
| Tutorial and survey ([liang2024foundation](https://arxiv.org/abs/2403.14735))† | Unverified (KDD 2024 per authors) | No stated cutoff; version of June 2024 | Data type, architecture, pretraining, adaptation, modality | 2025–2026 models and benchmarks; quantitative comparison |
| Forecasting models and fine-tuning ([laglil2026foundation](https://arxiv.org/abs/2607.23146))† | Unverified | Model selection frozen 9 April 2026 | Forecasters by architecture, corpus and loss | Non-forecasting tasks; experiments cover only two models |

No peer-reviewed survey of the whole time-series field covering late 2026 was found. Other surveys appeared in search listings but were not read; the [search log](Time%20series%20foundation%20models%20review%202%20search%20log.md) lists them. Start with Liang for vocabulary and Xie for adaptation, then use primary papers for anything released after April 2026.

## Themes

### Model families

A useful first cut is what the model was originally trained on. The table is this review's synthesis.

| Family | How a series enters | Examples | Appeal | Cost |
|---|---|---|---|---|
| Native forecaster | Value tokens or patches | Chronos, TimesFM, TiRex, Toto | Built for forecasting | Mainly one task |
| Native multi-task encoder | Patches, trained to reconstruct | MOMENT | One backbone, several tasks | Often behind specialists |
| Language-model reuse | Patches mapped into a language model | Time-LLM and similar | Possible route to text plus series | Compute; weak forecasting evidence |
| Vision reuse | Series drawn as an image | VisionTS | No time series training | Needs a period choice |
| Tabular reuse | One feature row per time step | TabPFN-TS | Handles known covariates | Slow |

**Native forecasters.** The original Chronos turned scaled values into a fixed vocabulary and trained T5 models of 20M to 710M parameters. Per its abstract, it won clearly on datasets inside its training corpus and was comparable, occasionally superior, to baselines trained on the unseen ones ([ansari2024chronos](https://arxiv.org/abs/2403.07815))†. TimesFM introduced a patched decoder-only model whose zero-shot accuracy approached per-dataset supervised models (abstract) ([das2024decoder](https://arxiv.org/abs/2310.10688))†.

The 2025–2026 successors changed shape:

- **Chronos-2** drops value tokens for patches, alternates attention over time and across related series, and outputs 21 quantiles. All its multivariate and covariate training data is synthetic ([ansari2025chronos](https://arxiv.org/abs/2510.15821))†.
- **TiRex-2** uses a recurrent xLSTM backbone, adds cross-variate attention and covariates, and updates at constant cost per new patch, about 15.5 ms. It also manufactures multivariate training data by synthetically coupling series ([podest2026tirex](https://arxiv.org/abs/2607.01204)).
- **Toto 2.0** spans 4M to 2.5B parameters, trained only on internal observability metrics and synthetic data. It reports accuracy rising with size, but offers no formal ablations ([khwaja2026toto](https://arxiv.org/abs/2605.20119))†.
- **TimesFM 3.0** (August 2026) has no report in this review. Google's vendor page describes 330M parameters, native multivariate and covariate inputs, and nine quantiles ([Google Research blog](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)). Its repository restricts the weights to non-commercial, non-production use outside authorized Google Cloud services ([GitHub](https://github.com/google-research/timesfm)).

The shared direction is quantile output, multi-step decoding and a second mixing axis for variates. Quantiles describe uncertainty at each step separately, not whole future trajectories.

**Reused models.** VisionTS renders a series as a grayscale image and lets an ImageNet-trained autoencoder fill in the future. Zero-shot, on six datasets, its mean squared error (MSE) was 0.309 against 0.310 for the best Moirai size, a negligible margin. It is univariate, gives point forecasts only and is sensitive to the chosen period ([chen2025visionts](https://arxiv.org/abs/2408.17253)). TabPFN-TS feeds calendar and seasonal features to an 11M-parameter tabular model. It sat close behind leading native models on GIFT-Eval and was strongest on 28 covariate tasks, at about 30 times the inference time of Chronos-Bolt-Base ([hoo2026from](https://arxiv.org/abs/2501.02945)). Both show that competitive forecasting does not require time series pretraining in the settings tested.

**Language models.** The strongest control study here is negative. Across 13 datasets and two error metrics, removing the language model matched or beat Time-LLM in 26 of 26 cases, CALF in 22 and OneFitsAll in 19. Time-LLM used about 6,652M parameters against 0.55M for its ablation. The finding covers three methods and forecasting only; the authors leave text-involving tasks open ([tan2024are](https://arxiv.org/abs/2406.16964)).

### Adaptation

Xie et al. divide post-training into five places to intervene ([xie2026survey](https://arxiv.org/abs/2607.20002)):

1. **Parameters:** full fine-tuning, low-parameter methods, test-time updates.
2. **Context:** retrieval, memory, input transformation.
3. **Composition:** model selection, ensembles, agent pipelines.
4. **Output:** correction, calibration.
5. **Compression:** distillation, pruning.

The survey advises full fine-tuning for severe distribution shift with ample target data, and lighter methods for milder shift.

Two broad tests urge caution. On 30 univariate datasets, LoRA (training small added weight matrices) beat zero-shot on 16, with a median gain of only 0.6%. It was more than 5% better on 3 and more than 5% worse on 11. Full fine-tuning won on just 9 ([jerome2026when](https://arxiv.org/abs/2607.04919))†. On GIFT-Eval, LoRA on Chronos-2 gained about 2–3% on medium and large datasets and lost about 13% on small ones. Full fine-tuning lost at every size, by about 36% on small data ([laglil2026foundation](https://arxiv.org/abs/2607.23146))†. Both used one fixed recipe, so they show that untuned fine-tuning is unreliable, not that careful tuning cannot help.

Some alternatives avoid per-dataset training:

- **In-context fine-tuning** teaches TimesFM to read related series as examples. On the Monash datasets, scaled absolute error was 0.643, against 0.694 zero-shot and 0.663 with full per-dataset fine-tuning. It needed extra one-time pretraining and was much worse than full fine-tuning on some datasets ([das2025incontext](https://arxiv.org/abs/2410.24087)).
- **Retrieval** with a small trained mixing module on frozen Chronos-Bolt cut MSE by 3.54% and absolute error by 1.43% on seven common datasets ([ning2025ts](https://arxiv.org/abs/2503.07649)).

No head-to-head comparison across the five families was found. A sensible order is to try strong zero-shot models first, then keep any adaptation only if it wins on a time-ordered validation split.

### Benchmarks and evaluation

| Benchmark | Contents | Note |
|---|---|---|
| GIFT-Eval ([aksu2024gift](https://arxiv.org/abs/2410.10393))† | 23 datasets, about 144,000 series (abstract) | Chronos-2 pretrains on parts of its training portions ([ansari2025chronos](https://arxiv.org/abs/2510.15821))† |
| fev-bench ([shchur2026fev](https://arxiv.org/html/2509.26468)) | 100 tasks, 46 with covariates | Leakage is self-reported; authors overlap with Chronos-2's |
| TIME ([qiao2026its](https://arxiv.org/abs/2602.12147)) | 50 new datasets, 98 tasks | Built to reduce legacy data and leakage |
| TSB-AD ([liu2024elephant](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf)) | 1,070 anomaly detection series | Recommends the VUS-PR measure |

**Accuracy.** On fev-bench, Chronos-2, TiRex and TimesFM-2.5 lead, and pretrained models beat the best statistical and task-specific baselines ([shchur2026fev](https://arxiv.org/html/2509.26468)). On data published after every tested model's release, pretrained models won 5 of 7 groups, lost one to the classical Theta method, and tied a seasonal-naive baseline on exchange rates (abstract) ([moghadasi2026later](https://arxiv.org/abs/2609.10357))†.

**Leakage.** An audit of 22 models and 401 datasets found only about 6% of datasets never used in any model's pretraining or fine-tuning ([meyer2025rethinking](https://arxiv.org/html/2510.13654v3))†. It also warns of indirect leakage, where correlated series in training extend into the test period. The proposed remedy is test data dated after every compared model's latest pretraining timestamp.

**Calibration.** A forecaster is calibrated when, for example, its 80% interval contains the truth 80% of the time. Five foundation models were better calibrated than ARIMA and N-BEATS on six datasets ([adler2026beyond](https://arxiv.org/html/2510.16060)). A study of 14 models found that pooled scores hide error: calibration measured per forecast step was worse in 98% of model–dataset pairs, by about 40% on average. Time-ordered recalibration cut pooled error by 37% but per-step error by only 19% ([decker2026evaluating](https://arxiv.org/html/2611.03592)).

### Beyond forecasting

**Classification** shows the clearest shortfall. Frozen embeddings from two forecasters trailed the best non-pretrained baseline in 15 of 17 settings and tied in 2. Pretraining still beat random weights on 5 of 6 datasets, so the embeddings carry signal, just not enough ([jain2026big](https://arxiv.org/abs/2611.06988))†.

**Anomaly detection** is mixed. TSB-AD finds that statistical and simpler methods often beat advanced neural ones. It also calls foundation models promising: good on point anomalies, weak on anomalies spanning a sequence, and exposed to contamination risk ([liu2024elephant](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf)).

**Multi-task.** MOMENT serves four tasks from one encoder. Its fine-tuned head led imputation on the ETT datasets, but zero-shot it did not beat linear interpolation. Its anomaly lead on an "adjusted" F1 score reversed on another measure, where a nearest-neighbor method won. Its pretraining also included training splits of the task collections it was tested on ([goswami2024moment](https://arxiv.org/abs/2402.03885)).

## Agreements and disagreements

**Broad agreement.** Evaluation choices change conclusions. TIME's rankings move with the level of aggregation ([qiao2026its](https://arxiv.org/abs/2602.12147)), and pooled calibration scores flatter models ([decker2026evaluating](https://arxiv.org/html/2611.03592)). Overlap between pretraining and test data is a recognized risk ([meyer2025rethinking](https://arxiv.org/html/2510.13654v3))†.

**How much does contamination matter?**

- **Large:** a Moirai retraining experiment, reported by Meyer from the GIFT-Eval authors, tied 0.1% overlap to MAPE (percentage error) lower by about 8, 15 and 29 points at short, medium and long horizons ([meyer2025rethinking](https://arxiv.org/html/2510.13654v3))†.
- **Small:** on rain-gauge series verified to be in Chronos's training files, the gap attributable to membership stayed below 5.2% to 5.7% of token cross-entropy, depending on how gauges were resampled (abstract) ([yang2026how](https://arxiv.org/abs/2611.35071))†.

These differ in model, metric, data and design, so they do not directly contradict each other. The typical size of the effect is unknown.

**Why do pretrained models win?** The post-release study links gains to domain familiarity: the largest, 28% lower scaled error than the best classical method, was on Wikipedia pageviews, a major TimesFM pretraining domain (abstract) ([moghadasi2026later](https://arxiv.org/abs/2609.10357))†. Seeing similar data is different from memorizing specific series, so this can coexist with Yang's small membership effect.

**Do multivariate inputs help?** Chronos-2 reports only modest gains from cross-series information, with larger gains from covariates ([ansari2025chronos](https://arxiv.org/abs/2510.15821))†. Removing cross-variate attention from TiRex-2 cost 9.7 skill points on fev-bench ([podest2026tirex](https://arxiv.org/abs/2607.01204)). One switches a capability on at inference; the other deletes a trained module.

**Who leads?** It depends on benchmark, metric and date.

- On TIME's camera-ready (arXiv v4), Chronos-2 is narrowly ahead of TimesFM-2.5 on point error (0.662 against 0.669) and probabilistic error (0.556 against 0.567). The first version had TimesFM-2.5 ahead on point error ([qiao2026its](https://arxiv.org/abs/2602.12147)).
- On fev-bench, Chronos-2 stays slightly ahead of TiRex-2 in skill score (47.3 against 45.5) ([podest2026tirex](https://arxiv.org/abs/2607.01204)).
- On GIFT-Eval with matched training data, TiRex-2 beats Chronos-2: scaled error 0.678 against 0.698, lower is better ([podest2026tirex](https://arxiv.org/abs/2607.01204)).
- Toto 2.0 ([khwaja2026toto](https://arxiv.org/abs/2605.20119))† and TimesFM 3.0 ([vendor page](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)) each claimed a lead at release.

Top models are often close, so speed, size, license and covariate support deserve as much weight as rank.

## Gaps and open questions

- **No independent comparison of late-2026 models.** The newest results are largely self-reported, and none of the fine-tuning tests covers TimesFM 3.0, TiRex-2 or Toto 2.0.
- **Does scale drive accuracy?** Toto 2.0 says yes without formal ablations ([khwaja2026toto](https://arxiv.org/abs/2605.20119))†. The research notes also hold a contrary abstract-level report with no paper record, so it is not cited here. Treat this as open.
- **When is a pretrained model worth it?** A classifier on cheap data features predicted whether and when classical methods overtake zero-shot models worse than always guessing the majority outcome ([jerome2026when](https://arxiv.org/abs/2607.04919))†.
- **Very long horizons.** Even the 2.5B Toto 2.0 loses some structure at 8,192 steps on synthetic sine mixtures ([khwaja2026toto](https://arxiv.org/abs/2605.20119))†.
- **Language models with real text.** The control study does not test text-conditioned forecasting or reasoning ([tan2024are](https://arxiv.org/abs/2406.16964)). Counter-evidence for language-model reuse surfaced only as search snippets, so this review cannot weigh it fairly.
- **Other tasks.** No current neutral benchmark spanning all tasks was found. Clustering, generation, irregular series and reasoning were not assessed.

## Reading list

1. [liang2024foundation](https://arxiv.org/abs/2403.14735)† — the vocabulary and broad map, dated to mid-2024.
2. [ansari2025chronos](https://arxiv.org/abs/2510.15821)† — a detailed example of a modern forecaster and its limits.
3. [xie2026survey](https://arxiv.org/abs/2607.20002) — the adaptation landscape.
4. [meyer2025rethinking](https://arxiv.org/html/2510.13654v3)† — why leaderboard scores need caution.
5. [tan2024are](https://arxiv.org/abs/2406.16964) — a model for testing whether a borrowed component does anything.

## Paper table

| Citation key | Title | Year | Venue | Status | Depth |
|---|---|---|---|---|---|
| [adler2026beyond](https://arxiv.org/html/2510.16060) | Beyond Accuracy: Are Time Series Foundation Models Well-Calibrated? | 2026 | ICLR | Peer-reviewed | Full text (first 100k of 117k characters) |
| [aksu2024gift](https://arxiv.org/abs/2410.10393)† | GIFT-Eval: A Benchmark For General Time Series Forecasting Model Evaluation | 2024 | arXiv | Unverified | Abstract only |
| [ansari2024chronos](https://arxiv.org/abs/2403.07815)† | Chronos: Learning the Language of Time Series | 2024 | arXiv | Unverified | Abstract only |
| [ansari2025chronos](https://arxiv.org/abs/2510.15821)† | Chronos-2: From Univariate to Universal Forecasting | 2025 | arXiv | Unverified | Full text |
| [chen2025visionts](https://arxiv.org/abs/2408.17253) | VisionTS: Visual Masked Autoencoders Are Free-Lunch Zero-Shot Time Series Forecasters | 2025 | ICML | Peer-reviewed | Full text (first 100k of 122k) |
| [das2024decoder](https://arxiv.org/abs/2310.10688)† | A decoder-only foundation model for time-series forecasting | 2024 | ICML per authors | Unverified | Abstract only |
| [das2025incontext](https://arxiv.org/abs/2410.24087) | In-Context Fine-Tuning for Time-Series Foundation Models | 2025 | ICML | Peer-reviewed | Full text (arXiv v1) |
| [decker2026evaluating](https://arxiv.org/html/2611.03592) | Evaluating Uncertainty Calibration in Probabilistic Time Series Foundation Models | 2026 | NeurIPS E&D | Peer-reviewed | Full text (first 100k of 193k) |
| [goswami2024moment](https://arxiv.org/abs/2402.03885) | MOMENT: A Family of Open Time-series Foundation Models | 2024 | ICML | Peer-reviewed | Full text (first 100k of 143k) |
| [hoo2026from](https://arxiv.org/abs/2501.02945) | From Tables to Time: Extending TabPFN-v2 to Time Series Forecasting | 2026 | TMLR | Peer-reviewed | Full text (first 100k of 137k) |
| [jain2026big](https://arxiv.org/abs/2611.06988)† | Big Models, Small Gains: Frozen Forecasters as Classifiers on MONSTER | 2026 | arXiv | Unverified | Full text (partial: about 11k of 46k, plus conclusion) |
| [jerome2026when](https://arxiv.org/abs/2607.04919)† | When Do Foundation Models Pay Off? A Break-Even Analysis of Pretrained Time Series Forecasters | 2026 | arXiv | Unverified | Full text |
| [khwaja2026toto](https://arxiv.org/abs/2605.20119)† | Toto 2.0: Time Series Forecasting Enters the Scaling Era | 2026 | arXiv | Unverified | Full text |
| [laglil2026foundation](https://arxiv.org/abs/2607.23146)† | Foundation Models and Fine-Tuning: Toward a New Generation of Models for Time Series Forecasting | 2026 | arXiv | Unverified | Full text (first 100k of 118k) |
| [liang2024foundation](https://arxiv.org/abs/2403.14735)† | Foundation Models for Time Series Analysis: A Tutorial and Survey | 2024 | KDD per authors | Unverified | Full text (all but last 2.5k) |
| [liu2024elephant](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf) | The Elephant in the Room: Towards A Reliable Time-Series Anomaly Detection Benchmark | 2024 | NeurIPS D&B | Peer-reviewed | Full text (excerpts) |
| [meyer2025rethinking](https://arxiv.org/html/2510.13654v3)† | Rethinking Evaluation in the Era of Time Series Foundation Models: (Un)known Information Leakage Challenges | 2025 | arXiv | Preprint | Full text |
| [moghadasi2026later](https://arxiv.org/abs/2609.10357)† | A Later Test Set Is Not a New Domain: Pretraining Familiarity Survives a Contamination-Free Hold-Out | 2026 | arXiv | Unverified | Abstract only |
| [ning2025ts](https://arxiv.org/abs/2503.07649) | TS-RAG: Retrieval-Augmented Generation based Time Series Foundation Models are Stronger Zero-Shot Forecaster | 2025 | NeurIPS | Peer-reviewed | Full text (first 100k of 118k) |
| [podest2026tirex](https://arxiv.org/abs/2607.01204) | TiRex-2: Generalizing TiRex to Multivariate Data and Streaming | 2026 | NeurIPS | Peer-reviewed | Full text (first 100k of 169k) |
| [qiao2026its](https://arxiv.org/abs/2602.12147) | It's TIME: Towards the Next Generation of Time Series Forecasting Benchmarks | 2026 | PMLR v306 (ICML) | Peer-reviewed | Full text (arXiv v1, first 100k of 183k; leaderboard numbers checked in v4) |
| [shchur2026fev](https://arxiv.org/html/2509.26468) | fev-bench: A Realistic Benchmark for Time Series Forecasting | 2026 | NeurIPS E&D | Peer-reviewed | Full text (first 100k of 131k) |
| [tan2024are](https://arxiv.org/abs/2406.16964) | Are Language Models Actually Useful for Time Series Forecasting? | 2024 | NeurIPS | Peer-reviewed | Full text (first 100k of 116k) |
| [xie2026survey](https://arxiv.org/abs/2607.20002) | A Survey of Post-Training in Time Series Foundation Models | 2026 | TMLR | Peer-reviewed | Full text (first 100k of 127k) |
| [yang2026how](https://arxiv.org/abs/2611.35071)† | How much does pretraining contamination help time series foundation models? | 2026 | arXiv | Unverified | Abstract only |

## Methods

- **Search:** all research searches ran on 2026-12-08, using web search, the arXiv API and pages, OpenReview, Semantic Scholar, proceedings and journal pages, GitHub and vendor pages. Every query is in the [search log](Time%20series%20foundation%20models%20review%202%20search%20log.md).
- **Date range:** no start date for surveys and foundational work, with emphasis on the last three years otherwise. Included papers run from 2023 to November 2026.
- **Citation chasing:** limited to the first 100 citations of Liang et al. and to the references and citations of two evaluation papers, plus citations of a third. The model, adaptation and reuse searches did none.
- **Selection:** 25 of 28 recorded papers. TimeCopilot, Timestral and a structured-pruning paper were left out to meet the limit. Items in the notes without a paper record are not cited as papers. The two TimesFM 3.0 vendor sources are not counted.
- **Reading limits:** pages were read mostly through a summarizing fetch tool, and many were truncated. Check numbers at the source before quoting them.
- **Labels:** Laglil et al. was recorded as both "Unverified" and "Preprint"; "Unverified" is used. Several unverified papers carry author-stated venues that were not checked.
- **Added while writing:** an arXiv metadata lookup for titles and authors, which also showed the fev-bench and Chronos-2 author overlap. An OpenReview check of one publication year was blocked during writing. The citation check later confirmed it (TabPFN-TS, 2026).
- **Not done:** no follow-up gap research round, and no live leaderboard check. Comparisons of numbers hold only within the same study and protocol.

## References

- Adler et al. (2026). [Beyond Accuracy: Are Time Series Foundation Models Well-Calibrated?](https://arxiv.org/html/2510.16060)
- Aksu et al. (2024). [GIFT-Eval: A Benchmark For General Time Series Forecasting Model Evaluation](https://arxiv.org/abs/2410.10393) †
- Ansari et al. (2024). [Chronos: Learning the Language of Time Series](https://arxiv.org/abs/2403.07815) †
- Ansari et al. (2025). [Chronos-2: From Univariate to Universal Forecasting](https://arxiv.org/abs/2510.15821) †
- Chen et al. (2025). [VisionTS: Visual Masked Autoencoders Are Free-Lunch Zero-Shot Time Series Forecasters](https://arxiv.org/abs/2408.17253)
- Das et al. (2024). [A decoder-only foundation model for time-series forecasting](https://arxiv.org/abs/2310.10688) †
- Das et al. (2025). [In-Context Fine-Tuning for Time-Series Foundation Models](https://arxiv.org/abs/2410.24087)
- Decker and Tresp (2026). [Evaluating Uncertainty Calibration in Probabilistic Time Series Foundation Models](https://arxiv.org/html/2611.03592)
- Goswami et al. (2024). [MOMENT: A Family of Open Time-series Foundation Models](https://arxiv.org/abs/2402.03885)
- Hoo et al. (2026). [From Tables to Time: Extending TabPFN-v2 to Time Series Forecasting](https://arxiv.org/abs/2501.02945)
- Jain et al. (2026). [Big Models, Small Gains: Frozen Forecasters as Classifiers on MONSTER](https://arxiv.org/abs/2611.06988) †
- Khwaja et al. (2026). [Toto 2.0: Time Series Forecasting Enters the Scaling Era](https://arxiv.org/abs/2605.20119) †
- Laglil et al. (2026). [Foundation Models and Fine-Tuning: Toward a New Generation of Models for Time Series Forecasting](https://arxiv.org/abs/2607.23146) †
- Liang et al. (2024). [Foundation Models for Time Series Analysis: A Tutorial and Survey](https://arxiv.org/abs/2403.14735) †
- Liu and Paparrizos (2024). [The Elephant in the Room: Towards A Reliable Time-Series Anomaly Detection Benchmark](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf)
- Meyer et al. (2025). [Rethinking Evaluation in the Era of Time Series Foundation Models: (Un)known Information Leakage Challenges](https://arxiv.org/html/2510.13654v3) †
- Moghadasi and Ghaderi (2026). [A Later Test Set Is Not a New Domain: Pretraining Familiarity Survives a Contamination-Free Hold-Out](https://arxiv.org/abs/2609.10357) †
- Ning et al. (2025). [TS-RAG: Retrieval-Augmented Generation based Time Series Foundation Models are Stronger Zero-Shot Forecaster](https://arxiv.org/abs/2503.07649)
- Podest et al. (2026). [TiRex-2: Generalizing TiRex to Multivariate Data and Streaming](https://arxiv.org/abs/2607.01204)
- Qiao et al. (2026). [It's TIME: Towards the Next Generation of Time Series Forecasting Benchmarks](https://arxiv.org/abs/2602.12147)
- Shchur et al. (2026). [fev-bench: A Realistic Benchmark for Time Series Forecasting](https://arxiv.org/html/2509.26468)
- Tan Jerome and Simon (2026). [When Do Foundation Models Pay Off? A Break-Even Analysis of Pretrained Time Series Forecasters](https://arxiv.org/abs/2607.04919) †
- Tan et al. (2024). [Are Language Models Actually Useful for Time Series Forecasting?](https://arxiv.org/abs/2406.16964)
- Xie et al. (2026). [A Survey of Post-Training in Time Series Foundation Models](https://arxiv.org/abs/2607.20002)
- Yang et al. (2026). [How much does pretraining contamination help time series foundation models?](https://arxiv.org/abs/2611.35071) †

## Verification

- **Checked:** 25 paper references and 2 vendor sources. Titles and authors matched for all 25. One year was wrong.
- **Labels:** all 13 Peer-reviewed labels confirmed on venue records. No label changed, nothing removed.
- **Fixed:**
  - TabPFN-TS year 2025 → 2026 (key now `hoo2026from`).
  - TIME leader: the camera-ready puts Chronos-2 first on both metrics.
  - Break-even classifier: it did not predict when adaptation pays off.
  - Chronos unseen-data result, Yang's 5.2–5.7% range, Toto long-horizon wording.
  - Sourced the GIFT-Eval overlap note to Chronos-2.
- **Consistency:** citation keys, `.bib` entries and paper table agree.
- **Not verified:** author-stated venues of Unverified papers (outside this check).
