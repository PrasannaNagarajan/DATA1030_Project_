# Predicting Family Food Insecurity

A DATA 1030 project at Brown by Liza Whitmire, Prasanna Nagarajan, and Declan Treacy.

We predict whether an adult's family has any food insecurity using answers from a national
health survey: household, income, housing, where they live, and health. In 2024 the USDA found
that 13.7% of US households (about 18.3 million) were food insecure at some point in the year.
A model that flags people at risk from questions a survey already asks could help point
screening and support to the right people.

## The problem

Our target is `FOOD_CONCERN`, a yes/no version of `FSSTATDET` (the USDA 30-day food security
scale):

| FSSTATDET | FOOD_CONCERN |
|-----------|--------------|
| 1 = high food security | 0 |
| 2 = marginal, 3 = low, 4 = very low | 1 |
| 9 = unknown | dropped |

After keeping adults only, we have **32,576 people** and **165 features**. Only **14.5%** have
a food concern, so the classes are imbalanced.

We score every model with **F2**, which counts recall twice as much as precision, because
missing a food-insecure person costs more than wrongly flagging someone who isn't. F2 is used to
pick hyperparameters, the number of trees (early stopping), and the cutoff, and we report test
F2. The baseline (flag everyone) has an F2 of **0.459**.

## The data

All data comes from the 2024 **IPUMS NHIS**, the CDC's National Health Interview Survey, pulled
through IPUMS (Health Surveys, Version 8.2). The full extract is 40,989 people and 791 columns.
We drop columns that restate another question, don't apply to everyone (NIU), are about health
insurance, or are mostly missing.

All data files are in `data/`: the raw IPUMS extract (`nhis_00006.dat.gz` + the `nhis_00006.xml`
codebook), the extracted `nhis_data.parquet`, and every processed feature matrix. The whole folder
is about 32 MB, so it fits on GitHub. You can also download the raw data yourself from
[IPUMS NHIS](https://nhis.ipums.org/) or by running `src/extraction.ipynb`.

## Method

- **Split:** stratified 80/20 train/test, then 5-fold stratified CV on the 80% for tuning.
- **Uncertainty:** the whole pipeline is repeated with 5 random seeds (0, 42, 84, 126, 168),
  and we report mean ± standard deviation of test F2.
- **Preprocessing** (`src/preprocessing.py`), fit on the training fold only:
  - continuous: special codes recoded, unknowns set to missing, then standardized
  - ordinal: ordinal encoded (unknowns first), then standardized
  - categorical: one-hot, with unknown answers kept as their own category
  - this gives 561 columns
- **Missing values:** XGBoost and random forest handle them natively. For logistic regression
  and SVM we impute with an iterative imputer (`src/multivariant.ipynb`).
- **Cutoff:** for each model we pick the cutoff with the best F2 on the validation fold and keep
  it fixed for the test set.

## Results

| Model | Test F2 (mean ± sd, 5 seeds) |
|-------|------------------------------|
| XGBoost | **0.676 ± 0.009** |
| Logistic regression (elastic net) | 0.675 ± 0.009 |
| SVM (RBF kernel) | 0.656 ± 0.006 |
| Random forest | 0.430 ± 0.014 |
| Baseline (flag everyone) | 0.459 |

![Model comparison](figures/model_comparison.png)

The best single model is **XGBoost, seed 84**: max depth 5, learning rate 0.03, L1 (alpha) 0.1,
L2 (lambda) 10, 90% of features and 66% of rows per tree, 197 trees (early stopping on F2), and a
0.12 cutoff. On the test set it gets F2 0.686, recall 0.856, precision 0.383 and PR AUC 0.602.
It is saved in `results/xgboost/best_model.joblib`.

### Interpretation

`src/models/best_xgboost_interpretation.ipynb` explains the best XGBoost model:

- **Global importance**, two ways: XGBoost gain and mean |SHAP| on the test set (plus a SHAP
  beeswarm). Both rank income relative to the poverty line, worry about medical bills, trouble
  paying for housing, SNAP and interest income near the top.
- **Local importance:** a SHAP waterfall for one food-insecure person the model gives a 20%
  risk, just over the 12% cutoff, in both log-odds and percent.

## How the repo is laid out

```
├── data/        IPUMS files (.dat.gz + .xml), the feature matrices (.parquet), variable lists
├── figures/     every figure: EDA, confusion matrices, model comparison, feature importance, SHAP
├── results/     saved models, test predictions, scores and SHAP values (no figures)
├── report/      the midterm report and, later, the final report and slides
├── src/         code only: data prep and EDA notebooks, .py helpers
│   └── models/  model notebooks: training, interpretation, comparison
├── environment.yml
├── requirements.txt
├── LICENSE
└── README.md
```

### Run order (paths are inside `src/`)

| Step | File | Output |
|------|------|--------|
| 1 | `extraction.ipynb` (`extraction_app.ipynb` is an older version) | `data/nhis_data.parquet` (needs an IPUMS API key) |
| 2 | `niu_features.ipynb`, `feature_matrix.ipynb` | `data/feature_matrix_unprocessed.parquet` (adults, target added) |
| 3 | `feature_selection.ipynb` | `data/feature_matrix_selected.parquet` (165 features) |
| 4 | `preprocessing.ipynb` | `data/feature_matrix.parquet` (checks the preprocessing) |
| 5 | `multivariant.ipynb` | `data/feature_matrix_imputed_{seed}.parquet` (imputed data for LR and SVM) |
| 6 | `models/xgboost.ipynb`, `models/logistic_regression.ipynb`, `models/svm_rbf.ipynb`, `models/random-forest.ipynb` (`models/reduced-features.ipynb` is an extra experiment) | models and scores in `results/` |
| 7 | `models/best_xgboost_interpretation.ipynb` | best model in `results/xgboost/`, importance and SHAP plots in `figures/` |
| 8 | `models/model_comparison.ipynb`, `models/confusion_matrix_plots.ipynb` | comparison and confusion matrix figures in `figures/` |

EDA: `eda_target_variable.ipynb`, `eda_famkidno.ipynb`, `eda_gotstampfam.ipynb`, `eda_urbrrl.ipynb`.

Helpers: `target.py` (makes `FOOD_CONCERN`), `features.py` (reads NIU and unknown codes from the
codebook), `nhis_feature_types.py` (which features are continuous / ordinal / categorical),
`preprocessing.py`, `scoring.py` (F2 and the best cutoff), `set_fig_theme.py`, and `api.py` /
`main.py` / `test.py` around the IPUMS API. More detail is in `src/README.md`.

## Setup

We used **Python 3.14.6** with these packages:

| Package | Version |
|---------|---------|
| pandas | 3.0.3 |
| numpy | 2.4.6 |
| scikit-learn | 1.9.0 |
| xgboost | 3.2.0 |
| shap | 0.52.0 |
| matplotlib | 3.11.0 |
| seaborn | 0.13.2 |
| pyarrow | 26.0.0 |
| joblib | 1.6.0 |
| ipumspy | 0.9.0 |
| python-dotenv | 1.2.3 |

With conda:

```bash
conda env create -f environment.yml
conda activate data1030
```

Or with pip:

```bash
pip install -r requirements.txt
```

Run each notebook from the folder it is in. Notebooks in `src/` use `../data/...`. Notebooks in
`src/models/` use `../../data/...` and add `src/` to the import path so they can use the helper
`.py` files.

### IPUMS API key

Only `extraction.ipynb` and `api.py` talk to IPUMS. They read your key from a `.env` file in the
project root:

```
IPUMS_API_KEY=your_key_here
```

`.env` is gitignored, so don't commit it. You can get a free key from your IPUMS NHIS account.

## A note on the data

IPUMS has its own terms of use. If you build on this, please cite IPUMS NHIS (Blewett et al.,
2026, DOI 10.18128/D070.V8.2).

## License

MIT, see [LICENSE](LICENSE).
