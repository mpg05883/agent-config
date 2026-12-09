# LLM-, vision-, tabular-based and multi-task foundation models for time series (as of 2026-12-08)

Depth tags: (full text) = body read, with truncation noted in the papers file; (abstract) = abstract only; (search result) = search-tool summary of a page I did not open, so check before quoting. Fetched pages were summarized by a fetch tool. Numbers from different papers are NOT comparable unless stated. Paper records: llm_vision_multitask_papers.md.

## How do these approaches differ from time-series-native forecasting models?

### Takeaway
Reuse approaches change the series into the input of a model trained on something else (LLM tokens or embeddings, an image, a table) and train little or nothing on time series. General multi-task models such as MOMENT are time-series-native but pre-train an encoder on reconstruction so that task heads can serve several tasks.

### Cited Findings
**Where they sit in survey taxonomies**
- Liang et al. list "LLM-repurposed" (e.g. Time-LLM) as an architecture class beside encoder, decoder, MLP and diffusion designs (full text, via survey notes) — [arXiv 2403.14735](https://arxiv.org/html/2403.14735v3)
- Time-LLM (reprogramming a language model for forecasting) is an ICLR 2024 poster; method not read here — [OpenReview](https://openreview.net/forum?id=Unb5CVPtae)

**LLM reuse**
- Tan et al. study three representative LLM-based forecasters: OneFitsAll/GPT4TS (GPT-2), Time-LLM (LLaMA) and CALF (GPT-2) (full text) — [arXiv 2406.16964](https://arxiv.org/html/2406.16964)

**Vision reuse: VisionTS (ICML 2025)** (full text) — [arXiv 2408.17253](https://arxiv.org/html/2408.17253)
- The look-back window is cut into period-length segments, stacked into a 2D matrix, rendered as a grayscale image; an ImageNet-pretrained masked autoencoder (MAE-Base, 112M parameters) fills in the masked part, which is the forecast.
- Zero-shot uses no time series training; only context length is tuned on validation data. "Full-shot" fine-tunes only layer-norm layers.
- Zero-shot long-term forecasting, six datasets chosen to avoid Moirai pretraining overlap: average MSE 0.309 vs Moirai-Base 0.310, Moirai-Small 0.327, Moirai-Large 0.329. The margin over the best Moirai size is negligible.
- Ranked first on GIFT-Eval normalized MASE at the paper's own cutoff (a dated snapshot, not a current rank).
- Limits: depends on choosing the period (setting P=1 on ETT raises average MSE from 0.344 to 0.559); channel-independent; point forecasts only.

**Tabular reuse: TabPFN-TS (TMLR)** (full text) — [arXiv 2501.02945](https://arxiv.org/html/2501.02945)
- Each time step becomes a table row of time index, calendar and FFT-derived seasonal features; the history is the in-context training table and future rows are queries. No lag features. TabPFN-v2 was pretrained on synthetic tabular tasks only, with no time series fine-tuning.
- GIFT-Eval (univariate): close behind TiRex, Toto-1.0 and Moirai-2, roughly on par with TimesFM-2.0 and Chronos-Bolt, with 11M parameters.
- fev-bench, 28 tasks with known future covariates: strongest overall, ahead of Chronos-Bolt, TiRex and Toto-1.0.
- Limits: about 30x the inference time of Chronos-Bolt-Base and TimesFM-2.0; context capped at 4,096 points; does not extrapolate trends beyond the observed range; covariates must be known for the future.

**General multi-task (time-series-native): MOMENT (ICML 2024)** (full text) — [arXiv 2402.03885](https://arxiv.org/html/2402.03885v3)
- Transformer encoder, univariate (channel-independent), fixed input length 512, 8-point patches, about 40M / 125M / 385M parameters, randomly initialized (not an LLM).
- Pre-trained by masked-patch reconstruction on the "Time Series Pile", which includes the training splits of forecasting (Informer sets, Monash), classification (UCR/UEA) and anomaly (TSB-UAD) collections.
- Zero-shot short-horizon forecasting (M3/M4, sMAPE) is its weakest area: Theta and ETS beat the deep models.

### Inferences
| Family | Input | Pre-training data | Main appeal | Main cost |
|---|---|---|---|---|
| Native forecaster | series patches or tokens | time series (real or synthetic) | fast, forecasting-tuned | one task by design |
| LLM reuse | patches mapped into an LLM | text, then time series training of adapters | path to text plus series | compute; weak ablation evidence |
| Vision reuse | series drawn as image | ImageNet | no time series training | period choice, point-only, univariate |
| Tabular reuse | feature table | synthetic tables | covariates, small model | slow per series |
| Multi-task encoder | series patches | time series, reconstruction | one backbone, many heads | weaker than specialists |

- The table is my synthesis. TabPFN-TS and VisionTS show that competitive zero-shot forecasting does not require time series pretraining in the settings they tested. That is different from showing they beat the current best native models.
- MOMENT's classification and anomaly results are not pure transfer to unseen collections, because training splits of those collections were in pretraining.

### Gaps
- UniTS, GPT4TS, LLMTime, Chronos, TimesFM and other primary method papers were not opened. VisionTS++ and newer tabular forecasters (late 2026) were not searched.
- No source retrieved compares vision, tabular, LLM and current native models under one protocol.
- TabPFN-TS numeric scores were not retrieved, only relative positions.

## What is the evidence for and against LLM reuse?

### Takeaway
The strongest controlled evidence (Tan et al., NeurIPS 2024) is negative for forecasting: removing or replacing the LLM matched or beat three popular LLM forecasters at far lower cost. Counter-evidence exists but is conditional and mostly seen only at search-result depth here; for language-involved tasks such as time series question answering the question is open and current accuracy is modest.

### Cited Findings
**Against** (Tan et al., full text) — [arXiv 2406.16964](https://arxiv.org/html/2406.16964); venue: [NeurIPS 2024 proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/file/6ed5bf446f59e2c6646d23058c86424b-Paper-Conference.pdf)
- Over 13 datasets and two metrics (MAE, MSE), LLM-free ablations beat Time-LLM in 26/26 cases, CALF in 22/26 and OneFitsAll in 19/26.
- Randomly initialized LLM weights did as well as or better than pretrained ones (8 vs 3 wins).
- Shuffling input order hurt LLM models no more than their ablations.
- With 10% of training data there was no LLM advantage (LLaMA and "without LLM" 8 wins each; CALF ablations beat GPT-2 in 12 of 14).
- Cost: Time-LLM about 6,652M parameters vs about 0.55M; 3,003 vs about 2.17 training minutes on Weather.
- Stated scope limits: forecasting only, evenly spaced series; authors suggest LLMs may fit multimodal and textual-reasoning tasks.
- Beyond forecasting: TSB-AD reports that LLM integration into anomaly detection (OneFitsAll) gave unsatisfactory results (full text, parts) — [TSB-AD paper](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf)

**For, or qualifying** (all search result, publication status not checked)
- A 2026 preprint reports pretrained LLM weights give the lowest error on 6/10 datasets in-domain and 6/7 out-of-domain against its ablations, with the benefit depending on data properties (stronger under distribution shift) — [arXiv 2602.14744](https://arxiv.org/html/2602.14744)
- A 2026 preprint finds pretrained initialization reaches a target CRPS in far fewer optimization steps than random initialization, but still needs time series fine-tuning — [arXiv 2605.20449](https://arxiv.org/html/2605.20449v1)
- A study reports that frozen language-pretrained LLMs carry forecasting-relevant information (beat a linear baseline; results differ by LLM) — [arXiv 2501.06386](https://arxiv.org/pdf/2501.06386)
- LLM4TS authors report their pretrained weights are essential in their own ablations — [ACM](https://dl.acm.org/doi/10.1145/3719207)

**Time series reasoning and question answering** (all search result)
- TSAQA (210k samples, 13 domains): best commercial LLM tested zero-shot, Gemini-2.5-Flash, averages 65.08 — [arXiv 2601.23204](https://arxiv.org/abs/2601.23204)
- MMTS-Bench: about 62% accuracy on feature analysis, 55% on temporal reasoning — [alphaXiv 2602.08588](https://www.alphaxiv.org/abs/2602.08588)
- TimeSeriesExam (ICLR 2026 proceedings link) reports models struggle with abstract time series reasoning even on controlled synthetic series — [ICLR 2026 proceedings](https://proceedings.iclr.cc/paper_files/paper/2026/file/8b6dd6597c2edeb9ee62468ccea6f512-Paper-Conference.pdf)
- A timestamp-perturbation audit argues accuracy alone overstates temporal reasoning — [arXiv 2611.34848](https://arxiv.org/pdf/2611.34848)

### Inferences
- Defensible verdict: for numeric forecasting, no good evidence that language knowledge in the LLM drives accuracy in the three audited designs. The result should not be stretched to every LLM method, newer larger LLMs, or text-conditioned tasks.
- "Pretrained beats random init inside the same big network" (some counter-studies) is a weaker claim than "beats a small purpose-built model". A fair rebuttal needs both controls.

### Gaps
- No peer-reviewed rebuttal of Tan et al. with matched protocol was verified. Citation chasing (Semantic Scholar) was not done for lack of tool budget, so stronger counter-evidence may exist.
- Evidence on LLMs that use real side text (news, reports) to improve forecasts was not searched.
- Prompt-only zero-shot LLM forecasting (e.g. LLMTime) was not read directly.

## How mature are non-forecasting tasks?

### Takeaway
Much less mature than forecasting. In anomaly detection and especially classification, simple statistical or random-convolution methods remain hard or impossible to beat reliably, evaluation has known flaws, and imputation and reasoning have thin or weak evidence.

### Cited Findings
**Anomaly detection: TSB-AD (NeurIPS 2024 Datasets and Benchmarks)** (full text: abstract and parts of sections 2, 4, 5) — [paper](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf)
- 1,070 curated series from 40 datasets, 40 algorithms, VUS-PR as the recommended measure.
- Prior literature suffers from flawed datasets, biased measures (including point adjustment, which creates an illusion of progress) and inconsistent practice.
- Statistical methods and simpler architectures often do better than advanced neural networks.
- Foundation models are good on point anomalies but struggle with sequence anomalies.
- The same discussion also says time series foundation models show great promise, with good fine-tuned results and better zero-shot ability than most statistical and neural methods, but flags contamination risk from large pretraining data.
- Newer author-reported claims (search result, unverified): TSFMs outperform traditional baselines on TSB-AD-U ([arXiv 2601.00446](https://arxiv.org/html/2601.00446)); TimeRCD, pretrained on synthetic data, leads most zero-shot settings while conceding simple statistical baselines stay competitive ([arXiv 2509.21190](https://arxiv.org/html/2509.21190)).

**Classification**
- Jain et al. 2026: frozen Reverso (2.6M) and Chronos-Bolt (205M) embeddings vs MiniRocket, MultiRocket, Hydra, Quant on six large MONSTER datasets at 1%, 10%, 100% labels; accuracy. Frozen forecasters were worse than the best non-pretrained baseline in 15 of 17 settings and tied in 2 (full text, partial) — [arXiv 2611.06988](https://arxiv.org/pdf/2611.06988)
- Same study: pretraining beat random-weight copies on 5 of 6 datasets, by up to 23 points. Limits: two forecasters, one random seed per model, accuracy only, fine-tuning on three datasets with two folds (full text, partial) — [arXiv 2611.06988](https://arxiv.org/pdf/2611.06988)
- Its related-work section reports that frozen forecasters matched dedicated classification foundation models on UCR/UEA (Auer et al. 2025, without ROCKET baselines), and that ROCKET features beat Mantis and MOMENT embeddings on 103 UCR datasets with the same TabPFN classifier (O'Rourke et al. 2026). Second-hand; originals not opened — [arXiv 2611.06988](https://arxiv.org/pdf/2611.06988)
- MOMENT on 91 UCR datasets (representations plus SVM): mean accuracy 0.794 vs DTW 0.764, but below TS2Vec, T-Loss, ResNet and FCN; ROCKET not reported (full text) — [arXiv 2402.03885](https://arxiv.org/html/2402.03885v3)

**MOMENT anomaly detection and imputation** (full text) — [arXiv 2402.03885](https://arxiv.org/html/2402.03885v3)
- UCR anomaly archive: MOMENT (linear probe) leads on adjusted best F1 (0.628 vs k-NN 0.554) but k-NN leads on VUS-ROC (0.706 vs 0.684).
- Imputation: fine-tuned (linear probe) MOMENT has lowest error on ETT; zero-shot MOMENT does not beat linear interpolation.

**Multi-task work still appearing** (search result, not opened)
- [TimeSeek, multi-task multi-domain pretraining](https://arxiv.org/pdf/2611.14491); [iAmTime, instruction-conditioned in-context tasks](https://arxiv.org/html/2603.22586v2)

**Reasoning / QA:** see the LLM question above; accuracies of roughly 55-65 on the benchmarks cited there.

### Inferences
- Maturity ranking (my judgement): forecasting > anomaly detection > classification > imputation and reasoning/QA. Imputation sits low because of thin evidence, not because of demonstrated failure.
- MOMENT's anomaly lead rests on an "adjusted" F1; TSB-AD criticizes point-adjusted scoring, and the metric that is not adjusted (VUS-ROC) favored k-NN. Treat the lead as unproven.
- TSB-AD and MOMENT anomaly numbers, and Jain and MOMENT classification numbers, are not comparable (different datasets, protocols, metrics).
- Pretraining does add information for classification (random-weight control), but not enough to beat cheap task-specific methods in the one controlled large-data study found.

### Gaps
- No neutral, current (late 2026) multi-task benchmark covering all tasks was found.
- TSB-AD foundation-model rank numbers and its tables were not extracted. Its model set dates to 2024.
- No evidence retrieved on clustering, generation, or event/irregular series tasks.
- Peer-review status of Jain et al. not checked (the PDF header names ACML 2026).
