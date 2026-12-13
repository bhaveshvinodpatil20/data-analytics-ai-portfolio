import json
import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.inspection import permutation_importance
from .data_prep import MODELS, IMAGES


def save(name, model, stats):
    path = MODELS / (name + ".joblib")
    joblib.dump(model, path, compress=3)
    assert path.stat().st_size < 25000000
    file = MODELS / "metrics.json"
    data = json.loads(file.read_text()) if file.exists() else {}
    data[name] = stats
    file.write_text(json.dumps(data, indent=2, allow_nan=False))


def chart(name):
    plt.tight_layout()
    plt.savefig(IMAGES / (name + ".png"), dpi=135)
    plt.close()


def importance(name, model, x, y, score):
    effect = permutation_importance(model, x, y, scoring=score, n_repeats=6, random_state=42)
    perm = pd.Series(effect.importances_mean, index=x.columns).sort_values(ascending=False)
    est = model[-1]
    weights = est.feature_importances_ if hasattr(
        est, "feature_importances_") else abs(
        est.coef_.ravel())
    native = pd.Series(weights, index=[s.split("__")[-1]
                       for s in model[0].get_feature_names_out()]).nlargest(12)
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    for ax, series, title in zip(axes, [native, perm], [
                                 "Model weights (absolute)", f"Drop in {score} after shuffling"]):
        series.sort_values().plot.barh(ax=ax, title=title, color="#087e82")
    chart(name + "_drivers")
    return dict(permutation=perm.to_dict(), weights=native.to_dict())
