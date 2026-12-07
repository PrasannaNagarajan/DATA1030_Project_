import numpy as np
from sklearn.metrics import precision_recall_curve

# F2 score: recall counts twice as much as precision
# F2 needs a cutoff, so we try every cutoff and keep the best one


def best_fbeta(y_true, scores, beta = 2):
    precision, recall, cutoffs = precision_recall_curve(y_true, scores)

    # F-beta formula (the tiny number stops dividing by 0)
    f = (1 + beta**2) * precision * recall / (beta**2 * precision + recall + 1e-12)

    # the last point has no cutoff, so skip it
    best = np.argmax(f[:-1])
    return f[best], cutoffs[best]


def f2_loss(y_true, y_pred):
    # early stopping needs a number that gets smaller when the model is better, so use 1 - F2
    return 1 - best_fbeta(y_true, y_pred, beta = 2)[0]
