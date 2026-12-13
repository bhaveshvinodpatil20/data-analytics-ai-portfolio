import shutil
import json
import matplotlib.pyplot as plt
from .data_prep import ROOT, IMAGES, MODELS, products
from .evaluate import chart


def package():
    app = ROOT / "app"
    fig, ax = plt.subplots(figsize=(11, 1.6))
    ax.axis("off")
    for i, label in enumerate(["Smart Retail\nOrders + catalog", "Feature tables\nProducts + customers",
                              "Saved pipelines\nPrice / risk / groups", "Streamlit\nGemini or offline"]):
        x = .12 + i * .25
        ax.text(x, .5, label, ha="center", va="center", color="white", bbox=dict(
            boxstyle="round,pad=.85", fc=["#102a43", "#116466", "#102a43", "#116466"][i], ec="none"))
        if i:
            ax.annotate("", (x - .105, .5), (x - .15, .5), arrowprops=dict(arrowstyle="->"))
    chart("architecture")
    products().drop(columns="mrp").to_csv(app / "catalog.csv", index=False)
    for src in ["ai_insights.py", "predict.py"]:
        shutil.copy(ROOT / "src" / src, app)
    for name in ["architecture", "price", "price_drivers", "churn", "churn_drivers"]:
        shutil.copy(IMAGES / (name + ".png"), app)
    for f in MODELS.glob("*"):
        if f.suffix in (".json", ".joblib"):
            (app / "models").mkdir(exist_ok=True)
            shutil.copy(f, app / "models")


if __name__ == "__main__":
    package()
