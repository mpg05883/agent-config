# Systematic Literature Review: Time Series Foundation Models

**Date**: 2026-12-07
**Papers included**: 69 (from 395 unique arXiv records screened)
**Scope**: arXiv only. No start date for surveys and foundational work. Emphasis on 2024 to 2026 for everything else.
**Evidence level**: abstracts and metadata only. No full texts were read.
**Citation format**: BibTeX (entries at the end, and in the `.bib` file beside this report)

## Executive summary

- **What the field is.** A time series foundation model (TSFM) is pretrained once on many series, then used on new series with little or no training. Forecasting is the best-studied task \cite{das2023a,ansari2024chronos,woo2024unified}.
- **How it moved.** First, general language models were reused \cite{zhou2023one,gruver2023large,jin2023time}. Then natively pretrained forecasters appeared \cite{garza2023timegpt,das2023a,rasul2023lag,ansari2024chronos,woo2024unified}. The newest work in this set adds covariates, multivariate input, streaming, synthetic pretraining and much smaller models \cite{ansari2025chronos,podest2026tirex,moroshan2025tempopfn,liu2025moirai}.
- **Strongest supported claim.** Zero-shot pretrained forecasters are often competitive with models trained on the target data \cite{das2023a,ansari2024chronos,woo2024unified}. Most of this evidence comes from the model authors.
- **Main caveat.** Independent domain studies are mixed. In some, classical or small task-specific models match or beat TSFMs \cite{hornek2025benchmarking,rahimikia2025revisiting,shyalika2024time,karaouli2025how}.
- **Evaluation is the weakest link.** Leakage \cite{meyer2025rethinking}, leaderboard differences too small to resolve \cite{sikder2026what} and aggregate scores that hide failures \cite{wang2026do} all limit how far rankings can be trusted.
- **Practical default** (my judgment from the above): treat a zero-shot TSFM as a strong baseline, compare it with a seasonal classical model on your own rolling backtest, and fine-tune only if the backtest shows a gain.

## 1. Existing surveys

| Survey | Year | Organizing idea | Use it for |
|---|---|---|---|
| \cite{zhang2023self} | 2023 | Generative, contrastive and adversarial self-supervision | Pre-TSFM representation learning |
| \cite{jin2023large} | 2023 | Large models for time series and spatio-temporal data | Broad map and resources |
| \cite{zhang2024large} | 2024 | Five ways to use LLMs: prompting, quantization, alignment, vision bridge, tools | LLM-based route |
| \cite{liang2024foundation} | 2024 | Methodology: architecture, pretraining, adaptation, modality | **Best first survey** on concepts |
| \cite{kottapalli2025foundation} | 2025 | Transformer TSFMs by patching, probabilistic output, variates, size, loss | Comparing model designs |
| \cite{chang2025a} | 2025 | Reasoning topology: direct, chain, branching | LLM reasoning and agents |
| \cite{xie2026a} | 2026 | Post-training by point of intervention | **Best survey for adaptation** |
| \cite{kong2026tracing} | 2026 | Zero-shot claims by source of evidence | Reading leaderboard claims critically |

The 2026 zero-shot evidence paper is a taxonomy and position paper more than a survey. None of the abstracts above describes a formal systematic protocol.

## 2. Foundations and precursors

- **Cross-series deep forecasting.** N-BEATS showed that a pure deep architecture could beat statistical benchmarks and the M4 winner on univariate competition data \cite{oreshkin2019n}.
- **Universal representations.** TS2Vec learned contrastive representations usable for classification, forecasting and anomaly detection \cite{yue2021ts2vec}.
- **The simple-baseline challenge.** One-layer linear models beat the Transformer forecasters of the time on nine datasets \cite{zeng2022are}.
- **Patching and channel independence.** PatchTST answered with subseries patches and shared per-channel weights, plus transferable masked pretraining \cite{nie2022a}.

## 3. Model families

```mermaid
flowchart TD
  A[Time series foundation models] --> B[Reuse another modality]
  A --> C[Natively pretrained]
  B --> B1[Language models]
  B --> B2[Vision: VisionTS]
  B --> B3[Tabular: TabPFN-TS]
  C --> C1[Forecasting-first]
  C --> C2[Multi-task or representation]
  C --> C3[Compact or non-Transformer]
```

### Family 1: language models reused

- **Frozen LLM with fine-tuned adapters** \cite{zhou2023one} or learned input reprogramming \cite{jin2023time}.
- **Direct prompting** with numbers written as text. It worked surprisingly well zero-shot, but tokenization and calibration mattered \cite{gruver2023large}.
- **Counter-evidence.** Removing the LLM from three LLM-based forecasters usually did not hurt \cite{tan2024are}. LLMs also scored near random on some time series reasoning tasks \cite{merrill2024language}.

### Family 2: natively pretrained forecasters

| Model | Design as stated in the abstract |
|---|---|
| TimeGPT \cite{garza2023timegpt} | Early pretrained forecaster. The abstract gives no architecture detail |
| TimesFM \cite{das2023a} | Patched decoder-only attention |
| Lag-Llama \cite{rasul2023lag} | Decoder-only, lag features, probabilistic, univariate |
| Chronos \cite{ansari2024chronos} | Values quantized to tokens, T5 backbones, 20M to 710M parameters |
| Moirai \cite{woo2024unified} | Masked encoder, any number of variates, 27B observations |
| Time-MoE \cite{shi2024time} | Sparse mixture of experts, up to 2.4B parameters, 300B time points |
| Sundial \cite{liu2025sundial} | Flow-matching loss on continuous values, one trillion time points |
| Toto \cite{cohen2025this} | 151M parameters, observability-heavy corpus |
| Chronos-2 \cite{ansari2025chronos} | Group attention for univariate, multivariate and covariates |
| Moirai 2.0 \cite{liu2025moirai} | Simpler decoder-only, quantile loss, thirty times smaller than its predecessor's best |

### Family 3: multi-task and representation models

- **MOMENT** \cite{goswami2024moment}, **Timer** \cite{liu2024timer} and **UniTS** \cite{gao2024units} target several tasks (such as forecasting, imputation, anomaly detection, classification) rather than forecasting alone.
- **Mantis** targets classification and is pretrained only on synthetic data \cite{feofanov2025mantis}.

### Family 4: compact and non-Transformer

- **TTM**: mixer architecture from about 1M parameters, runs on CPU \cite{ekambaram2024tiny}.
- **TiRex and TiRex-2**: xLSTM recurrence. TiRex-2 adds covariates and constant-cost streaming \cite{auer2025tirex,podest2026tirex}.
- **TempoPFN**: linear RNN trained only on synthetic data \cite{moroshan2025tempopfn}.

### Family 5: other modalities

- **VisionTS** treats forecasting as image reconstruction with an ImageNet-pretrained autoencoder \cite{chen2024visionts}.
- **TabPFN-TS** turns forecasting into tabular regression with an 11M-parameter tabular model \cite{hoo2025from}.

### Does scale help?

- **For:** scaling laws for model size and training tokens \cite{shi2024time}. Similar scaling in and out of distribution, with architecture mattering \cite{yao2024towards}.
- **Against or qualified:** performance plateaus with parameter count within the Moirai 2.0 family \cite{liu2025moirai}. Large pretrained models do not win everywhere against small Transformers \cite{chakraborty2025scaling}.

## 4. Adaptation

The 2026 post-training survey splits methods into five groups: parameter adaptation, context augmentation, model composition, output and uncertainty control, and compression \cite{xie2026a}.

- **Parameter fine-tuning.** LoRA improved Lag-Llama, Moirai and Chronos on ICU vital signs \cite{gupta2024low}. Splitting data into sub-domains before fitting separate LoRA modules beat per-dataset and pooled fine-tuning \cite{lee2026adapting}. Reinforcement fine-tuning is proposed against overfitting under temporal shift \cite{li2026timerft}.
- **In-context adaptation.** Related series placed in the context window rivaled explicit fine-tuning \cite{das2024in}.
- **Covariates.** Built in through in-context learning \cite{auer2025zero,ansari2025chronos}, or bolted on afterwards without touching weights, with a reported 24 to 27 percent gain over the base models \cite{dange2025tfmadapter}.
- **Retrieval.** A learned retriever over task-specific knowledge bases improved zero-shot forecasts \cite{zhang2024timeraf}.
- **Compression.** Distillation cut parameters by up to 150 times with comparable accuracy \cite{li2026distilling}.

**When not to fine-tune.** A 30-dataset study found LoRA rarely helped and degraded short series by up to 52 percent \cite{jerome2026when}. This conflicts with the positive results above and is the most useful tension to test on your own data.

## 5. Evaluation

### Benchmarks

| Benchmark | Distinguishing feature as stated |
|---|---|
| TFB \cite{qiu2024tfb} | Broad domains and strong statistical baselines. Not TSFM-specific |
| GIFT-Eval \cite{aksu2024gift} | 23 datasets, plus a non-leaking pretraining corpus |
| fev-bench \cite{shchur2025fev} | 100 tasks, 46 with covariates, bootstrapped confidence intervals |
| TIME \cite{qiao2026its} | 50 fresh datasets, built for strict zero-shot testing |
| BOOM \cite{cohen2025this} | Observability telemetry, released by the Toto authors |

### Threats to validity

- **Leakage.** Train-test overlap and temporal overlap of correlated series both occur \cite{meyer2025rethinking}. Auditing methods are emerging \cite{li2026tsfmaudit}.
- **Resolution.** One analysis reports that GIFT-Eval's top ten holds fewer than two statistically distinct steps, and that boards do not record history length \cite{sikder2026what}.
- **Reuse and aggregation.** Static test sets invite benchmark-specific tuning \cite{zhang2026beyond}. In traffic data, 90 percent intervals covered as little as 55 percent during regime transitions while averages looked fine \cite{wang2026do}.
- **Calibration.** One study finds TSFMs better calibrated than baselines \cite{adler2025beyond}. Another finds systematic miscalibration that standard metrics hide \cite{decker2026evaluating}.

### Known failure modes

- **Spectral shift:** frequencies absent from pretraining degrade accuracy \cite{wang2025frequency}.
- **Cross-channel use:** useful relationships are underused and irrelevant inputs still move forecasts \cite{choi2026when}.
- **Internals:** Transformer TSFMs tolerate removal of whole layers, and specific heads drive motif parroting and seasonality bias \cite{bao2026universal}.
- **Interpretability:** still early. One approach distills trend and noise descriptions into small language models on synthetic data \cite{boileau2025towards}.

## 6. Beyond forecasting, and domain evidence

- **Classification.** Frozen forecasting models matched or beat classification-specific pretraining \cite{auer2025pre}. Mantis reports the lead for a dedicated classification model \cite{feofanov2025mantis}.
- **Anomaly detection.** Traditional statistical and deep models often matched or beat TSFMs \cite{shyalika2024time}. Coverage of this task here is thin.
- **Finance.** Off-the-shelf TSFMs generally performed poorly on daily excess returns. Finance-native pretraining helped on some metrics \cite{rahimikia2025revisiting}.
- **Electricity prices.** No TSFM statistically beat a two-season MSTL model across five European markets \cite{hornek2025benchmarking}.

## 7. Convergences and disagreements

### Convergences

- Zero-shot pretrained forecasting is viable and often competitive \cite{das2023a,ansari2024chronos,woo2024unified,rasul2023lag}.
- Evaluation needs leakage control and better statistics \cite{aksu2024gift,shchur2025fev,qiao2026its,meyer2025rethinking,sikder2026what}.
- Performance depends on how close the target is to the pretraining data \cite{karaouli2025how,wang2025frequency,lee2026adapting,rahimikia2025revisiting}.
- Large size is not required for competitive accuracy \cite{ekambaram2024tiny,hoo2025from,auer2025tirex,liu2025moirai}.

### Disagreements

| Question | One side | Other side | Likely source of the gap (my reading) |
|---|---|---|---|
| Do LLMs help forecasting? | \cite{zhou2023one,gruver2023large,jin2023time} | \cite{tan2024are,merrill2024language} | Ablations versus end-to-end comparisons. Forecasting versus reasoning |
| Do TSFMs beat simple models? | \cite{ansari2024chronos,woo2024unified,garza2023timegpt} | \cite{hornek2025benchmarking,rahimikia2025revisiting,karaouli2025how} | Public benchmarks versus specific domains |
| Does fine-tuning help? | \cite{rasul2023lag,gupta2024low,chen2024visionts,lee2026adapting} | \cite{jerome2026when,karaouli2025how} | Series length, domain distance, cost accounting |
| Does scaling help? | \cite{shi2024time,yao2024towards} | \cite{liu2025moirai,chakraborty2025scaling} | Different corpora, architectures and size ranges |
| Does contamination inflate scores? | \cite{meyer2025rethinking,li2026tsfmaudit} | \cite{yang2026how} | The small measured gap is for one auditable rain-gauge benchmark, mainly Chronos |
| Are forecasts calibrated? | \cite{adler2025beyond} | \cite{decker2026evaluating,wang2026do} | Pooled versus horizon-wise or regime-wise calibration |
| Are covariates used well? | \cite{ansari2025chronos,auer2025zero} | \cite{choi2026when} | Benchmark averages versus controlled dependence tests |
| Is forecasting pretraining enough for classification? | \cite{auer2025pre} | \cite{feofanov2025mantis} | Different model sets and test-time methods |

The rain-gauge contamination result does not refute leakage concerns in general. It bounds one kind of effect on one benchmark.

## 8. Gaps and open problems

These combine limitations stated in abstracts with my own synthesis.

1. **Fresh, leakage-audited evaluation.** Pretraining corpora are often undocumented \cite{li2026tsfmaudit,qiao2026its}.
2. **Statistically meaningful ranking.** Boards need to report resolution and context length \cite{sikder2026what}.
3. **Regime-aware and conditional calibration** for decisions that depend on tails and transitions \cite{wang2026do,decker2026evaluating}.
4. **Multivariate and covariate reasoning** that uses real cross-channel structure \cite{choi2026when}.
5. **A rule for when to adapt**, and how. Cheap dataset features did not predict the break-even category \cite{jerome2026when}.
6. **Long horizons and data scaling** \cite{liu2025moirai}.
7. **Unseen dynamics** such as new frequency bands \cite{wang2025frequency}.
8. **Context, text and agents** with evaluation that ties reasoning to usefulness \cite{chang2025a,merrill2024language}.
9. **Mechanistic understanding** of what pretrained models learn \cite{bao2026universal,boileau2025towards}.
10. **Tasks other than forecasting**, especially anomaly detection and imputation, where this set has little independent evidence.

## 9. Suggested reading order

1. Concepts: \cite{liang2024foundation}
2. Three contrasting designs: \cite{ansari2024chronos}, \cite{das2023a}, \cite{woo2024unified}
3. The skeptical view: \cite{zeng2022are}, \cite{tan2024are}
4. Evaluation: \cite{aksu2024gift}, \cite{meyer2025rethinking}, \cite{sikder2026what}
5. Adaptation: \cite{xie2026a}, \cite{jerome2026when}

## 10. Methodology

- **Database:** arXiv API through the skill's `arxiv_search.py`.
- **Searches:** 85 calls, no failures, 31 returned nothing. The script matches multi-word queries as exact phrases, which explains most empty results.
- **Screening:** 395 unique records, deduplicated by arXiv ID and screened by title. 69 were selected and their abstracts read.
- **Selection rule:** surveys, widely referenced precursors and model papers, then recent work bearing on adaptation, evaluation or a disagreement. Selection was by one reviewer's judgment, with no formal quality scoring.
- **Reproducibility:** no random seeds are involved. arXiv results change over time. The query log is below.

### Limitations of this review

- **Abstracts only.** Numbers and claims are as reported there and were not checked against tables or code.
- **"State of the art" claims are not comparable.** Each was made by authors at a different date on different protocols.
- **Publication status not verified.** The script returns no venue field, so every entry is `@misc` even where a paper was later published.
- **Non-arXiv work is absent**, including model releases documented only in blogs or model cards.
- **Known thin areas:** anomaly detection, imputation, generation, spatio-temporal models and healthcare. No report was selected for TimesFM releases after the first paper.
- **Very recent papers** (late 2026) are likely not peer reviewed.
- **Not a PRISMA review.** There was no registered protocol or second screener.

### Query log

| Query (exact phrase) | Filters | Cap | Hits |
|---|---|---|---|
| time series foundation models | relevance | 50 | 50 |
| time series foundation models | sort-by=submittedDate | 40 | 40 |
| foundation models for time series | relevance | 40 | 40 |
| survey of time series foundation | relevance | 10 | 0 |
| large models for time series | relevance | 20 | 5 |
| large language models for time series | relevance | 25 | 21 |
| pre-trained models for time series | relevance | 20 | 1 |
| self-supervised learning for time series | relevance | 15 | 12 |
| universal time series forecasting | relevance | 15 | 6 |
| zero-shot time series forecasting | relevance | 25 | 25 |
| Chronos: Learning the Language of Time Series | relevance | 3 | 1 |
| Chronos-2: From Univariate to Universal Forecasting | relevance | 3 | 1 |
| Chronos-Bolt | relevance | 6 | 6 |
| TimesFM | relevance | 15 | 15 |
| Moirai | relevance | 15 | 15 |
| Lag-Llama | relevance | 5 | 5 |
| TimeGPT-1 | relevance | 5 | 2 |
| Tiny Time Mixers | relevance | 6 | 6 |
| Timer: Generative Pre-trained Transformers | relevance | 5 | 1 |
| UniTS: A Unified Multi-Task Time Series Model | relevance | 3 | 1 |
| Time-LLM: Time Series Forecasting by Reprogramming | relevance | 3 | 1 |
| Are Language Models Actually Useful for Time Series Forecasting | relevance | 3 | 1 |
| TiRex | relevance | 8 | 8 |
| TabPFN time series | relevance | 8 | 1 |
| FlowState | relevance | 5 | 2 |
| Toto time series observability | relevance | 5 | 0 |
| This Time is Different: An Observability Perspective on Time Series Foundation Models | relevance | 3 | 1 |
| YingLong | relevance | 5 | 5 |
| Kairos time series | relevance | 5 | 0 |
| A Time Series is Worth 64 Words | relevance | 3 | 1 |
| Are Transformers Effective for Time Series Forecasting | relevance | 3 | 2 |
| TS2Vec | relevance | 3 | 3 |
| N-BEATS: Neural basis expansion analysis | relevance | 3 | 1 |
| synthetic data pretraining time series forecasting | relevance | 8 | 0 |
| scaling laws time series | relevance | 15 | 0 |
| fine-tuning time series foundation models | relevance | 30 | 4 |
| parameter-efficient fine-tuning time series | relevance | 12 | 0 |
| in-context fine-tuning | category=cs.LG | 10 | 10 |
| retrieval-augmented time series forecasting | relevance | 15 | 8 |
| test-time adaptation time series foundation | relevance | 8 | 0 |
| covariates time series foundation models | relevance | 8 | 0 |
| GIFT-Eval | sort-by=submittedDate | 25 | 25 |
| fev-bench | relevance | 5 | 5 |
| TIME benchmark time series forecasting leakage | relevance | 5 | 0 |
| It's TIME: Towards the Next Generation of Time Series Forecasting Benchmarks | relevance | 3 | 1 |
| data contamination time series | relevance | 10 | 0 |
| data leakage time series foundation | relevance | 8 | 0 |
| benchmarking time series foundation models | relevance | 20 | 4 |
| statistical baselines foundation models forecasting | relevance | 10 | 0 |
| position time series forecasting | category=cs.LG, start-date=2024-01-01 | 20 | 0 |
| time series foundation models anomaly detection | relevance | 15 | 0 |
| time series foundation models classification | relevance | 10 | 0 |
| limitations of time series foundation models | relevance | 10 | 0 |
| time series reasoning survey | relevance | 8 | 1 |
| A Survey of Reasoning and Agentic Systems in Time Series | relevance | 4 | 1 |
| anomaly detection foundation models | category=cs.LG, start-date=2024-01-01 | 20 | 1 |
| scaling-laws | category=cs.LG, start-date=2024-01-01 | 8 | 8 |
| time series forecasting benchmark | start-date=2024-01-01 | 15 | 15 |
| time series foundation model evaluation | relevance | 15 | 2 |
| synthetic pretraining | category=cs.LG, start-date=2025-01-01 | 15 | 15 |
| LoRA time series | relevance | 15 | 0 |
| adapting time series foundation models | relevance | 10 | 2 |
| conformal prediction foundation models time series | relevance | 5 | 0 |
| multimodal time series forecasting survey | relevance | 8 | 0 |
| time series language models survey | relevance | 8 | 0 |
| survey foundation models spatio-temporal | relevance | 8 | 0 |
| TSFM | start-date=2024-01-01, sort-by=relevance | 30 | 30 |
| time series model zoo selection | relevance | 8 | 0 |
| foundation model forecasting survey | relevance | 8 | 0 |
| TFB: Towards Comprehensive and Fair Benchmarking | relevance | 3 | 1 |
| foundation models underperform | category=cs.LG, start-date=2024-01-01 | 15 | 1 |
| representation learning for time series survey | relevance | 6 | 0 |
| time series pre-trained models survey | relevance | 6 | 0 |
| Time-MoE | relevance | 5 | 5 |
| There are no Champions in | relevance | 4 | 4 |
| Language Models Still Struggle to Zero-shot Reason about Time Series | relevance | 3 | 1 |
| TSB-AD | relevance | 6 | 6 |
| time series anomaly detection foundation | relevance | 6 | 0 |
| pre-trained time series anomaly detection zero-shot | relevance | 6 | 0 |
| zero-shot anomaly detection time series | start-date=2024-01-01 | 15 | 0 |
| simple baselines time series anomaly | relevance | 6 | 0 |
| multivariate time series foundation | relevance | 10 | 5 |
| Chronos-2 covariates | relevance | 8 | 0 |
| ensembles time series foundation | relevance | 6 | 0 |
| agentic time series forecasting | relevance | 10 | 6 |

## 11. Per-paper annotations

All entries are based on the abstract. "Limits" is my assessment unless it restates the authors.

### \cite{zhang2023self} — [Self-Supervised Learning for Time Series Analysis: Taxonomy, Progress, and Prospects](https://arxiv.org/abs/2306.10125) (2023)

- **Question:** How can self-supervised time series methods be organized?
- **Method:** Survey with a three-way taxonomy and ten subcategories
- **Findings:** Collects methods and datasets across four tasks
- **Limits:** Predates most TSFMs

### \cite{jin2023large} — [Large Models for Time Series and Spatio-Temporal Data: A Survey and Outlook](https://arxiv.org/abs/2310.10196) (2023)

- **Question:** What large models exist for temporal data?
- **Method:** Survey along data type, model category, scope and task
- **Findings:** Separates time series from spatio-temporal, general from domain-specific
- **Limits:** Early snapshot, revised since first posting

### \cite{zhang2024large} — [Large Language Models for Time Series: A Survey](https://arxiv.org/abs/2402.01801) (2024)

- **Question:** How can LLMs analyze time series?
- **Method:** Survey and taxonomy
- **Findings:** Five method groups, plus multimodal datasets
- **Limits:** Centered on LLMs, not native TSFMs

### \cite{liang2024foundation} — [Foundation Models for Time Series Analysis: A Tutorial and Survey](https://arxiv.org/abs/2403.14735) (2024)

- **Question:** Why and how do foundation models help time series?
- **Method:** Methodology-centric tutorial survey
- **Findings:** Organizes by architecture, pretraining, adaptation and modality
- **Limits:** Early 2024 coverage

### \cite{kottapalli2025foundation} — [Foundation Models for Time Series: A Survey](https://arxiv.org/abs/2504.04011) (2025)

- **Question:** How do Transformer TSFMs differ?
- **Method:** Taxonomy survey
- **Findings:** Categories include patching, output type, variates, scale and loss
- **Limits:** Limited to Transformers

### \cite{chang2025a} — [A Survey of Reasoning and Agentic Systems in Time Series with Large Language Models](https://arxiv.org/abs/2509.11575) (2025)

- **Question:** How do LLM systems reason over time series?
- **Method:** Survey by reasoning topology
- **Findings:** Highlights faithfulness, cost and reproducibility trade-offs
- **Limits:** Reasoning focus

### \cite{xie2026a} — [A Survey of Post-Training in Time Series Foundation Models](https://arxiv.org/abs/2607.20002) (2026)

- **Question:** How are pretrained TSFMs adapted?
- **Method:** Survey by locus of intervention
- **Findings:** Five post-training categories
- **Limits:** Qualitative comparison per the abstract

### \cite{kong2026tracing} — [Tracing the Evidence Behind Zero-Shot Time-Series Forecasting: A Source-First Taxonomy and Audit Framework](https://arxiv.org/abs/2609.21425) (2026)

- **Question:** What evidence does a zero-shot claim rely on?
- **Method:** Taxonomy and audit questions
- **Findings:** Three evidence sources: LLM prior, time series pretraining, retrieval
- **Limits:** Proposal, no experiments described

### \cite{oreshkin2019n} — [N-BEATS: Neural basis expansion analysis for interpretable time series forecasting](https://arxiv.org/abs/1905.10437) (2019)

- **Question:** Can pure deep learning forecast univariate series well?
- **Method:** Deep residual fully connected stacks
- **Findings:** 11% better than a statistical benchmark, 3% better than the M4 winner
- **Limits:** Univariate point forecasts

### \cite{yue2021ts2vec} — [TS2Vec: Towards Universal Representation of Time Series](https://arxiv.org/abs/2106.10466) (2021)

- **Question:** Can one representation serve many tasks?
- **Method:** Hierarchical contrastive learning
- **Findings:** Strong results on classification, forecasting and anomaly detection
- **Limits:** Not large-scale cross-dataset pretraining

### \cite{zeng2022are} — [Are Transformers Effective for Time Series Forecasting?](https://arxiv.org/abs/2205.13504) (2022)

- **Question:** Are Transformers needed for long-term forecasting?
- **Method:** One-layer linear baselines
- **Findings:** Linear models won on all nine datasets tested
- **Limits:** Concerns models of 2022

### \cite{nie2022a} — [A Time Series is Worth 64 Words: Long-term Forecasting with Transformers](https://arxiv.org/abs/2211.14730) (2022)

- **Question:** How should Transformers ingest time series?
- **Method:** Patching and channel independence
- **Findings:** Better accuracy and useful transfer of masked pretraining
- **Limits:** Ignores cross-channel structure by design

### \cite{zhou2023one} — [One Fits All:Power General Time Series Analysis by Pretrained LM](https://arxiv.org/abs/2302.11939) (2023)

- **Question:** Can frozen language or vision backbones serve time series?
- **Method:** Fine-tune around frozen residual blocks
- **Findings:** Comparable or best results on major tasks
- **Limits:** Needs task fine-tuning

### \cite{gruver2023large} — [Large Language Models Are Zero-Shot Time Series Forecasters](https://arxiv.org/abs/2310.07820) (2023)

- **Question:** Can LLMs forecast zero-shot?
- **Method:** Numbers encoded as text
- **Findings:** Competitive with purpose-built models. GPT-4 could be worse than GPT-3
- **Limits:** Cost and calibration concerns

### \cite{jin2023time} — [Time-LLM: Time Series Forecasting by Reprogramming Large Language Models](https://arxiv.org/abs/2310.01728) (2023)

- **Question:** Can LLMs be reprogrammed for forecasting?
- **Method:** Text prototypes and prompt prefix, frozen backbone
- **Findings:** Reports beating specialized models
- **Limits:** Contribution of the LLM later questioned

### \cite{tan2024are} — [Are Language Models Actually Useful for Time Series Forecasting?](https://arxiv.org/abs/2406.16964) (2024)

- **Question:** Do LLM components matter?
- **Method:** Ablations on three LLM forecasters
- **Findings:** Removing the LLM usually did not hurt
- **Limits:** Three methods only

### \cite{merrill2024language} — [Language Models Still Struggle to Zero-shot Reason about Time Series](https://arxiv.org/abs/2404.11757) (2024)

- **Question:** Can LLMs reason about time series?
- **Method:** New reasoning tasks across ten domains
- **Findings:** Near random on some tasks, modest gains from context
- **Limits:** Models of early 2024

### \cite{garza2023timegpt} — [TimeGPT-1](https://arxiv.org/abs/2310.03589) (2023)

- **Question:** Can one pretrained model forecast unseen data?
- **Method:** Pretrained forecaster, zero-shot comparison
- **Findings:** Reports leading accuracy and efficiency
- **Limits:** Abstract gives little technical detail

### \cite{das2023a} — [A decoder-only foundation model for time-series forecasting](https://arxiv.org/abs/2310.10688) (2023)

- **Question:** Can zero-shot match per-dataset training?
- **Method:** Patched decoder pretraining
- **Findings:** Close to supervised state of the art
- **Limits:** "Comes close", not better

### \cite{rasul2023lag} — [Lag-Llama: Towards Foundation Models for Probabilistic Time Series Forecasting](https://arxiv.org/abs/2310.08278) (2023)

- **Question:** Probabilistic foundation forecasting
- **Method:** Decoder-only with lag features
- **Findings:** Strong zero-shot, best on average after fine-tuning
- **Limits:** Univariate

### \cite{ansari2024chronos} — [Chronos: Learning the Language of Time Series](https://arxiv.org/abs/2403.07815) (2024)

- **Question:** Can language model training transfer to series?
- **Method:** Quantize values, train T5
- **Findings:** Best on seen datasets, comparable on unseen
- **Limits:** Authors note the seen versus unseen gap

### \cite{woo2024unified} — [Unified Training of Universal Time Series Forecasting Transformers](https://arxiv.org/abs/2402.02592) (2024)

- **Question:** Universal forecasting across frequencies and variates
- **Method:** Masked encoder on a 27B-observation archive
- **Findings:** Competitive or better than full-shot models
- **Limits:** Later replaced by a simpler design

### \cite{goswami2024moment} — [MOMENT: A Family of Open Time-series Foundation Models](https://arxiv.org/abs/2402.03885) (2024)

- **Question:** Open general-purpose TSFMs
- **Method:** Large public corpus and limited-supervision benchmark
- **Findings:** Effective with little data and fine-tuning
- **Limits:** Authors note immature benchmarks

### \cite{ekambaram2024tiny} — [Tiny Time Mixers (TTMs): Fast Pre-trained Models for Enhanced Zero/Few-Shot Forecasting of Multivariate Time Series](https://arxiv.org/abs/2401.03955) (2024)

- **Question:** Can small models transfer?
- **Method:** Mixer architecture, about 1M parameters
- **Findings:** Reports 4 to 40% gains in zero or few-shot
- **Limits:** Cross-channel and exogenous modeling added at fine-tuning

### \cite{liu2024timer} — [Timer: Generative Pre-trained Transformers Are Large Time Series Models](https://arxiv.org/abs/2402.02368) (2024)

- **Question:** Generative pretraining for several tasks
- **Method:** GPT-style model, up to 1B time points
- **Findings:** One generative framing for forecasting, imputation, anomaly detection
- **Limits:** Adapted per task

### \cite{gao2024units} — [UniTS: A Unified Multi-Task Time Series Model](https://arxiv.org/abs/2403.00131) (2024)

- **Question:** One model for predictive and generative tasks
- **Method:** Task tokens, 38 datasets
- **Findings:** Reports beating task-specific baselines
- **Limits:** Broad claims on author-chosen setups

### \cite{shi2024time} — [Time-MoE: Billion-Scale Time Series Foundation Models with Mixture of Experts](https://arxiv.org/abs/2409.16040) (2024)

- **Question:** Does scaling help?
- **Method:** Sparse mixture of experts, 2.4B parameters
- **Findings:** Reports scaling laws and better accuracy
- **Limits:** High pretraining cost

### \cite{chen2024visionts} — [VisionTS: Visual Masked Autoencoders Are Free-Lunch Zero-Shot Time Series Forecasters](https://arxiv.org/abs/2408.17253) (2024)

- **Question:** Can an image model forecast?
- **Method:** ImageNet masked autoencoder
- **Findings:** Better zero-shot than TSFMs, further gain after one epoch
- **Limits:** Mechanism not explained in abstract

### \cite{hoo2025from} — [From Tables to Time: Extending TabPFN-v2 to Time Series Forecasting](https://arxiv.org/abs/2501.02945) (2025)

- **Question:** Can a tabular model forecast?
- **Method:** Temporal features plus TabPFN-v2
- **Findings:** Strong with covariates, competitive univariate
- **Limits:** Depends on feature choices

### \cite{auer2025tirex} — [TiRex: Zero-Shot Forecasting Across Long and Short Horizons with Enhanced In-Context Learning](https://arxiv.org/abs/2505.23719) (2025)

- **Question:** Can recurrence learn in context?
- **Method:** xLSTM with masking strategy
- **Findings:** Reports leading short and long-horizon results
- **Limits:** Univariate

### \cite{liu2025sundial} — [Sundial: A Family of Highly Capable Time Series Foundation Models](https://arxiv.org/abs/2502.00816) (2025)

- **Question:** Native continuous-value generative pretraining
- **Method:** Flow-matching loss, 1T points
- **Findings:** Leading point and probabilistic results, fast inference
- **Limits:** Self-reported

### \cite{cohen2025this} — [This Time is Different: An Observability Perspective on Time Series Foundation Models](https://arxiv.org/abs/2505.14766) (2025)

- **Question:** Observability forecasting
- **Method:** 151M decoder, new BOOM benchmark
- **Findings:** Leading on BOOM and general benchmarks
- **Limits:** BOOM comes from the same organization

### \cite{ansari2025chronos} — [Chronos-2: From Univariate to Universal Forecasting](https://arxiv.org/abs/2510.15821) (2025)

- **Question:** Univariate, multivariate and covariates in one model
- **Method:** Group attention, synthetic multivariate structure
- **Findings:** Leads three benchmarks, large covariate gains
- **Limits:** Self-reported

### \cite{liu2025moirai} — [Moirai 2.0: When Less Is More for Time Series Forecasting](https://arxiv.org/abs/2511.11698) (2025)

- **Question:** Can a simpler, smaller model do better?
- **Method:** Decoder-only, quantile loss
- **Findings:** Smaller and faster with better accuracy
- **Limits:** Plateau with size, weaker long horizons (authors)

### \cite{podest2026tirex} — [TiRex-2: Generalizing TiRex to Multivariate Data and Streaming](https://arxiv.org/abs/2607.01204) (2026)

- **Question:** Multivariate and streaming recurrence
- **Method:** xLSTM with group attention
- **Findings:** Beats some Chronos-2 variants on GIFT-Eval
- **Limits:** Chronos-2 stays ahead on fev-bench skill score (authors)

### \cite{moroshan2025tempopfn} — [TempoPFN: Synthetic Pre-training of Linear RNNs for Zero-shot Time Series Forecasting](https://arxiv.org/abs/2510.25502) (2025)

- **Question:** Is synthetic-only pretraining enough?
- **Method:** Linear RNN on generated data
- **Findings:** Beats most real-data models
- **Limits:** Univariate

### \cite{yao2024towards} — [Towards Neural Scaling Laws for Time Series Foundation Models](https://arxiv.org/abs/2410.12360) (2024)

- **Question:** How do TSFMs scale out of distribution?
- **Method:** Encoder and decoder Transformers across sizes
- **Findings:** Similar ID and OOD scaling, encoder-only scales better
- **Limits:** Likelihood loss focus

### \cite{chakraborty2025scaling} — [Scaling Transformers for Time Series Forecasting: Do Pretrained Large Models Outperform Small-Scale Alternatives?](https://arxiv.org/abs/2507.02907) (2025)

- **Question:** Large pretrained versus small Transformers
- **Method:** Empirical comparison
- **Findings:** Each wins in some scenarios
- **Limits:** Abstract gives no numbers

### \cite{das2024in} — [In-Context Fine-Tuning for Time-Series Foundation Models](https://arxiv.org/abs/2410.24087) (2024)

- **Question:** Can context replace fine-tuning?
- **Method:** Pretrain to use related series in context
- **Findings:** Rivals explicit fine-tuning
- **Limits:** Needs a model trained for it

### \cite{auer2025zero} — [Zero-Shot Time Series Forecasting with Covariates via In-Context Learning](https://arxiv.org/abs/2506.03128) (2025)

- **Question:** Covariates zero-shot
- **Method:** Covariate augmentation during training
- **Findings:** Strong with and without covariates
- **Limits:** Training covariates are synthetic augmentations

### \cite{gupta2024low} — [Low-Rank Adaptation of Time Series Foundational Models for Out-of-Domain Modality Forecasting](https://arxiv.org/abs/2405.10216) (2024)

- **Question:** Does LoRA help on unseen modalities?
- **Method:** Three TSFMs on ICU vital signs
- **Findings:** Large improvement, comparable to from-scratch models
- **Limits:** One clinical setting

### \cite{lee2026adapting} — [Adapting Time Series Foundation Models through Data Mixtures](https://arxiv.org/abs/2603.02840) (2026)

- **Question:** How to fine-tune across mixed data?
- **Method:** Bayesian mixture split, then LoRA
- **Findings:** Beats pooled and per-dataset tuning
- **Limits:** Needs related datasets

### \cite{zhang2024timeraf} — [TimeRAF: Retrieval-Augmented Foundation model for Zero-shot Time Series Forecasting](https://arxiv.org/abs/2412.20810) (2024)

- **Question:** Does retrieval help zero-shot?
- **Method:** Learned retriever over knowledge bases
- **Findings:** Improvement across datasets
- **Limits:** Knowledge base is task-specific

### \cite{dange2025tfmadapter} — [TFMAdapter: Lightweight Instance-Level Adaptation of Foundation Models for Forecasting with Covariates](https://arxiv.org/abs/2509.13906) (2025)

- **Question:** Add covariates without retraining
- **Method:** Gaussian process cascade per instance
- **Findings:** 24 to 27% improvement with little data
- **Limits:** Extra per-series fitting

### \cite{li2026distilling} — [Distilling Time Series Foundation Models for Efficient Forecasting](https://arxiv.org/abs/2601.12785) (2026)

- **Question:** Compress TSFMs
- **Method:** Horizon-weighted distillation
- **Findings:** Up to 150 times fewer parameters, much faster
- **Limits:** Compression ratios are best cases

### \cite{li2026timerft} — [TimeRFT: Stimulating Generalizable Time Series Forecasting for TSFMs via Reinforcement Finetuning](https://arxiv.org/abs/2605.00015) (2026)

- **Question:** Reduce fine-tuning overfit
- **Method:** Reinforcement fine-tuning
- **Findings:** Beats supervised fine-tuning
- **Limits:** Added training complexity

### \cite{qiu2024tfb} — [TFB: Towards Comprehensive and Fair Benchmarking of Time Series Forecasting Methods](https://arxiv.org/abs/2403.20150) (2024)

- **Question:** Fair forecasting benchmarks
- **Method:** Many datasets and method classes
- **Findings:** Addresses bias against traditional methods
- **Limits:** Not built for TSFMs

### \cite{aksu2024gift} — [GIFT-Eval: A Benchmark For General Time Series Forecasting Model Evaluation](https://arxiv.org/abs/2410.10393) (2024)

- **Question:** Standard zero-shot benchmark
- **Method:** 23 datasets and non-leaking corpus
- **Findings:** 17 baselines compared
- **Limits:** Leaderboard resolution later questioned

### \cite{shchur2025fev} — [fev-bench: A Realistic Benchmark for Time Series Forecasting](https://arxiv.org/abs/2509.26468) (2025)

- **Question:** Realistic, rigorous benchmark
- **Method:** 100 tasks with bootstrap intervals
- **Findings:** Reports win rates and skill scores
- **Limits:** Abstract reports no ranking

### \cite{qiao2026its} — [It's TIME: Towards the Next Generation of Time Series Forecasting Benchmarks](https://arxiv.org/abs/2602.12147) (2026)

- **Question:** Fix benchmark data and task design
- **Method:** 50 new datasets, 12 TSFMs
- **Findings:** Pattern-level analysis
- **Limits:** Freshness decays as models retrain

### \cite{meyer2025rethinking} — [Rethinking Evaluation in the Era of Time Series Foundation Models: (Un)known Information Leakage Challenges](https://arxiv.org/abs/2510.13654) (2025)

- **Question:** Does leakage affect evaluation?
- **Method:** Review of evaluation practice
- **Findings:** Two leakage types identified
- **Limits:** Position paper, size of effect not given

### \cite{li2026tsfmaudit} — [TSFMAudit: Data Contamination Auditing in Forecasting Time Series Foundation Models](https://arxiv.org/abs/2605.26161) (2026)

- **Question:** Detect contaminated datasets
- **Method:** Adaptation-dynamics probe, 6 TSFMs, 187 datasets
- **Findings:** Contamination shows as unusually fast adaptation
- **Limits:** Abstract gives no accuracy figure

### \cite{yang2026how} — [How much does pretraining contamination help time series foundation models?](https://arxiv.org/abs/2611.35071) (2026)

- **Question:** How large is the leakage effect?
- **Method:** Membership comparison and planted copies
- **Findings:** Gap bounded near 5 to 6% on rain gauges, exact copies need 8 to 80 exposures
- **Limits:** One audited benchmark (authors)

### \cite{sikder2026what} — [What a Forecasting Leaderboard Can Establish: Resolution Reporting for Zero-Shot Time-Series Models](https://arxiv.org/abs/2611.31619) (2026)

- **Question:** What can leaderboards resolve?
- **Method:** Resolution analysis of public boards
- **Findings:** Most top ranks are not separable
- **Limits:** Very recent, unreviewed

### \cite{zhang2026beyond} — [Beyond Static Leaderboards: Capability-Focused Evaluation with Structural Diversity for Time Series Foundation Models](https://arxiv.org/abs/2610.26251) (2026)

- **Question:** Move beyond one score
- **Method:** Structure-based resampled evaluation
- **Findings:** Per-feature strengths, better conditional selection
- **Limits:** Uses augmented data

### \cite{wang2026do} — [Do Time Series Foundation Model Benchmarks Hide Regime-Dependent Failures? Evidence from Traffic Speed Forecasting](https://arxiv.org/abs/2606.18367) (2026)

- **Question:** Do averages hide failures?
- **Method:** Regime-stratified traffic evaluation
- **Findings:** Sharp error and coverage failure at transitions
- **Limits:** Three models, traffic only

### \cite{karaouli2025how} — [How Foundational are Foundation Models for Time Series Forecasting?](https://arxiv.org/abs/2510.00742) (2025)

- **Question:** Are TSFMs really foundational?
- **Method:** Zero-shot and fine-tuning tests
- **Findings:** Tied to pretraining domains, gains not worth size consistently
- **Limits:** Abstract gives no scale of study

### \cite{jerome2026when} — [When Do Foundation Models Pay Off? A Break-Even Analysis of Pretrained Time Series Forecasters](https://arxiv.org/abs/2607.04919) (2026)

- **Question:** When does an FM pay off?
- **Method:** 30 datasets, six training sizes
- **Findings:** FMs win on 16, LoRA rarely helps
- **Limits:** Three FMs, benchmark-scale only

### \cite{wang2025frequency} — [Frequency Matters: When Time Series Foundation Models Fail Under Spectral Shift](https://arxiv.org/abs/2511.05619) (2025)

- **Question:** Why do TSFMs fail in industry?
- **Method:** Gaming task and synthetic spectra
- **Findings:** Unseen frequency bands degrade accuracy
- **Limits:** One industrial case

### \cite{choi2026when} — [When Time Series Foundation Models Fail Under Cross-Channel Dependence](https://arxiv.org/abs/2611.39397) (2026)

- **Question:** Do TSFMs use cross-channel data?
- **Method:** Synthetic and real controlled tests
- **Findings:** Underuse and spurious influence, model-dependent
- **Limits:** Very recent, unreviewed

### \cite{adler2025beyond} — [Beyond Accuracy: Are Time Series Foundation Models Well-Calibrated?](https://arxiv.org/abs/2510.16060) (2025)

- **Question:** Are TSFMs calibrated?
- **Method:** Five TSFMs, two baselines
- **Findings:** Better calibrated than baselines
- **Limits:** Baseline set is small

### \cite{decker2026evaluating} — [Evaluating Uncertainty Calibration in Probabilistic Time Series Foundation Models](https://arxiv.org/abs/2611.03592) (2026)

- **Question:** Finer-grained calibration
- **Method:** Horizon-wise and conditional framework
- **Findings:** Systematic miscalibration, partly fixable
- **Limits:** Very recent, unreviewed

### \cite{boileau2025towards} — [Towards Interpretable Time Series Foundation Models](https://arxiv.org/abs/2507.07439) (2025)

- **Question:** Interpretable small models
- **Method:** Distill descriptions into Qwen models
- **Findings:** Models learn trend and noise description
- **Limits:** Synthetic mean-reverting data only

### \cite{bao2026universal} — [Universal Redundancies in Time Series Foundation Models](https://arxiv.org/abs/2602.01605) (2026)

- **Question:** What is redundant inside TSFMs?
- **Method:** Ablation and attribution
- **Findings:** Robust to removing layers, heads linked to parroting
- **Limits:** Transformer TSFMs only

### \cite{auer2025pre} — [Pre-trained Forecasting Models: Strong Zero-Shot Feature Extractors for Time Series Classification](https://arxiv.org/abs/2510.26777) (2025)

- **Question:** Do forecasters give good features?
- **Method:** Frozen embeddings for classification
- **Findings:** Match or beat classification-specific models
- **Limits:** Classification only

### \cite{feofanov2025mantis} — [Mantis: Lightweight Foundation Model for Time Series Classification](https://arxiv.org/abs/2502.15637) (2025)

- **Question:** Foundation model for classification
- **Method:** Contrastive synthetic pretraining
- **Findings:** Leads four dataset collections
- **Limits:** Relies partly on test-time ensembling

### \cite{shyalika2024time} — [Time Series Foundational Models: Their Role in Anomaly Detection and Prediction](https://arxiv.org/abs/2412.19286) (2024)

- **Question:** TSFMs for anomaly tasks
- **Method:** Multi-dataset comparison
- **Findings:** Simpler models often match or win
- **Limits:** 2024-era models

### \cite{rahimikia2025revisiting} — [Re(Visiting) Time Series Foundation Models in Finance](https://arxiv.org/abs/2511.18578) (2025)

- **Question:** TSFMs in finance
- **Method:** Zero-shot, fine-tune and from-scratch
- **Findings:** Off-the-shelf poor, finance-native helps partly
- **Limits:** Daily returns only

### \cite{hornek2025benchmarking} — [Benchmarking Pre-Trained Time Series Models for Electricity Price Forecasting](https://arxiv.org/abs/2506.08113) (2025)

- **Question:** TSFMs for electricity prices
- **Method:** Six models, five markets, 2024
- **Findings:** MSTL not statistically beaten
- **Limits:** One year, one-day horizon

## 12. BibTeX bibliography

```bibtex
@misc{zhang2023self,
  author        = {Zhang, Kexin and Wen, Qingsong and Zhang, Chaoli and Cai, Rongyao and Jin, Ming and Liu, Yong and Zhang, James and Liang, Yuxuan and Pang, Guansong and Song, Dongjin and Pan, Shirui},
  title         = {{Self-Supervised Learning for Time Series Analysis: Taxonomy, Progress, and Prospects}},
  year          = {2023},
  eprint        = {2306.10125},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2306.10125}
}

@misc{jin2023large,
  author        = {Jin, Ming and Kong, Yaxuan and Liang, Yuxuan and Zhang, Chaoli and Xue, Siqiao and Wang, Xue and Zhang, James and Wang, Yi and Chen, Haifeng and Li, Xiaoli and Tseng, Vincent S. and Zheng, Yu and Chen, Lei and Xiong, Hui and Pan, Shirui and Wen, Qingsong},
  title         = {{Large Models for Time Series and Spatio-Temporal Data: A Survey and Outlook}},
  year          = {2023},
  eprint        = {2310.10196},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2310.10196}
}

@misc{zhang2024large,
  author        = {Zhang, Xiyuan and Chowdhury, Ranak Roy and Gupta, Rajesh K. and Shang, Jingbo},
  title         = {{Large Language Models for Time Series: A Survey}},
  year          = {2024},
  eprint        = {2402.01801},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2402.01801}
}

@misc{liang2024foundation,
  author        = {Liang, Yuxuan and Wen, Haomin and Nie, Yuqi and Jiang, Yushan and Jin, Ming and Song, Dongjin and Pan, Shirui and Wen, Qingsong},
  title         = {{Foundation Models for Time Series Analysis: A Tutorial and Survey}},
  year          = {2024},
  eprint        = {2403.14735},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2403.14735}
}

@misc{kottapalli2025foundation,
  author        = {Kottapalli, Siva Rama Krishna and Hubli, Karthik and Chandrashekhara, Sandeep and Jain, Garima and Hubli, Sunayana and Botla, Gayathri and Doddaiah, Ramesh},
  title         = {{Foundation Models for Time Series: A Survey}},
  year          = {2025},
  eprint        = {2504.04011},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2504.04011}
}

@misc{chang2025a,
  author        = {Chang, Ching and Shi, Yidan and Cao, Defu and Yang, Wei and Hwang, Jeehyun and Wang, Haixin and Pang, Jiacheng and Wang, Wei and Liu, Yan and Peng, Wen-Chih and Chen, Tien-Fu},
  title         = {{A Survey of Reasoning and Agentic Systems in Time Series with Large Language Models}},
  year          = {2025},
  eprint        = {2509.11575},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2509.11575}
}

@misc{xie2026a,
  author        = {Xie, Shifeng and Odonnat, Ambroise and Xiao, Zehao and Zan, Lei and Tiomoko, Malik and Pan, Lujia and Palpanas, Themis and Oreshkin, Boris N. and Liu, Chenghao and Zhang, Keli},
  title         = {{A Survey of Post-Training in Time Series Foundation Models}},
  year          = {2026},
  eprint        = {2607.20002},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2607.20002}
}

@misc{kong2026tracing,
  author        = {Kong, Delun and Ling, Wanyun and Liu, Chenxi and Li, Ziyue},
  title         = {{Tracing the Evidence Behind Zero-Shot Time-Series Forecasting: A Source-First Taxonomy and Audit Framework}},
  year          = {2026},
  eprint        = {2609.21425},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2609.21425}
}

@misc{oreshkin2019n,
  author        = {Oreshkin, Boris N. and Carpov, Dmitri and Chapados, Nicolas and Bengio, Yoshua},
  title         = {{N-BEATS: Neural basis expansion analysis for interpretable time series forecasting}},
  year          = {2019},
  eprint        = {1905.10437},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/1905.10437}
}

@misc{yue2021ts2vec,
  author        = {Yue, Zhihan and Wang, Yujing and Duan, Juanyong and Yang, Tianmeng and Huang, Congrui and Tong, Yunhai and Xu, Bixiong},
  title         = {{TS2Vec: Towards Universal Representation of Time Series}},
  year          = {2021},
  eprint        = {2106.10466},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2106.10466}
}

@misc{zeng2022are,
  author        = {Zeng, Ailing and Chen, Muxi and Zhang, Lei and Xu, Qiang},
  title         = {{Are Transformers Effective for Time Series Forecasting?}},
  year          = {2022},
  eprint        = {2205.13504},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2205.13504}
}

@misc{nie2022a,
  author        = {Nie, Yuqi and Nguyen, Nam H. and Sinthong, Phanwadee and Kalagnanam, Jayant},
  title         = {{A Time Series is Worth 64 Words: Long-term Forecasting with Transformers}},
  year          = {2022},
  eprint        = {2211.14730},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2211.14730}
}

@misc{zhou2023one,
  author        = {Zhou, Tian and Niu, PeiSong and Wang, Xue and Sun, Liang and Jin, Rong},
  title         = {{One Fits All:Power General Time Series Analysis by Pretrained LM}},
  year          = {2023},
  eprint        = {2302.11939},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2302.11939}
}

@misc{gruver2023large,
  author        = {Gruver, Nate and Finzi, Marc and Qiu, Shikai and Wilson, Andrew Gordon},
  title         = {{Large Language Models Are Zero-Shot Time Series Forecasters}},
  year          = {2023},
  eprint        = {2310.07820},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2310.07820}
}

@misc{jin2023time,
  author        = {Jin, Ming and Wang, Shiyu and Ma, Lintao and Chu, Zhixuan and Zhang, James Y. and Shi, Xiaoming and Chen, Pin-Yu and Liang, Yuxuan and Li, Yuan-Fang and Pan, Shirui and Wen, Qingsong},
  title         = {{Time-LLM: Time Series Forecasting by Reprogramming Large Language Models}},
  year          = {2023},
  eprint        = {2310.01728},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2310.01728}
}

@misc{tan2024are,
  author        = {Tan, Mingtian and Merrill, Mike A. and Gupta, Vinayak and Althoff, Tim and Hartvigsen, Thomas},
  title         = {{Are Language Models Actually Useful for Time Series Forecasting?}},
  year          = {2024},
  eprint        = {2406.16964},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2406.16964}
}

@misc{merrill2024language,
  author        = {Merrill, Mike A. and Tan, Mingtian and Gupta, Vinayak and Hartvigsen, Tom and Althoff, Tim},
  title         = {{Language Models Still Struggle to Zero-shot Reason about Time Series}},
  year          = {2024},
  eprint        = {2404.11757},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  url           = {https://arxiv.org/abs/2404.11757}
}

@misc{garza2023timegpt,
  author        = {Garza, Azul and Challu, Cristian and Mergenthaler-Canseco, Max},
  title         = {{TimeGPT-1}},
  year          = {2023},
  eprint        = {2310.03589},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2310.03589}
}

@misc{das2023a,
  author        = {Das, Abhimanyu and Kong, Weihao and Sen, Rajat and Zhou, Yichen},
  title         = {{A decoder-only foundation model for time-series forecasting}},
  year          = {2023},
  eprint        = {2310.10688},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  url           = {https://arxiv.org/abs/2310.10688}
}

@misc{rasul2023lag,
  author        = {Rasul, Kashif and Ashok, Arjun and Williams, Andrew Robert and Ghonia, Hena and Bhagwatkar, Rishika and Khorasani, Arian and Bayazi, Mohammad Javad Darvishi and Adamopoulos, George and Riachi, Roland and Hassen, Nadhir and Bilo{\v s}, Marin and Garg, Sahil and Schneider, Anderson and Chapados, Nicolas and Drouin, Alexandre and Zantedeschi, Valentina and Nevmyvaka, Yuriy and Rish, Irina},
  title         = {{Lag-Llama: Towards Foundation Models for Probabilistic Time Series Forecasting}},
  year          = {2023},
  eprint        = {2310.08278},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2310.08278}
}

@misc{ansari2024chronos,
  author        = {Ansari, Abdul Fatir and Stella, Lorenzo and Turkmen, Caner and Zhang, Xiyuan and Mercado, Pedro and Shen, Huibin and Shchur, Oleksandr and Rangapuram, Syama Sundar and Arango, Sebastian Pineda and Kapoor, Shubham and Zschiegner, Jasper and Maddix, Danielle C. and Wang, Hao and Mahoney, Michael W. and Torkkola, Kari and Wilson, Andrew Gordon and Bohlke-Schneider, Michael and Wang, Yuyang},
  title         = {{Chronos: Learning the Language of Time Series}},
  year          = {2024},
  eprint        = {2403.07815},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2403.07815}
}

@misc{woo2024unified,
  author        = {Woo, Gerald and Liu, Chenghao and Kumar, Akshat and Xiong, Caiming and Savarese, Silvio and Sahoo, Doyen},
  title         = {{Unified Training of Universal Time Series Forecasting Transformers}},
  year          = {2024},
  eprint        = {2402.02592},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2402.02592}
}

@misc{goswami2024moment,
  author        = {Goswami, Mononito and Szafer, Konrad and Choudhry, Arjun and Cai, Yifu and Li, Shuo and Dubrawski, Artur},
  title         = {{MOMENT: A Family of Open Time-series Foundation Models}},
  year          = {2024},
  eprint        = {2402.03885},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2402.03885}
}

@misc{ekambaram2024tiny,
  author        = {Ekambaram, Vijay and Jati, Arindam and Dayama, Pankaj and Mukherjee, Sumanta and Nguyen, Nam H. and Gifford, Wesley M. and Reddy, Chandra and Kalagnanam, Jayant},
  title         = {{Tiny Time Mixers (TTMs): Fast Pre-trained Models for Enhanced Zero/Few-Shot Forecasting of Multivariate Time Series}},
  year          = {2024},
  eprint        = {2401.03955},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2401.03955}
}

@misc{liu2024timer,
  author        = {Liu, Yong and Zhang, Haoran and Li, Chenyu and Huang, Xiangdong and Wang, Jianmin and Long, Mingsheng},
  title         = {{Timer: Generative Pre-trained Transformers Are Large Time Series Models}},
  year          = {2024},
  eprint        = {2402.02368},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2402.02368}
}

@misc{gao2024units,
  author        = {Gao, Shanghua and Koker, Teddy and Queen, Owen and Hartvigsen, Thomas and Tsiligkaridis, Theodoros and Zitnik, Marinka},
  title         = {{UniTS: A Unified Multi-Task Time Series Model}},
  year          = {2024},
  eprint        = {2403.00131},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2403.00131}
}

@misc{shi2024time,
  author        = {Shi, Xiaoming and Wang, Shiyu and Nie, Yuqi and Li, Dianqi and Ye, Zhou and Wen, Qingsong and Jin, Ming},
  title         = {{Time-MoE: Billion-Scale Time Series Foundation Models with Mixture of Experts}},
  year          = {2024},
  eprint        = {2409.16040},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2409.16040}
}

@misc{chen2024visionts,
  author        = {Chen, Mouxiang and Shen, Lefei and Li, Zhuo and Wang, Xiaoyun Joy and Sun, Jianling and Liu, Chenghao},
  title         = {{VisionTS: Visual Masked Autoencoders Are Free-Lunch Zero-Shot Time Series Forecasters}},
  year          = {2024},
  eprint        = {2408.17253},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV},
  url           = {https://arxiv.org/abs/2408.17253}
}

@misc{hoo2025from,
  author        = {Hoo, Shi Bin and M{\"u}ller, Samuel and Salinas, David and Hutter, Frank},
  title         = {{From Tables to Time: Extending TabPFN-v2 to Time Series Forecasting}},
  year          = {2025},
  eprint        = {2501.02945},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2501.02945}
}

@misc{auer2025tirex,
  author        = {Auer, Andreas and Podest, Patrick and Klotz, Daniel and B{\"o}ck, Sebastian and Klambauer, G{\"u}nter and Hochreiter, Sepp},
  title         = {{TiRex: Zero-Shot Forecasting Across Long and Short Horizons with Enhanced In-Context Learning}},
  year          = {2025},
  eprint        = {2505.23719},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2505.23719}
}

@misc{liu2025sundial,
  author        = {Liu, Yong and Qin, Guo and Shi, Zhiyuan and Chen, Zhi and Yang, Caiyin and Huang, Xiangdong and Wang, Jianmin and Long, Mingsheng},
  title         = {{Sundial: A Family of Highly Capable Time Series Foundation Models}},
  year          = {2025},
  eprint        = {2502.00816},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2502.00816}
}

@misc{cohen2025this,
  author        = {Cohen, Ben and Khwaja, Emaad and Doubli, Youssef and Lemaachi, Salahidine and Lettieri, Chris and Masson, Charles and Miccinilli, Hugo and Ram{\'e}, Elise and Ren, Qiqi and Rostamizadeh, Afshin and Terrail, Jean Ogier du and Toon, Anna-Monica and Wang, Kan and Xie, Stephan and Xu, Zongzhe and Zhukova, Viktoriya and Asker, David and Talwalkar, Ameet and Abou-Amal, Othmane},
  title         = {{This Time is Different: An Observability Perspective on Time Series Foundation Models}},
  year          = {2025},
  eprint        = {2505.14766},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2505.14766}
}

@misc{ansari2025chronos,
  author        = {Ansari, Abdul Fatir and Shchur, Oleksandr and K{\"u}ken, Jaris and Auer, Andreas and Han, Boran and Mercado, Pedro and Rangapuram, Syama Sundar and Shen, Huibin and Stella, Lorenzo and Zhang, Xiyuan and Goswami, Mononito and Kapoor, Shubham and Maddix, Danielle C. and Guerron, Pablo and Hu, Tony and Yin, Junming and Erickson, Nick and Desai, Prateek Mutalik and Wang, Hao and Rangwala, Huzefa and Karypis, George and Wang, Yuyang and Bohlke-Schneider, Michael},
  title         = {{Chronos-2: From Univariate to Universal Forecasting}},
  year          = {2025},
  eprint        = {2510.15821},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2510.15821}
}

@misc{liu2025moirai,
  author        = {Liu, Chenghao and Aksu, Taha and Liu, Juncheng and Liu, Xu and Yan, Hanshu and Pham, Quang and Savarese, Silvio and Sahoo, Doyen and Xiong, Caiming and Li, Junnan},
  title         = {{Moirai 2.0: When Less Is More for Time Series Forecasting}},
  year          = {2025},
  eprint        = {2511.11698},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2511.11698}
}

@misc{podest2026tirex,
  author        = {Podest, Patrick and Pichler, Marco and B{\"u}rger, Elias and Z{\'o}lyomi, Levente and Voggenberger, Bernhard and Berghammer, Wilhelm and Klotz, Daniel and B{\"o}ck, Sebastian and Klambauer, G{\"u}nter and Hochreiter, Sepp},
  title         = {{TiRex-2: Generalizing TiRex to Multivariate Data and Streaming}},
  year          = {2026},
  eprint        = {2607.01204},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2607.01204}
}

@misc{moroshan2025tempopfn,
  author        = {Moroshan, Vladyslav and Siems, Julien and Zela, Arber and Carstensen, Timur and Hutter, Frank},
  title         = {{TempoPFN: Synthetic Pre-training of Linear RNNs for Zero-shot Time Series Forecasting}},
  year          = {2025},
  eprint        = {2510.25502},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2510.25502}
}

@misc{yao2024towards,
  author        = {Yao, Qingren and Yang, Chao-Han Huck and Jiang, Renhe and Liang, Yuxuan and Jin, Ming and Pan, Shirui},
  title         = {{Towards Neural Scaling Laws for Time Series Foundation Models}},
  year          = {2024},
  eprint        = {2410.12360},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2410.12360}
}

@misc{chakraborty2025scaling,
  author        = {Chakraborty, Sanjay and Delibasoglu, Ibrahim and Heintz, Fredrik},
  title         = {{Scaling Transformers for Time Series Forecasting: Do Pretrained Large Models Outperform Small-Scale Alternatives?}},
  year          = {2025},
  eprint        = {2507.02907},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2507.02907}
}

@misc{das2024in,
  author        = {Das, Abhimanyu and Faw, Matthew and Sen, Rajat and Zhou, Yichen},
  title         = {{In-Context Fine-Tuning for Time-Series Foundation Models}},
  year          = {2024},
  eprint        = {2410.24087},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2410.24087}
}

@misc{auer2025zero,
  author        = {Auer, Andreas and Parthipan, Raghul and Mercado, Pedro and Ansari, Abdul Fatir and Stella, Lorenzo and Wang, Bernie and Bohlke-Schneider, Michael and Rangapuram, Syama Sundar},
  title         = {{Zero-Shot Time Series Forecasting with Covariates via In-Context Learning}},
  year          = {2025},
  eprint        = {2506.03128},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2506.03128}
}

@misc{gupta2024low,
  author        = {Gupta, Divij and Bhatti, Anubhav and Parmar, Suraj and Dan, Chen and Liu, Yuwei and Shen, Bingjie and Lee, San},
  title         = {{Low-Rank Adaptation of Time Series Foundational Models for Out-of-Domain Modality Forecasting}},
  year          = {2024},
  eprint        = {2405.10216},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2405.10216}
}

@misc{lee2026adapting,
  author        = {Lee, Thomas L. and Ponti, Edoardo M. and Storkey, Amos},
  title         = {{Adapting Time Series Foundation Models through Data Mixtures}},
  year          = {2026},
  eprint        = {2603.02840},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2603.02840}
}

@misc{zhang2024timeraf,
  author        = {Zhang, Huanyu and Xu, Chang and Zhang, Yi-Fan and Zhang, Zhang and Wang, Liang and Bian, Jiang and Tan, Tieniu},
  title         = {{TimeRAF: Retrieval-Augmented Foundation model for Zero-shot Time Series Forecasting}},
  year          = {2024},
  eprint        = {2412.20810},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2412.20810}
}

@misc{dange2025tfmadapter,
  author        = {Dange, Afrin and Sarawagi, Sunita},
  title         = {{TFMAdapter: Lightweight Instance-Level Adaptation of Foundation Models for Forecasting with Covariates}},
  year          = {2025},
  eprint        = {2509.13906},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2509.13906}
}

@misc{li2026distilling,
  author        = {Li, Yuqi and Ding, Kuiye and Yang, Chuanguang and Chen, Szu-Yu and Tian, Yingli},
  title         = {{Distilling Time Series Foundation Models for Efficient Forecasting}},
  year          = {2026},
  eprint        = {2601.12785},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2601.12785}
}

@misc{li2026timerft,
  author        = {Li, Siyang and Chen, Yize and Zhu, Zijie and Pan, Yuxin and Guo, Yan and Huang, Ming and Xiong, Hui},
  title         = {{TimeRFT: Stimulating Generalizable Time Series Forecasting for TSFMs via Reinforcement Finetuning}},
  year          = {2026},
  eprint        = {2605.00015},
  archivePrefix = {arXiv},
  primaryClass  = {eess.SP},
  url           = {https://arxiv.org/abs/2605.00015}
}

@misc{qiu2024tfb,
  author        = {Qiu, Xiangfei and Hu, Jilin and Zhou, Lekui and Wu, Xingjian and Du, Junyang and Zhang, Buang and Guo, Chenjuan and Zhou, Aoying and Jensen, Christian S. and Sheng, Zhenli and Yang, Bin},
  title         = {{TFB: Towards Comprehensive and Fair Benchmarking of Time Series Forecasting Methods}},
  year          = {2024},
  eprint        = {2403.20150},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2403.20150}
}

@misc{aksu2024gift,
  author        = {Aksu, Taha and Woo, Gerald and Liu, Juncheng and Liu, Xu and Liu, Chenghao and Savarese, Silvio and Xiong, Caiming and Sahoo, Doyen},
  title         = {{GIFT-Eval: A Benchmark For General Time Series Forecasting Model Evaluation}},
  year          = {2024},
  eprint        = {2410.10393},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2410.10393}
}

@misc{shchur2025fev,
  author        = {Shchur, Oleksandr and Ansari, Abdul Fatir and Turkmen, Caner and Stella, Lorenzo and Erickson, Nick and Guerron, Pablo and Bohlke-Schneider, Michael and Wang, Yuyang},
  title         = {{fev-bench: A Realistic Benchmark for Time Series Forecasting}},
  year          = {2025},
  eprint        = {2509.26468},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2509.26468}
}

@misc{qiao2026its,
  author        = {Qiao, Zhongzheng and Pan, Sheng and Wang, Anni and Zhukova, Viktoriya and Liu, Yong and Jiang, Xudong and Wen, Qingsong and Long, Mingsheng and Jin, Ming and Liu, Chenghao},
  title         = {{It's TIME: Towards the Next Generation of Time Series Forecasting Benchmarks}},
  year          = {2026},
  eprint        = {2602.12147},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2602.12147}
}

@misc{meyer2025rethinking,
  author        = {Meyer, Marcel and Kaltenpoth, Sascha and Zalipski, Kevin and M{\"u}ller, Oliver},
  title         = {{Rethinking Evaluation in the Era of Time Series Foundation Models: (Un)known Information Leakage Challenges}},
  year          = {2025},
  eprint        = {2510.13654},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2510.13654}
}

@misc{li2026tsfmaudit,
  author        = {Li, Hongkai and Xie, Shifeng and Shen, Lefei and Li, Zhuo and Chen, Mouxiang and Zhang, Xiaobin and Fu, Han and Sun, Jianling and Ren, Xiaoxue and Liu, Chenghao},
  title         = {{TSFMAudit: Data Contamination Auditing in Forecasting Time Series Foundation Models}},
  year          = {2026},
  eprint        = {2605.26161},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2605.26161}
}

@misc{yang2026how,
  author        = {Yang, Runshi and Sehgal, Jyotsna and Bayati, Khashayar},
  title         = {{How much does pretraining contamination help time series foundation models?}},
  year          = {2026},
  eprint        = {2611.35071},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2611.35071}
}

@misc{sikder2026what,
  author        = {Sikder, Arya and Pillutla, Sriram},
  title         = {{What a Forecasting Leaderboard Can Establish: Resolution Reporting for Zero-Shot Time-Series Models}},
  year          = {2026},
  eprint        = {2611.31619},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2611.31619}
}

@misc{zhang2026beyond,
  author        = {Zhang, Hongyin and Xiang, Mingyi and Chen, Rongzhao and Wang, Yankai and Qiao, Jialin and Huang, Xiangdong and Ding, Xiaoou and Wang, Chen and Pei, Zhongyi and Wang, Jianmin},
  title         = {{Beyond Static Leaderboards: Capability-Focused Evaluation with Structural Diversity for Time Series Foundation Models}},
  year          = {2026},
  eprint        = {2610.26251},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2610.26251}
}

@misc{wang2026do,
  author        = {Wang, Yingshuo and Sun, Xian and Kong, Lingdong and Gao, Wei and Li, Yanhang and Fan, Zhichao and Zhuang, Zexin},
  title         = {{Do Time Series Foundation Model Benchmarks Hide Regime-Dependent Failures? Evidence from Traffic Speed Forecasting}},
  year          = {2026},
  eprint        = {2606.18367},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2606.18367}
}

@misc{karaouli2025how,
  author        = {Karaouli, Nouha and Coquenet, Denis and Fromont, Elisa and Mermillod, Martial and Reyboz, Marina},
  title         = {{How Foundational are Foundation Models for Time Series Forecasting?}},
  year          = {2025},
  eprint        = {2510.00742},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2510.00742}
}

@misc{jerome2026when,
  author        = {Jerome, Nicholas Tan and Simon, Frank},
  title         = {{When Do Foundation Models Pay Off? A Break-Even Analysis of Pretrained Time Series Forecasters}},
  year          = {2026},
  eprint        = {2607.04919},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2607.04919}
}

@misc{wang2025frequency,
  author        = {Wang, Tianze and Ennadir, Sofiane and Pertoft, John and Gandler, Gabriela Zarzar and Cao, Lele and Senane, Zineb and Katsarou, Styliani and Asadi, Sahar and Karlsson, Axel and Smirnov, Oleg},
  title         = {{Frequency Matters: When Time Series Foundation Models Fail Under Spectral Shift}},
  year          = {2025},
  eprint        = {2511.05619},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2511.05619}
}

@misc{choi2026when,
  author        = {Choi, Jinmyeong and Jang, Jinkwan and Lee, Seul and Kim, Taesup},
  title         = {{When Time Series Foundation Models Fail Under Cross-Channel Dependence}},
  year          = {2026},
  eprint        = {2611.39397},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2611.39397}
}

@misc{adler2025beyond,
  author        = {Adler, Coen and Chang, Yuxin and Draxler, Felix and Abdi, Samar and Smyth, Padhraic},
  title         = {{Beyond Accuracy: Are Time Series Foundation Models Well-Calibrated?}},
  year          = {2025},
  eprint        = {2510.16060},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2510.16060}
}

@misc{decker2026evaluating,
  author        = {Decker, Thomas and Tresp, Volker},
  title         = {{Evaluating Uncertainty Calibration in Probabilistic Time Series Foundation Models}},
  year          = {2026},
  eprint        = {2611.03592},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2611.03592}
}

@misc{boileau2025towards,
  author        = {Boileau, Matthieu and Helluy, Philippe and Pawlus, Jeremy and Vyetrenko, Svitlana},
  title         = {{Towards Interpretable Time Series Foundation Models}},
  year          = {2025},
  eprint        = {2507.07439},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  url           = {https://arxiv.org/abs/2507.07439}
}

@misc{bao2026universal,
  author        = {Bao, Anthony and Vattikuti, Venkata Hasith and Lai, Jeffrey and Gilpin, William},
  title         = {{Universal Redundancies in Time Series Foundation Models}},
  year          = {2026},
  eprint        = {2602.01605},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2602.01605}
}

@misc{auer2025pre,
  author        = {Auer, Andreas and Klotz, Daniel and B{\"o}ck, Sebastinan and Hochreiter, Sepp},
  title         = {{Pre-trained Forecasting Models: Strong Zero-Shot Feature Extractors for Time Series Classification}},
  year          = {2025},
  eprint        = {2510.26777},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2510.26777}
}

@misc{feofanov2025mantis,
  author        = {Feofanov, Vasilii and Wen, Songkang and Xie, Shifeng and Roschmann, Simon and Alonso, Marius and Guo, Hongbo and Ilbert, Romain and Tiomoko, Malik and Bouniot, Quentin and Akata, Zeynep and Pan, Lujia and Zhang, Jianfeng and Redko, Ievgen},
  title         = {{Mantis: Lightweight Foundation Model for Time Series Classification}},
  year          = {2025},
  eprint        = {2502.15637},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2502.15637}
}

@misc{shyalika2024time,
  author        = {Shyalika, Chathurangi and Bagga, Harleen Kaur and Bhatt, Ahan and Prasad, Renjith and Ghazo, Alaa Al and Sheth, Amit},
  title         = {{Time Series Foundational Models: Their Role in Anomaly Detection and Prediction}},
  year          = {2024},
  eprint        = {2412.19286},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2412.19286}
}

@misc{rahimikia2025revisiting,
  author        = {Rahimikia, Eghbal and Ni, Hao and Wang, Weiguan},
  title         = {{Re(Visiting) Time Series Foundation Models in Finance}},
  year          = {2025},
  eprint        = {2511.18578},
  archivePrefix = {arXiv},
  primaryClass  = {q-fin.CP},
  url           = {https://arxiv.org/abs/2511.18578}
}

@misc{hornek2025benchmarking,
  author        = {Hornek, Timoth{\'e}e and Sartipi, Amir and Tchappi, Igor and Fridgen, Gilbert},
  title         = {{Benchmarking Pre-Trained Time Series Models for Electricity Price Forecasting}},
  year          = {2025},
  eprint        = {2506.08113},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2506.08113}
}
```
