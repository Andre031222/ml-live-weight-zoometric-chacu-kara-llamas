# Machine Learning Prediction of Live Weight from Zoometric Measurements in K'ara and Ch'acu Llamas

**Seven machine learning algorithms and four statistical models, nested cross-validation, and a critical look at the correlation filter used in earlier livestock studies — 240 llamas (*Lama glama*) from the Peruvian Altiplano.**

[![Status](https://img.shields.io/badge/Manuscript-in_revision_(Smart_Agricultural_Technology)-F59E0B?style=flat-square)](#citation)
[![Journal](https://img.shields.io/badge/Scopus-Q1-2E7D32?style=flat-square)](https://www.scimagojr.com/journalsearch.php?q=21101111783&tip=sid&clean=0)
[![Code: MIT](https://img.shields.io/badge/Code-MIT-337AB7?style=flat-square)](LICENSE)
[![Data: on request](https://img.shields.io/badge/Data-available_on_request-6b7280?style=flat-square)](#data--code-availability)
[![R 4.6](https://img.shields.io/badge/R-4.6-276DC3?style=flat-square&logo=r&logoColor=white)](https://www.r-project.org/)
[![Python 3.15](https://img.shields.io/badge/Python-3.15-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Validation](https://img.shields.io/badge/Validation-nested_CV_10×10-2E7D32?style=flat-square)](#methods-in-brief)

<p align="center">
  <img src="03_RESULTS/figures/graphical_abstract.png" width="95%" alt="Graphical abstract">
</p>

---

## Overview

Live weight guides feeding, health treatment and selection of llamas, but scales are rarely available in high-Andean herds. This repository contains the complete code of a study that predicts live weight from twelve body measurements taken with a zoometric stick and a measuring tape, in two breeds kept for different purposes: the meat-oriented **K'ara** and the fibre-oriented **Ch'acu**.

The study answers three questions:

1. **Which algorithm predicts live weight best**, analysing each breed and sex separately?
2. **Does the |r| ≥ 0.75 correlation filter** used in earlier sheep and alpaca studies help or hurt when animals of several ages are combined?
3. **Which measurements carry the most information** in each group?

<p align="center">
  <img src="03_RESULTS/figures/Figure_2.png" width="70%" alt="Zoometric measurements">
  <br><sub><b>Figure 2.</b> The twelve zoometric measurements (llama illustration generated with AI; labels added by the authors).</sub>
</p>

---

## Key results

**Nested cross-validated performance of the best model** (all twelve measurements; 10-fold outer CV repeated 10 times, inner 5-fold tuning)

| Dataset | Best model | RMSE (kg) | MAE (kg) | MAPE (%) | R² | MLR RMSE | vs MLR |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|
| K'ara | KNN | **2.31** | 1.37 | 1.67 | 0.991 | 6.47 | −64% |
| K'ara males | ANN | **2.50** | 2.00 | 2.36 | 0.993 | 4.31 | −42% |
| K'ara females | AdaBoost | **0.94** | 0.60 | 0.73 | 0.995 | 2.59 | −64% |
| Ch'acu | SVM | **2.14** | 1.81 | 2.46 | 0.991 | 5.06 | −58% |
| Ch'acu males | AdaBoost | **2.28** | 1.42 | 1.72 | 0.980 | 3.56 | −36% |
| Ch'acu females | AdaBoost | **1.56** | 1.21 | 1.52 | 0.988 | 2.43 | −36% |
| Pooled | SVM | **3.12** | 2.42 | 3.11 | 0.985 | 6.31 | −51% |

**How the lowest error depends on the validation design**

| Validation design | Lowest RMSE by dataset (kg) |
|---|:---:|
| Random folds (10 × 10) | 0.94–3.12 |
| Similar animals kept in the same fold (1 cm tolerance) | 1.47–3.55 |
| Similar animals kept in the same fold (2 cm tolerance) | 2.00–4.80 |
| A whole age class held out | 4.23–13.28 |

- **Random folds are optimistic**: many animals of the same breed, sex and age are alike. When similar animals are kept together, the best model still has 28–54% lower error than linear regression.
- **No single algorithm was best**: KNN, SVM, AdaBoost and a regularised neural network led different datasets; KNN did not differ significantly from the best model in any of the seven (corrected resampled *t*-test). With an age class missing from training, the neural network, the elastic net and the allometric model were safer.
- **Within age classes**, the RMSE of the best models was 0.3–6.9 kg (median 2.0 kg).
- **The |r| ≥ 0.75 filter discarded the most informative measurements**: it kept only two or three predictors and raised the error 1.2 to 4.5 times compared with using all twelve.
- **Breed-specific models had 26–31% lower error** than the pooled model.
- **Six to eleven measurements** were needed to come within 5% of the lowest error.

<p align="center">
  <img src="03_RESULTS/figures/Figure_4.png" width="88%" alt="Collinearity and predictor selection">
  <br><sub><b>Figure 4.</b> Correlations among measurements (a) and error of the best model under each selection strategy (b).</sub>
</p>

<p align="center">
  <img src="03_RESULTS/figures/Figure_8.png" width="88%" alt="Validation designs">
  <br><sub><b>Figure 8.</b> Error (a) and position of each model (b) under four validation designs.</sub>
</p>

<p align="center">
  <img src="03_RESULTS/figures/Figure_9.png" width="88%" alt="SHAP values and number of measurements">
  <br><sub><b>Figure 9.</b> SHAP values of the best breed-level models (a, b) and error against the number of measurements (c).</sub>
</p>

### Field equations (heart girth only)

For producers with only a measuring tape — PEVI in kg, PETO (heart girth) in cm; cross-validated error:

| Group | Equation | RMSE (kg) | MAPE (%) |
|---|---|:---:|:---:|
| K'ara males | PEVI = 1.18 × 10⁻⁴ · PETO^2.858 | 7.57 | 6.7 |
| K'ara females | PEVI = 2.32 × 10⁻⁴ · PETO^2.720 | 7.55 | 8.3 |
| Ch'acu males | PEVI = 7.41 × 10⁻⁶ · PETO^3.432 | 6.94 | 7.0 |
| Ch'acu females | PEVI = 3.83 × 10⁻⁵ · PETO^3.113 | 6.03 | 6.9 |

With similar animals kept together, the error of these equations barely changes (6.3–7.9 kg). Elastic net equations that use the twelve measurements are in [`enet_equations.csv`](03_RESULTS/nested_2026-12-11/enet_equations.csv). All equations come from one herd and need validation elsewhere before field use.

---

## Methods in brief

| Step | Implementation |
|---|---|
| Data | 240 llamas of CIP La Raya (Universidad Nacional del Altiplano de Puno), 2 breeds × 2 sexes × 5 ages × 12 animals; single biometric survey (2015) |
| Datasets | K'ara, Ch'acu, each breed by sex, and pooled (7 datasets) |
| Quality control | Robust z-scores of breed × sex × age ANOVA residuals; re-fitted inside every training fold |
| Predictor selection | A: \|r\| ≥ 0.75 filter + Boruta · B: response-guided \|r\| ≥ 0.95 filter + Boruta · C: all 12 measurements — all fitted inside training folds |
| Models | MLR, allometric (log–log), elastic net, PLS, KNN, CART, random forest, XGBoost, SVM (RBF), ANN (one hidden layer, weight decay), AdaBoost |
| Validation | Nested CV: outer 10-fold × 10 repeats stratified by breed × sex × age; inner 5-fold hyperparameter tuning |
| Sensitivity | Similar animals grouped in the same fold; one age class held out; without record 139; outlier thresholds; number of measurements |
| Comparison | Friedman test; Nadeau–Bengio corrected resampled *t*-test against the best model |
| Agreement | Bland–Altman (bias, limits of agreement, proportional bias), calibration slope and intercept, within-age errors |
| Importance | Permutation importance and SHAP values in the outer test folds |

---

## Repository structure

```
ml-live-weight-zoometric-chacu-kara-llamas/
├── 01_DATA/
│   └── README.md                 # Data dictionary — the data themselves are NOT included
├── 02_CODE/
│   ├── R/                        # Modules: loading, quality control, ANOVA, models, figures, map
│   ├── analisis.R                # Descriptive statistics, ANOVA, slope-homogeneity tests
│   ├── ecuaciones_campo.R        # Field equations (heart girth) with 10×10 CV
│   ├── figuras_final.R           # Manuscript figures 3–9, S1 and S2
│   ├── figuras_articulo.R        # Figure 1 (study area)
│   ├── graphical_abstract.R      # Graphical abstract
│   └── python_nested/            # Nested cross-validation (scikit-learn, XGBoost)
│       ├── run_r1.sh             # Runs every analysis in order
│       ├── nested.py             # Outer/inner CV, strategies A–C and sensitivity designs
│       ├── summarize.py          # Model comparison, Bland–Altman, within-age errors
│       ├── importance.py         # Permutation importance
│       ├── shapley.py            # SHAP values of the best models
│       ├── figure_illustration.py # Figure 2 (labels on the AI illustration)
│       ├── figure_measurements.py # Figure 2, vector alternative
│       ├── curve.py              # Error against number of measurements
│       ├── field_enet.py         # Elastic net equations with the twelve measurements
│       ├── field_girth.py        # Heart-girth equations with similar animals grouped
│       ├── export_r1.py          # Exports results for the R figures
│       ├── build_tex.py          # Manuscript tables
│       ├── build_supp.py         # Supplementary tables
│       └── fotos_campo.py        # Blurs staff faces in the field photographs
└── 03_RESULTS/
    ├── nested_2026-12-11/        # Aggregated metrics per dataset and model (no animal-level data)
    ├── ecuaciones_campo.csv      # Field equation coefficients and CV error
    └── figures/                  # Manuscript figures and graphical abstract
```

> **Note.** Only aggregated results are published. Files that contain animal-level values — the raw spreadsheet, out-of-fold predictions per animal, fold-level selections and the outlier log — are excluded because the data are private (see below).

---

## Reproducing the results

With access to the data file (see [Data & Code Availability](#data--code-availability)), place it in `01_DATA/` with its original name and run from the repository root:

```bash
# 1. Nested cross-validation (Python 3.15)
cd 02_CODE/python_nested
python -m venv venv && venv/bin/pip install -r requirements.txt
./run_r1.sh
cd ../..

# 2. Descriptive analysis, field equations and figures (R 4.6)
Rscript 02_CODE/analisis.R
Rscript 02_CODE/ecuaciones_campo.R
Rscript 02_CODE/figuras_final.R
Rscript 02_CODE/graphical_abstract.R
```

The data path can also be set with the environment variable `LLAMAS_XLSX`. All random seeds are fixed (`2026`). R packages are installed automatically by `02_CODE/R/paquetes.R` (main: ggplot2, patchwork, ggdist, ggside, ggtext, ggridges, scico, caret, sf, terra).

---

## Data & Code Availability

- **Code**: all code is released here under the MIT License.
- **Data**: the biometric records belong to the La Raya Research and Production Centre (CIP La Raya) of the Universidad Nacional del Altiplano de Puno and are **not publicly available**. They can be requested from the corresponding author and are shared with the permission of CIP La Raya.
- The field photographs were taken by the authors; faces of the staff have been blurred.

---

## Authors

Universidad Nacional del Altiplano de Puno (UNA-Puno), Peru.

| Author | ORCID |
|--------|-------|
| **Vladimiro Ibañez-Quispe** \* | [0000-0002-0277-4945](https://orcid.org/0000-0002-0277-4945) |
| **Bernabé Canqui-Flores** | [0000-0003-2204-0620](https://orcid.org/0000-0003-2204-0620) |
| **Charles Ignacio Mendoza-Mollocondo** | [0000-0002-4766-2701](https://orcid.org/0000-0002-4766-2701) |
| **Roberto Elvis Roque-Claros** | [0000-0001-6674-4684](https://orcid.org/0000-0001-6674-4684) |
| **Teresa Paola Alvarez-Rozas** | [0000-0002-3214-4506](https://orcid.org/0000-0002-3214-4506) |
| **Alfredo Tumi-Figueroa** | [0000-0003-2970-061X](https://orcid.org/0000-0003-2970-061X) |
| **Richar Andre Vilca-Solorzano** | [0009-0003-2385-5263](https://orcid.org/0009-0003-2385-5263) |

<sub>\* Corresponding author: V. Ibañez-Quispe.</sub>

---

## Citation

The article was submitted to *Smart Agricultural Technology* (Elsevier) on 24 October 2026 and is in revision. Until it is published, please cite this repository:

```bibtex
@software{IbanezQuispe2026LlamaWeight,
  author = {Iba{\~n}ez-Quispe, Vladimiro and Canqui-Flores, Bernab{\'e} and
            Mendoza-Mollocondo, Charles Ignacio and Roque-Claros, Roberto Elvis and
            Alvarez-Rozas, Teresa Paola and Tumi-Figueroa, Alfredo and
            Vilca-Solorzano, Richar Andre},
  title  = {Machine learning prediction of live weight from zoometric measurements
            in Ch'acu and K'ara llamas: code},
  year   = {2026},
  url    = {https://github.com/Andre031222/ml-live-weight-zoometric-chacu-kara-llamas}
}
```

---

## Acknowledgments

Funded by the Vicerrectorado de Investigación of the Universidad Nacional del Altiplano de Puno (grant 0106-2025-VRI-UNA-Puno). We thank the staff of CIP La Raya for their help in handling the animals and recording the measurements.

---

## License

Code released under the **MIT License** — see [LICENSE](LICENSE). The data are not covered by this license and are not included.
