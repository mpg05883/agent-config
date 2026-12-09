# Paper records: time-series-native foundation models

"Full text" means read through a summarizing fetch tool, possibly truncated.

## A decoder-only foundation model for time-series forecasting
- Authors: Abhimanyu Das, Weihao Kong, Rajat Sen, Yichen Zhou
- Year: 2024
- Venue: ICML 2024
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=jn2iTJas6h))
- Link: https://arxiv.org/abs/2310.10688
- Depth: full text
- Type: method
- Summary: TimesFM. Patched decoder, point forecasts, real plus synthetic data. Near or above supervised baselines zero-shot on Monash and ETT. Univariate, no covariates, no probabilistic output.
- Found by: known model list

## Chronos: Learning the Language of Time Series
- Authors: Abdul Fatir Ansari, Lorenzo Stella, Caner Turkmen, Xiyuan Zhang, Pedro Mercado, Huibin Shen, Oleksandr Shchur, Syama Sundar Rangapuram, Sebastian Pineda Arango, Shubham Kapoor, Jasper Zschiegner, Danielle C. Maddix, Hao Wang, Michael W. Mahoney, Kari Torkkola, Andrew Gordon Wilson, Michael Bohlke-Schneider, Yuyang Wang
- Year: 2024
- Venue: TMLR
- Status: Peer-reviewed ([evidence](https://api2.openreview.net/notes/search?term=Chronos%3A%20Learning%20the%20Language%20of%20Time%20Series&limit=5))
- Link: https://arxiv.org/abs/2403.07815
- Depth: abstract only
- Type: method
- Summary: Quantized values, T5 language model, probabilistic. Evaluated on 42 datasets. Univariate.
- Found by: known model list

## Unified Training of Universal Time Series Forecasting Transformers
- Authors: Gerald Woo, Chenghao Liu, Akshat Kumar, Caiming Xiong, Silvio Savarese, Doyen Sahoo
- Year: 2024
- Venue: ICML 2024 (oral)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=Yd8eHMY1wz))
- Link: https://arxiv.org/abs/2402.02592
- Depth: abstract only
- Type: method
- Summary: Moirai. Masked encoder, LOTSA corpus (27B+ observations).
- Found by: known model list

## Lag-Llama: Towards Foundation Models for Probabilistic Time Series Forecasting
- Authors: Kashif Rasul, Arjun Ashok, Andrew Robert Williams, Hena Ghonia, Rishika Bhagwatkar, Arian Khorasani, Mohammad Javad Darvishi Bayazi, George Adamopoulos, Roland Riachi, Nadhir Hassen, Marin Biloš, Sahil Garg, Anderson Schneider, Nicolas Chapados, Alexandre Drouin, Valentina Zantedeschi, Yuriy Nevmyvaka, Irina Rish
- Year: 2023
- Venue: NeurIPS 2023 R0-FoMo workshop
- Status: Workshop ([evidence](https://openreview.net/forum?id=jYluzCLFDM))
- Link: https://arxiv.org/abs/2310.08278
- Depth: abstract only
- Type: method
- Summary: Univariate decoder-only probabilistic model with lag features.
- Found by: known model list

## TimeGPT-1
- Authors: Azul Garza, Cristian Challu, Max Mergenthaler-Canseco
- Year: 2023
- Venue: arXiv
- Status: Preprint ([evidence](https://arxiv.org/abs/2310.03589); no OpenReview match)
- Link: https://arxiv.org/abs/2310.03589
- Depth: abstract only
- Type: method
- Summary: Closed model. Zero-shot claims without architecture or numbers in the abstract.
- Found by: known model list

## Timer: Generative Pre-trained Transformers Are Large Time Series Models
- Authors: Yong Liu, Haoran Zhang, Chenyu Li, Xiangdong Huang, Jianmin Wang, Mingsheng Long
- Year: 2024
- Venue: ICML 2024
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=bYRYb7DMNo))
- Link: https://arxiv.org/abs/2402.02368
- Depth: abstract only
- Type: method
- Summary: GPT-style generative model for several tasks, up to 1B points.
- Found by: known model list

## Timer-XL: Long-Context Transformers for Unified Time Series Forecasting
- Authors: Yong Liu, Guo Qin, Xiangdong Huang, Jianmin Wang, Mingsheng Long
- Year: 2025
- Venue: ICLR 2025
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=KMCJXjlDDr))
- Link: https://arxiv.org/abs/2410.04803
- Depth: abstract only
- Type: method
- Summary: Long-context decoder with TimeAttention, multivariate and covariates.
- Found by: known model list

## Tiny Time Mixers (TTMs): Fast Pre-trained Models for Enhanced Zero/Few-Shot Forecasting of Multivariate Time Series
- Authors: Vijay Ekambaram, Arindam Jati, Pankaj Dayama, Sumanta Mukherjee, Nam H. Nguyen, Wesley M. Gifford, Chandra Reddy, Jayant Kalagnanam
- Year: 2024
- Venue: NeurIPS 2024
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=3O5YCEWETq))
- Link: https://arxiv.org/abs/2401.03955
- Depth: abstract only
- Type: method
- Summary: Small mixer models (from 1M parameters), CPU-friendly.
- Found by: arXiv title query

## Sundial: A Family of Highly Capable Time Series Foundation Models
- Authors: Yong Liu, Guo Qin, Zhiyuan Shi, Zhi Chen, Caiyin Yang, Xiangdong Huang, Jianmin Wang, Mingsheng Long
- Year: 2025
- Venue: ICML 2025 (oral)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=LO7ciRpjI5))
- Link: https://arxiv.org/abs/2502.00816
- Depth: full text (first 100k characters, limitations not read)
- Type: method
- Summary: Flow-matching loss for sample-based probabilistic forecasts, TimeBench 1T points. Univariate pretraining.
- Found by: arXiv title query

## TiRex: Zero-Shot Forecasting Across Long and Short Horizons with Enhanced In-Context Learning
- Authors: Andreas Auer, Patrick Podest, Daniel Klotz, Sebastian Böck, Günter Klambauer, Sepp Hochreiter
- Year: 2025
- Venue: NeurIPS 2025
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=v7UqniC9pF))
- Link: https://arxiv.org/abs/2505.23719
- Depth: abstract only
- Type: method
- Summary: xLSTM forecaster with contiguous patch masking.
- Found by: arXiv title query

## From Tables to Time: Extending TabPFN-v2 to Time Series Forecasting
- Authors: Shi Bin Hoo, Samuel Müller, David Salinas, Frank Hutter
- Year: 2025
- Venue: arXiv
- Status: Unverified ([record](https://arxiv.org/abs/2501.02945); OpenReview lookup used an older title)
- Link: https://arxiv.org/abs/2501.02945
- Depth: abstract only
- Type: method
- Summary: Tabular foundation model plus time features, covariate-aware. Not strictly time-series-native.
- Found by: arXiv id lookup

## Moirai 2.0: When Less Is More for Time Series Forecasting
- Authors: Chenghao Liu, Taha Aksu, Juncheng Liu, Xu Liu, Hanshu Yan, Quang Pham, Silvio Savarese, Doyen Sahoo, Caiming Xiong, Junnan Li
- Year: 2025
- Venue: arXiv
- Status: Preprint ([evidence](https://arxiv.org/abs/2511.11698); no OpenReview match)
- Link: https://arxiv.org/abs/2511.11698
- Depth: full text
- Type: method
- Summary: Decoder-only quantile model, univariate only. Small model beats larger ones.
- Found by: arXiv title query

## Chronos-2: From Univariate to Universal Forecasting
- Authors: Abdul Fatir Ansari, Oleksandr Shchur, Jaris Küken, Andreas Auer, Boran Han, Pedro Mercado, Syama Sundar Rangapuram, Huibin Shen, Lorenzo Stella, Xiyuan Zhang, Mononito Goswami, Shubham Kapoor, Danielle C. Maddix, Pablo Guerron, Tony Hu, Junming Yin, Nick Erickson, Prateek Mutalik Desai, Hao Wang, Huzefa Rangwala, George Karypis, Yuyang Wang, Michael Bohlke-Schneider
- Year: 2025
- Venue: arXiv
- Status: Preprint ([evidence](https://api2.openreview.net/notes/search?term=Chronos-2%3A%20From%20Univariate%20to%20Universal%20Forecasting); only a dblp CoRR record)
- Link: https://arxiv.org/abs/2510.15821
- Depth: abstract only (see extended version below)
- Type: method
- Summary: Group attention for multivariate and covariate forecasting.
- Found by: arXiv title query

## Chronos-2: A foundation model for multivariate time series forecasting
- Authors: As above, plus Florian Saupe and Markus Reichstein (per the fetched page)
- Year: 2026
- Venue: arXiv (extended version of 2510.15821)
- Status: Unverified ([record](https://arxiv.org/abs/2610.41956))
- Link: https://arxiv.org/abs/2610.41956
- Depth: full text (first 100k of 170k characters)
- Type: method
- Summary: 120M encoder, 21 quantiles, benchmarks and case studies. No static metadata or text inputs.
- Found by: arXiv title query

## TiRex-2: Generalizing TiRex to Multivariate Data and Streaming
- Authors: Patrick Podest, Marco Pichler, Elias Bürger, Levente Zólyomi, Bernhard Voggenberger, Wilhelm Berghammer, Daniel Klotz, Sebastian Böck, Günter Klambauer, Sepp Hochreiter
- Year: 2026
- Venue: NeurIPS 2026 (oral)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=YgN3LimhOJ))
- Link: https://arxiv.org/abs/2607.01204
- Depth: full text (first 100k of 169k characters)
- Type: method
- Summary: xLSTM with asymmetric variate attention and streaming. Beats Chronos-2 on GIFT-Eval, trails on fev-bench skill.
- Found by: arXiv title query

## Toto 2.0: Time Series Forecasting Enters the Scaling Era
- Authors: Emaad Khwaja, Chris Lettieri, Gerald Woo, Eden Belouadah, Marc Cenac, Guillaume Jarry, Enguerrand Paquin, Xunyi Zhao, Viktoriya Zhukova, Othmane Abou-Amal, Chenghao Liu, Ameet Talwalkar, David Asker
- Year: 2026
- Venue: arXiv
- Status: Preprint ([evidence](https://arxiv.org/abs/2605.20119); no OpenReview match)
- Link: https://arxiv.org/abs/2605.20119
- Depth: full text
- Type: method
- Summary: 4M-2.5B family, observability plus synthetic data. Scaling helps, not monotonic on TIME. Private pretraining data.
- Found by: arXiv title query

## Timer-S1: A Billion-Scale Time Series Foundation Model with Serial Scaling
- Authors: Yong Liu, Xingjian Su, Shiyu Wang, Haoran Zhang, Haixuan Liu, Yuxuan Wang, Zhou Ye, Yang Xiang, Jianmin Wang, Mingsheng Long
- Year: 2026
- Venue: arXiv
- Status: Unverified ([record](https://arxiv.org/abs/2603.04791))
- Link: https://arxiv.org/abs/2603.04791
- Depth: abstract only
- Type: method
- Summary: 8.3B mixture-of-experts (0.75B active), Serial-Token Prediction.
- Found by: arXiv title query

## Timer-M1: A Multivariate Time Series Foundation Model via Learning Primitives
- Authors: Haoran Zhang, Haixuan Liu, Xingjian Su, Zhi Chen, Yuxuan Wang, Jianmin Wang, Mingsheng Long, Yong Liu
- Year: 2026
- Venue: arXiv
- Status: Unverified ([record](https://arxiv.org/abs/2610.11734))
- Link: https://arxiv.org/abs/2610.11734
- Depth: full text
- Type: method
- Summary: 121M 2D Transformer, primitive-based synthetic data. First on fev and TIME, second on GIFT-Eval. Weak under target corruption.
- Found by: web search

## Timestral
- Authors: Adrien Petralia, Alexandre Gavaudan, Artjom Joosen, Etienne Goffinet, Richard Kurle, Yassine El Ouahidi, Yassir Bendou, and others
- Year: 2026
- Venue: arXiv
- Status: Unverified ([record](https://arxiv.org/abs/2610.37585))
- Link: https://arxiv.org/abs/2610.37585
- Depth: full text
- Type: method
- Summary: 5M-209M family, synthetic-only pretraining. Reports first on GIFT-Eval, TIME, fev-bench. No contamination check described.
- Found by: web search

## t0: A Time-Series Foundation Model for Forecasting with Context
- Authors: Lucas Meyer, Claudio Sole, Huikan Xiang, Nicolas Li, Lucas Franceschino, Arnau Quera-Bofarull, Maarten P. Scholl, Joachim Fainberg, Geoffrey Négiar
- Year: 2026
- Venue: arXiv
- Status: Unverified ([record](https://arxiv.org/abs/2609.24559))
- Link: https://arxiv.org/abs/2609.24559
- Depth: abstract only
- Type: method
- Summary: Open-weights 102M and 256M covariate-aware models.
- Found by: arXiv date-filtered query

## Tabby: An Open Pretraining Recipe for Time Series Foundation Models
- Authors: Shifeng Xie, Bahaeddine Abdessalem, Zehao Xiao, Youssef Attia El Hili, Ambroise Odonnat, Zhiwei Dong, Lei Zan, Themis Palpanas, Jianfeng Zhang, Lujia Pan, Keli Zhang, Malik Tiomoko
- Year: 2026
- Venue: arXiv (technical report)
- Status: Unverified ([record](https://arxiv.org/abs/2609.13956))
- Link: https://arxiv.org/abs/2609.13956
- Depth: abstract only
- Type: method
- Summary: 145M encoder with open training recipe.
- Found by: arXiv date-filtered query

## TimesFM-3: A zero-shot foundation model for multivariate forecasting
- Authors: Ayush Jain, Rajat Sen
- Year: 2026
- Venue: Google Research blog (not a paper)
- Status: Unverified ([source](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/))
- Link: https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/
- Depth: full text (blog)
- Type: method
- Summary: 330M multivariate and covariate model, non-commercial weights. No numbers in text.
- Found by: web search

## Foundations without Fundamentals: Zero-Shot Blind Spots in Time Series FMs
- Authors: Nafiseh Ghoroghchian, Haipeng Zhang, Shuyi Han, Alex Labach, George Stein
- Year: 2026
- Venue: arXiv
- Status: Unverified ([record](https://arxiv.org/abs/2610.02058))
- Link: https://arxiv.org/abs/2610.02058
- Depth: full text
- Type: analysis
- Summary: Past covariates largely ignored zero-shot by Chronos-2, Moirai, Toto. Small test set.
- Found by: web search

## Search log
All on 2026-12-07.

| Query or lookup | Source | Worked |
|---|---|---|
| "time series foundation model released 2026 GIFT-Eval multivariate covariates" | Web search | Yes |
| ti:"time series foundation model" AND abs:forecasting, Apr-Dec 2026 (2 pages) | arXiv API | Yes, 60-result cap |
| ti: model family names | arXiv API | Yes, last 17k characters not read |
| 2610.41956, 2607.01204, 2605.20119 | arXiv HTML | Yes, two truncated |
| "TimesFM 3.0 Google 2026 multivariate covariates release" | Web search | Yes |
| google-research/timesfm README | GitHub | Yes |
| id_list lookups (2 calls) | arXiv API | Yes |
| 2610.37585, 2610.11734, 2610.02058, 2511.11698, 2310.10688, 2502.00816 | arXiv HTML | Yes |
| 2609.24559 | arXiv HTML | No (404), abstract used |
| TimesFM-3 post | research.google | Yes |
| TimesFM title, Chronos title | OpenReview API | Yes |
| 14 titles venue check (script) | OpenReview API | Yes, no match for TimeGPT-1, Toto 2.0, TabPFN-TS (old title), Moirai 2.0 |
| Citations of 2510.15821, 2403.07815 | Semantic Scholar | No (429) |
| Citations of 2510.15821 (326 results) and 2607.01204 (29 results), retry with backoff | Semantic Scholar | Yes, filtered by title keywords |
| Citations of 2605.20119, references of 2403.07815 | Semantic Scholar | Not retrieved before the tool budget ended |
