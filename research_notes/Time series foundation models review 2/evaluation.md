# Evaluation of time series foundation models (TSFMs) and its critiques (as of 2026-12-08)

Depth tags: (full text) = body read, usually only the first 100k characters. (abstract) = abstract only. (search result) = search snippet only, low confidence. Fetched pages were read through a summarizing tool, so check numbers and wording at the source before quoting. Full records for six papers are in `evaluation_papers.md`. Other papers carry an inline status tag.

## Do foundation models beat strong statistical and supervised baselines, and under which conditions?

### Takeaway
Often yes on average: current zero-shot TSFMs lead broad benchmarks and several post-release hold-outs. The advantage is not universal. It shrinks or vanishes against tuned or domain-specific methods, on unfamiliar or near-unforecastable domains, and when the score is not average error.

### Cited Findings

**Where TSFMs win**
- fev-bench (100 tasks, 7 domains; metrics SQL = scaled quantile loss, and MASE): Chronos-2 ranks first on both, with 91.4% win rate and 47.3% skill score on SQL, 87.2% and 35.5% on MASE. TiRex and TimesFM-2.5 follow. Authors report pretrained models are more accurate and faster than the best statistical and task-specific models (TFT, SCUM ensemble) (full text; NeurIPS 2026 E&D) — [fev-bench](https://arxiv.org/html/2509.26468)
- fev-bench, same tables: the statistical ensemble scores 45.5% (SQL) and 47.7% (MASE), CatBoost 52.4% and TFT 45.7% (MASE), Seasonal Naive 20.0% (MASE). The fetch did not label these columns clearly. They appear to be win rates, so verify against the table (full text) — [fev-bench](https://arxiv.org/html/2509.26468)
- Impermanent, a live benchmark on GitHub event counts for the top 400 repositories (hourly to monthly; MASE and scaled CRPS): Chronos-2, Moirai 2.0, TimesFM 2.5 and TiRex take the top four places over AutoARIMA, AutoETS, AutoCES, Theta, Prophet and Seasonal Naive. Early snapshot to 2026-02-12 only (full text; ICLR 2026 TSALM workshop) — [Impermanent](https://arxiv.org/html/2603.08707)

**Where the advantage is conditional**
- Post-release hold-out (13 forecasters: 4 classical, 3 trained per dataset, 6 pretrained; 7 groups from 5 domains; all observations published after the last model release): pretrained models win 5 of 7 groups, lose 1 to Theta, and on daily exchange rates are indistinguishable from seasonal naive, as is every other method. Seasonal strength and spectral entropy do not explain the pattern. Domain familiarity does: the largest gain (28% lower MASE than the best classical method) is on weekly Wikipedia pageviews, a main TimesFM pretraining domain (abstract; status Unverified) — [Moghadasi & Ghaderi](https://arxiv.org/abs/2609.10357)
- Private weekly retail scanner data (mostly fresh produce; 1,000-series stratified sample; 5 rolling origins; 4- and 13-week horizons; MASE, RMSSE; tuned models got 20 Optuna trials): at 4 weeks Chronos-2, TimesFM-2.5, AutoARIMA and N-HiTS are statistically indistinguishable. Cost ranged from 2.3 (Chronos-2, cheapest) to 3,404 (AutoARIMA) compute-seconds per 1,000 series. 6 of 16 other models fail to beat naive (full text; Preprint, 2026-12-04) — [Kohyarnejadfard & Reavie](https://arxiv.org/html/2612.08361)
- Electricity price forecasting (two datasets chosen to limit contamination): TSFMs often beat general-purpose baselines but do not consistently beat domain-specific methods, and depend heavily on covariate support. Simple ensembles of both look promising (abstract; Unverified) — [Pan & Ezzat](https://arxiv.org/abs/2607.02623)
- Realized volatility on about 5,000 Chinese stocks (2023-2025): Kronos matches or underperforms simple baselines zero-shot, fine-tuned and hybrid. Moirai and Lag-Llama only match HAR-RV (search result) — [Finance Research Letters](https://www.sciencedirect.com/science/article/abs/pii/S1544612326011347)

**Usability beyond average error**
- UseCast (55 tasks with evaluation windows all in 2026, after every tested model's release): five quantile-only TSFMs have about half the weighted quantile loss of seasonal naive, but "succeed" on only 15-21% of windows against 21% for seasonal naive. Success requires keeping documented data laws, getting event questions right, and error not much worse than seasonal naive. Rounding, clipping and reconciling outputs raises success to 33-41%. This is the authors' own success definition (abstract; Unverified) — [Piao et al.](https://arxiv.org/abs/2612.07139)

**Calibration**
- Adler et al. (5 TSFMs: Chronos-Bolt, TimesFM, Moirai 2.0, TiRex, YingLong; baselines ARIMA, N-BEATS; 6 univariate datasets; PCE = probabilistic calibration error): TSFMs are consistently better calibrated than both baselines and not systematically over- or underconfident at short horizons. On Reviews, TSFM PCE is about 0.012-0.015 vs 0.061 (N-BEATS) and 0.176 (ARIMA). No TSFM dominates. All models are overconfident on Patents (full text; ICLR 2026 poster) — [arXiv 2510.16060](https://arxiv.org/html/2510.16060)
- Same paper: in long autoregressive rollouts, Moirai 2.0 with branching is overconfident at step sizes 16 and 32 (centered calibration error often above 0.15). WQL and CRPS mix calibration with sharpness and can misrank calibration (full text) — [arXiv 2510.16060](https://arxiv.org/html/2510.16060)
- Decker & Tresp (14 zero-shot TSFMs; 55 short-term GIFT-Eval configurations; quantiles 0.1-0.9): per-horizon error exceeds pooled error in 98% of model-dataset pairs, by about 40% on average. Conditional errors are larger still. Lowest pooled error: Moirai-Large 0.0484, TiRex 0.0502. Worst: Sundial-Base 0.1467, whose nominal 80% interval covers about 40% (full text; NeurIPS 2026 E&D) — [arXiv 2611.03592](https://arxiv.org/html/2611.03592)
- Same paper: isotonic recalibration on the earliest 20% of windows cuts pooled error by 37%, per-horizon by 19%, conditional by 15%, while the horizon gap rises 24%. A random (not time-ordered) calibration split would show a 67% pooled reduction (full text) — [arXiv 2611.03592](https://arxiv.org/html/2611.03592)
- Traffic speed, 3 TSFMs on 2 benchmarks: in congestion transitions MAE reaches 11 mph (vs 3 overall) and 90% interval coverage drops as low as 55%. A historical conditional baseline covers transitions better but is much less accurate overall (abstract; ICML 2026 workshop per author comment) — [Wang et al.](https://arxiv.org/abs/2606.18367)

### Inferences
- A safe summary: TSFMs are strong zero-shot defaults, not automatic winners. Test them against a statistical ensemble, a tuned global model and a domain method on your own post-release data.
- The numbers above are not comparable across studies. Datasets, splits, metrics, baselines and model versions all differ.
- Weak baselines can flip conclusions on calibration. Adler compares against only ARIMA and N-BEATS, and Decker & Tresp include no statistical baseline in the sections read.
- Preprocessing is an uncontrolled factor in baseline strength: per-series optimized preprocessing gave about 27-87% gains across 11 models on 29,000 M4 series, mostly for models without built-in treatment (abstract; Preprint, under review per authors) — [Padilha et al.](https://arxiv.org/abs/2610.09096). Per-series optimization may itself overfit, which the abstract does not address.

### Gaps
- No per-frequency or per-horizon breakdown of where baselines beat TSFMs on fev-bench or GIFT-Eval was retrieved. Live leaderboards were not opened.
- No independent head-to-head with heavily tuned supervised deep models across a broad benchmark was found.
- A "break-even" preprint reports ARIMA, Naive, ETS and XGBoost splitting all 30 datasets (11/7/6/6) against Chronos-Bolt, Moirai and Lag-Llama (search result) — [arXiv 2607.04919](https://arxiv.org/pdf/2607.04919). That leaves no TSFM win, which conflicts with other evidence. Do not use without reading it.
- Anomaly detection, classification and imputation evaluation were not covered. This theme is forecasting only.

## What leakage or protocol problems are documented?

### Takeaway
Dataset reuse across pretraining and testing is widespread and well documented. How much it inflates scores is much less settled. Other problems: correlated-series leakage across time, domain familiarity that survives temporal hold-outs, static test windows, and aggregate metrics that hide failures.

### Cited Findings

**Direct leakage (test data seen in pretraining)**
- Lineage audit of 22 TSFMs and 401 datasets: only about 6% never appeared in any model's pretraining or fine-tuning corpus. The same data circulates under different names (e.g. Electricity, ECL, Elecdemand). GIFT-Eval's Alabama solar data is entangled with the Chronos pretraining corpus and other sources (full text; Preprint) — [Meyer et al.](https://arxiv.org/html/2510.13654v3)
- Effect size, from a Moirai ablation originating with GIFT-Eval (Aksu et al.) and reported in Meyer's appendix: with 0.1% of the held-out data in pretraining, MAPE was lower by about 8 / 15 / 29 percentage points at short / medium / long horizons, and by about 4 / 13 / 34 points for Moirai S / B / L. Compared against a Moirai retrained on a non-overlapping corpus (full text, appendix) — [Meyer et al.](https://arxiv.org/html/2510.13654v3)
- Chronos 2 and TTM-R3-PT were pretrained on part of the GIFT-Eval training data (full text, from the survey notes; Preprint) — [Laglil et al.](https://arxiv.org/html/2607.23146v1)

**Indirect leakage (correlated series overlapping the test period)**
- Madrid transport: training on correlated bus, road and train series that extend into the metro test period gave MAE 248.24 vs 439.14 with a common split (about 43% better). This is a cited earlier study (full text) — [Meyer et al.](https://arxiv.org/html/2510.13654v3)
- COVID crash replication: a small transformer trained from scratch, with 7 stock indices running into 2020, beat the clean model on S&P 500 in 8 of 10 seeds (MAE about 190 vs 217 up to 1 May, about equal afterwards). Not a production TSFM (full text) — [Meyer et al.](https://arxiv.org/html/2510.13654v3)
- Proposed fix: no restriction on pretraining data, but all test observations must postdate the latest pretraining timestamp of every compared model (full text) — [Meyer et al.](https://arxiv.org/html/2510.13654v3)

**Detection and control**
- fev-bench relies on contributors self-reporting leakage and does not count resampled variants. Flagged results are replaced with Chronos-Bolt (Base) scores. Dropping the 10 flagged tasks left the ranking unchanged (full text) — [fev-bench](https://arxiv.org/html/2509.26468)
- TSFMAudit (6 TSFMs, 137 datasets; labels are proxies from documented training sources): best detector reaches only MCC 0.125 ± 0.090, balanced accuracy 0.603, which is weak. Documented exposure ranges from 12/137 datasets (TimesFM 2.0) to 132/137 (Moirai 1). The abstract cites 187 datasets, the experiments 137 (full text; Unverified) — [Li et al.](https://arxiv.org/html/2605.26161)

**Other protocol problems**
- A temporal hold-out removes memorization of a window but not familiarity with a domain. TimesFM outranks Chronos by 0.53 ranks on Wikipedia vs 0.09 elsewhere (1,500 vs 754 series, p < 1e-5). Authors ask for domain hold-outs stated relative to disclosed corpora (abstract) — [Moghadasi & Ghaderi](https://arxiv.org/abs/2609.10357)
- TIME argues GIFT-Eval, TFB and fev-bench reuse legacy data, check quality weakly and set tasks mechanically. Its rankings change with aggregation level (full text of v1, from the survey notes; PMLR v306) — [TIME](https://arxiv.org/html/2602.12147v1)
- LiveHouse-TS (11 domains, 17 datasets, scored on real future data) reports that static rankings reshuffle dramatically under a live protocol. No numbers read (abstract; Unverified) — [Wen et al.](https://arxiv.org/abs/2608.17299)
- On intermittent retail series, 14 of 17 models change rank between sMAPE and MASE (full text) — [Kohyarnejadfard & Reavie](https://arxiv.org/html/2612.08361)
- UseCast: WQL and deployment success pick different winners on a third of system pairs (abstract) — [Piao et al.](https://arxiv.org/abs/2612.07139)
- Dataset cherry-picking can make many models look state of the art. Cited via Meyer, original not read — [Meyer et al.](https://arxiv.org/html/2510.13654v3); original: [arXiv 2412.14435](https://arxiv.org/abs/2412.14435)

### Inferences
- Any zero-shot ranking on GIFT-Eval or other pre-2025 public data needs a contamination caveat, even if the effect later proves small.
- "Post-release test data" is necessary but not sufficient. A strong protocol also discloses corpus domains, uses time-ordered calibration splits, reports several metrics and gives uncertainty on rankings.
- The Moirai ablation compares two separately trained models, so it may mix leakage with other corpus differences. This is my reading, not a claim from the paper.

### Gaps
- Appendix and later sections of several papers were cut off (Decker & Tresp last 93k characters, retail paper last 115k, fev-bench last 31k). The retail paper's calibration and contamination tables were not seen.
- Test-set model selection and hyperparameter tuning on benchmark scores is raised as a concern by Impermanent, but no quantitative study of it was found.

## Where do papers disagree?

### Takeaway
The sharpest disagreements are on how much contamination matters, how well calibrated TSFMs are, and whether static leaderboard rankings can be trusted.

### Cited Findings

**1. Size of the contamination effect**
- Large: 0.1% overlap tied to 8-29 point MAPE gains in Moirai (full text) — [Meyer et al.](https://arxiv.org/html/2510.13654v3)
- Small: on daily rain gauges verified value by value in Chronos training files, in-corpus windows were harder than matched out-of-corpus ones. After adjustment the membership-associated gap is below 5.2% of token cross-entropy (one-sided 97.5% limit). Membership scores and an adaptation probe detect nothing. Planted exact copies become detectable only after 8-80 exposures, and never in Moirai. Scope is one auditable benchmark (abstract; Unverified, 2026-11-25) — [Yang et al.](https://arxiv.org/abs/2611.35071)
- Detection itself is contested: TSFMAudit's adaptation-based signal is weakly positive (MCC 0.125) (full text) — [Li et al.](https://arxiv.org/html/2605.26161); Yang et al. find an adaptation probe detects nothing on their benchmark — [Yang et al.](https://arxiv.org/abs/2611.35071)
- Ranking robustness: fev-bench reports unchanged rankings without flagged tasks — [fev-bench](https://arxiv.org/html/2509.26468); Meyer argues self-contained clean cross-model comparison is hard on most public data — [Meyer et al.](https://arxiv.org/html/2510.13654v3)

**2. Calibration**
- Favorable: TSFMs beat ARIMA and N-BEATS and are not systematically miscalibrated at short horizons, using pooled metrics (full text) — [Adler et al.](https://arxiv.org/html/2510.16060)
- Critical: miscalibration is common across all uncertainty representations, and pooled metrics understate it (full text) — [Decker & Tresp](https://arxiv.org/html/2611.03592)
- Narrower studies also split by model and horizon. One reports TimesFM and Moirai often overconfident at long horizons and Chronos and TiRex better (search result) — [arXiv 2609.25788](https://arxiv.org/html/2609.25788). An energy-load study puts Chronos-2 near perfect calibration and Moirai-2 overconfident (search result) — [arXiv 2602.10848](https://arxiv.org/html/2602.10848v1)

**3. Why TSFMs win**
- Moghadasi & Ghaderi link gains to domain familiarity from pretraining (abstract) — [arXiv 2609.10357](https://arxiv.org/abs/2609.10357). Yang et al. find small series-level membership effects (abstract) — [arXiv 2611.35071](https://arxiv.org/abs/2611.35071)

**4. Stability of static rankings**
- fev-bench rankings are nearly unchanged under domain or frequency reweighting (full text) — [fev-bench](https://arxiv.org/html/2509.26468)
- TIME finds rankings change with aggregation level (full text) — [TIME](https://arxiv.org/html/2602.12147v1), and LiveHouse-TS reports dramatic reshuffling under live scoring (abstract) — [LiveHouse-TS](https://arxiv.org/abs/2608.17299)

### Inferences
- The contamination results are not a direct contradiction. They differ in model (Moirai vs Chronos), metric (MAPE vs cross-entropy), data type and design (retraining ablation vs observational membership comparison). The fair statement is that leakage risk is documented and its typical magnitude is unresolved.
- Domain familiarity and series memorization are different things, so disagreement 3 can be reconciled: models may benefit from having seen similar data without having memorized specific series.
- The calibration papers can both be right: "better than ARIMA and N-BEATS on average" is compatible with "still materially miscalibrated per horizon and conditionally". Their datasets and model versions differ, so their error values are not comparable.

### Gaps
- No paper was found that replicates the Moirai leakage ablation on a second model family at benchmark scale.
- No direct response or rebuttal between these authors was found. The disagreements above are my cross-reading.
- fev-bench author affiliations were not captured. If its authors overlap with the Chronos team (my background recollection, unverified), note that when citing Chronos-2's first place.
- Conformal prediction results for TSFMs were seen only as search hits and were not assessed.
