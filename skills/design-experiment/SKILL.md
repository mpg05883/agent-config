---
name: design-experiment
description: Design and scaffold ML experiments, ablations, hyperparameter sweeps, baseline comparisons, or EDA. Reads existing dataset/model docs first, drafts a dated writeup in notes/writeups/ for user approval, then scaffolds experiments/ and cli/ with an optional dev or timing run.
---

# Design Experiment

Two-phase workflow for planning and scaffolding experiments (or EDA). Never scaffold code or submit real jobs before the user approves the design writeup.

## Phase 1: Design Doc (Read → Ask → Draft → Approve)

1. **Read existing repo context first.** Inspect `AGENTS.md`, `docs/data/` (or dataset docs per `AGENTS.md`), `docs/models.md`, and recent folders in `experiments/` before asking anything. Take splits, preprocessing, and baselines from existing docs and code — never re-derive splits or invent metrics. Ask only what is missing.
2. **Choose the branch:**
   - **EDA branch:** If the task is exploratory data analysis, skip Baselines, Treatments, and Metrics. Clarify only what is missing for: **Question/purpose**, **Dataset & slice**, **Planned plots**, and **Expected insight**.
   - **Experiment / ablation / sweep / baseline branch:** Ask only what is missing across these 7 items (in one concise batch):
     1. **Question / purpose:** What is the main goal (collecting baselines/reproducing results, testing a hypothesis, or an exploratory sweep without a hypothesis)?
     2. **Baselines:** What are the baseline(s)? Required whenever testing a new model architecture or data preprocessing method. Ask whether to tune hyperparameters on the baselines.
     3. **Treatments:** What new method or variable is being varied? (Skip for pure baseline collection or reproduction.) Ask whether to tune hyperparameters on the treatments.
     4. **Metrics:** At least one metric to compare baseline and treatment.
     5. **Reproducibility & variability:** How many random seeds to run (default: at least 1).
     6. **Results:** Desired plot(s) (default: at least one plot comparing baseline vs treatment metric).
     7. **Analysis:** What insight we aim to extract and what result would change our plans.
3. **Hyperparameter tuning:** Whenever the user wants to tune baselines or treatments, invoke the global `hparam-tuning` skill to decide which hyperparameters to tune and how to structure the sweep.
4. **Draft and pause for approval:** Write the plan to `notes/writeups/YYYY-MM-DD_<short-name>.md`, ask the user to read and approve it, and **stop** until they approve.

## Phase 2: Scaffold & Optional Dev/Timing Run

Once the writeup is approved:

Before scaffolding, use `review-experiment` in the experiment worktree
to register the approved writeup and actual implementation host. If handing
off a design only, leave registration for the implementing host. Include
pre-run and post-run review commands in the handoff. The implementing agent
runs both checkpoints automatically as the skill's review loop, and stops
where that loop says to ask the user.

1. **Scaffold the experiment folder** `experiments/YYYY-MM-DD_<short-name>/` (using the example experiment as a template):
   - `README.md` (setup, commands, results table, observations — record configs, seeds, and launch commit)
   - `view_results.ipynb` (reads local CSVs from `results/wandb/` and saves plots to `results/figures/`)
   - Thin read-only `download_wandb.py` (uses the package's W&B download helpers to write `results/wandb/`)
   - Optional `run.py` (argparse or Hydra, W&B `disabled` by default)
   - Store kept outputs under `results/` (`checkpoints/`, `figures/`, `wandb/`) and disposable logs under `logs/` (SLURM logs, `*.done`, and `hydra/{runs,sweeps}/` if using Hydra)
2. **Scaffold CLI launchers** in `cli/YYYY-MM-DD_<short-name>/` sourcing `cli/utils/utils.sh`:
   - `run.sh` (supports `--real` to enable W&B)
   - `download_wandb.sh`
3. **Register the experiment:** Add a 1-line entry to `experiments/README.md`.
4. **Follow repo W&B and status conventions in `AGENTS.md`** (and track experiment status only in `experiments/README.md`).
5. **Offer a dev or timing run:** Before submitting real jobs (`--real`, which requires user confirmation), offer a quick local dev run or 1-epoch timing run to verify end-to-end execution and estimate walltime.
