# How to use the Dataframe

You need to add this to your top of the file: **from api import FOF_dataframe**

* you can now use the the dataset as a pandas dataframe

# Target + feature matrix

`target.py` -> `make_binary_target(df)` makes FOOD_CONCERN (0 = FSSTATDET 1, 1 = FSSTATDET 2/3/4, drops the 9s)

`features.py` -> `build_feature_matrix()` gives X (adults only, 105 features), y and the feature names. `niu_features.ipynb` has how we picked them

run `feature_matrix.ipynb` once to save `data/feature_matrix.parquet`, then:

```python
data = pd.read_parquet('../data/feature_matrix.parquet')
X = data.drop(columns = ['FOOD_CONCERN'])
y = data['FOOD_CONCERN']
```

from `results/` add `sys.path.append('../src')` before importing from src
