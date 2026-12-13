import numpy as np
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, dendrogram
from sklearn.cluster import KMeans, AgglomerativeClustering, DBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler, FunctionTransformer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from .data_prep import snapshot, ROOT
from .evaluate import chart, save


def train():
    x = snapshot()[0][["recency", "frequency", "monetary", "return_rate", "discount_affinity"]]
    prep = make_pipeline(ColumnTransformer([("log", FunctionTransformer(np.log1p), [
                         "recency", "frequency", "monetary"])], remainder="passthrough"), StandardScaler())
    z = prep.fit_transform(x)
    ks = range(2, 9)
    fits = [KMeans(k, n_init=15, random_state=42).fit(z) for k in ks]
    scores = [silhouette_score(z, m.labels_, sample_size=1500, random_state=42) for m in fits]
    best = fits[np.argmax(scores)]
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for ax, v, title in zip(axes, [[m.inertia_ for m in fits], scores], [
                            "Within-cluster sum of squares", "Silhouette"]):
        ax.plot(ks, v, "o-")
        ax.set(xlabel="k", title=title)
    chart("selection")
    sample = z[np.random.default_rng(42).choice(len(z), 600, replace=False)]
    dendrogram(linkage(sample[:45], method="ward"), no_labels=True)
    plt.title("Ward linkage on 45 customers")
    plt.ylabel("Merge distance")
    chart("ward")
    comparison = {}
    for method in [KMeans(best.n_clusters, n_init=15, random_state=42), AgglomerativeClustering(
            best.n_clusters), DBSCAN(eps=.8, min_samples=6)]:
        labels = method.fit_predict(sample)
        keep = labels != -1
        count = len(set(labels[keep]))
        comparison[type(method).__name__] = dict(groups=count, noise=int(
            sum(~keep)), silhouette=silhouette_score(sample[keep], labels[keep]) if count > 1 else None)
    groups = x.groupby(best.labels_)
    profiles = groups.mean().round(2)
    profiles["customers"] = groups.size()
    profiles["name"] = ["Dormant shoppers", "Frequent returners", "Loyal spenders"]
    profiles["action"] = [
        "Send a reminder and measure reactivation.",
        "Offer product guidance and track returns.",
        "Test early access and measure repeat margin."]
    points = PCA(2, random_state=42).fit_transform(z)
    plt.scatter(*points.T, c=best.labels_, s=5, alpha=.5, cmap="viridis")
    plt.xlabel("PC 1")
    plt.ylabel("PC 2")
    plt.title("Customer behaviour")
    chart("segments")
    import pandas as pd
    pd.DataFrame(dict(PC1=points[:, 0], PC2=points[:, 1], cluster=best.labels_)).round(
        4).to_csv(ROOT / "app/pca.csv", index=False)
    save(
        "segments",
        make_pipeline(
            prep,
            best),
        dict(
            k=best.n_clusters,
            scores=scores,
            comparison=comparison,
            profiles=profiles.to_dict("records")))


if __name__ == "__main__":
    train()
