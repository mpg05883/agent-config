# Literature review: time series foundation models

**Date:** 2026-12-07 · **Papers included:** 109 (28 peer-reviewed, 2 workshop, 9 preprint, 70 unverified)

Citation marks: **†** not verified as peer-reviewed (preprint, workshop or unverified). **‡** claim rests on less than the full text (abstract, snippet, record or title). "Full text" reads went through a summarizing fetch tool and were often partial, so check any number against the paper before quoting it.

## Summary

Time series foundation models (TSFMs) are now a strong default for zero-shot forecasting, but not a guaranteed win on any particular dataset. Most of the newest evidence is author-run or not yet peer-reviewed.

| Finding | Confidence |
|---|---|
| On broad benchmarks, recent TSFMs usually beat statistical and task-specific baselines ([shchur2026fev](https://arxiv.org/html/2509.26468)). They lose in some settings, such as 5-minute cloud load ([toner2025performance](https://arxiv.org/html/2502.12944)†). | **Moderate to high** for the average, **low** for a given series family |
| Model design has converged on patched, quantile-output Transformers with attention across variates and heavy synthetic data. TiRex-2 (recurrent) is the main strong exception ([ansari2026chronos](https://arxiv.org/html/2610.41956)†, [podest2026tirex](https://arxiv.org/html/2607.01204), [petralia2026timestral](https://arxiv.org/html/2610.37585)†). | **High** as a description |
| The leading late-2026 models are close, and each paper reports its own model at or near the top ([petralia2026timestral](https://arxiv.org/html/2610.37585)†, [zhang2026timer](https://arxiv.org/html/2610.11734)†, [podest2026tirex](https://arxiv.org/html/2607.01204)). | **High** that margins are small |
| Fine-tuning a strong model often adds little and can hurt ([tanjerome2026when](https://arxiv.org/html/2607.04919)†, [laglil2026foundation](https://arxiv.org/html/2607.23146)†). | **Moderate** (preprints) |
| Train-test overlap is widespread ([meyer2025rethinking](https://arxiv.org/html/2510.13654)†). How much it inflates scores is disputed ([aksu2024gift](https://arxiv.org/html/2410.10393)†, [yang2026how](https://arxiv.org/html/2611.35071)†). | **High** that it exists, **low** on its size |
| Good pooled calibration hides miscalibration by horizon ([decker2026evaluating](https://arxiv.org/html/2611.03592)). | **Moderate to high** |
| Anomaly detection and classification lag forecasting. Simple or feature-based methods match or beat generic pretrained encoders ([zhu2026when](https://iclr.cc/virtual/2026/poster/10010437)‡, [orourke2026rocketpfn](https://arxiv.org/abs/2606.21786)†‡). | **Moderate** |
| No survey found covers the whole field up to late 2026. | Limited by the searches run |

**Practical reading:** try a recent TSFM zero-shot, and check it against seasonal naive, a statistical ensemble and one tuned domain or supervised model on your own validation split. This is a judgment drawn from the evidence below.

## Existing surveys

| Survey | Status | Covers work up to | Organizes well | Misses |
|---|---|---|---|---|
| Post-training ([xie2026survey](https://arxiv.org/html/2607.20002)) | Peer-reviewed (TMLR) | April 2026 (stated) | Adaptation, by where the intervention acts | Pretraining-side design. Forecasting-dominated and preprint-heavy by its own account |
| Evaluation practice ([dilling2026survey](https://zenodo.org/records/24282220)†‡) | Unverified | 2026-06-01 (stated) | 45 articles, systematic (PRISMA) protocol | One database (Scopus). Only the abstract was read |
| Large models for time series and spatio-temporal data ([jin2026large](https://arxiv.org/html/2310.10196)†) | Unverified (authors say ACM CSUR) | Not stated, includes 2026 entries | Breadth across data types and domains | No cutoff date |
| Modality-aware survey ([ye2025empowering](https://arxiv.org/html/2405.02358)†) | Unverified | Not stated, includes 2025 models | Time series, language and vision base models | No dedicated evaluation benchmark in the part read |
| Tutorial and survey ([liang2024foundation](https://arxiv.org/html/2403.14735)†) | Unverified (authors say KDD 2024) | Not stated, latest models from 2024 | Data, architecture, pretraining, adaptation | Everything after mid-2024. No evaluation benchmark in the text read |
| Probabilistic forecasting ([besher2026beyond](https://arxiv.org/html/2609.13345)†) | Unverified (arXiv lists TMLR 11/2026) | Not stated | Where uncertainty enters a model | Its foundation-model section was not read |
| Other broad or adjacent reviews ([miller2024survey](https://arxiv.org/abs/2401.13912)†‡, [kottapalli2025foundation](https://arxiv.org/abs/2504.04011)†‡, [liu2025empowering](https://arxiv.org/abs/2503.11411)†‡, [liu2025how](https://arxiv.org/abs/2503.11835)†‡, [csur2026time](https://dl.acm.org/doi/10.1145/3828164)†‡) | Unverified | Not checked | Forecasting, synthetic data, multimodality | Not read beyond records or snippets |

There is **no shared taxonomy**. One survey divides by base-model modality ([ye2025empowering](https://arxiv.org/html/2405.02358)†), one by pipeline stage ([liang2024foundation](https://arxiv.org/html/2403.14735)†), one by data type and model type ([jin2026large](https://arxiv.org/html/2310.10196)†), and one by intervention point (parameters, context, model composition, output, compression) ([xie2026survey](https://arxiv.org/html/2607.20002)). This review uses two cuts, as its own synthesis: first by **where the pretrained prior comes from**, then by **lifecycle stage** (design, adaptation, evaluation).

Searches tried: arXiv title and abstract queries for survey, review, tutorial, overview and position papers, plus web searches for 2026 and for ACM CSUR, IJCAI and TPAMI surveys. Citation chasing for surveys was not done.

## Themes

### Native forecasters converged on one recipe

**First generation (2023-2024)** explored very different designs.

| Model | Design | Output |
|---|---|---|
| TimesFM ([das2024decoder](https://arxiv.org/html/2310.10688)) | Patched decoder, 80% real and 20% synthetic data | Point |
| Chronos ([ansari2024chronos](https://arxiv.org/abs/2403.07815)‡) | Values quantized into tokens, T5 language-model architecture | Probabilistic |
| Moirai ([woo2024unified](https://arxiv.org/abs/2402.02592)‡) | Masked encoder, 27B+ observation open corpus | Mixture distribution ([liu2025moirai](https://arxiv.org/html/2511.11698)†) |
| Lag-Llama ([rasul2023lag](https://arxiv.org/abs/2310.08278)†‡) | Univariate decoder with lag features | Probabilistic |
| Timer ([liu2024timer](https://arxiv.org/abs/2402.02368)‡) | GPT-style generative model for several tasks | Generative |
| TTM ([ekambaram2024tiny](https://arxiv.org/abs/2401.03955)‡) | Small mixer from 1M parameters, runs on CPU | Zero-shot and few-shot forecasts |
| TimeGPT-1 ([garza2023timegpt](https://arxiv.org/abs/2310.03589)†‡) | Architecture not stated in the abstract | Forecasts |

Early zero-shot claims were modest by today's standard. TimesFM scored 0.685 scaled MAE on Monash against 0.701 for N-BEATS, a gap within significance. On the Darts datasets, an LLM-prompting method and ARIMA both had lower error, though TimesFM stayed within significance of them ([das2024decoder](https://arxiv.org/html/2310.10688)).

**Through 2025**, designs added long context ([liu2025timer](https://arxiv.org/abs/2410.04803)‡), generative sample paths through a flow-matching loss ([liu2025sundial](https://arxiv.org/html/2502.00816)), and a recurrent xLSTM backbone with a training-time masking strategy ([auer2025tirex](https://arxiv.org/abs/2505.23719)‡). Moirai 2.0 moved to a decoder with quantile outputs, dropped covariates and cross-variate modeling, and found its smallest size best ([liu2025moirai](https://arxiv.org/html/2511.11698)†).

**Since late 2025**, the main change is native multivariate and covariate forecasting with explicit variate roles (target, past-only, known-in-advance).

| Model | Size | Cross-variate mechanism | Covariates |
|---|---|---|---|
| Chronos-2 ([ansari2025chronos](https://arxiv.org/abs/2510.15821)†‡, [ansari2026chronos](https://arxiv.org/html/2610.41956)†) | 120M | Alternating time and group attention | Past and future |
| TiRex-2 ([podest2026tirex](https://arxiv.org/html/2607.01204)) | 38.4M / 82.5M | Asymmetric attention over xLSTM, supports streaming | Past and future |
| TimesFM-3 ([jain2026timesfm](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)†) | 330M | Alternating time and variate attention | Past and future |
| Timestral ([petralia2026timestral](https://arxiv.org/html/2610.37585)†) | 5.2M-209M | Variate attention every fourth block | Past and future |
| Timer-M1 ([zhang2026timer](https://arxiv.org/html/2610.11734)†) | 121M | Gated variate attention | Past and future |
| t0 ([meyer2026t0](https://arxiv.org/abs/2609.24559)†‡) | 102M, 256M | Alternating time and variate attention | Past and future |
| Toto 2.0 ([khwaja2026toto](https://arxiv.org/html/2605.20119)†) | 4M-2.5B | Alternating time and variate attention | No exogenous support described |

Three shifts run through this table.

- **Output:** direct quantile heads replaced point or token outputs in most of these models. They give per-step quantiles, not joint sample paths.
- **Synthetic data:** it went from a supplement to a core ingredient. Toto 2.0 uses 57.5% synthetic data ([khwaja2026toto](https://arxiv.org/html/2605.20119)†), and Timestral pretrains entirely on synthetic data before post-training on a real and synthetic mix ([petralia2026timestral](https://arxiv.org/html/2610.37585)†). An open training recipe now exists ([xie2026tabby](https://arxiv.org/abs/2609.13956)†‡).
- **Scale:** models reach billions of parameters, including an 8.3B mixture-of-experts with 0.75B active ([liu2026timers1](https://arxiv.org/abs/2603.04791)†‡).

TimesFM-3 is documented only by a blog and repository. Its downloadable weights are restricted to non-commercial, non-production use. The repository points commercial users to Google Cloud BigQuery ML ([repository](https://github.com/google-research/timesfm)). This matters if you plan to deploy.

**Author-reported scores.** GIFT-Eval and TIME show normalized MASE / CRPS (lower is better). fev-bench shows MASE / quantile-loss skill over seasonal naive (higher is better).

| Model | GIFT-Eval | TIME | fev-bench | Numbers from |
|---|---|---|---|---|
| Timestral-209M | 0.6575 / 0.4460 | 0.6262 / 0.5223 | 39.49 / 50.39 | ([petralia2026timestral](https://arxiv.org/html/2610.37585)†) |
| t0-gamma | 0.6608 / 0.4520 | 0.6370 / 0.5340 | 37.99 / 49.42 | ([petralia2026timestral](https://arxiv.org/html/2610.37585)†) |
| TimesFM-3 | 0.6668 / 0.4557 | 0.6398 / 0.5363 | 37.82 / 48.99 | ([petralia2026timestral](https://arxiv.org/html/2610.37585)†) |
| Timer-M1 | 0.6806 / 0.4688 | 0.6372 / 0.5363 | 37.71 / 48.87 | ([zhang2026timer](https://arxiv.org/html/2610.11734)†) |
| TiRex-2 | 0.697 / 0.478 | not read | 33.7 / 45.5 | ([podest2026tirex](https://arxiv.org/html/2607.01204)) |
| Chronos-2 | 0.698 / 0.485 | 0.6620 / 0.5563 | 35.5 / 47.3 | ([zhang2026timer](https://arxiv.org/html/2610.11734)†, [podest2026tirex](https://arxiv.org/html/2607.01204)) |

Treat this as a dated snapshot, not a ranking. t0-gamma is a later variant than the two models in the t0 report. Training-data exposure is not matched across models, and Timer-M1's authors say their TIME margin over TimesFM-3 is not statistically established ([zhang2026timer](https://arxiv.org/html/2610.11734)†). Timestral describes no contamination check for its real post-training data ([petralia2026timestral](https://arxiv.org/html/2610.37585)†). No independent, peer-reviewed head-to-head of the 2026 models was found.

### Covariate support is real but uneven

Authors' ablations show that cross-variate attention earns its place. Removing it costs TiRex-2 9.67 fev-bench skill points ([podest2026tirex](https://arxiv.org/html/2607.01204)), and Chronos-2's version adds about 4.1 ([ansari2026chronos](https://arxiv.org/html/2610.41956)†). On fev-bench's 42 dynamic-covariate tasks, adding covariates moved Chronos-2 from 40.9% to 47.0% skill. Multivariate input barely mattered there (54.4% to 55.0% on 35 tasks) ([shchur2026fev](https://arxiv.org/html/2509.26468)).

The weak point is **past-only covariates**. In a small independent test, Chronos-2 reproduced a copy of the target almost perfectly when it was given as a known-future covariate, but gained almost nothing on stochastic data from a perfect leading past covariate. An 840-parameter DLinear with covariates beat it on two examples, one using a synthetic covariate ([ghoroghchian2026foundations](https://arxiv.org/html/2610.02058)†). The test does not cover the newest models. Related work reports that Chronos-2 understates the effect of inputs ([won2026attenuated](https://arxiv.org/abs/2610.08118)†‡), and that covariate-aware models carry a confounding gap that interventional post-training reduces ([bai2026forecasting](https://arxiv.org/abs/2610.31869)†‡).

### Borrowing from language, vision and tabular models

| Route | Idea | Where the evidence stands |
|---|---|---|
| LLM prompting | Write the series as digit strings | Early positive result against 2023 baselines ([gruver2023large](https://arxiv.org/abs/2310.07820)‡) |
| LLM backbone | Use a pretrained LLM as the forecasting backbone ([zhou2023one](https://openreview.net/forum?id=gMS6FVZvmF)‡, [jin2024time](https://openreview.net/forum?id=Unb5CVPtae)‡) | Weak or conditional for forecasting ([tan2024are](https://arxiv.org/html/2406.16964)) |
| LLM reasoning | Answer questions over text and series | New and unsettled ([merrill2024language](https://arxiv.org/abs/2404.11757)†‡, [langer2026opentslm](https://arxiv.org/abs/2510.02410)†‡) |
| Vision | Render the series as an image for a masked autoencoder | Competitive zero-shot ([chen2025visionts](https://arxiv.org/html/2408.17253)) |
| Tabular | Treat each time step as a table row | Strong with covariates, slower ([hoo2026from](https://arxiv.org/html/2501.02945)) |

**LLM backbones.** The strongest controlled test removed or replaced the LLM in three published forecasters across 13 datasets. The stripped versions won 26 of 26 comparisons against Time-LLM, 22 of 26 against CALF and 19 of 26 against OneFitsAll, at far lower cost ([tan2024are](https://arxiv.org/html/2406.16964)). A tokenizer-controlled study also finds the LLM backbone limited ([zhang2025from](https://arxiv.org/abs/2504.08818)†‡). A 2026 preprint disagrees: with cross-domain training, pretrained LLM weights beat random ones, most under distribution shift. The same paper finds that part of the gain is architectural and that a stronger backbone does not reliably help ([qiu2026rethinking](https://arxiv.org/html/2602.14744)†).

**Vision.** VisionTS needs no time series training and was best in 7 of 14 long-horizon cases. It depends heavily on choosing the right period (ETT MSE 0.559 with period 1, 0.344 with the frequency-based period), treats channels independently and gives point forecasts only ([chen2025visionts](https://arxiv.org/html/2408.17253)). Its successor claims large gains but was withdrawn from ICLR 2026 ([shen2025visionts](https://arxiv.org/abs/2508.04379)†‡).

**Tabular.** TabPFN-TS uses an 11M-parameter tabular model with calendar and periodicity features. Its authors report it best on fev-bench covariate tasks among the models they compared. It is about 30 times slower than Chronos-Bolt-Base and cannot extrapolate a trend beyond observed values ([hoo2026from](https://arxiv.org/html/2501.02945)). The fev-bench table places Chronos-2 above it with covariates ([shchur2026fev](https://arxiv.org/html/2509.26468)).

The common thread, as an inference: the transformation (digits, image, feature table) supplies much of the useful bias.

### Tasks beyond forecasting trail behind

Multi-task models cover classification, anomaly detection and imputation with one network. MOMENT uses masked reconstruction ([goswami2024moment](https://arxiv.org/html/2402.03885)), UniTS uses task tokens ([gao2024units](https://arxiv.org/html/2403.00131)), and TSPulse does it with about 1M parameters ([ekambaram2026tspulse](https://arxiv.org/abs/2505.13033)‡). In-context task specification is a newer direction ([saha2026foundation](https://arxiv.org/abs/2603.22586)†‡). Their self-reported wins are not comparable with one another.

- **Anomaly detection:** five model families did no meaningfully better than one-line baselines such as moving-window variance ([zhu2026when](https://iclr.cc/virtual/2026/poster/10010437)‡). This conflicts with TSPulse's claimed 20% gain on the TSB-AD leaderboard ([ekambaram2026tspulse](https://arxiv.org/abs/2505.13033)‡). Proposed fixes include anomaly-specific pretraining ([lan2026towards](https://arxiv.org/abs/2509.21190)†‡), adaptation using normal examples ([zhou2026normality](https://arxiv.org/abs/2610.06453)†‡) and in-context supervision ([lan2026anlu](https://arxiv.org/abs/2610.06180)†‡).
- **Classification:** MOMENT's own table puts it below TS2Vec (0.794 against 0.851 mean accuracy on 91 UCR datasets) ([goswami2024moment](https://arxiv.org/html/2402.03885)). Random-convolution features fed to a tabular model match HIVE-COTE 2, a strong non-pretrained ensemble ([orourke2026rocketpfn](https://arxiv.org/abs/2606.21786)†‡, [cuppers2026context](https://arxiv.org/html/2607.19234)†), and beat time series model embeddings under the same classifier ([orourke2026rocketpfn](https://arxiv.org/abs/2606.21786)†‡). A newer encoder and a post-training method claim gains over earlier time series models ([feofanov2026mantisv2](https://arxiv.org/abs/2602.17868)†‡, [liu2026from](https://arxiv.org/abs/2610.26114)†‡).
- **Imputation:** MOMENT leads on ETT with a linear probe, but its zero-shot version loses to linear interpolation ([goswami2024moment](https://arxiv.org/html/2402.03885)). No independent TSFM imputation benchmark was found.

### Adaptation often adds little to a strong model

| Evidence | Result |
|---|---|
| LoRA on 30 univariate datasets (Chronos-Bolt, Moirai) ([tanjerome2026when](https://arxiv.org/html/2607.04919)†) | Median gain 0.6%. More than 5% worse on 11 datasets |
| Chronos-2 on GIFT-Eval, small datasets ([laglil2026foundation](https://arxiv.org/html/2607.23146)†) | Zero-shot 0.423, LoRA 0.477, full fine-tune 0.577 (weighted quantile loss, lower is better) |
| Chronos-2 on GIFT-Eval, large datasets ([laglil2026foundation](https://arxiv.org/html/2607.23146)†) | LoRA 0.301, zero-shot 0.310, full fine-tune 0.322 |
| Electrical load ([aliullah2026parameter](https://arxiv.org/abs/2610.28200)†‡) | LoRA cuts Moirai-Large error 7.5%. Chronos-2 gains less |
| Long-history series, 24 model-task pairs ([chen2026swift](https://arxiv.org/html/2611.17915)†) | Dataset-level LoRA beat zero-shot in 50% of MASE and 20.8% of quantile-loss comparisons |

Larger gains show up where there is a real mismatch: respiratory signals (error 24-31% below zero-shot, 4-6% below a GRU) ([kim2026leveraging](https://arxiv.org/abs/2612.02886)†‡), response to control inputs ([won2026attenuated](https://arxiv.org/abs/2610.08118)†‡), and training on downstream decision cost, which cut cost 25.8% against 7.0% for ordinary fine-tuning ([bao2026decision](https://arxiv.org/abs/2612.03928)†‡).

**Method families** have not been compared on one benchmark, so the rows below are not comparable.

| Family | Representative result | Cost or limit |
|---|---|---|
| In-context fine-tuning ([faw2025context](https://arxiv.org/html/2410.24087)) | Monash scaled MAE 0.643, against 0.663 for per-dataset fine-tuning and 0.694 for the base model | Needs related series. One base model |
| Parameter-efficient tuning ([aliullah2026parameter](https://arxiv.org/abs/2610.28200)†‡, [li2026trace](https://arxiv.org/abs/2503.16991)†‡, [park2025probabilistic](https://arxiv.org/abs/2506.00630)†‡) | Matches or beats full tuning in some settings | Dataset-dependent |
| Retrieval ([ning2025ts](https://arxiv.org/html/2503.07649)) | Average MSE 0.2008 to 0.1940 (about 3.4%) | Seven standard datasets |
| Routing and ensembling ([ning2026timerouter](https://arxiv.org/html/2606.11625)†, [garza2025timecopilot](https://arxiv.org/html/2509.00616)†) | Router about 3% better MASE than the best single model | Must run the model pool |
| Per-window tuning ([chen2026swift](https://arxiv.org/html/2611.17915)†) | 6.41% MASE on selected tasks, only 1.25% on GIFT-Eval | Needs long history |
| Pruning ([zhao2025less](https://arxiv.org/html/2505.23195)) | 1.0-4.4% lower MSE than fine-tuning, up to 7.4x faster on CPU | Speedup near zero for some models |
| Distillation ([li2026distilling](https://arxiv.org/html/2601.12785)†) | Claims up to 1/150 of the parameters | Two horizons, split not stated |

Retrieval and memory variants are multiplying ([cakiroglu2026when](https://arxiv.org/abs/2609.20193)†‡, [chi2026roar](https://arxiv.org/abs/2605.24911)†‡, [asadi2026align](https://arxiv.org/abs/2608.05571)†‡, [zhang2026echo](https://arxiv.org/abs/2610.16433)†‡, [he2026freshcast](https://arxiv.org/abs/2610.07834)†‡, [yu2026memts](https://arxiv.org/abs/2602.13783)†‡, [tsrbench2026](https://doi.org/10.1145/3770855.3817598)†‡), but these were seen by title only and paper count is not evidence of effect. Other post-April 2026 work adapts frozen backbones or decoding ([nallagatla2026adacast](https://arxiv.org/abs/2610.12240)†‡, [li2026mora](https://arxiv.org/abs/2611.15413)†‡, [voggenberger2026unused](https://arxiv.org/abs/2611.14357)†‡, [kim2026dynamic](https://arxiv.org/abs/2610.34409)†‡), builds forecasting pipelines agentically ([liu2026timersi](https://arxiv.org/abs/2610.19725)†‡), adapts classifiers to changing operating conditions ([abeywickrama2026recurrent](https://arxiv.org/abs/2611.24075)†‡) or federated private tuning ([sharma2026fedchronos](https://arxiv.org/abs/2608.01290)†‡), and trains on the known forecast distributions of synthetic data ([biswas2026distillation](https://arxiv.org/abs/2609.09586)†‡).

### Evaluation is the field's weakest link

Evaluation has moved in three steps (this framing is an inference): fair pipelines ([qiu2024tfb](https://arxiv.org/html/2403.20150)†), then broad zero-shot leaderboards ([aksu2024gift](https://arxiv.org/html/2410.10393)†, [shchur2026fev](https://arxiv.org/html/2509.26468), [li2025tsfm](https://arxiv.org/abs/2410.11802)†‡), then fresh data and usability checks ([qiao2026time](https://arxiv.org/html/2602.12147), [wen2026livehouse](https://arxiv.org/html/2608.17299)†, [piao2026are](https://arxiv.org/html/2612.07139)†).

| Benchmark | What it is | Watch out for |
|---|---|---|
| GIFT-Eval ([aksu2024gift](https://arxiv.org/html/2410.10393)†) | 23 datasets, non-leaking pretraining set | Workshop paper (rejected at ICLR 2025). No covariates |
| fev-bench ([shchur2026fev](https://arxiv.org/html/2509.26468)) | 100 tasks, 46 with covariates, bootstrap intervals | Leakage is self-reported. Authors include staff of Chronos's developer |
| TIME ([qiao2026time](https://arxiv.org/html/2602.12147)) | 50 new datasets, 98 tasks | Only a seasonal naive baseline seen. Two authors work at Toto's developer |
| TSB-AD ([liu2024elephant](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf)‡) | Anomaly detection | Seen only as a search snippet |

Other options include live pre-registered forecasting ([meyer2026tsarena](https://arxiv.org/abs/2512.20761)†‡, [wen2026livehouse](https://arxiv.org/html/2608.17299)†), tuned-baseline frameworks ([goktas2026tempusbench](https://arxiv.org/abs/2604.11529)†‡) and structure-aware scoring ([zhang2026beyond](https://arxiv.org/abs/2610.26251)†‡).

**What the baselines show.** On fev-bench, Chronos-2 reaches 47.3% probabilistic skill over seasonal naive, against 32.2% for TFT, 23.0% for CatBoost and 20.7% for a statistical ensemble ([shchur2026fev](https://arxiv.org/html/2509.26468)). Quoting skill against seasonal naive alone overstates the margin. In narrower tests:

- **Electricity prices (2025 market data):** Chronos-2 with covariates narrowly beats a domain model, and averaging the two is best ([pan2026evaluating](https://arxiv.org/html/2607.02623)†).
- **Data released after the models:** pretrained models lead 5 of 7 groups, while a classical method wins Danish electricity ([moghadasi2026later](https://arxiv.org/html/2609.10357)†).
- **Cloud serverless load:** seasonal naive beat every zero-shot model tested, all small or early variants ([toner2025performance](https://arxiv.org/html/2502.12944)†).
- **Nordic carbon intensity:** a 2025 win became inconclusive on the 2026 holdout ([nicolaysen2026zero](https://arxiv.org/abs/2611.02895)†‡).

**Leakage.** Across 401 datasets and 22 models, only 6% of datasets were never used in any model's pretraining or fine-tuning ([meyer2025rethinking](https://arxiv.org/html/2510.13654)†). Detection is weak: the best audit method reaches a per-model average correlation (MCC) of only 0.125 with proxy labels, or 0.498 pooled over model-dataset pairs ([li2026tsfmaudit](https://arxiv.org/html/2605.26161)†). A later test period also does not remove familiarity with a domain ([moghadasi2026later](https://arxiv.org/html/2609.10357)†). Preprocessing choices ([padilha2026are](https://arxiv.org/html/2610.09096)†) and discarding the last test batch ([qiu2024tfb](https://arxiv.org/html/2403.20150)†) can move results too.

**Calibration.** Five TSFMs were better calibrated than ARIMA and N-BEATS on six datasets ([adler2026beyond](https://arxiv.org/html/2510.16060)). A larger study of 14 models found per-horizon error above pooled error in 98% of model-dataset pairs, by about 40% on average. Recalibration fixed only part of it ([decker2026evaluating](https://arxiv.org/html/2611.03592)).

**Deployment.** One very new benchmark requires forecasts to pass consistency, event and path checks. Quantile-only TSFMs had about half the quantile loss of seasonal naive yet passed only 15-21% of windows, against 21% for seasonal naive and 5-6% for ETS and ARIMA ([piao2026are](https://arxiv.org/html/2612.07139)†). The criteria are the authors' own, so read this as "low loss does not guarantee usable output". Speed favors several TSFMs, which is a practical advantage ([shchur2026fev](https://arxiv.org/html/2509.26468), [moghadasi2026later](https://arxiv.org/html/2609.10357)†).

## Agreements and disagreements

**Broad agreement**

- Zero-shot forecasting from a pretrained model is competitive on broad benchmarks ([shchur2026fev](https://arxiv.org/html/2509.26468), [moghadasi2026later](https://arxiv.org/html/2609.10357)†, [tanjerome2026when](https://arxiv.org/html/2607.04919)†).
- Adaptation gains depend on the dataset ([xie2026survey](https://arxiv.org/html/2607.20002), [laglil2026foundation](https://arxiv.org/html/2607.23146)†, [tanjerome2026when](https://arxiv.org/html/2607.04919)†).
- Benchmark contamination is a real risk ([aksu2024gift](https://arxiv.org/html/2410.10393)†, [meyer2025rethinking](https://arxiv.org/html/2510.13654)†, [shchur2026fev](https://arxiv.org/html/2509.26468)).
- Aggregate scores hide important behavior, such as near-flat forecasts that still score well ([qiao2026time](https://arxiv.org/html/2602.12147), [decker2026evaluating](https://arxiv.org/html/2611.03592), [piao2026are](https://arxiv.org/html/2612.07139)†).

**Open disputes.** Numbers on opposite sides come from different data and metrics, so they are not directly comparable.

| Question | One side | Other side | Conditions that differ (inference) |
|---|---|---|---|
| Do TSFMs beat supervised models? | A supervised PatchTST was best overall (normalized CRPS 0.563) ([aksu2024gift](https://arxiv.org/html/2410.10393)†) | TSFMs well ahead of TFT and CatBoost ([shchur2026fev](https://arxiv.org/html/2509.26468)) | Model generation, tasks, splits, tuning |
| How much does leakage matter? | It usually helps scores ([aksu2024gift](https://arxiv.org/html/2410.10393)†), sometimes a lot ([meyer2025rethinking](https://arxiv.org/html/2510.13654)†) | Gap bounded near 5-6% in one test ([yang2026how](https://arxiv.org/html/2611.35071)†). Ranking unchanged without flagged tasks ([shchur2026fev](https://arxiv.org/html/2509.26468)) | Metric, model, dose, direct or time-overlap leakage |
| Are TSFMs well calibrated? | Better than baselines ([adler2026beyond](https://arxiv.org/html/2510.16060)). Chronos-2 leads its authors' comparison ([ansari2026chronos](https://arxiv.org/html/2610.41956)†) | Miscalibrated by horizon ([decker2026evaluating](https://arxiv.org/html/2611.03592)). 80% intervals under-cover on 2026 data ([moghadasi2026later](https://arxiv.org/html/2609.10357)†) | Pooled or fine-grained, relative or absolute |
| Do pretrained LLM weights help? | Yes, under cross-domain shift ([qiu2026rethinking](https://arxiv.org/html/2602.14744)†) | No, on per-dataset benchmarks ([tan2024are](https://arxiv.org/html/2406.16964), [zhang2025from](https://arxiv.org/abs/2504.08818)†‡) | Training regime |
| Does scale help? | Yes, mostly, up to 2.5B ([khwaja2026toto](https://arxiv.org/html/2605.20119)†) | No, the small model won ([liu2025moirai](https://arxiv.org/html/2511.11698)†) | About 5T points against about 295B |
| Does fine-tuning help? | Yes with suitable hyperparameters, especially at long horizons. Its Chronos-2 LoRA loses on small datasets ([laglil2026foundation](https://arxiv.org/html/2607.23146)†) | Rarely by a meaningful margin ([tanjerome2026when](https://arxiv.org/html/2607.04919)†) | Models, datasets, metrics |
| Do static rankings hold on live data? | Live rankings reshuffle ([wen2026livehouse](https://arxiv.org/html/2608.17299)†) | Models stay robust on live energy data ([meyer2026tsarena](https://arxiv.org/abs/2512.20761)†‡) | Datasets and questions differ |
| Are universal TSFMs a sound goal? | The benchmark gains above | A position paper calls it a category error ([dai2026position](https://arxiv.org/abs/2602.05287)†‡) | Argument not read |

The live-data challenge is weaker than it sounds. Its headline favors TSFMs over classical methods, yet its table as read ranks ARIMA above TimesFM-2.5 on CRPS, and the study gives no uncertainty estimates ([wen2026livehouse](https://arxiv.org/html/2608.17299)†).

## Gaps and open questions

A follow-up research round to close these was not run. Each item means "not found in these searches", not "does not exist".

1. **When will adaptation pay off?** Cheap dataset features did not predict it ([tanjerome2026when](https://arxiv.org/html/2607.04919)†). No peer-reviewed, tuned fine-tuning study across current leading models was found.
2. **Can contamination be measured?** Audit and membership scores are weak or near chance ([li2026tsfmaudit](https://arxiv.org/html/2605.26161)†, [yang2026how](https://arxiv.org/html/2611.35071)†). The one clean retrain of a released model family found was Moirai on GIFT-Eval ([aksu2024gift](https://arxiv.org/html/2410.10393)†).
3. **Do models use past covariates and causal structure?** Early tests say poorly ([ghoroghchian2026foundations](https://arxiv.org/html/2610.02058)†, [bai2026forecasting](https://arxiv.org/abs/2610.31869)†‡). The newest models are untested.
4. **Are the baselines fair?** No broad comparison of fine-tuned TSFMs against carefully tuned boosting or deep models was found.
5. **Joint uncertainty and usable output:** per-step quantiles do not give coherent paths ([piao2026are](https://arxiv.org/html/2612.07139)†), and conditional miscalibration survives recalibration ([decker2026evaluating](https://arxiv.org/html/2611.03592)).
6. **Non-forecasting benchmarks:** no independent, unified benchmark for classification, anomaly detection, imputation and representations was found.
7. **Production evidence:** no peer-reviewed study of monitoring, drift or cost over time was found. No targeted search for industry case studies was run.
8. **Compression and retrieval:** efficiency metrics do not match across papers, and harmful retrieved context is unsolved ([xie2026survey](https://arxiv.org/html/2607.20002)).
9. **Text and metadata inputs:** Chronos-2 takes neither ([ansari2026chronos](https://arxiv.org/html/2610.41956)†), and language models still struggled to reason about series in 2024 tests ([merrill2024language](https://arxiv.org/abs/2404.11757)†‡).

## Reading list

1. [shchur2026fev](https://arxiv.org/html/2509.26468): what "beats the baselines" means, with intervals, covariates and leakage handling.
2. [podest2026tirex](https://arxiv.org/html/2607.01204): current multivariate design, ablations and a careful comparison with Chronos-2.
3. [xie2026survey](https://arxiv.org/html/2607.20002): the best-verified map of adaptation.
4. [meyer2025rethinking](https://arxiv.org/html/2510.13654)†: how leakage enters evaluation (preprint).
5. [decker2026evaluating](https://arxiv.org/html/2611.03592): why a single calibration number misleads.

## Paper table

| Citation key | Title | Year | Venue | Status | Depth |
|---|---|---|---|---|---|
| abeywickrama2026recurrent | Recurrent Domain Incremental Adaptation of Time-Series Foundation Models | 2026 | arXiv (under review) | Unverified | abstract only |
| adler2026beyond | Beyond Accuracy: Are Time Series Foundation Models Well-Calibrated? | 2026 | ICLR 2026 | Peer-reviewed | full text (partial) |
| aksu2024gift | GIFT-Eval: A Benchmark For General Time Series Forecasting Model Evaluation | 2024 | NeurIPS 2024 TSALM Workshop | Workshop | full text (partial) |
| aliullah2026parameter | Parameter-Efficient Adaptation of Time Series Foundation Models for Electrical Load Forecasting | 2026 | arXiv (authors say PESS 2026) | Unverified | abstract only |
| ansari2024chronos | Chronos: Learning the Language of Time Series | 2024 | TMLR | Peer-reviewed | abstract only |
| ansari2025chronos | Chronos-2: From Univariate to Universal Forecasting | 2025 | arXiv | Preprint | abstract only |
| ansari2026chronos | Chronos-2: A foundation model for multivariate time series forecasting | 2026 | arXiv (extended version of 2510.15821) | Unverified | full text (partial) |
| asadi2026align | Align-RAG: Alignment Is All You Need for TSFM In-Context Learning | 2026 | arXiv | Unverified | title only |
| auer2025tirex | TiRex: Zero-Shot Forecasting Across Long and Short Horizons with Enhanced In-Context Learning | 2025 | NeurIPS 2025 | Peer-reviewed | abstract only |
| bai2026forecasting | Forecasting Associations, Not Interventions: A Preregistered Causal Audit of Covariate-Aware Time Series Foundation Models | 2026 | arXiv | Unverified | abstract only |
| bao2026decision | Decision-Aligned Reinforcement Learning for Time-Series Foundation Models | 2026 | arXiv | Unverified | abstract only |
| besher2026beyond | Beyond Point Forecasts: A Survey on Probabilistic Forecasting for Time Series and Spatiotemporal Data | 2026 | arXiv (lists TMLR 11/2026) | Unverified | full text (partial) |
| biswas2026distillation | Distillation of Synthetic Data for Time Series Foundation Models | 2026 | arXiv | Unverified | snippet |
| cakiroglu2026when | When Does Retrieval Help Time-Series Forecasting? | 2026 | arXiv | Unverified | title only |
| chen2025visionts | VisionTS: Visual Masked Autoencoders Are Free-Lunch Zero-Shot Time Series Forecasters | 2025 | ICML 2025 | Peer-reviewed | full text (partial) |
| chen2026swift | SWIFT: Sample-Wise Instance Fine-Tuning of Time-Series Foundation Models for Forecasting | 2026 | arXiv (submitted to Neural Networks) | Preprint | full text |
| chi2026roar | ROAR: Retrieval Opportunity-Aware Refinement for Zero-Shot Time Series Forecasting | 2026 | arXiv | Unverified | title only |
| csur2026time | Time Series Forecasting Methods: A Systematic Review from Classical Models to Deep Learning | 2026 | ACM CSUR (lead) | Unverified | snippet |
| cuppers2026context | In-Context Time Series Classification with Random Convolutional Features | 2026 | arXiv | Preprint | full text |
| dai2026position | Position: Universal Time Series Foundation Models Rest on a Category Error | 2026 | arXiv | Unverified | abstract only |
| das2024decoder | A decoder-only foundation model for time-series forecasting | 2024 | ICML 2024 | Peer-reviewed | full text |
| decker2026evaluating | Evaluating Uncertainty Calibration in Probabilistic Time Series Foundation Models | 2026 | NeurIPS 2026 Evaluations and Datasets Track | Peer-reviewed | full text (partial) |
| dilling2026survey | A Survey on Current Practices for Time Series Foundation Model Evaluation | 2026 | Zenodo | Unverified | abstract only |
| ekambaram2024tiny | Tiny Time Mixers (TTMs): Fast Pre-trained Models for Enhanced Zero/Few-Shot Forecasting of Multivariate Time Series | 2024 | NeurIPS 2024 | Peer-reviewed | abstract only |
| ekambaram2026tspulse | TSPulse: Tiny Pre-Trained Models with Disentangled Representations for Rapid Time-Series Analysis | 2026 | ICLR 2026 | Peer-reviewed | abstract only |
| faw2025context | In-Context Fine-Tuning for Time-Series Foundation Models | 2025 | ICML 2025 | Peer-reviewed | full text |
| feofanov2026mantisv2 | MantisV2: Closing the Zero-Shot Gap in Time Series Classification with Synthetic Data and Test-Time Strategies | 2026 | arXiv | Unverified | abstract only |
| gao2024units | UniTS: A Unified Multi-Task Time Series Model | 2024 | NeurIPS 2024 | Peer-reviewed | full text (partial) |
| garza2023timegpt | TimeGPT-1 | 2023 | arXiv | Preprint | abstract only |
| garza2025timecopilot | TimeCopilot | 2025 | arXiv | Unverified | full text |
| ghoroghchian2026foundations | Foundations without Fundamentals: Zero-Shot Blind Spots in Time Series FMs | 2026 | arXiv | Unverified | full text |
| goktas2026tempusbench | TempusBench: An Evaluation Framework for Time-Series Forecasting | 2026 | arXiv | Unverified | abstract only |
| goswami2024moment | MOMENT: A Family of Open Time-series Foundation Models | 2024 | ICML 2024 | Peer-reviewed | full text (partial) |
| gruver2023large | Large Language Models Are Zero-Shot Time Series Forecasters | 2023 | NeurIPS 2023 | Peer-reviewed | abstract only |
| he2026freshcast | FreshCast: Timely and Complementary Retrieval for Frozen Time Series Forecasters | 2026 | arXiv | Unverified | title only |
| hoo2026from | From Tables to Time: Extending TabPFN-v2 to Time Series Forecasting | 2026 | TMLR | Peer-reviewed | full text (partial) |
| jain2026timesfm | TimesFM-3: A zero-shot foundation model for multivariate forecasting | 2026 | Google Research blog | Unverified | full text |
| jin2024time | Time-LLM: Time Series Forecasting by Reprogramming Large Language Models | 2024 | ICLR 2024 | Peer-reviewed | record only |
| jin2026large | Large Models for Time Series and Spatio-Temporal Data: A Survey and Outlook | 2026 | arXiv (authors say ACM CSUR) | Unverified | full text (partial) |
| khwaja2026toto | Toto 2.0: Time Series Forecasting Enters the Scaling Era | 2026 | arXiv | Preprint | full text |
| kim2026dynamic | Dynamic Multi-Step Decoding for Time-Series Foundation Models | 2026 | arXiv | Unverified | abstract only |
| kim2026leveraging | Leveraging a fine-tuned time-series foundation model for respiratory signal prediction with a limited number of patients: a feasibility study | 2026 | arXiv | Unverified | abstract only |
| kottapalli2025foundation | Foundation Models for Time Series: A Survey | 2025 | arXiv | Unverified | abstract only |
| laglil2026foundation | Foundation Models and Fine-Tuning: Toward a New Generation of Models for Time Series Forecasting | 2026 | arXiv | Unverified | full text (partial) |
| lan2026anlu | Anlu: Enabling In-Context Time Series Anomaly Detection in Foundation Models via Counterfactual Supervision | 2026 | arXiv | Unverified | abstract only |
| lan2026towards | Towards Foundation Models for Zero-Shot Time Series Anomaly Detection: Leveraging Synthetic Data and Relative Context Discrepancy | 2026 | arXiv (PMLR v306 lead) | Unverified | abstract only |
| langer2026opentslm | OpenTSLM: Time-Series Language Models for Reasoning over Multivariate Medical Text- and Time-Series Data | 2026 | arXiv (ICML 2026 lead) | Unverified | record only |
| li2025tsfm | TSFM-Bench: A Comprehensive and Unified Benchmark of Foundation Models for Time Series Forecasting | 2025 | arXiv (KDD 2025 lead) | Unverified | abstract only |
| li2026distilling | Distilling Time Series Foundation Models for Efficient Forecasting | 2026 | arXiv (ICASSP 2026 lead) | Unverified | full text |
| li2026mora | MORA: Correcting Time Series Forecasts with Coarse Future Signals | 2026 | arXiv | Unverified | abstract only |
| li2026trace | TRACE: Time SeRies PArameter EffiCient FinE-tuning | 2026 | arXiv | Unverified | snippet |
| li2026tsfmaudit | TSFMAudit: Data Contamination Auditing in Forecasting Time Series Foundation Models | 2026 | arXiv | Unverified | full text (partial) |
| liang2024foundation | Foundation Models for Time Series Analysis: A Tutorial and Survey | 2024 | arXiv (authors say KDD 2024) | Unverified | full text |
| liu2024elephant | The Elephant in the Room: Towards A Reliable Time-Series Anomaly Detection Benchmark | 2024 | NeurIPS 2024 Datasets and Benchmarks Track | Peer-reviewed | snippet |
| liu2024timer | Timer: Generative Pre-trained Transformers Are Large Time Series Models | 2024 | ICML 2024 | Peer-reviewed | abstract only |
| liu2025empowering | Empowering Time Series Analysis with Synthetic Data: A Survey and Outlook in the Era of Foundation Models | 2025 | arXiv | Unverified | abstract only |
| liu2025how | How Can Time Series Analysis Benefit From Multiple Modalities? A Survey and Outlook | 2025 | arXiv | Unverified | abstract only |
| liu2025moirai | Moirai 2.0: When Less Is More for Time Series Forecasting | 2025 | arXiv | Preprint | full text |
| liu2025sundial | Sundial: A Family of Highly Capable Time Series Foundation Models | 2025 | ICML 2025 | Peer-reviewed | full text (partial) |
| liu2025timer | Timer-XL: Long-Context Transformers for Unified Time Series Forecasting | 2025 | ICLR 2025 | Peer-reviewed | abstract only |
| liu2026from | From Retrieval to Recognition:Knowledge-Enhanced Post-training of Time Series Foundation Models for Classification | 2026 | arXiv (authors say NeurIPS 2026) | Unverified | abstract only |
| liu2026timers1 | Timer-S1: A Billion-Scale Time Series Foundation Model with Serial Scaling | 2026 | arXiv | Unverified | abstract only |
| liu2026timersi | TimeRSI: Towards Self-Improved Agentic Deployment for Time-Series Foundation Models | 2026 | arXiv | Unverified | abstract only |
| merrill2024language | Language Models Still Struggle to Zero-shot Reason about Time Series | 2024 | arXiv (EMNLP Findings 2024 lead) | Unverified | abstract only |
| meyer2025rethinking | Rethinking Evaluation in the Era of Time Series Foundation Models: (Un)known Information Leakage Challenges | 2025 | arXiv | Preprint | full text (partial) |
| meyer2026t0 | t0: A Time-Series Foundation Model for Forecasting with Context | 2026 | arXiv | Unverified | abstract only |
| meyer2026tsarena | TS-Arena -- A Live Forecast Pre-Registration Platform | 2026 | arXiv (KDD lead) | Unverified | abstract only |
| miller2024survey | A Survey of Deep Learning and Foundation Models for Time Series Forecasting | 2024 | arXiv | Unverified | abstract only |
| moghadasi2026later | A Later Test Set Is Not a New Domain: Pretraining Familiarity Survives a Contamination-Free Hold-Out | 2026 | arXiv | Unverified | full text |
| nallagatla2026adacast | AdaCast: Conditional Parameter Generation for Adaptive Time Series Forecasting | 2026 | arXiv | Unverified | abstract only |
| nicolaysen2026zero | Zero-shot time-series foundation models against the Khepri v1.5 baselines for 96-hour carbon-intensity forecasts in nine Nordic bidding zones: a preregistered comparison | 2026 | arXiv | Unverified | abstract only |
| ning2025ts | TS-RAG: Retrieval-Augmented Generation based Time Series Foundation Models are Stronger Zero-Shot Forecaster | 2025 | NeurIPS 2025 | Peer-reviewed | full text (partial) |
| ning2026timerouter | TimeRouter: Efficient and Adaptive Routing of Time-Series Foundation Models | 2026 | arXiv | Unverified | full text |
| orourke2026rocketpfn | RocketPFN: Accurate Time Series Classification via In-Context Learning | 2026 | arXiv | Unverified | abstract only |
| padilha2026are | Are We Really Benchmarking Forecasting Models? The Impact of Preprocessing on Time Series Performance | 2026 | arXiv | Unverified | full text (partial) |
| pan2026evaluating | Evaluating Time Series Foundation Models for Electricity Price Forecasting: Contamination Risk, Distributional Shifts, and Covariate Dependence | 2026 | arXiv | Unverified | full text |
| park2025probabilistic | Probabilistic Forecasting for Building Energy Systems using Time-Series Foundation Models | 2025 | arXiv | Unverified | snippet |
| petralia2026timestral | Timestral | 2026 | arXiv | Unverified | full text |
| piao2026are | Are Time Series Foundation Models Ready for Real-World Deployment? A Benchmark of Real-World Laws, Paths and Events | 2026 | arXiv | Unverified | full text (partial) |
| podest2026tirex | TiRex-2: Generalizing TiRex to Multivariate Data and Streaming | 2026 | NeurIPS 2026 | Peer-reviewed | full text (partial) |
| qiao2026time | It's TIME: Towards the Next Generation of Time Series Forecasting Benchmarks | 2026 | ICML 2026 | Peer-reviewed | full text (partial) |
| qiu2024tfb | TFB: Towards Comprehensive and Fair Benchmarking of Time Series Forecasting Methods | 2024 | PVLDB (as stated in paper) | Unverified | full text |
| qiu2026rethinking | Rethinking the Role of LLMs in Time Series Forecasting | 2026 | arXiv | Preprint | full text (partial) |
| rasul2023lag | Lag-Llama: Towards Foundation Models for Probabilistic Time Series Forecasting | 2023 | NeurIPS 2023 R0-FoMo Workshop | Workshop | abstract only |
| saha2026foundation | A Foundation Model for Instruction-Conditioned In-Context Time Series Tasks | 2026 | arXiv | Unverified | abstract only |
| sharma2026fedchronos | FedChronos: Federated Fine-Tuning of Time-Series Foundation Models for Privacy-Preserving Commodity Price Forecasting | 2026 | arXiv | Unverified | abstract only |
| shchur2026fev | fev-bench: A Realistic Benchmark for Time Series Forecasting | 2026 | NeurIPS 2026 Evaluations and Datasets Track | Peer-reviewed | full text (partial) |
| shen2025visionts | VisionTS++: Cross-Modal Time Series Foundation Model with Continual Pre-trained Vision Backbones | 2025 | arXiv (withdrawn from ICLR 2026) | Preprint | record only |
| tan2024are | Are Language Models Actually Useful for Time Series Forecasting? | 2024 | NeurIPS 2024 | Peer-reviewed | full text (partial) |
| tanjerome2026when | When Do Foundation Models Pay Off? A Break-Even Analysis of Pretrained Time Series Forecasters | 2026 | arXiv | Unverified | full text |
| toner2025performance | Performance of Zero-Shot Time Series Foundation Models on Cloud Data | 2025 | arXiv | Unverified | full text |
| tsrbench2026 | TSRBench: Benchmarking Time-Series Retrieval | 2026 | KDD 2026 (lead) | Unverified | title only |
| voggenberger2026unused | The Unused Input: The Initial State as a Conditioning Interface for Recurrent TSFMs | 2026 | arXiv (authors say NeurIPS 2026 workshop) | Unverified | abstract only |
| wen2026livehouse | LiveHouse-TS: An Open-world Living Benchmark for Time Series Foundation Models | 2026 | arXiv | Unverified | full text (partial) |
| won2026attenuated | Attenuated in-context identification in time-series foundation models: diagnosis under counterfactual inputs and repair by synthetic forced-system fine-tuning | 2026 | arXiv | Unverified | abstract only |
| woo2024unified | Unified Training of Universal Time Series Forecasting Transformers | 2024 | ICML 2024 | Peer-reviewed | abstract only |
| xie2026survey | A Survey of Post-Training in Time Series Foundation Models | 2026 | TMLR | Peer-reviewed | full text |
| xie2026tabby | Tabby: An Open Pretraining Recipe for Time Series Foundation Models | 2026 | arXiv | Unverified | abstract only |
| yang2026how | How much does pretraining contamination help time series foundation models? | 2026 | arXiv | Unverified | full text |
| ye2025empowering | Empowering Time Series Analysis with Foundation Models: A Comprehensive Survey | 2025 | arXiv | Unverified | full text (partial) |
| yu2026memts | MEMTS: Internalizing Domain Knowledge via Parameterized Memory for Retrieval-Free Domain Adaptation of Time Series Foundation Models | 2026 | arXiv (KDD 2026 lead) | Unverified | title only |
| zhang2025from | From Tokenizer Bias to Backbone Capability: A Controlled Study of LLMs for Time Series Forecasting | 2025 | arXiv | Unverified | abstract only |
| zhang2026beyond | Beyond Static Leaderboards: Capability-Focused Evaluation with Structural Diversity for Time Series Foundation Models | 2026 | arXiv | Unverified | abstract only |
| zhang2026echo | ECHO: Correcting Time Series Foundation Model Forecasts with Historical Analogues and Errors | 2026 | arXiv | Unverified | title only |
| zhang2026timer | Timer-M1: A Multivariate Time Series Foundation Model via Learning Primitives | 2026 | arXiv | Unverified | full text |
| zhao2025less | Less is More: Unlocking Specialization of Time Series Foundation Models via Structured Pruning | 2025 | NeurIPS 2025 | Peer-reviewed | full text (partial) |
| zhou2023one | One Fits All: Power General Time Series Analysis by Pretrained LM | 2023 | NeurIPS 2023 | Peer-reviewed | record only |
| zhou2026normality | Normality Constraint Learning: Adapting Foundation Models for Time Series Anomaly Detection | 2026 | arXiv | Unverified | abstract only |
| zhu2026when | When Foundation Models are One-Liners: Limitations and Future Directions for Time Series Anomaly Detection | 2026 | ICLR 2026 | Peer-reviewed | abstract only |

## Methods

- **Sources searched:** arXiv (API and HTML), OpenReview API, Semantic Scholar citation lists, web search, Zenodo, GitHub, the Google Research blog, and conference poster pages.
- **Search date:** 2026-12-07, all lookups.
- **Date range:** no start date for surveys and foundational work. Emphasis on the last three years (about December 2023 onward) for everything else. The newest paper included was posted 2026-12-04.
- **Inclusion:** works with a paper record in the research notes. Items the notes mention without a record (several late-2026 entrants and follow-ups) were left out. One entry is a developer blog (TimesFM-3). The TimesFM repository is linked as a source, not counted as a paper.
- **Scope assumptions:** orientation review. Forecasting gets most of the depth. Evaluation of anomaly detection, classification and imputation was covered only through the multi-task searches. Spatio-temporal and domain-specific models were not surveyed.
- **Not run:** a follow-up research round to fill gaps.
- **Merged records:** where two research passes recorded the same paper, the deeper reading and the status backed by a venue record were kept. The two Chronos-2 arXiv versions are listed separately.
- **Bibliography metadata:** one arXiv API lookup by identifier (101 papers, 2026-12-07) supplied arXiv classes, author lists and current titles. No paper text was read in that step. arXiv 2610.07834 appears in the notes as "Retrieval Is Not Enough" and is now titled "FreshCast". `csur2026time` and `tsrbench2026` use a title or venue word in the key.
- **Blocked or failed:** the full text of the anomaly-detection critique (`zhu2026when`) was behind a bot check. Several Semantic Scholar requests returned HTTP 429. The t0 HTML page returned 404.
- **Left unread:** most long papers were cut at about 100,000 characters. Live leaderboards were not checked. Citation chasing was partial, and none was done for surveys. Research passes stopped at tool-call budgets. Venue records were not checked for most 2026 preprints.

## References

- **abeywickrama2026recurrent**: Sachith Abeywickrama et al (2026). Recurrent Domain Incremental Adaptation of Time-Series Foundation Models. arXiv (under review). <https://arxiv.org/abs/2611.24075>
- **adler2026beyond**: Coen Adler et al (2026). Beyond Accuracy: Are Time Series Foundation Models Well-Calibrated?. ICLR 2026. <https://arxiv.org/html/2510.16060>
- **aksu2024gift**: Taha Aksu et al (2024). GIFT-Eval: A Benchmark For General Time Series Forecasting Model Evaluation. NeurIPS 2024 TSALM Workshop. <https://arxiv.org/html/2410.10393>
- **aliullah2026parameter**: Aliullah et al (2026). Parameter-Efficient Adaptation of Time Series Foundation Models for Electrical Load Forecasting. arXiv (authors say PESS 2026). <https://arxiv.org/abs/2610.28200>
- **ansari2024chronos**: Abdul Fatir Ansari et al (2024). Chronos: Learning the Language of Time Series. TMLR. <https://arxiv.org/abs/2403.07815>
- **ansari2025chronos**: Abdul Fatir Ansari et al (2025). Chronos-2: From Univariate to Universal Forecasting. arXiv. <https://arxiv.org/abs/2510.15821>
- **ansari2026chronos**: Abdul Fatir Ansari et al (2026). Chronos-2: A foundation model for multivariate time series forecasting. arXiv (extended version of 2510.15821). <https://arxiv.org/html/2610.41956>
- **asadi2026align**: Mohammad Asadi et al (2026). Align-RAG: Alignment Is All You Need for TSFM In-Context Learning. arXiv. <https://arxiv.org/abs/2608.05571>
- **auer2025tirex**: Andreas Auer et al (2025). TiRex: Zero-Shot Forecasting Across Long and Short Horizons with Enhanced In-Context Learning. NeurIPS 2025. <https://arxiv.org/abs/2505.23719>
- **bai2026forecasting**: Zong-Han Bai (2026). Forecasting Associations, Not Interventions: A Preregistered Causal Audit of Covariate-Aware Time Series Foundation Models. arXiv. <https://arxiv.org/abs/2610.31869>
- **bao2026decision**: Yifan Bao et al (2026). Decision-Aligned Reinforcement Learning for Time-Series Foundation Models. arXiv. <https://arxiv.org/abs/2612.03928>
- **besher2026beyond**: Donia Besher et al (2026). Beyond Point Forecasts: A Survey on Probabilistic Forecasting for Time Series and Spatiotemporal Data. arXiv (lists TMLR 11/2026). <https://arxiv.org/html/2609.13345>
- **biswas2026distillation**: Niloy Biswas, Noureddine El Karoui (2026). Distillation of Synthetic Data for Time Series Foundation Models. arXiv. <https://arxiv.org/abs/2609.09586>
- **cakiroglu2026when**: Mert Onur Cakiroglu et al (2026). When Does Retrieval Help Time-Series Forecasting?. arXiv. <https://arxiv.org/abs/2609.20193>
- **chen2025visionts**: Mouxiang Chen et al (2025). VisionTS: Visual Masked Autoencoders Are Free-Lunch Zero-Shot Time Series Forecasters. ICML 2025. <https://arxiv.org/html/2408.17253>
- **chen2026swift**: Yang Chen et al (2026). SWIFT: Sample-Wise Instance Fine-Tuning of Time-Series Foundation Models for Forecasting. arXiv (submitted to Neural Networks). <https://arxiv.org/html/2611.17915>
- **chi2026roar**: Jinjin Chi et al (2026). ROAR: Retrieval Opportunity-Aware Refinement for Zero-Shot Time Series Forecasting. arXiv. <https://arxiv.org/abs/2605.24911>
- **csur2026time**: Frank Emmert-Streib, Shailesh Tripathi, Olli Yli-Harja (2026). Time Series Forecasting Methods: A Systematic Review from Classical Models to Deep Learning. ACM CSUR (lead). <https://dl.acm.org/doi/10.1145/3828164>
- **cuppers2026context**: Joscha Cüppers, Jilles Vreeken (2026). In-Context Time Series Classification with Random Convolutional Features. arXiv. <https://arxiv.org/html/2607.19234>
- **dai2026position**: Xilin Dai et al (2026). Position: Universal Time Series Foundation Models Rest on a Category Error. arXiv. <https://arxiv.org/abs/2602.05287>
- **das2024decoder**: Abhimanyu Das et al (2024). A decoder-only foundation model for time-series forecasting. ICML 2024. <https://arxiv.org/html/2310.10688>
- **decker2026evaluating**: Thomas Decker, Volker Tresp (2026). Evaluating Uncertainty Calibration in Probabilistic Time Series Foundation Models. NeurIPS 2026 Evaluations and Datasets Track. <https://arxiv.org/html/2611.03592>
- **dilling2026survey**: Ties Dilling et al (2026). A Survey on Current Practices for Time Series Foundation Model Evaluation. Zenodo. <https://zenodo.org/records/24282220>
- **ekambaram2024tiny**: Vijay Ekambaram et al (2024). Tiny Time Mixers (TTMs): Fast Pre-trained Models for Enhanced Zero/Few-Shot Forecasting of Multivariate Time Series. NeurIPS 2024. <https://arxiv.org/abs/2401.03955>
- **ekambaram2026tspulse**: Vijay Ekambaram et al (2026). TSPulse: Tiny Pre-Trained Models with Disentangled Representations for Rapid Time-Series Analysis. ICLR 2026. <https://arxiv.org/abs/2505.13033>
- **faw2025context**: Matthew Faw et al (2025). In-Context Fine-Tuning for Time-Series Foundation Models. ICML 2025. <https://arxiv.org/html/2410.24087>
- **feofanov2026mantisv2**: Vasilii Feofanov et al (2026). MantisV2: Closing the Zero-Shot Gap in Time Series Classification with Synthetic Data and Test-Time Strategies. arXiv. <https://arxiv.org/abs/2602.17868>
- **gao2024units**: Shanghua Gao et al (2024). UniTS: A Unified Multi-Task Time Series Model. NeurIPS 2024. <https://arxiv.org/html/2403.00131>
- **garza2023timegpt**: Azul Garza, Cristian Challu, Max Mergenthaler-Canseco (2023). TimeGPT-1. arXiv. <https://arxiv.org/abs/2310.03589>
- **garza2025timecopilot**: Azul Garza, Renée Rosillo (2025). TimeCopilot. arXiv. <https://arxiv.org/html/2509.00616>
- **ghoroghchian2026foundations**: Nafiseh Ghoroghchian et al (2026). Foundations without Fundamentals: Zero-Shot Blind Spots in Time Series FMs. arXiv. <https://arxiv.org/html/2610.02058>
- **goktas2026tempusbench**: Denizalp Goktas et al (2026). TempusBench: An Evaluation Framework for Time-Series Forecasting. arXiv. <https://arxiv.org/abs/2604.11529>
- **goswami2024moment**: Mononito Goswami et al (2024). MOMENT: A Family of Open Time-series Foundation Models. ICML 2024. <https://arxiv.org/html/2402.03885>
- **gruver2023large**: Nate Gruver et al (2023). Large Language Models Are Zero-Shot Time Series Forecasters. NeurIPS 2023. <https://arxiv.org/abs/2310.07820>
- **he2026freshcast**: Chao He et al (2026). FreshCast: Timely and Complementary Retrieval for Frozen Time Series Forecasters. arXiv. <https://arxiv.org/abs/2610.07834>
- **hoo2026from**: Shi Bin Hoo et al (2026). From Tables to Time: Extending TabPFN-v2 to Time Series Forecasting. TMLR. <https://arxiv.org/html/2501.02945>
- **jain2026timesfm**: Ayush Jain, Rajat Sen (2026). TimesFM-3: A zero-shot foundation model for multivariate forecasting. Google Research blog. <https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/>
- **jin2024time**: Ming Jin et al (2024). Time-LLM: Time Series Forecasting by Reprogramming Large Language Models. ICLR 2024. <https://openreview.net/forum?id=Unb5CVPtae>
- **jin2026large**: Ming Jin et al (2026). Large Models for Time Series and Spatio-Temporal Data: A Survey and Outlook. arXiv (authors say ACM CSUR). <https://arxiv.org/html/2310.10196>
- **khwaja2026toto**: Emaad Khwaja et al (2026). Toto 2.0: Time Series Forecasting Enters the Scaling Era. arXiv. <https://arxiv.org/html/2605.20119>
- **kim2026dynamic**: Birmjune Kim, Hyungju Lee, Hyun Oh Song (2026). Dynamic Multi-Step Decoding for Time-Series Foundation Models. arXiv. <https://arxiv.org/abs/2610.34409>
- **kim2026leveraging**: Changhwan Kim et al (2026). Leveraging a fine-tuned time-series foundation model for respiratory signal prediction with a limited number of patients: a feasibility study. arXiv. <https://arxiv.org/abs/2612.02886>
- **kottapalli2025foundation**: Siva Rama Krishna Kottapalli et al (2025). Foundation Models for Time Series: A Survey. arXiv. <https://arxiv.org/abs/2504.04011>
- **laglil2026foundation**: Morad Laglil et al (2026). Foundation Models and Fine-Tuning: Toward a New Generation of Models for Time Series Forecasting. arXiv. <https://arxiv.org/html/2607.23146>
- **lan2026anlu**: Tian Lan et al (2026). Anlu: Enabling In-Context Time Series Anomaly Detection in Foundation Models via Counterfactual Supervision. arXiv. <https://arxiv.org/abs/2610.06180>
- **lan2026towards**: Tian Lan et al (2026). Towards Foundation Models for Zero-Shot Time Series Anomaly Detection: Leveraging Synthetic Data and Relative Context Discrepancy. arXiv (PMLR v306 lead). <https://arxiv.org/abs/2509.21190>
- **langer2026opentslm**: Patrick Langer et al (2026). OpenTSLM: Time-Series Language Models for Reasoning over Multivariate Medical Text- and Time-Series Data. arXiv (ICML 2026 lead). <https://arxiv.org/abs/2510.02410>
- **li2025tsfm**: Zhe Li et al (2025). TSFM-Bench: A Comprehensive and Unified Benchmark of Foundation Models for Time Series Forecasting. arXiv (KDD 2025 lead). <https://arxiv.org/abs/2410.11802>
- **li2026distilling**: Yuqi Li et al (2026). Distilling Time Series Foundation Models for Efficient Forecasting. arXiv (ICASSP 2026 lead). <https://arxiv.org/html/2601.12785>
- **li2026mora**: Hu Li et al (2026). MORA: Correcting Time Series Forecasts with Coarse Future Signals. arXiv. <https://arxiv.org/abs/2611.15413>
- **li2026trace**: Yuze Li, Wei Zhu (2026). TRACE: Time SeRies PArameter EffiCient FinE-tuning. arXiv. <https://arxiv.org/abs/2503.16991>
- **li2026tsfmaudit**: Hongkai Li et al (2026). TSFMAudit: Data Contamination Auditing in Forecasting Time Series Foundation Models. arXiv. <https://arxiv.org/html/2605.26161>
- **liang2024foundation**: Yuxuan Liang et al (2024). Foundation Models for Time Series Analysis: A Tutorial and Survey. arXiv (authors say KDD 2024). <https://arxiv.org/html/2403.14735>
- **liu2024elephant**: Qinghua Liu, John Paparrizos (2024). The Elephant in the Room: Towards A Reliable Time-Series Anomaly Detection Benchmark. NeurIPS 2024 Datasets and Benchmarks Track. <https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf>
- **liu2024timer**: Yong Liu et al (2024). Timer: Generative Pre-trained Transformers Are Large Time Series Models. ICML 2024. <https://arxiv.org/abs/2402.02368>
- **liu2025empowering**: Xu Liu et al (2025). Empowering Time Series Analysis with Synthetic Data: A Survey and Outlook in the Era of Foundation Models. arXiv. <https://arxiv.org/abs/2503.11411>
- **liu2025how**: Haoxin Liu et al (2025). How Can Time Series Analysis Benefit From Multiple Modalities? A Survey and Outlook. arXiv. <https://arxiv.org/abs/2503.11835>
- **liu2025moirai**: Chenghao Liu et al (2025). Moirai 2.0: When Less Is More for Time Series Forecasting. arXiv. <https://arxiv.org/html/2511.11698>
- **liu2025sundial**: Yong Liu et al (2025). Sundial: A Family of Highly Capable Time Series Foundation Models. ICML 2025. <https://arxiv.org/html/2502.00816>
- **liu2025timer**: Yong Liu et al (2025). Timer-XL: Long-Context Transformers for Unified Time Series Forecasting. ICLR 2025. <https://arxiv.org/abs/2410.04803>
- **liu2026from**: Zhen Liu et al (2026). From Retrieval to Recognition:Knowledge-Enhanced Post-training of Time Series Foundation Models for Classification. arXiv (authors say NeurIPS 2026). <https://arxiv.org/abs/2610.26114>
- **liu2026timers1**: Yong Liu et al (2026). Timer-S1: A Billion-Scale Time Series Foundation Model with Serial Scaling. arXiv. <https://arxiv.org/abs/2603.04791>
- **liu2026timersi**: Haoxin Liu et al (2026). TimeRSI: Towards Self-Improved Agentic Deployment for Time-Series Foundation Models. arXiv. <https://arxiv.org/abs/2610.19725>
- **merrill2024language**: Mike A. Merrill et al (2024). Language Models Still Struggle to Zero-shot Reason about Time Series. arXiv (EMNLP Findings 2024 lead). <https://arxiv.org/abs/2404.11757>
- **meyer2025rethinking**: Marcel Meyer et al (2025). Rethinking Evaluation in the Era of Time Series Foundation Models: (Un)known Information Leakage Challenges. arXiv. <https://arxiv.org/html/2510.13654>
- **meyer2026t0**: Lucas Meyer et al (2026). t0: A Time-Series Foundation Model for Forecasting with Context. arXiv. <https://arxiv.org/abs/2609.24559>
- **meyer2026tsarena**: Marcel Meyer et al (2026). TS-Arena -- A Live Forecast Pre-Registration Platform. arXiv (KDD lead). <https://arxiv.org/abs/2512.20761>
- **miller2024survey**: John A. Miller et al (2024). A Survey of Deep Learning and Foundation Models for Time Series Forecasting. arXiv. <https://arxiv.org/abs/2401.13912>
- **moghadasi2026later**: Mahdi Naser Moghadasi, Faezeh Ghaderi (2026). A Later Test Set Is Not a New Domain: Pretraining Familiarity Survives a Contamination-Free Hold-Out. arXiv. <https://arxiv.org/html/2609.10357>
- **nallagatla2026adacast**: Darahaas Nallagatla, Darryl Cherian Jacob, Pan He (2026). AdaCast: Conditional Parameter Generation for Adaptive Time Series Forecasting. arXiv. <https://arxiv.org/abs/2610.12240>
- **nicolaysen2026zero**: Eirik Botten Nicolaysen (2026). Zero-shot time-series foundation models against the Khepri v1.5 baselines for 96-hour carbon-intensity forecasts in nine Nordic bidding zones: a preregistered comparison. arXiv. <https://arxiv.org/abs/2611.02895>
- **ning2025ts**: Kanghui Ning et al (2025). TS-RAG: Retrieval-Augmented Generation based Time Series Foundation Models are Stronger Zero-Shot Forecaster. NeurIPS 2025. <https://arxiv.org/html/2503.07649>
- **ning2026timerouter**: Kanghui Ning et al (2026). TimeRouter: Efficient and Adaptive Routing of Time-Series Foundation Models. arXiv. <https://arxiv.org/html/2606.11625>
- **orourke2026rocketpfn**: Franco Martino O'Rourke, Ana Trisovic, Dimitris Bertsimas (2026). RocketPFN: Accurate Time Series Classification via In-Context Learning. arXiv. <https://arxiv.org/abs/2606.21786>
- **padilha2026are**: Guilherme Afonso Galindo Padilha, Paulo S. G. de Mattos Neto, Rafael M. O. Cruz (2026). Are We Really Benchmarking Forecasting Models? The Impact of Preprocessing on Time Series Performance. arXiv. <https://arxiv.org/html/2610.09096>
- **pan2026evaluating**: Zhenghua Pan, Ahmed Aziz Ezzat (2026). Evaluating Time Series Foundation Models for Electricity Price Forecasting: Contamination Risk, Distributional Shifts, and Covariate Dependence. arXiv. <https://arxiv.org/html/2607.02623>
- **park2025probabilistic**: Young Jin Park et al (2025). Probabilistic Forecasting for Building Energy Systems using Time-Series Foundation Models. arXiv. <https://arxiv.org/abs/2506.00630>
- **petralia2026timestral**: Adrien Petralia et al (2026). Timestral. arXiv. <https://arxiv.org/html/2610.37585>
- **piao2026are**: Xihao Piao et al (2026). Are Time Series Foundation Models Ready for Real-World Deployment? A Benchmark of Real-World Laws, Paths and Events. arXiv. <https://arxiv.org/html/2612.07139>
- **podest2026tirex**: Patrick Podest et al (2026). TiRex-2: Generalizing TiRex to Multivariate Data and Streaming. NeurIPS 2026. <https://arxiv.org/html/2607.01204>
- **qiao2026time**: Zhongzheng Qiao et al (2026). It's TIME: Towards the Next Generation of Time Series Forecasting Benchmarks. ICML 2026. <https://arxiv.org/html/2602.12147>
- **qiu2024tfb**: Xiangfei Qiu et al (2024). TFB: Towards Comprehensive and Fair Benchmarking of Time Series Forecasting Methods. PVLDB (as stated in paper). <https://arxiv.org/html/2403.20150>
- **qiu2026rethinking**: Xin Qiu et al (2026). Rethinking the Role of LLMs in Time Series Forecasting. arXiv. <https://arxiv.org/html/2602.14744>
- **rasul2023lag**: Kashif Rasul et al (2023). Lag-Llama: Towards Foundation Models for Probabilistic Time Series Forecasting. NeurIPS 2023 R0-FoMo Workshop. <https://arxiv.org/abs/2310.08278>
- **saha2026foundation**: Anish Saha, Konstantin Shmakov (2026). A Foundation Model for Instruction-Conditioned In-Context Time Series Tasks. arXiv. <https://arxiv.org/abs/2603.22586>
- **sharma2026fedchronos**: Amit Sharma, Nitin Auluck, Akramul Azim (2026). FedChronos: Federated Fine-Tuning of Time-Series Foundation Models for Privacy-Preserving Commodity Price Forecasting. arXiv. <https://arxiv.org/abs/2608.01290>
- **shchur2026fev**: Oleksandr Shchur et al (2026). fev-bench: A Realistic Benchmark for Time Series Forecasting. NeurIPS 2026 Evaluations and Datasets Track. <https://arxiv.org/html/2509.26468>
- **shen2025visionts**: Lefei Shen et al (2025). VisionTS++: Cross-Modal Time Series Foundation Model with Continual Pre-trained Vision Backbones. arXiv (withdrawn from ICLR 2026). <https://arxiv.org/abs/2508.04379>
- **tan2024are**: Mingtian Tan et al (2024). Are Language Models Actually Useful for Time Series Forecasting?. NeurIPS 2024. <https://arxiv.org/html/2406.16964>
- **tanjerome2026when**: Nicholas Tan Jerome, Frank Simon (2026). When Do Foundation Models Pay Off? A Break-Even Analysis of Pretrained Time Series Forecasters. arXiv. <https://arxiv.org/html/2607.04919>
- **toner2025performance**: William Toner et al (2025). Performance of Zero-Shot Time Series Foundation Models on Cloud Data. arXiv. <https://arxiv.org/html/2502.12944>
- **tsrbench2026**: Cenjie Hu et al (2026). TSRBench: Benchmarking Time-Series Retrieval. KDD 2026 (lead). <https://doi.org/10.1145/3770855.3817598>
- **voggenberger2026unused**: Bernhard Voggenberger et al (2026). The Unused Input: The Initial State as a Conditioning Interface for Recurrent TSFMs. arXiv (authors say NeurIPS 2026 workshop). <https://arxiv.org/abs/2611.14357>
- **wen2026livehouse**: Haomin Wen et al (2026). LiveHouse-TS: An Open-world Living Benchmark for Time Series Foundation Models. arXiv. <https://arxiv.org/html/2608.17299>
- **won2026attenuated**: Hong-In Won (2026). Attenuated in-context identification in time-series foundation models: diagnosis under counterfactual inputs and repair by synthetic forced-system fine-tuning. arXiv. <https://arxiv.org/abs/2610.08118>
- **woo2024unified**: Gerald Woo et al (2024). Unified Training of Universal Time Series Forecasting Transformers. ICML 2024. <https://arxiv.org/abs/2402.02592>
- **xie2026survey**: Shifeng Xie et al (2026). A Survey of Post-Training in Time Series Foundation Models. TMLR. <https://arxiv.org/html/2607.20002>
- **xie2026tabby**: Shifeng Xie et al (2026). Tabby: An Open Pretraining Recipe for Time Series Foundation Models. arXiv. <https://arxiv.org/abs/2609.13956>
- **yang2026how**: Runshi Yang, Jyotsna Sehgal, Khashayar Bayati (2026). How much does pretraining contamination help time series foundation models?. arXiv. <https://arxiv.org/html/2611.35071>
- **ye2025empowering**: Jiexia Ye et al (2025). Empowering Time Series Analysis with Foundation Models: A Comprehensive Survey. arXiv. <https://arxiv.org/html/2405.02358>
- **yu2026memts**: Xiaoyun Yu et al (2026). MEMTS: Internalizing Domain Knowledge via Parameterized Memory for Retrieval-Free Domain Adaptation of Time Series Foundation Models. arXiv (KDD 2026 lead). <https://arxiv.org/abs/2602.13783>
- **zhang2025from**: Xinyu Zhang et al (2025). From Tokenizer Bias to Backbone Capability: A Controlled Study of LLMs for Time Series Forecasting. arXiv. <https://arxiv.org/abs/2504.08818>
- **zhang2026beyond**: Hongyin Zhang et al (2026). Beyond Static Leaderboards: Capability-Focused Evaluation with Structural Diversity for Time Series Foundation Models. arXiv. <https://arxiv.org/abs/2610.26251>
- **zhang2026echo**: Boya Zhang et al (2026). ECHO: Correcting Time Series Foundation Model Forecasts with Historical Analogues and Errors. arXiv. <https://arxiv.org/abs/2610.16433>
- **zhang2026timer**: Haoran Zhang et al (2026). Timer-M1: A Multivariate Time Series Foundation Model via Learning Primitives. arXiv. <https://arxiv.org/html/2610.11734>
- **zhao2025less**: Lifan Zhao et al (2025). Less is More: Unlocking Specialization of Time Series Foundation Models via Structured Pruning. NeurIPS 2025. <https://arxiv.org/html/2505.23195>
- **zhou2023one**: Tian Zhou et al (2023). One Fits All: Power General Time Series Analysis by Pretrained LM. NeurIPS 2023. <https://openreview.net/forum?id=gMS6FVZvmF>
- **zhou2026normality**: Xiaohui Zhou et al (2026). Normality Constraint Learning: Adapting Foundation Models for Time Series Anomaly Detection. arXiv. <https://arxiv.org/abs/2610.06453>
- **zhu2026when**: Xiaokun Zhu, Louis Carpentier, Mathias Verbeke (2026). When Foundation Models are One-Liners: Limitations and Future Directions for Time Series Anomaly Detection. ICLR 2026. <https://iclr.cc/virtual/2026/poster/10010437>

## Search log

All entries are dated 2026-12-07.

| Pass | Query or lookup | Source | Outcome |
|---|---|---|---|
| Surveys | ti: "time series" AND "foundation models" AND survey/review/tutorial | arXiv API | Yes, 6 entries |
| Surveys | "time series foundation models survey 2026" | Web search | Yes |
| Surveys | "time series foundation models benchmark 2026" | Web search | Yes |
| Surveys | abs: "time series foundation models" AND ti: survey/review/overview/position/tutorial | arXiv API | Yes, 4 entries |
| Surveys | 2607.20002v4 body (both parts) | arXiv HTML | Yes |
| Surveys | "From pre-training to post-training" techrxiv | Web search | No match |
| Surveys | Zenodo 24282220 | Zenodo | Yes |
| Surveys | 2405.02358v4, 2403.14735v3, 2310.10196v3, 2609.13345v2 bodies | arXiv HTML | Yes, partial |
| Surveys | CSUR/IJCAI/TPAMI survey search | Web search | Partial |
| Surveys | survey/review AND "foundation models" AND "time series" | arXiv API | Yes |
| Surveys | 2602.12147 | arXiv abs | Yes |
| Surveys | GIFT-Eval, fev-bench, TFB, TSFM-Bench search | Web search | Partial |
| Surveys | leakage and baselines search | Web search | Yes |
| Surveys | GIFT-Eval, fev-bench, Rethinking Evaluation, post-training survey titles | OpenReview API | Yes |
| Surveys | id_list of benchmark and critique papers (two calls) | arXiv API | Yes |
| Surveys | TSFM-Bench KDD 2025 | Web search | Yes, venue record not fetched |
| Surveys | anomaly and classification benchmark search | Web search | Anomaly only |
| Surveys | Citation chasing | Semantic Scholar | Not attempted (budget) |
| Native models | "time series foundation model released 2026 GIFT-Eval multivariate covariates" | Web search | Yes |
| Native models | ti:"time series foundation model" AND abs:forecasting, Apr-Dec 2026 (2 pages) | arXiv API | Yes, 60-result cap |
| Native models | ti: model family names | arXiv API | Yes, last 17k characters not read |
| Native models | 2610.41956, 2607.01204, 2605.20119 | arXiv HTML | Yes, two truncated |
| Native models | "TimesFM 3.0 Google 2026 multivariate covariates release" | Web search | Yes |
| Native models | google-research/timesfm README | GitHub | Yes |
| Native models | id_list lookups (2 calls) | arXiv API | Yes |
| Native models | 2610.37585, 2610.11734, 2610.02058, 2511.11698, 2310.10688, 2502.00816 | arXiv HTML | Yes |
| Native models | 2609.24559 | arXiv HTML | No (404), abstract used |
| Native models | TimesFM-3 post | research.google | Yes |
| Native models | TimesFM title, Chronos title | OpenReview API | Yes |
| Native models | 14 titles venue check (script) | OpenReview API | Yes, no match for TimeGPT-1, Toto 2.0, TabPFN-TS (old title), Moirai 2.0 |
| Native models | Citations of 2510.15821, 2403.07815 | Semantic Scholar | No (429) |
| Native models | Citations of 2510.15821 (326 results) and 2607.01204 (29 results), retry with backoff | Semantic Scholar | Yes, filtered by title keywords |
| Native models | Citations of 2605.20119, references of 2403.07815 | Semantic Scholar | Not retrieved before the tool budget ended |
| LLM, vision, multi-task | time series foundation model classification anomaly detection imputation benchmark 2026 arXiv | Web search | Yes |
| LLM, vision, multi-task | LLMs for time series forecasting critical evaluation 2026 arXiv | Web search | Yes |
| LLM, vision, multi-task | tabular foundation model time series forecasting TabPFN-TS TabPFN-3 2026 | Web search | Yes |
| LLM, vision, multi-task | vision foundation models for time series VisionTS++ 2026 | Web search | Yes |
| LLM, vision, multi-task | HTML 2406.16964 | arXiv | Yes, first 100k chars |
| LLM, vision, multi-task | HTML 2602.14744 | arXiv | Yes, first 100k chars |
| LLM, vision, multi-task | HTML 2402.03885 | arXiv | Yes, first 100k chars |
| LLM, vision, multi-task | HTML 2403.00131 | arXiv | Yes, first 100k chars |
| LLM, vision, multi-task | time series classification foundation models benchmark UCR MultiRocket Hydra comparison 2026 arXiv | Web search | Yes |
| LLM, vision, multi-task | time series reasoning LLM 2026 benchmark LLMs fail to understand time series OpenTSLM TimeOmni | Web search | Yes |
| LLM, vision, multi-task | HTML 2501.02945 | arXiv | Yes, first 100k chars |
| LLM, vision, multi-task | HTML 2408.17253 | arXiv | Yes, first 100k chars |
| LLM, vision, multi-task | HTML 2607.19234 | arXiv | Yes |
| LLM, vision, multi-task | abs 2505.13033 | arXiv | Yes |
| LLM, vision, multi-task | foundation models time series anomaly detection fail to beat simple baselines 2026 | Web search | Yes |
| LLM, vision, multi-task | abs 2310.07820 | arXiv | Yes |
| LLM, vision, multi-task | Title search for 14 papers | OpenReview API (api2) | Yes, no record for Qiu et al. |
| LLM, vision, multi-task | Citations of 2402.03885, 2406.16964, 2403.00131, filtered by title keywords | Semantic Scholar | Partial: MOMENT 500 (then 429), Tan 387, UniTS failed (429) |
| LLM, vision, multi-task | openreview.net/pdf?id=H27kvyG4qf | OpenReview | No, bot check |
| LLM, vision, multi-task | ti:"One-Liners" AND abs:"anomaly" | arXiv API | No results |
| LLM, vision, multi-task | ICLR 2026 poster 10010437 | iclr.cc | Yes |
| LLM, vision, multi-task | abs 2404.11757 | arXiv | Yes |
| LLM, vision, multi-task | id_list 2602.17868, 2606.21786, 2603.22586, 2504.08818, 2610.06453, 2509.21190 | arXiv API | Yes |
| Adaptation | abs:"time series foundation" AND (fine-tuning OR LoRA OR adaptation), newest 40 | arXiv API | Yes (last entry truncated) |
| Adaptation | Post-training survey 2607.20002v4 | arXiv HTML | Yes, first 100,000 characters |
| Adaptation | when does fine-tuning ... help over zero-shot study 2026 | Web search | Yes |
| Adaptation | 2607.04919 | arXiv HTML | Yes |
| Adaptation | 2607.23146v1 | arXiv HTML | Yes, partial |
| Adaptation | retrieval-augmented time series foundation model forecasting 2026 | Web search | Yes |
| Adaptation | Chronos-2 TimesFM-ICF in-context fine-tuning few-shot ICML | Web search | Yes |
| Adaptation | ensembling ... model selection TimeCopilot 2026 GIFT-Eval | Web search | Yes |
| Adaptation | distillation compression time series foundation models 2026 | Web search | Yes |
| Adaptation | 2410.24087 | arXiv HTML | Yes |
| Adaptation | parameter-efficient fine-tuning comparison LoRA ... ICLR 2025 2026 | Web search | Yes, no comparative benchmark found |
| Adaptation | "Less is More" pruning time series foundation models | Web search | Yes |
| Adaptation | 2606.11625 | arXiv HTML | Yes |
| Adaptation | 2503.07649 | arXiv HTML | Yes, partial |
| Adaptation | In-Context Fine-Tuning title | OpenReview API | Yes (only withdrawn ICLR 2025 records) |
| Adaptation | TS-RAG title | OpenReview API | Yes |
| Adaptation | Less is More title | OpenReview API | Yes |
| Adaptation | 2505.23195 | arXiv HTML | Yes, partial |
| Adaptation | 2601.12785 | arXiv HTML | Yes |
| Adaptation | 2611.17915 | arXiv HTML | Yes |
| Adaptation | Citations of arXiv:2410.24087 | Semantic Scholar | Yes, one page |
| Adaptation | "In-Context Fine-Tuning ..." PMLR 267 | Web search | Yes |
| Adaptation | 2509.00616v2 | arXiv HTML | Yes |
| Adaptation | Citations of arXiv:2503.07649 | Semantic Scholar | Yes, one page (73 entries) |
| Evaluation | surveys.md | local notes | worked |
| Evaluation | arXiv HTML 2509.26468, 2410.10393, 2602.12147, 2510.13654 | arxiv.org | worked, truncated at 100k |
| Evaluation | "time series foundation models vs simple baselines critique 2026 arXiv" | web search (extended) | worked |
| Evaluation | abs "time series foundation models" AND (leakage OR contamination OR leaderboard) | arXiv API | worked, up to 40 results |
| Evaluation | arXiv HTML 2611.35071, 2510.16060, 2612.07139, 2608.17299, 2403.20150, 2607.02623, 2502.12944 | arxiv.org | worked |
| Evaluation | ti calibration AND "time series" AND "foundation models" | arXiv API | worked, 3 results |
| Evaluation | arXiv HTML 2611.03592, 2605.26161 | arxiv.org | worked, truncated |
| Evaluation | GIFT-Eval HTML, offset 100000 (appendix F.2) | arxiv.org | partial: results table not visible |
| Evaluation | Citations of 2510.13654 | Semantic Scholar | worked, 24 results, one page |
| Evaluation | Citations of 2410.10393 | Semantic Scholar | failed, HTTP 429 |
| Evaluation | "time series foundation models outperformed by gradient boosting fine-tuned supervised comparison 2026" | web search | worked |
| Evaluation | arXiv HTML 2609.10357, 2607.04919, 2610.09096 | arxiv.org | worked |
| Evaluation | "It's TIME" title | OpenReview API | worked, ICML 2026 record |
| Report writing | id_list of 101 arXiv papers (bibliography metadata only) | arXiv API | Yes |

## Verification

Checked 2026-12-07 by a second pass that did not write the review.

**References: 109 of 109 checked. All 109 were found, none removed.**

- **arXiv (101):** titles and author lists match the arXiv API. `faw2025context` follows the ICML 2025 author order, which differs from arXiv.
- **Non-arXiv (8):** checked against OpenReview, Crossref, Zenodo, the ICLR poster page or the Google blog.
- **Matched unchanged:** 102. **Metadata fixed:** 7.
- **Status labels:** all 28 Peer-reviewed and 2 Workshop labels confirmed against OpenReview venue records. No label changed, so the counts at the top are unchanged. The Lag-Llama workshop record carries an earlier title without "Probabilistic".
- **Consistency:** every citation key has a `.bib` entry, and every entry is cited and in the paper table.
- **Claims:** numbers and Summary claims were compared with arXiv HTML or abstracts, the TimesFM-3 blog and repository, and the ICLR poster page.

**Metadata fixed**

- Authors added: `jin2024time`, `zhou2023one`, `csur2026time`, `tsrbench2026`. Full names added: `liu2024elephant`.
- Year set to the published version: `meyer2026tsarena` (was 2025, KDD 2026) and `li2026trace` (was 2025, Neurocomputing 2026). Keys renamed to match. The research notes still use the old year.

**Claims fixed**

- **Wrong:** the respiratory-signal gain was described as not measured against zero-shot. The abstract reports 24-31% lower error than zero-shot.
- **Overstated or incomplete:** fine-tuning "usually" helps (`laglil2026foundation`), TimesFM beaten on Darts (within significance), the audit MCC of 0.125 (one of two averages), the TimesFM-3 license, the known-future covariate test, TSPulse "up to" 20%, and classification methods claiming to "close the gap".
- **Misdescribed:** `liu2026timersi`, `abeywickrama2026recurrent` and `biswas2026distillation`.
- **Beyond what was read:** "closed model" (TimeGPT-1), whole-horizon masking (TiRex), LLM input and output layers (record-only papers). Moirai's output type now cites the Moirai 2.0 full text.
- **Added:** a note that t0-gamma is not one of the models in the t0 report.

**Could not verify**

- **California market** for `pan2026evaluating`: the arXiv HTML does not name the market. Removed.
- **Short evaluation window** for `wen2026livehouse`: no overall duration found. Removed.
- **Survey table:** coverage dates and "organizes well / misses" cells were only spot-checked.
- **"Not found" statements** (gaps, missing benchmarks, no survey covering the field): the searches were not rerun.
- **Title-only and record-only papers:** existence and metadata checked, content not read.
- **Years of unpublished revisions:** `ye2025empowering` uses its latest arXiv revision year (first posted 2024).
- **Blocked:** OpenReview's single-record endpoint returned 403. Its search endpoint was used instead.

**Labels left as Unverified although a publication record now appears.** These were not upgraded, because this pass checked existing Peer-reviewed and Workshop labels.

- OpenReview, TMLR: `besher2026beyond`.
- Crossref: `jin2026large` and `csur2026time` (ACM Computing Surveys), `meyer2026tsarena` and `tsrbench2026` (KDD 2026), `li2026trace` (Neurocomputing).
