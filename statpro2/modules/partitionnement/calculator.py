"""K-Means avec courbe du coude + CAH avec dendrogramme."""
import numpy as np
from sklearn.cluster import KMeans, AgglomerativeClustering
from scipy.cluster.hierarchy import linkage, dendrogram
import warnings
warnings.filterwarnings("ignore")


def _fmt(x, d=4):
    try: return f"{round(float(x), d):g}"
    except: return "—"


def compute_kmeans(points_array: np.ndarray, k: int, names: list = None):
    """points_array: shape (n, dim)"""
    n, dim = points_array.shape
    if names is None: names = [f"P{i+1}" for i in range(n)]

    km = KMeans(n_clusters=k, n_init='auto', random_state=123)
    km.fit(points_array)
    labels = km.labels_
    centers = km.cluster_centers_
    inertia = km.inertia_
    score = km.score(points_array)

    groups = {i: [] for i in range(k)}
    for i, lbl in enumerate(labels):
        groups[lbl].append(names[i])

    results = {
        "Groupes k":         (_fmt(k,0), ""),
        "Points n":          (_fmt(n,0), ""),
        "Inertie":           (_fmt(inertia), "Somme des distances² intra-groupe"),
        "Score":             (_fmt(score), "Négatif de l'inertie"),
    }
    for i in range(k):
        members = groups.get(i, [])
        results[f"Groupe {i+1} ({len(members)} pts)"] = (", ".join(members), "")
        c = centers[i]
        results[f"Centroïde G{i+1}"] = (f"({', '.join(_fmt(v) for v in c)})", "")

    concl = [("info", f"K-Means convergé avec k={k} groupes")]
    for i in range(k):
        members = groups.get(i, [])
        if members: concl.append(("info", f"Groupe {i+1} : {', '.join(members)}"))

    return labels, centers, results, concl


def elbow_curve(points_array: np.ndarray, k_max: int = 8):
    """Calcule l'inertie pour k=1..k_max (courbe du coude)."""
    inerties = []
    for k in range(1, min(k_max+1, len(points_array))):
        km = KMeans(n_clusters=k, n_init='auto', random_state=123)
        km.fit(points_array)
        inerties.append(km.inertia_)
    return list(range(1, len(inerties)+1)), inerties


def compute_cah(points_array: np.ndarray, names: list = None, method='ward', n_clusters=None):
    """CAH avec linkage Ward. Retourne Z (pour dendrogramme) + labels si n_clusters fourni."""
    if names is None: names = [f"P{i+1}" for i in range(len(points_array))]
    Z = linkage(points_array, method=method, metric='euclidean')
    labels = None
    if n_clusters:
        hc = AgglomerativeClustering(n_clusters=n_clusters, metric='euclidean', linkage=method)
        labels = hc.fit_predict(points_array)
    return Z, names, labels
