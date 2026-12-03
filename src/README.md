# How to use the Dataframe

You need to add this to your top of the file: **from api import FOF_dataframe**

* you can now use the the dataset as a pandas dataframe

# Target + feature matrix

`target.py` -> `make_binary_target(df)` makes FOOD_CONCERN (0 = FSSTATDET 1, 1 = FSSTATDET 2/3/4, drops the 9s)

`feature_matrix.ipynb` builds X (adults only, 201 features with no NIU, unknown codes kept) + y and saves `data/feature_matrix.parquet`. unknown codes in the 13 continuous features are NaN so impute them in preprocessing. `niu_features.ipynb` has how we picked them

load it with:

```python
data = pd.read_parquet('../data/feature_matrix.parquet')
X = data.drop(columns = ['FOOD_CONCERN'])
y = data['FOOD_CONCERN']
```

from `results/` add `sys.path.append('../src')` before importing from src
