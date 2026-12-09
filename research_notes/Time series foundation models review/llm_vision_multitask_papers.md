# Paper records: LLM, vision, tabular and multi-task time series models

Authors marked "not retrieved" were not on any page read. Do not fill them from memory without checking.
"Full text" means a summarizing fetch of the HTML body, usually the first 100,000 characters.
"Record only" means only the venue record was checked and no abstract was read.

## Large Language Models Are Zero-Shot Time Series Forecasters
- Authors: Nate Gruver, Marc Finzi, Shikai Qiu, Andrew Gordon Wilson
- Year: 2023
- Venue: NeurIPS 2023
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=md68e8iZK1))
- Link: https://arxiv.org/abs/2310.07820
- Depth: abstract only
- Type: method
- Summary: Encodes series as digit strings and lets GPT-3 or LLaMA-2 forecast zero-shot. Reports parity with or wins over trained models. GPT-4 is worse than GPT-3 (tokenization, calibration).
- Found by: known central paper, abstract fetch

## One Fits All: Power General Time Series Analysis by Pretrained LM
- Authors: not retrieved
- Year: 2023
- Venue: NeurIPS 2023 (spotlight)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=gMS6FVZvmF))
- Link: https://openreview.net/forum?id=gMS6FVZvmF
- Depth: record only
- Type: method
- Summary: GPT-2 reused as backbone (GPT4TS / OneFitsAll). Used as a baseline by Tan, MOMENT and UniTS.
- Found by: baseline in Tan et al., MOMENT, UniTS

## Time-LLM: Time Series Forecasting by Reprogramming Large Language Models
- Authors: not retrieved
- Year: 2024
- Venue: ICLR 2024 (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=Unb5CVPtae))
- Link: https://openreview.net/forum?id=Unb5CVPtae
- Depth: record only
- Type: method
- Summary: LLaMA-based reprogramming forecaster. Tan et al. find ablations beat it in 26/26 cases.
- Found by: baseline in Tan et al.

## Are Language Models Actually Useful for Time Series Forecasting?
- Authors: Mingtian Tan, Mike A. Merrill, Vinayak Gupta, Tim Althoff, Thomas Hartvigsen
- Year: 2024
- Venue: NeurIPS 2024 (spotlight)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=DV15UbHCY1))
- Link: https://arxiv.org/abs/2406.16964
- Depth: full text
- Type: analysis
- Summary: Ablates three LLM forecasters on 13 datasets. Removing or replacing the LLM mostly improves results at far lower cost. Forecasting only.
- Found by: known central paper

## Rethinking the Role of LLMs in Time Series Forecasting
- Authors: Xin Qiu, Junlong Tong, Yirong Sun, Yunpu Ma, Wei Zhang, Xiaoyu Shen
- Year: 2026
- Venue: arXiv
- Status: Preprint ([evidence](https://arxiv.org/abs/2602.14744), no OpenReview record found by title)
- Link: https://arxiv.org/abs/2602.14744
- Depth: full text
- Type: analysis
- Summary: Larger cross-domain study finds pretrained LLMs help, most under distribution shift. Part of the gain is architectural and bigger backbones do not reliably help.
- Found by: "LLMs for time series forecasting critical evaluation 2026 arXiv"

## From Tokenizer Bias to Backbone Capability: A Controlled Study of LLMs for Time Series Forecasting
- Authors: Xinyu Zhang, Shanshan Feng, Xutao Li, Kenghong Lin, Fan Li, Pengfei Jia
- Year: 2025
- Venue: arXiv (a search summary says KDD 2026, not confirmed)
- Status: Unverified ([lead](https://arxiv.org/abs/2504.08818))
- Link: https://arxiv.org/abs/2504.08818
- Depth: abstract only
- Type: analysis
- Summary: Controls for tokenizer overfitting. LLM backbone is limited in zero/few-shot forecasting.
- Found by: same query as above

## Language Models Still Struggle to Zero-shot Reason about Time Series
- Authors: Mike A. Merrill, Mingtian Tan, Vinayak Gupta, Tom Hartvigsen, Tim Althoff
- Year: 2024
- Venue: EMNLP Findings 2024 (dblp import only)
- Status: Unverified ([lead](https://openreview.net/forum?id=xherVXPFVv); ACL Anthology not checked)
- Link: https://arxiv.org/abs/2404.11757
- Depth: abstract only
- Type: benchmark
- Summary: LLMs near random on series identification and QA, up to 30 points below humans.
- Found by: title seen in search reference lists

## OpenTSLM: Time-Series Language Models for Reasoning over Multivariate Medical Text- and Time-Series Data
- Authors: not retrieved
- Year: 2026
- Venue: ICML 2026 (per ICML virtual poster page seen in search results, not opened)
- Status: Unverified ([lead](https://icml.cc/virtual/2026/poster/65261))
- Link: https://arxiv.org/abs/2510.02410
- Depth: record only (search snippet)
- Type: method
- Summary: Native time-series input to LLMs. F1 69.88% sleep staging, 67.64% HAR (snippet).
- Found by: "time series reasoning LLM 2026 benchmark ..."

## VisionTS: Visual Masked Autoencoders Are Free-Lunch Zero-Shot Time Series Forecasters
- Authors: Mouxiang Chen, Lefei Shen, Zhuo Li, Xiaoyun Joy Wang, Jianling Sun, Chenghao Liu
- Year: 2025
- Venue: ICML 2025 (poster). Earlier rejected from ICLR 2025
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=5DSj3MfWrB))
- Link: https://arxiv.org/abs/2408.17253
- Depth: full text
- Type: method
- Summary: ImageNet MAE forecasts series rendered as images. Competitive zero-shot. Period-sensitive, channel-independent, point forecasts only.
- Found by: known central paper

## VisionTS++: Cross-Modal Time Series Foundation Model with Continual Pre-trained Vision Backbones
- Authors: not retrieved
- Year: 2025
- Venue: arXiv
- Status: Preprint, withdrawn from ICLR 2026 ([evidence](https://openreview.net/forum?id=sl7s5KRnyh))
- Link: https://arxiv.org/abs/2508.04379
- Depth: record only (search snippet)
- Type: method
- Summary: Continually pretrains the visual backbone on time series. Claims 6-44% MSE reduction.
- Found by: "vision foundation models for time series VisionTS++ 2026"

## From Tables to Time: Extending TabPFN-v2 to Time Series Forecasting
- Authors: Shi Bin Hoo, Samuel Müller, David Salinas, Frank Hutter
- Year: 2026 (latest arXiv version v5 dated Nov 2026; TMLR publication date not checked)
- Venue: TMLR
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=KIkQj8VOUY))
- Link: https://arxiv.org/abs/2501.02945
- Depth: full text
- Type: method
- Summary: Forecasting as tabular regression. Strong with covariates, slower, cannot extrapolate trends out of range.
- Found by: "tabular foundation model time series forecasting ..."

## MOMENT: A Family of Open Time-series Foundation Models
- Authors: Mononito Goswami, Konrad Szafer, Arjun Choudhry, Yifu Cai, Shuo Li, Artur Dubrawski
- Year: 2024
- Venue: ICML 2024 (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=FVvf69a5rx))
- Link: https://arxiv.org/abs/2402.03885
- Depth: full text
- Type: method
- Summary: Masked-reconstruction encoder for five task settings. Good imputation with linear probe, below best on classification and forecasting.
- Found by: known central paper

## UniTS: A Unified Multi-Task Time Series Model
- Authors: Shanghua Gao, Teddy Koker, Owen Queen, Thomas Hartvigsen, Theodoros Tsiligkaridis, Marinka Zitnik
- Year: 2024
- Venue: NeurIPS 2024 (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=nBOdYBptWW))
- Link: https://arxiv.org/abs/2403.00131
- Depth: full text
- Type: method
- Summary: Task-token model for forecasting, classification, imputation, anomaly detection. Few-shot focus. Zero-shot harder.
- Found by: known central paper

## TSPulse: Tiny Pre-Trained Models with Disentangled Representations for Rapid Time-Series Analysis
- Authors: Vijay Ekambaram, Subodh Kumar, Arindam Jati, Sumanta Mukherjee, Tomoya Sakai, Pankaj Dayama, Wesley M. Gifford, Jayant Kalagnanam
- Year: 2026
- Venue: ICLR 2026 (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=Kw2mvnzCoc))
- Link: https://arxiv.org/abs/2505.13033
- Depth: abstract only
- Type: method
- Summary: ~1M-parameter models claiming gains in anomaly detection, imputation, classification, similarity search. Anomaly claim is challenged by Zhu et al.
- Found by: known central paper

## A Foundation Model for Instruction-Conditioned In-Context Time Series Tasks
- Authors: Anish Saha, Konstantin Shmakov
- Year: 2026
- Venue: arXiv
- Status: Unverified ([lead](https://arxiv.org/abs/2603.22586))
- Link: https://arxiv.org/abs/2603.22586
- Depth: abstract only
- Type: method
- Summary: iAmTime infers tasks from demonstrations across six task types.
- Found by: "time series foundation model classification anomaly detection imputation benchmark 2026 arXiv"

## When Foundation Models are One-Liners: Limitations and Future Directions for Time Series Anomaly Detection
- Authors: Xiaokun Zhu, Louis Carpentier, Mathias Verbeke
- Year: 2026
- Venue: ICLR 2026 (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=H27kvyG4qf))
- Link: https://iclr.cc/virtual/2026/poster/10010437
- Depth: abstract only
- Type: analysis
- Summary: Five foundation-model families do no better than one-line anomaly baselines.
- Found by: "foundation models time series anomaly detection fail to beat simple baselines 2026"

## Normality Constraint Learning: Adapting Foundation Models for Time Series Anomaly Detection
- Authors: Xiaohui Zhou, Yijie Wang, Hongzuo Xu, Weixuan Liang, Guansong Pang
- Year: 2026
- Venue: arXiv
- Status: Unverified ([lead](https://arxiv.org/abs/2610.06453))
- Link: https://arxiv.org/abs/2610.06453
- Depth: abstract only
- Type: method
- Summary: Plug-in adaptation of frozen foundation models using a normality subspace.
- Found by: anomaly detection searches

## Towards Foundation Models for Zero-Shot Time Series Anomaly Detection: Leveraging Synthetic Data and Relative Context Discrepancy
- Authors: Tian Lan, Hao Duong Le, Jinbo Li, Wenjun He, Meng Wang, Chenghao Liu, Chen Zhang
- Year: 2026
- Venue: PMLR v306 (page seen in search results, not opened)
- Status: Unverified ([lead](https://proceedings.mlr.press/v306/lan26b.html))
- Link: https://arxiv.org/abs/2509.21190
- Depth: abstract only
- Type: method
- Summary: TimeRCD, anomaly-specific foundation model trained on synthetic anomalies.
- Found by: anomaly detection search

## RocketPFN: Accurate Time Series Classification via In-Context Learning
- Authors: Franco Martino O'Rourke, Ana Trisovic, Dimitris Bertsimas
- Year: 2026
- Venue: arXiv
- Status: Unverified ([lead](https://arxiv.org/abs/2606.21786))
- Link: https://arxiv.org/abs/2606.21786
- Depth: abstract only
- Type: method
- Summary: Rocket features plus TabPFN v2.5 matches HC2 and beats time-series foundation-model embeddings.
- Found by: cites MOMENT

## In-Context Time Series Classification with Random Convolutional Features
- Authors: Joscha Cüppers, Jilles Vreeken
- Year: 2026
- Venue: arXiv
- Status: Preprint ([evidence](https://openreview.net/forum?id=MZDkSPc6oH), CoRR import only)
- Link: https://arxiv.org/abs/2607.19234
- Depth: full text
- Type: method
- Summary: MASHT (MultiRocket and Hydra features plus TabPFN-3). Level with HC2 on univariate and multivariate benchmarks.
- Found by: "time series classification foundation models benchmark UCR ..."

## MantisV2: Closing the Zero-Shot Gap in Time Series Classification with Synthetic Data and Test-Time Strategies
- Authors: Vasilii Feofanov, Songkang Wen, Jianfeng Zhang, Lujia Pan, Ievgen Redko
- Year: 2026
- Venue: arXiv
- Status: Unverified ([lead](https://arxiv.org/abs/2602.17868))
- Link: https://arxiv.org/abs/2602.17868
- Depth: abstract only
- Type: method
- Summary: Lightweight classification encoder, claims best zero-shot results among time-series foundation models.
- Found by: cites MOMENT

## Search log
All lookups on 2026-12-07.

| # | Query or lookup | Source | Worked |
|---|---|---|---|
| 1 | time series foundation model classification anomaly detection imputation benchmark 2026 arXiv | Web search | Yes |
| 2 | LLMs for time series forecasting critical evaluation 2026 arXiv | Web search | Yes |
| 3 | tabular foundation model time series forecasting TabPFN-TS TabPFN-3 2026 | Web search | Yes |
| 4 | vision foundation models for time series VisionTS++ 2026 | Web search | Yes |
| 5 | HTML 2406.16964 | arXiv | Yes, first 100k chars |
| 6 | HTML 2602.14744 | arXiv | Yes, first 100k chars |
| 7 | HTML 2402.03885 | arXiv | Yes, first 100k chars |
| 8 | HTML 2403.00131 | arXiv | Yes, first 100k chars |
| 9 | time series classification foundation models benchmark UCR MultiRocket Hydra comparison 2026 arXiv | Web search | Yes |
| 10 | time series reasoning LLM 2026 benchmark LLMs fail to understand time series OpenTSLM TimeOmni | Web search | Yes |
| 11 | HTML 2501.02945 | arXiv | Yes, first 100k chars |
| 12 | HTML 2408.17253 | arXiv | Yes, first 100k chars |
| 13 | HTML 2607.19234 | arXiv | Yes |
| 14 | abs 2505.13033 | arXiv | Yes |
| 15 | foundation models time series anomaly detection fail to beat simple baselines 2026 | Web search | Yes |
| 16 | abs 2310.07820 | arXiv | Yes |
| 17 | Title search for 14 papers | OpenReview API (api2) | Yes, no record for Qiu et al. |
| 18 | Citations of 2402.03885, 2406.16964, 2403.00131, filtered by title keywords | Semantic Scholar | Partial: MOMENT 500 (then 429), Tan 387, UniTS failed (429) |
| 19 | openreview.net/pdf?id=H27kvyG4qf | OpenReview | No, bot check |
| 20 | ti:"One-Liners" AND abs:"anomaly" | arXiv API | No results |
| 21 | ICLR 2026 poster 10010437 | iclr.cc | Yes |
| 22 | abs 2404.11757 | arXiv | Yes |
| 23 | id_list 2602.17868, 2606.21786, 2603.22586, 2504.08818, 2610.06453, 2509.21190 | arXiv API | Yes |

Not done: reference chasing for any paper, citation chasing for UniTS, proceedings checks for papers labelled Unverified.
