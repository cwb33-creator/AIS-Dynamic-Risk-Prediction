# Dynamic prediction after ischaemic stroke in intensive care

Software release 1.0.0 | Research use | No clinical deployment

This repository accompanies *Vital signs and Glasgow Coma Scale scores for dynamic prediction of adverse events after ischaemic stroke in intensive care*. It contains an offline synthetic test suite and selected original analysis sources. It does not distribute clinical records, adjudications, model weights, patient predictions or database credentials. No clinical data are required to run the tests.

## Where to start

For a first run, use [the synthetic checks](demo/check.py). To inspect the study, start with [risk set construction](archive/review15/cohort.py), [primary fitting](archive/S06_v01/Train.cs) and [GCS evaluation](archive/S06_E03/run.py). No database connection is needed to inspect the code.

## Quick start

Use Python 3.12 (tested with 3.12.14). From the repository root create a virtual environment with `python -m venv .venv`. Activate it using `.venv\Scripts\Activate.ps1` on Windows PowerShell or `source .venv/bin/activate` on Linux or macOS. Then run:

```sh
python -m pip install -r requirements.txt
python -B demo/check.py
python -B demo/integration.py
```

On Windows with the 64-bit .NET Framework 4 compiler, also run:

```powershell
python -B demo/check.py --native
```

Use a trusted Python environment with assertions enabled. Exit code zero indicates success. No network or database is used by these tests. Test files are created in temporary directories. Output hashes can differ between platforms. Compare repeat runs on the same system.

### What the tests verify

- check.py generates two entirely artificial cohorts with two landmarks per person. The seed pair is 716/717. Subject groups stay together during five-fold cross-validation. The program refits each specification on all development rows for synthetic external evaluation. It checks eight arrays against demo/expected.json (absolute tolerance 2e-7). Each array gives AUROC, average precision, Brier score, calibration intercept, calibration slope, mean risk and observed fraction. These values serve only as regression checks.
- The optional native test compiles archive/S06_v01/Train.cs, runs seed zero including nested ridge selection, and compares out-of-fold M0 logits with Python to 1e-7. The original C# code fixes the development subject count at 1,113. The generator respects that constraint. It does not run the full native bootstrap.
- integration.py constructs temporary synthetic snapshots and independent manifests (seeds 821/822). It runs the original E02 main function with ten grouped bootstrap draws and runs the E03 analysis with its original 2,000 draws per comparison. It exercises incomplete paired data, GCS fallback and hospital clustering. Checks cover M0 agreement, bootstrap file counts and 84 interval rows with finite replicates. It prints file hashes, not study estimates.
- demo/method.py reproduces the archived E03 numerical routines. The fixtures test program behaviour, not the validity of the clinical phenotype, source queries, manuscript estimates or figures.

## Study and source map

The prediction times are 6, 12, 24 and 48 hours after ICU admission. The outcome is the first recorded creatinine-defined AKI, new sustained vasopressor therapy or ICU death in the next 24 hours within the index ICU stay. Alive discharge before a recorded event counts as no recorded event in that window. Missing repeat creatinine does not establish physiological absence of AKI. Outcomes are rule-based. Use the final cohort code for exclusions and unresolved evidence.

| Path under archive/ | Purpose |
| --- | --- |
| core.py, extract_m.py, extract_e.py, features.py, refresh.py | PostgreSQL extraction with embedded SQL and initial features |
| early02, review03–review14 | AIS evidence, candidate definitions and historical audits. Some alternatives were discarded. |
| review15/renal.py, cohort.py, accept.py | Rolling creatinine checks, final risk sets and acceptance checks |
| S06_v01 | Main logistic model and secondary respiratory-rate trend ridge analysis. prep.py lays out the C# input and metrics.py evaluates predictions. |
| S06_d01, S06_E02, S06_E02_QA, S06_E02_run | Diagnostics, paired cohort, creatinine and pressure extensions |
| S06_E03 and post | GCS extraction, training, evaluation, fallback and post-analysis |
| S07_audit, S07_paper | Sensitivities, table and plot sources. ESJ/V4–V6 contain the later analyses and figure revisions. |

M0 uses heart rate, respiratory rate, oxygen saturation and elapsed hours. M1 adds log2 creatinine, M2 adds mean arterial pressure per 10 mmHg, and M3 adds GCS (primary lookback 12 h). Compare models on their respective paired subsets. The ridge trend comparison is separate. MIMIC supplies the development folds. eICU supplies external evaluation.

## Working with authorised data

Obtain individual access through [PhysioNet](https://physionet.org/) for each required resource, including MIMIC-IV 3.1, relevant MIMIC notes and ED modules, and eICU-CRD 2.0. Follow the data use agreements and institutional requirements. Never send records to a public CI runner. Keep all inputs, logs, trained artefacts and derived data outside version control.

The archive is a source record, not an unattended rebuild. Some scripts execute on import, print sensitive diagnostics, create outputs or require previous review files. Work only in an isolated, access-controlled copy outside the repository. Do not run historical lock scripts to claim new approvals. Historical labels and filenames use UTF-8 Chinese. M and E denote development and external sources. 库, id, 时点, 折, 候选 and 站点 mean database, subject key, landmark hour, fold, outcome and site. The demo constructs examples of the analysis interface.

1. Install PostgreSQL client tools and put psql on PATH. Configure read-only libpq services outside the repository. Set AIS_MIMIC_SERVICE and AIS_EICU_SERVICE to their service names, using letters, digits, underscores or hyphens. Use protected local authentication. No passwords belong in this repository.
2. Inspect schemas and time fields before running extraction. Start from refresh.py and the source map above. Run stages from their own directories in the protected copy. Preserve relative paths. Earlier exploratory definitions must not replace review15. Reconstruct the locally reviewed inputs and patient folds under your own governance.
3. Primary fitting requires the original input layout, a compatible C# compiler and matching cohort size. The analysis guards expect local snapshots and SHA-256 manifests. Private snapshots, manual decisions, original manifests, office templates and intermediate tables are intentionally absent. A new cohort requires its own checks and manifests. Do not bypass failed integrity checks.
4. The plotting and document sources may require ReportLab, pypdfium2, pypdf, Pillow, python-docx and openpyxl. Set AIS_FONT_DIR to the local directory containing licensed arial.ttf and arialbd.ttf for V5 plots. Only the demo dependencies are pinned. Full database extraction, chart review, all sensitivity analyses and manuscript rendering were not rerun for this release.

## Integrity and version history

Run python -B verify_files.py from the repository root before running the examples. The verifier compares each listed file with SHA256SUMS. Version 0.1.0-rc.2 expands the original archive, adds an integrity check and updates documentation, citation and licensing. The analysis logic is unchanged. The review08 script aux.py is distributed as auxiliary.py for Windows compatibility. The synthetic reference JSON uses LF line endings.

Version 1.0.0 is the first public release of the verified source tree.

## Citation

Cui W, Fan Y, Li F, Wu Y, Yin L. Dynamic prediction after ischaemic stroke in intensive care: analysis code. Version 1.0.0. [Software repository](https://github.com/cwb33-creator/AIS-Dynamic-Risk-Prediction). See [CITATION.cff](CITATION.cff) for machine-readable metadata. Cite the databases separately when using their records.

## Licence and data access

The [MIT licence](LICENSE) applies to the software in this repository. It grants no rights to access or redistribute clinical records. Obtain access to [MIMIC-IV](https://doi.org/10.13026/kpb9-mt58) and [eICU-CRD](https://doi.org/10.13026/C2WM1R) through their custodians. Do not include clinical records, database credentials, private paths or patient-level outputs in issues or contributions.
