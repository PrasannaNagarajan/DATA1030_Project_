import pandas as pd

# FSSTATDET: 1 = high, 2 = marginal, 3 = low, 4 = very low food security, 9 = unknown
# FOOD_CONCERN: 0 = high food security (1), 1 = any food concern (2, 3, 4)

TARGET = 'FOOD_CONCERN'


def make_binary_target(df):
    # drop unknowns
    df = df[df['FSSTATDET'] != 9].copy()

    df[TARGET] = (df['FSSTATDET'] != 1).astype(int)

    # drop original so it doesnt end up in X
    df = df.drop(columns = ['FSSTATDET'])
    return df
