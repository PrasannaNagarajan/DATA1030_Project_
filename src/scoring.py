import numpy as np
from sklearn.metrics import precision_recall_curve

# shared scoring for all the models (xgboost, logistic regression, svm, random forest)
# F2 = recall counts 2x more than precision
# F2 needs a cutoff, so we try every cutoff and keep the best one
# works on probabilities (predict_proba) or svm scores (decision_function)


def best_fbeta(y_true, scores, beta = 2):
    precision, recall, thresholds = precision_recall_curve(y_true, scores)
    f = (1 + beta**2) * precision * recall / (beta**2 * precision + recall + 1e-12)
    best = np.argmax(f[:-1])  # last point has no cutoff
    return f[best], thresholds[best]


def f2_loss(y_true, y_pred):
    # for xgboost early stopping, xgboost minimizes custom metrics so return 1 - F2
    return 1 - best_fbeta(y_true, y_pred, beta = 2)[0]
