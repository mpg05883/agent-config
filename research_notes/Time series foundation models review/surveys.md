# Surveys, reviews and benchmarks of time series foundation models (TSFMs), as of 2026-12-07

Depth labels: (full text) means the arXiv HTML body was read through a summarizing fetch tool, often only the first 100,000 characters. (abstract) means abstract or record page only. (snippet) means a search-result summary only, so verify before quoting. Peer-review labels are in `surveys_papers.md`.

## Which surveys and reviews exist, and which are the newest and strongest?

### Takeaway
No survey found covers the whole field up to late 2026. The newest strong one with a stated cutoff is Xie et al. (TMLR), which covers work up to April 2026 but only post-training. The broad surveys are older in framing or state no cutoff.

### Cited Findings

| Survey | Scope | Last date covered | Status |
|---|---|---|---|
| Xie et al., A Survey of Post-Training in TSFMs | Post-training only | April 2026 (stated search cutoff). arXiv v4 2026-11-08 | Peer-reviewed (TMLR) |
| Dilling et al., Current Practices for TSFM Evaluation | Evaluation, 45 articles, PRISMA | 2026-06-01 (Scopus search) | Unverified (Zenodo preprint v2, 2026-11-16) |
| Jin et al., Large Models for Time Series and Spatio-Temporal Data | Broad | No stated cutoff. v3 2026-06-08, includes 2026 entries | Unverified (authors say ACM CSUR) |
| Besher et al., Probabilistic Forecasting survey | Uncertainty, with a foundation-model section | No stated cutoff found. v2 2026-11-24 | Unverified (arXiv lists TMLR 11/2026) |
| Ye et al., Empowering Time Series Analysis with Foundation Models | Broad | No stated cutoff. v4 2025-09-17 | Unverified |
| Liang et al., Tutorial and Survey | Broad | No stated cutoff. v3 2024-06-18 | Unverified (authors say KDD 2024) |

- Xie et al. state a search cutoff of April 2026 and say later work is not covered (full text) — [arXiv 2607.20002v4](https://arxiv.org/html/2607.20002v4)
- Their own stated limits: preprint-heavy evidence, subjective category assignment, forecasting dominates, and only representative methods are discussed, so per-category counts do not measure research activity (full text) — [arXiv 2607.20002v4](https://arxiv.org/html/2607.20002v4)
- The TMLR acceptance is on the venue's OpenReview record — [OpenReview search](https://api2.openreview.net/notes/search?term=A%20Survey%20of%20Post-Training%20in%20Time%20Series%20Foundation%20Models&limit=5)
- Dilling et al. find the literature mostly builds and benchmarks models, and that causal analysis of abilities and limits is underexplored (abstract) — [Zenodo 24282220](https://zenodo.org/records/24282220)
- Jin et al. say they cover works released up to submission, with no date given. Visible tables include 2026 entries (OpenTSLM, TimeOmni-1) and Chronos-2 (full text, first half) — [arXiv 2310.10196v3](https://arxiv.org/html/2310.10196v3)
- Ye et al. include 2025 models such as Sundial and Time-MoE (full text, partial) — [arXiv 2405.02358v4](https://arxiv.org/html/2405.02358v4)
- Liang et al.'s latest listed models are from 2024, for example Moirai, Timer, Chronos, UniTS (full text) — [arXiv 2403.14735v3](https://arxiv.org/html/2403.14735v3)
- Narrower or adjacent reviews, titles and dates only: multimodal time series (v4 2025-10-02), synthetic data (2025-03-14), anomaly detection (2026-10-22, authors say IEEE TAI), lightweight long-term forecasting audit (2026-11-23), VAR-to-AI forecasting (v2 2026-11-28), clean energy forecasting FMs (2025-07-30) — [arXiv API listing](http://export.arxiv.org/api/query?search_query=(ti:survey+OR+ti:review)+AND+abs:%22foundation+models%22+AND+abs:%22time+series%22&sortBy=submittedDate&sortOrder=descending&max_results=40)
- Older broad surveys: Miller et al. (2024-01-25), Kottapalli et al. (2025-04-05) (record only) — [arXiv API listing](http://export.arxiv.org/api/query?search_query=ti:%22time+series%22+AND+ti:%22foundation+models%22+AND+(ti:survey+OR+ti:review+OR+ti:tutorial)&sortBy=submittedDate&sortOrder=descending&max_results=40)
- A 2026 ACM Computing Surveys review of forecasting methods, classical to deep learning, also covers foundation models (snippet) — [ACM 10.1145/3828164](https://dl.acm.org/doi/10.1145/3828164)

### Inferences
- A new review adds most by covering April 2026 to December 2026, and by treating pretraining-side model design and evaluation together. This rests on the searches here, which may have missed surveys.
- "Strongest" is a judgment: Xie et al. for rigor (stated cutoff, selection criteria, verified peer review), Ye et al. for a broad modality-based map, Jin et al. for breadth including spatio-temporal.

### Gaps
- No peer-reviewed, field-wide TSFM survey with a stated 2026 cutoff was found.
- No citation chasing (Semantic Scholar references or citations) was done because of the tool budget. Surveys could be missing.
- A TechRxiv survey "From pre-training to post-training" appeared as a citation in one search summary but could not be located.
- Venue records for KDD 2024, ACM CSUR and the probabilistic survey's TMLR entry were not checked.

## What taxonomy do they use to divide the field?

### Takeaway
There is no shared taxonomy. Surveys cut the field along different axes: base-model modality, pipeline stage (data, architecture, pretraining, adaptation), or where a post-training intervention acts.

### Cited Findings
- **Modality of the base model (Ye et al.)** (full text) — [arXiv 2405.02358v4](https://arxiv.org/html/2405.02358v4)
  - Time series-based FMs: pre-training corpus construction, input encoding, architecture design, task configuration
  - Language-based FMs for time series: input encoding, modality alignment, tuning strategy
  - Vision-based FMs for time series: input encoding, backbone adaptation, tuning strategy, task configuration
- **Methodology pipeline (Liang et al.)** (full text) — [arXiv 2403.14735v3](https://arxiv.org/html/2403.14735v3)
  - Data category: standard, spatial (spatio-temporal graph, raster), trajectory and event
  - Architecture: Transformer, non-Transformer, diffusion
  - Pre-training: fully supervised, self-supervised (generative, contrastive, hybrid)
  - Adaptation: direct use (zero-shot), fine-tuning, prompt engineering, tokenization
  - Modality: single, multi
- **Data type, model type, scope (Jin et al.)** (full text, partial) — [arXiv 2310.10196v3](https://arxiv.org/html/2310.10196v3)
  - LM4TS (time series) vs LM4STD (spatio-temporal graphs, temporal knowledge graphs, video)
  - LLMs vs pretrained foundation models (PFMs)
  - General-purpose vs domain-specific (transport, finance, healthcare, climate)
- **Locus of post-training intervention (Xie et al.)** (full text) — [arXiv 2607.20002v4](https://arxiv.org/html/2607.20002v4)
  - Parameter adaptation: full finetuning and continual pretraining, parameter-efficient, test-time and online, domain and frequency transfer, federated and private
  - Context augmentation: retrieval, memory, context transformation
  - Model composition: selection, adaptive fusion, sequential fusion
  - Output processing and uncertainty control: refinement, calibration, probabilistic output, anomaly detection
  - Compression and specialization: distillation, pruning
- **Where uncertainty enters (Besher et al.)**: model-agnostic (pre-control limits, ensembles, conformal) vs model-intrinsic (Bayesian, parametric distributions, distributional regression, generative). Foundation models get a separate section (full text, first quarter only) — [arXiv 2609.13345v2](https://arxiv.org/html/2609.13345v2)

### Inferences
- A workable synthesis for a review has two levels. First by base model (time-series-native, LLM-based, vision-based). Then by lifecycle stage (data and tokenization, architecture, pretraining objective, post-training, evaluation). This is a proposal, not a taxonomy any single source uses.

### Gaps
- Dilling et al.'s taxonomy categories are not described on the Zenodo page, and the PDF was not read.
- The foundation-model subdivision in Besher et al. fell outside the text read.

## Which benchmarks and critical evaluation papers do they or others rely on?

### Takeaway
For forecasting, the main benchmarks are GIFT-Eval, fev-bench and TIME, with TFB and TSFM-Bench alongside. TSB-AD is the anomaly-detection one. Data leakage is the central criticism, and the surveys themselves engage little with benchmarks.

### Cited Findings

#### What the surveys cite
- Xie et al. name GIFT-Eval, fev-bench, the UCR and UEA archives, and Time-MMD (full text) — [arXiv 2607.20002v4](https://arxiv.org/html/2607.20002v4)
- Liang et al. name no evaluation benchmark in the text read (full text) — [arXiv 2403.14735v3](https://arxiv.org/html/2403.14735v3)
- Ye et al. name pretraining corpora (LOTSA, Time Series Pile, UTSD, Time-300B, TimeBench) and no dedicated evaluation benchmark in the part read (full text, partial) — [arXiv 2405.02358v4](https://arxiv.org/html/2405.02358v4)

#### Benchmarks
- **GIFT-Eval**: zero-shot forecasting, 23 datasets, over 144,000 series, 177 million points, 7 domains, 17 baselines, plus a non-leaking pretraining set of about 230 billion points (abstract) — [arXiv 2410.10393](https://arxiv.org/abs/2410.10393). Rejected at ICLR 2025, accepted at the NeurIPS 2024 TSALM workshop — [OpenReview](https://api2.openreview.net/notes/search?term=GIFT-Eval%3A%20A%20Benchmark%20For%20General%20Time%20Series%20Forecasting%20Model%20Evaluation&limit=10)
- **fev-bench**: 100 tasks, 7 domains, 46 with covariates, win rates and skill scores with bootstrap confidence intervals (abstract) — [arXiv 2509.26468](https://arxiv.org/abs/2509.26468). NeurIPS 2026 Evaluations and Datasets — [OpenReview](https://api2.openreview.net/notes/search?term=fev-bench%3A%20A%20Realistic%20Benchmark%20for%20Time%20Series%20Forecasting&limit=10)
- **TIME**: 50 new datasets, 98 tasks, strict zero-shot design against leakage, 12 TSFMs, pattern-level evaluation (abstract; authors say ICML 2026) — [arXiv 2602.12147](https://arxiv.org/abs/2602.12147)
- **TFB**: general forecasting benchmark, 10 domains, 21 univariate methods on 8,068 series, 14 multivariate methods on 25 datasets (abstract; authors say PVLDB 2024) — [arXiv 2403.20150](https://arxiv.org/abs/2403.20150)
- **TSFM-Bench**: LLM-based and time-series-pretrained models under zero-shot, few-shot and full-shot protocols (abstract; KDD 2025 lead, DOI 10.1145/3711896.3737442) — [arXiv 2410.11802](https://arxiv.org/abs/2410.11802)
- **TSB-AD**: anomaly detection benchmark that includes foundation models, NeurIPS 2024 Datasets and Benchmarks (snippet) — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf)

#### Critical evaluations
- **Leakage**: Meyer et al. identify train-test sample overlap from dataset reuse, and temporal overlap between correlated train and test series, and warn of overly optimistic estimates (abstract; preprint) — [arXiv 2510.13654](https://arxiv.org/abs/2510.13654)
- **Contamination auditing**: TSFMAudit, tested on 6 models and 187 datasets against 10 baselines (abstract) — [arXiv 2605.26161](https://arxiv.org/abs/2605.26161)
- **Calibration**: Adler et al. (ICLR 2026) find five TSFMs consistently better calibrated than two baselines and not systematically over- or under-confident (abstract) — [arXiv 2510.16060](https://arxiv.org/abs/2510.16060)
- Decker and Tresp, "Evaluating Uncertainty Calibration in Probabilistic Time Series Foundation Models", NeurIPS 2026 Evaluations and Datasets (title and record only, findings not read) — [OpenReview](https://api2.openreview.net/notes/search?term=GIFT-Eval%3A%20A%20Benchmark%20For%20General%20Time%20Series%20Forecasting%20Model%20Evaluation&limit=10)
- **Deployment readiness**: UseCast (posted 2026-12-04) uses 55 tasks from 2026 data, 100 fev-bench tasks and 32 synthetic tasks. Five quantile-only models get about half the WQL (weighted quantile loss) of seasonal naive but succeed on only 15–21% of windows, against 21% for seasonal naive. The success criterion is the authors' own (checks on laws, sample paths, events) (abstract; new preprint) — [arXiv 2612.07139](https://arxiv.org/abs/2612.07139)

### Inferences
- GIFT-Eval's wide use does not rest on main-track peer review. Say so if the review leans on its leaderboard.
- Leaderboard ranks should be treated with caution where model pretraining data may overlap test data. TIME and fev-bench are the newer options to compare against GIFT-Eval.
- Calibration results (Adler et al.) and deployment-success results (UseCast) measure different things. Their numbers are not comparable.

### Gaps
- No full texts of benchmark papers were read, so there are no model rankings or splits here. Do not compare scores across these benchmarks.
- Live leaderboard standings were not checked. Vendor claims of leading GIFT-Eval, fev-bench and TIME were seen only in snippets and are left out.
- No dedicated classification or imputation benchmark for TSFMs was found. Only the UCR and UEA archives appear.
- A search summary reports that a 0.1% pretraining overlap changed MAPE materially in Meyer et al. The body was not read, so verify before using any figure.
