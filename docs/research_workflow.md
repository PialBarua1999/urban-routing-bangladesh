# Reproducing and reporting the study

## Evidence for each research question

| Question | Filter and comparison | Evidence |
|---|---|---|
| RQ1, policy trade-offs | split=evaluation; pair using key, never row position across policies | runs.csv, paired_effects.csv, paper Table in section 6 |
| RQ2, withheld topology | split=evaluation and kind=hybrid; report all four methods | 32 instances per method, no hybrid instances in the development split |
| RQ2, stress | profile=mixed, seeds 101–104. Match on seed and kind. Compare stress variants with evaluation/reference. | 16 instances per method per condition, same base seeds. Large also changes generator size. |
| RQ3, external validity | Assess geometry, speed, closures, dwell, orders and cost against independent field evidence | Paper section 7, with measurements, holdouts and interpretation |

For the large variant, changing road count and order count also changes random draw sequences. The pair identifies a shared seed, not identical customers. Other stress variants preserve the reference graph and orders except for the parameter explicitly perturbed. Profiles are paired across policies. Random draw sequences can differ across profiles; interpret profile summaries as scenario contrasts.

## Exact reproduction and analysis

1. Run the launcher from the repository root. Audit the archived and reproduced runs with verify_results.py. A machine-independent equality check should compare all columns of runs.csv except runtime_s for the same key and method. The gzip header may contain a creation time. Compare decoded records for exact trace checks.
2. For a new experiment, copy the project or use a version-control branch and retain the original configuration. Update the JSON configuration and generator together when adding a new named variant. The scenario definitions and dispatch semantics are executable code in routing/world.py and routing/engine.py.
3. Retain a new configuration digest, input archive, solver version, seed list, baseline options and computation environment. Repeated invocations targeting the same output directory replace generated files there.
4. For a paper revision, regenerate charts from the selected results folder using the following from the repository root. The publication workflow uses additional software; the hosted study and dashboard do not need it.

```sh
uv run --no-project --python 3.12 --with matplotlib==3.10.8 --with pandas==2.2.3 python analysis/make_figures.py results
pandoc paper/manuscript.md --citeproc --bibliography=paper/references.bib --standalone --css=print.css -o paper/manuscript.html
uv run --no-project --python 3.12 --with weasyprint==70.0 python -m weasyprint paper/manuscript.html paper/Urban_Routing_Research_Paper.pdf
```

Pandoc is an external executable. WeasyPrint requires its platform rendering libraries. Alternatively open the generated HTML beside print.css and print it to PDF. The markdown and BibTeX files can be adapted for a journal template. The manuscript prose and numerical tables are an authored snapshot of the archived results. Reconcile them with regenerated CSVs before submitting a changed experiment.

## Writing a submission

- **Introduction.** Explain the operational decision, then state the three questions. Distinguish plausibility of Dhaka-inspired stressors from measurement of those stressors.
- **Related work.** Use the cited studies to motivate finite payloads, windows, dynamic releases, time-dependent travel and validation. Record databases, search strings, dates and inclusion rules if expanding this targeted review into a systematic review.
- **Methods.** Report departure cutoff, late returns, closure waiting, information masks, solver budget, shared decision cadence, penalty units and the held-out network definition. Document interventions that change more than one factor.
- **Results.** Show all baselines on the same instance set; give group sizes. Report seed-block intervals and denominators alongside point estimates. Do not use the 920 correlated runs as 920 independent observations. Separate hard feasibility, lateness and missed orders.
- **Discussion.** State the observed load/timeliness trade-off. Treat causal explanations as hypotheses unless supported by a specific ablation. Keep CPU timing tied to the recorded environment. Discuss observational error, correlated disruptions and counterfactual route times before extrapolating.
- **Field validation.** Section 7 defines the minimum data, calibration and test split. Record consent and data-sharing arrangements before collecting personal traces. Use anonymized vehicle-day IDs, restricted raw GPS access and aggregate publication. Report an OSM geometry extension as mixed-provenance data.
- **Submission metadata.** Supply the actual authors and contributions, affiliations, funding, conflicts, repository release tag, citation and chosen licence. Apply the chosen venue's formatting and disclosure requirements. No journal acceptance, external peer review or field pilot is claimed by this release.
