import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.experimental import enable_iterative_imputer  # needed before importing IterativeImputer
from sklearn.impute import IterativeImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, OrdinalEncoder, StandardScaler
from xgboost import XGBRegressor

from features import continuous_recode
from nhis_feature_types import feature_type, ordinal_recode

# groups come from nhis_feature_types.py, anything not in there is treated as categorical
#   continuous -> special codes recoded, unknowns NaN (left as NaN), scaler
#                 impute = True adds an xgboost imputer + missing indicator for models that cant handle NaN
#   ordinal -> unknowns first (-1), ordinal encoder, scaler
#   categorical -> one hot (unknown codes are their own category)


def clean_continuous(X, unknown_codes):
    X = X.astype(float)  # Int64 cant hold 0.5 or NaN, also makes a copy
    for col in X.columns:
        for code, value in continuous_recode.get(col, {}).items():
            X.loc[X[col] == code, col] = value
        X.loc[X[col].isin(unknown_codes.get(col, [])), col] = np.nan
    return X


def clean_ordinal(X, unknown_codes):
    X = X.astype(float)
    for col in X.columns:
        unknown = X[col].isin(unknown_codes.get(col, []))
        # some ordinals arent coded in order (see nhis_feature_types.py)
        if col in ordinal_recode:
            X[col] = X[col].map(lambda v: ordinal_recode[col].get(v, v))
        # all unknown codes -> -1 so they come first
        X.loc[unknown, col] = -1
    return X


def make_preprocessor(X_train, unknown_codes, impute = False):
    cont_feats = [f for f in X_train.columns if feature_type.get(f) == 'continuous']
    ord_feats = [f for f in X_train.columns if feature_type.get(f) == 'ordinal']
    cat_feats = [f for f in X_train.columns if f not in cont_feats and f not in ord_feats]

    not_listed = [f for f in X_train.columns if f not in feature_type]
    if not_listed:
        print('not in nhis_feature_types, treating as categorical:', not_listed)

    cont_steps = [('clean', FunctionTransformer(clean_continuous, kw_args = {'unknown_codes': unknown_codes}, feature_names_out = 'one-to-one'))]
    if impute:
        cont_steps.append(('impute', IterativeImputer(estimator = XGBRegressor(n_estimators = 100, max_depth = 3, random_state = 42),
                                                      max_iter = 10, random_state = 42, add_indicator = True)))
    # StandardScaler ignores NaN when fitting and keeps them as NaN
    cont_steps.append(('scale', StandardScaler()))
    continuous = Pipeline(cont_steps)

    ordinal = Pipeline([
        ('clean', FunctionTransformer(clean_ordinal, kw_args = {'unknown_codes': unknown_codes}, feature_names_out = 'one-to-one')),
        ('encode', OrdinalEncoder(handle_unknown = 'use_encoded_value', unknown_value = -1)),
        ('scale', StandardScaler())
    ])

    categorical = OneHotEncoder(handle_unknown = 'ignore', sparse_output = False)

    preprocessor = ColumnTransformer([
        ('cont', continuous, cont_feats),
        ('ord', ordinal, ord_feats),
        ('cat', categorical, cat_feats)
    ])

    return preprocessor
