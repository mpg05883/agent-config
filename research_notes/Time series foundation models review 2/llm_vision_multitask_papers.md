# Paper records: LLM, vision, tabular and multi-task time series foundation models

## Are Language Models Actually Useful for Time Series Forecasting?
- Authors: Mingtian Tan, Mike A. Merrill, Vinayak Gupta, Tim Althoff, Thomas Hartvigsen
- Year: 2024
- Venue: NeurIPS 2024
- Status: Peer-reviewed ([evidence](https://proceedings.neurips.cc/paper_files/paper/2024/file/6ed5bf446f59e2c6646d23058c86424b-Paper-Conference.pdf))
- Link: https://arxiv.org/abs/2406.16964
- Depth: full text (first 100k of 116k characters)
- Type: analysis
- Summary: Tests whether LLMs drive accuracy in OneFitsAll, Time-LLM and CALF by removing or replacing the LLM. Ablations match or win in most cases at far lower cost. Limited to forecasting on evenly spaced series and three methods.
- Found by: known foundational critique, confirmed by web search "LLMs useful for time series forecasting 2026 rebuttal"

## VisionTS: Visual Masked Autoencoders Are Free-Lunch Zero-Shot Time Series Forecasters
- Authors: Mouxiang Chen, Lefei Shen, Zhuo Li, Xiaoyun Joy Wang, Jianling Sun, Chenghao Liu
- Year: 2025
- Venue: ICML 2025 (poster). An earlier ICLR 2025 submission was rejected.
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=5DSj3MfWrB))
- Link: https://arxiv.org/abs/2408.17253
- Depth: full text (first 100k of 122k characters; arXiv version)
- Type: method
- Summary: Renders series as images and forecasts by MAE reconstruction with no time series training. Competitive with Moirai zero-shot (MSE 0.309 vs 0.310 for Moirai-Base). Depends on period choice; point and univariate only.
- Found by: direct fetch of known arXiv id

## From Tables to Time: Extending TabPFN-v2 to Time Series Forecasting
- Authors: Shi Bin Hoo, Samuel Müller, David Salinas, Frank Hutter
- Year: 2026 or earlier (TMLR acceptance year not checked; arXiv first posted January 2025)
- Venue: TMLR
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=KIkQj8VOUY))
- Link: https://arxiv.org/abs/2501.02945
- Depth: full text (v5, first 100k of 137k characters)
- Type: method
- Summary: Casts forecasting as tabular regression for TabPFN-v2 with calendar and seasonal features. Competitive on GIFT-Eval, strongest on fev-bench known-covariate tasks. Slow, context capped, weak trend extrapolation.
- Found by: direct fetch of known arXiv id

## MOMENT: A Family of Open Time-series Foundation Models
- Authors: Mononito Goswami, Konrad Szafer, Arjun Choudhry, Yifu Cai, Shuo Li, Artur Dubrawski
- Year: 2024
- Venue: ICML 2024 (poster)
- Status: Peer-reviewed ([evidence](https://openreview.net/forum?id=FVvf69a5rx))
- Link: https://arxiv.org/abs/2402.03885
- Depth: full text (v3, first 100k of 143k characters)
- Type: method
- Summary: Masked-reconstruction encoder serving forecasting, classification, anomaly detection and imputation. Good in limited-supervision settings but often behind specialists; weak zero-shot short-horizon forecasting.
- Found by: web search on TSFM anomaly detection and classification

## The Elephant in the Room: Towards A Reliable Time-Series Anomaly Detection Benchmark
- Authors: Qinghua Liu, John Paparrizos
- Year: 2024
- Venue: NeurIPS 2024 Datasets and Benchmarks Track
- Status: Peer-reviewed ([evidence](https://proceedings.neurips.cc/paper_files/paper/2024/file/c3f3c690b7a99fba16d0efd35cb83b2c-Paper-Datasets_and_Benchmarks_Track.pdf))
- Link: same as evidence
- Depth: full text (extracted excerpts: abstract, parts of sections 1-5)
- Type: benchmark
- Summary: Curated anomaly benchmark (1,070 series, 40 algorithms, VUS-PR). Statistical and simple methods often win; foundation models are good on point anomalies, weak on sequence anomalies; contamination risk.
- Found by: web search "TSB-AD anomaly detection benchmark"

## Big Models, Small Gains: Frozen Forecasters as Classifiers on MONSTER
- Authors: Rishit Jain, Rishit Kar, Chetashri Bhadane, Nilesh Patil
- Year: 2026
- Venue: PDF header says ACML 2026 (not checked against the venue)
- Status: Unverified ([paper](https://arxiv.org/abs/2611.06988))
- Link: https://arxiv.org/abs/2611.06988
- Depth: full text (first ~11k of 46k extracted characters plus conclusion and limitations)
- Type: benchmark
- Summary: Frozen Reverso and Chronos-Bolt embeddings vs ROCKET-family and Quant on MONSTER with random-weight controls. Pretraining helps over random weights but never reliably beats the best baseline. Small scope (two forecasters, six datasets).
- Found by: web search "benchmarking time series foundation models classification ROCKET"

## Search log
All on 2026-12-08.
- arXiv HTML 2406.16964 (fetch): worked
- Web search "LLMs useful for time series forecasting 2026 rebuttal evidence pretrained weights help": worked
- Web search "time series foundation models anomaly detection classification benchmark 2026 arXiv underperform simple baselines": worked
- arXiv HTML 2408.17253: worked
- arXiv HTML 2501.02945: worked
- Web search "benchmarking time series foundation models classification ROCKET comparison 2026": worked
- Web search "TSB-AD anomaly detection benchmark foundation models statistical methods": worked
- arXiv HTML 2402.03885v3: worked
- arXiv PDF 2611.06988: fetch returned binary; text extracted locally, worked
- NeurIPS proceedings PDF (TSB-AD): fetch returned binary; text extracted locally, worked
- Web search "LLM time series reasoning question answering benchmark 2026": worked
- PDF page rendering with the Read tool: failed (pdftoppm not installed)
- OpenReview API title search (VisionTS, TabPFN-TS, MOMENT, Time-LLM): worked
- Not done (tool budget): Semantic Scholar citation chasing for any paper
