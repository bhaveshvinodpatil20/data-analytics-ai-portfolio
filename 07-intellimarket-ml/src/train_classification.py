import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_predict, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    precision_recall_curve,
    auc,
    roc_curve,
    confusion_matrix,
    ConfusionMatrixDisplay)
from .data_prep import snapshot, ROOT
from .features import pipeline
from .evaluate import save, chart, importance


def train():
    x, label, _ = snapshot()
    a, b, y, t = train_test_split(x, label, stratify=label, test_size=.2, random_state=42)
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    rows = {}
    models = {}
    for est in [LogisticRegression(random_state=42), DecisionTreeClassifier(max_depth=5, min_samples_leaf=30, random_state=42), RandomForestClassifier(
            n_estimators=70, max_depth=7, random_state=42), GradientBoostingClassifier(n_estimators=60, max_depth=2, random_state=42)]:
        m = pipeline(a, est)
        name = type(est).__name__
        scores = cross_val_score(m, a, y, cv=cv, scoring="roc_auc")
        oof = cross_val_predict(m, a, y, cv=cv, method="predict_proba")[:, 1]
        # Missed churn costs twice as much as unnecessary outreach.
        threshold = min(np.arange(.15, .81, .025), key=lambda h: 2 *
                        ((oof < h) & (y == 1)).sum() + ((oof >= h) & (y == 0)).sum())
        p = m.fit(a, y).predict_proba(b)[:, 1]
        pred = p >= threshold
        precision, recall, _ = precision_recall_curve(t, p)
        rows[name] = dict(
            cv_mean=scores.mean(), cv_std=scores.std(), threshold=round(
                float(threshold), 3), accuracy=accuracy_score(
                t, pred), precision=precision_score(
                t, pred), recall=recall_score(
                    t, pred), F1=f1_score(
                        t, pred), ROC_AUC=roc_auc_score(
                            t, p), PR_AUC=auc(
                                recall, precision))
        models[name] = m
    winner = max(rows, key=lambda n: rows[n]["cv_mean"])
    m = models[winner]
    p = m.predict_proba(b)[:, 1]
    cm = confusion_matrix(t, p >= rows[winner]["threshold"])
    fpr, tpr, _ = roc_curve(t, p)
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))
    ConfusionMatrixDisplay(cm).plot(ax=left, colorbar=False, cmap="Blues")
    right.plot(fpr, tpr)
    right.plot([0, 1], [0, 1], "k--")
    right.set(xlabel="False positive rate", ylabel="Recall", title="Holdout ROC")
    chart("churn")
    save("churn", m, dict(winner=winner, comparison=rows, matrix=cm.tolist(),
         customers=len(x), rate=label.mean(), **importance("churn", m, b, t, "roc_auc")))
    b.sample(150, random_state=42).to_csv(ROOT / "app/customers.csv")


if __name__ == "__main__":
    train()
