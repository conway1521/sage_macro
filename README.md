# SAGE

A quarterly heterogeneous-agent model of household wellbeing in France, Germany and Italy, written in Julia.

Households save in one liquid asset, lose and find work, and draw benefits as each country's rules pay them, quarter by quarter. Beside material living standards (G, gain), three dimensions of wellbeing can be switched on: social participation (S), agency (A: dread of losing one's job and job search) and environment (E: places by degree of urbanisation, and air quality). Switching a dimension off returns the model without it exactly, which is tested for every pair. Every parameter is a published estimate, fitted to a named moment, or a stated normalisation.

The model began as my master's thesis (Conway 2020) and was rebuilt in 2026 on the Eurosystem Household Finance and Consumption Survey. The latest tagged release is v2.1.

- **Model note:** [`paper/sage_v2_note.pdf`](paper/sage_v2_note.pdf), with every parameter, target, test and limit. A shorter summary is [`paper/sage_v2_summary.pdf`](paper/sage_v2_summary.pdf).
- **Results:** [`results/`](results/), every table of the note as a CSV file.
- **Notebook:** [`notebook/sage.py`](notebook/sage.py), a shorter, interactive account of the model in marimo.
- **Why spending falls too much after a job loss in version 2.1:** [`paper/sage_v2_job_loss_check.md`](paper/sage_v2_job_loss_check.md), a robustness check for France.
- **Whether over-optimism about work explains it:** [`paper/sage_v2_beliefs_check.md`](paper/sage_v2_beliefs_check.md), a second check for France.
- **Version 3:** [`ROADMAP.md`](ROADMAP.md), a proposal to let hiring respond to policy, with its stop rules, and what was set aside.

## What the model shows

The wellbeing account is in points of life satisfaction per head and per year, so it reads directly in WELLBYs. Dread of a change in one's job situation over the coming year costs 0.04 to 0.05 points per head at the model's own fall in consumption on job loss. That fall is about one and a half times the one measured in French bank accounts, and brought down to it, dread costs 0.013 to 0.025 points (`SAGE_Bewley/scripts/dread_rescaled_scenarios.jl`). Taking part in community life adds about 0.01 to 0.02 points, air quality costs 0.05 to 0.10, and commuting at most 0.09 to 0.11. With places switched on, Germany's hand-to-mouth share rises from cities to rural areas, and the gradient comes from dread acting on households' choices.

## Limits

The model note states them in full. The main ones are these. The model has one asset, so it cannot show households with housing or pension wealth and little cash. The marginal propensity to consume within twelve months is above the survey in France and Germany, and the fall in spending on job loss is about one and a half times the French evidence. The model is in partial equilibrium: the interest rate is the measured real return on deposits, held fixed because the three countries share a monetary policy, and wages are fixed. Policy results are comparisons of steady states.

## Running it

The solver needs Julia 1.7.2. The minimal environment is `SAGE_Bewley/scripts/run_env`.

```bash
julia --project=SAGE_Bewley/scripts/run_env -e 'using Pkg; Pkg.instantiate()'
julia --project=SAGE_Bewley/scripts/run_env SAGE_Bewley/scripts/probe_reduction.jl
```

The second line is the quick check that runs on every push: with S off, the participation solver must reproduce the base model to 1e-6. It takes about a minute.

A full configuration takes from half an hour (G) to most of a day (G+S+A with places), more than a laptop should carry. The repository is public, so a fork can run everything on GitHub's free runners from the Actions tab. Full G+S+A scenario runs for France and Italy exceed the six hours a free runner allows, while calibrations, G+A scenarios and the staged places runs fit:

| What | Workflow | Inputs |
|---|---|---|
| Calibrate G or G+A | `probe` | `script=calibrate_quarterly.jl` with the country and configuration |
| Fit job search | `probe` | `script=calibrate_search_q.jl` |
| Calibrate G+S or G+S+A | `probe` | `script=calibrate_quarterly_s.jl` |
| The on/off test of the switches | `probe` | `script=onoff_v2q.jl` |
| Spending a windfall, by year and by liquid wealth | `probe` | `script=probe_v2_impc.jl` |
| The brute-force benchmark for job search | `probe` | `script=benchmark_search.jl` |
| Places (any configuration with E) | `places` | `code` and `cfg`; long runs hand over between jobs on their own |

Each script's header gives its arguments. Calibrations are written as files in `SAGE_Bewley/scripts/` (`calibration_v5q_<country>_<configuration>.txt`), and the committed ones are those the note reports. The loader `quarterly_calibrated(code, cfg)` in `SAGE_Bewley/scripts/quarterly.jl` reads them.

## Repository

- `SAGE_Bewley/` the solver (`src/`, `scripts/`) and figures.
- `paper/` the model notes and summaries for versions 1 and 2.
- `results/` the note's tables as CSV files.
- `notebook/` the interactive notebook and the results it reads.
- `data/` the official statistics the model is calibrated to, and the aggregate HFCS targets.
- `hfcs_protocol/` the code that computes the HFCS targets. The survey's microdata never enter the repository.
- `docs/history/` working notes from the model's development, kept for the record.

## Data

This repository uses data from the Eurosystem Household Finance and Consumption Survey. Results are aggregates, and cells with fewer than 30 unweighted households are suppressed. Other data are official statistics from Eurostat, the OECD (TaxBEN) and the ECB, and the European Social Survey, whose microdata are not redistributed.

## Citing

Please cite the model note:

> Conway, A. (2026). SAGE, version 2: a quarterly economy with unemployment durations, benefit profiles and job search. Model note and code, github.com/conway1521/sage_macro.

`CITATION.cff` gives the same in machine-readable form. The thesis the model began as is Conway, A. (2020), *Wellbeing and macroeconomics: a SAGE approach*, master's thesis, Sciences Po.

## Licence and questions

The code is under the MIT licence (`LICENSE`), and the notes in `paper/` are under CC BY 4.0 (`LICENSE-docs.md`). The model is provided as it is. Questions are welcome as GitHub issues, and I answer when I can.
