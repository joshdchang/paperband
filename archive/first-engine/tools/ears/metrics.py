"""Set-to-set distances and a probe classifier on embeddings."""

import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from scipy import linalg


class Space:
    """Standardise and whiten-free project with statistics of a reference set only."""

    def __init__(self, ref, k=64):
        self.mu = ref.mean(0)
        self.sd = ref.std(0) + 1e-6
        z = (ref - self.mu) / self.sd
        self.pca = PCA(n_components=min(k, len(ref) - 1, ref.shape[1]), random_state=0).fit(z)
        # RBF bandwidth: median distance between reference windows (fixed per model)
        i = np.random.default_rng(0).choice(len(z), min(400, len(z)), replace=False)
        d2 = ((z[i, None, :] - z[None, i, :]) ** 2).sum(-1)
        self.s2 = float(np.median(d2[np.triu_indices(len(i), 1)]))

    def z(self, x):
        return (x - self.mu) / self.sd

    def p(self, x):
        return self.pca.transform(self.z(x))


def kid(a, b):
    """Unbiased squared MMD, cubic polynomial kernel (as in KID), x1000."""
    d = a.shape[1]
    k = lambda x, y: (x @ y.T / d + 1) ** 3
    m, n = len(a), len(b)
    kaa, kbb, kab = k(a, a), k(b, b), k(a, b)
    s = (kaa.sum() - np.trace(kaa)) / (m * (m - 1)) + (kbb.sum() - np.trace(kbb)) / (n * (n - 1)) - 2 * kab.mean()
    return 1000 * s


def mmd(a, b, s2):
    """Unbiased squared MMD with an RBF kernel of fixed bandwidth, x100.

    Bounded: 0 = same distribution, at most 200 = nothing in common. Unlike KID's
    cubic kernel it does not let a few far outliers dominate."""
    def k(x, y):
        d = (x**2).sum(1)[:, None] + (y**2).sum(1)[None, :] - 2 * x @ y.T
        return np.exp(-np.maximum(d, 0) / s2)
    m, n = len(a), len(b)
    kaa, kbb, kab = k(a, a), k(b, b), k(a, b)
    return 100 * ((kaa.sum() - m) / (m * (m - 1)) + (kbb.sum() - n) / (n * (n - 1)) - 2 * kab.mean())


def frechet(a, b):
    m1, m2 = a.mean(0), b.mean(0)
    c1, c2 = np.cov(a, rowvar=False), np.cov(b, rowvar=False)
    s = linalg.sqrtm(c1 @ c2)
    return float(((m1 - m2) ** 2).sum() + np.trace(c1 + c2 - 2 * s.real))


def distances(space, a, b):
    """KID in the standardised space and Frechet in the reference PCA space (16 dims)."""
    za, zb = space.z(a), space.z(b)
    pa, pb = space.p(a)[:, :16], space.p(b)[:, :16]
    return dict(kid=kid(za, zb), fd=frechet(pa, pb))


def probe_auc(x, y, groups, folds=5, C=0.1):
    """Held-out AUC of a linear real-vs-other classifier; groups never split."""
    folds = min(folds, len(set(groups)))
    pred = np.zeros(len(y))
    for tr, te in GroupKFold(folds).split(x, y, groups):
        clf = make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=3000))
        clf.fit(x[tr], y[tr])
        pred[te] = clf.predict_proba(x[te])[:, 1]
    return roc_auc_score(y, pred), pred


def boot(f, a, b, ga, gb, n=200, seed=0):
    """Bootstrap over groups (takes), not windows, for a 90% interval."""
    rng = np.random.default_rng(seed)
    ua, ub = np.unique(ga), np.unique(gb)
    vals = []
    for _ in range(n):
        sa = rng.choice(ua, len(ua))
        sb = rng.choice(ub, len(ub))
        ia = np.concatenate([np.flatnonzero(ga == g) for g in sa])
        ib = np.concatenate([np.flatnonzero(gb == g) for g in sb])
        vals.append(f(a[ia], b[ib]))
    return np.percentile(vals, [5, 95])


def dist(space, a, b):
    """The primary distance: RBF MMD^2 (x100) in the reference-standardised space."""
    return mmd(space.z(a), space.z(b), space.s2)
