import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, KFold, cross_val_score, RandomizedSearchCV, cross_val_predict
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from .data_prep import products, PRICE
from .features import pipeline
from .evaluate import save, chart, importance


def train():
    d = products()
    a, b, y, t = train_test_split(d[PRICE], d.mrp, test_size=.2, random_state=42)
    cv = KFold(5, shuffle=True, random_state=42)
    models = [
        LinearRegression(), Ridge(), Lasso(
            max_iter=50000, tol=.001), RandomForestRegressor(
            max_depth=9, n_estimators=70, random_state=42), GradientBoostingRegressor(
                random_state=42)]
    rows = {}

    def assess(m):
        scores = cross_val_score(m, a, y, cv=cv, scoring="r2")
        pred = m.fit(a, y).predict(b)
        return dict(MAE=mean_absolute_error(t, pred), RMSE=root_mean_squared_error(
            t, pred), R2=r2_score(t, pred), cv_mean=scores.mean(), cv_std=scores.std())
    candidates = {type(m).__name__: pipeline(a, m) for m in models}
    for name, m in candidates.items():
        rows[name] = assess(m)
    winner = max(rows, key=lambda n: rows[n]["cv_mean"])
    m = candidates[winner]
    params = {"max_depth": [2, 3, 5, 8], "n_estimators": [50, 80, 120]} if hasattr(
        m[-1], "n_estimators") else ({"alpha": [.01, .1, 1, 10]} if hasattr(m[-1], "alpha") else {"fit_intercept": [True, False]})
    search = RandomizedSearchCV(m, {winner.lower() + "__" + k: v for k, v in params.items()}, n_iter=min(
        6, int(np.prod(list(map(len, params.values()))))), cv=cv, random_state=42, scoring="r2").fit(a, y)
    tuned = search.best_estimator_
    rows["Tuned " + winner] = assess(tuned)
    if search.best_score_ >= rows[winner]["cv_mean"]:
        m = tuned
        winner = "Tuned " + winner
    pred = m.predict(b)
    radius = np.quantile(abs(y - cross_val_predict(m, a, y, cv=cv)), .9)
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    left.scatter(t, pred)
    left.plot([0, t.max()], [0, t.max()], "k--")
    left.set(xlabel="Actual MRP (INR)", ylabel="Predicted MRP")
    right.scatter(pred, t - pred)
    right.axhline(0, color="k")
    right.set(xlabel="Predicted MRP", ylabel="Residual (INR)")
    chart("price")
    save("price", m, dict(winner=winner, comparison=rows, search=search.best_params_, radius=radius,
         coverage=float((abs(t - pred) <= radius).mean()), **importance("price", m, b, t, "r2")))


if __name__ == "__main__":
    train()
