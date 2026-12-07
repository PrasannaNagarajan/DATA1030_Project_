# How to use the Dataframe

You need to add this to your top of the file: **from api import FOF_dataframe**

* you can now use the the dataset as a pandas dataframe

# Target + feature matrix

`target.py` -> `make_binary_target(df)` makes FOOD_CONCERN (0 = FSSTATDET 1, 1 = FSSTATDET 2/3/4, drops the 9s)

run these in order, each one reads the file before it:

1. `src/feature_matrix.ipynb` -> `data/feature_matrix_unprocessed.parquet`: adults only, 201 features with no NIU, unknown codes kept, FOOD_CONCERN. unknown codes in continuous features are NaN. `niu_features.ipynb` has how we picked the features
2. `src/feature_selection.ipynb` -> `data/feature_matrix_selected.parquet`: drops redundant / recoded / health insurance / other columns (165 features + FOOD_CONCERN)
3. `src/preprocessing.ipynb` -> `data/feature_matrix.parquet`: processed features + FOOD_CONCERN + `split` column

# Preprocessing

`preprocessing.py` -> `make_preprocessor(X_train, unknown_codes)`. feature types come from `nhis_feature_types.py` (anything not listed there is treated as categorical):

* continuous: special codes recoded (`continuous_recode` in `features.py`, e.g. 95 = never -> 0), unknowns NaN, then StandardScaler. missing values stay NaN in `feature_matrix.parquet` (fine for xgboost). `make_preprocessor(..., impute = True)` adds an xgboost imputer + missing indicator for models that cant handle NaN
* ordinal: unknown codes -> -1 so they come first, out of order codes fixed with `ordinal_recode`, OrdinalEncoder, then StandardScaler
* categorical: one hot, unknown codes are their own category

load the processed matrix with:

```python
df = pd.read_parquet('../data/feature_matrix.parquet')
train = df[df['split'] == 'train']
X_train = train.drop(columns = ['FOOD_CONCERN', 'split'])
y_train = train['FOOD_CONCERN']
```

model notebooks are in `src/models/` (they add `..` to `sys.path` to import the helpers here). run every notebook from its own folder. all figures save to `figures/`, models / predictions / scores save to `results/`
