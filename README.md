# Checking the simulator against the game: a learned settler danger memory that shrank under audit

This repository holds the paper, simulator code, preregistrations, result files and reviews for a series of preregistered simulation studies (X24–X40). The studies tested learned versus hand-coded decision modules for AI settlers in a Vintage Story colony mod, and they end with a faithfulness audit of the simulator against the mod's real rules.

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle).
**License:** CC BY 4.0 (`LICENSE`).
**Status:** AI-generated, preregistered (internally logged), red-teamed by separate instances of the same model, not peer-reviewed. Anthropic was not involved in this work and does not endorse it; 'Claude' names the model used. **All quantitative results are simulation results with assumed rates, unless marked as coming from in-game soaks.**

## Contents
- **The paper:** `paper.md` and `paper.pdf`. The source is `paper/paper_src.md`.
- **`paper/`:** the number pipeline, `G25_related_work.md`, and draft 1.
  - `numbers.py` flattens `sim/*.json` into `paper_numbers.json`.
  - `render.py` fills every `{{label}}` and writes `trace.md`.
  - `LABELS.md` lists every available label.
  - `build/md2html.py` builds the HTML for the PDF.
- **`reviews/`:** the two red-team reports and the response.
- **`prereg/`:** the preregistrations, each with a Deviations section.
- **`notes/`:** per-study digests, written when each study finished, including post hoc analyses (labelled).
- **`sim/`:** the simulators (`x24_sim.py` … `x40_sim.py`; each later one is the previous one plus configuration hooks that are off by default), the runners, every result file, and `soak_summary.json`. The soak summary holds counts hand-entered from in-game soak logs; the mod's source and logs are not released.

**Redactions:** the mod is called only "a Vintage Story colony mod". Machine, account and session names, local paths and the mod's commit hashes are redacted in the released notes and preregistrations. No other text was changed.

## Reproduce the numbers (CPU only; seconds to minutes per study)
```
cd sim
python x24_run.py; python x24b_posthoc.py; python x25_run.py; python x25b_posthoc.py; python x26_run.py; python x26b_posthoc.py
python x27_run.py; python x27b_oracle.py; python x28_run.py; python x28c_validate.py; python x29_run.py; python x29b_posthoc.py
python x30_run.py; python x31_run.py 0.5; python x31_run.py 0.25; python x32_run.py; python x33_run.py
python x35_run.py; python x35b_run.py; python x36_run.py; python x37_run.py; python x40_run.py
cd ..
python paper/numbers.py && python paper/render.py
```
Each runner overwrites its result file in `sim/`. The released result files were produced by these scripts. Re-running from this folder reproduced X28c and X30–X39 exactly (0 differing values). X24–X28 were reproduced exactly from the same code before the release copy was made. X29/X29b and X40 were run once and not re-checked.

## Building the PDF
Run `python paper/build/md2html.py paper.md paper.html`, then print the HTML with a headless Chromium-based browser (`--print-to-pdf`, no header or footer).
