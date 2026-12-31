"""Fit on the open families only (70%), and write the small model and the list of known licences."""
import json
import math
import sys
from array import array
from collections import Counter

import numpy as np
import scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold

sys.path[:0] = ["scripts"]
from licencesort.clues import clues
from licencesort.model import HERE, SKETCH, broad
from licencesort.text import terms
from load import licences

KEEP, SCALE = 4000, 0.15
everything = licences()[0]
R = [r for r in everything if r["side"] == "design"]
y = np.array([r["kind"] for r in R])
kinds = sorted(set(y))
C = np.array([clues(r["text"]) + [math.log(len(r["words"])) / 3] for r in R])


def fit(rows):
    v = TfidfVectorizer(analyzer=lambda r: terms(r["words"]), sublinear_tf=True, min_df=4, max_features=12000)
    A = v.fit_transform([R[i] for i in rows])
    mu, sd = C[rows].mean(0), C[rows].std(0) + 1e-9
    Z = (C[rows] - mu) / sd * SCALE
    learn = lambda X: [LogisticRegression(C=10, solver="liblinear", class_weight="balanced").fit(X, y[rows] == k) for k in kinds]
    first = np.array([m.coef_[0] for m in learn(sp.hstack([A, Z]).tocsr())])
    keep = np.argsort(-abs(first[:, : A.shape[1]]).max(0))[:KEEP]
    B = A[:, keep]
    size = np.sqrt(np.asarray(B.multiply(B).sum(1)).ravel())
    kept = float(np.mean(size))
    B = sp.diags(kept / np.maximum(size, 1e-9)) @ B
    ms = learn(sp.hstack([B, Z]).tocsr())
    W = np.array([m.coef_[0] for m in ms])
    names = v.get_feature_names_out()[keep]
    return {"kinds": kinds, "base": [float(m.intercept_[0]) for m in ms], "kept_length": kept, "clue_scale": SCALE, "clue_mean": mu.tolist(), "clue_sd": sd.tolist(), "clue_weights": np.round(W[:, len(keep) :], 3).tolist(),
            "terms": {n: [round(float(v.idf_[j]), 3), np.round(W[:, i], 2).tolist()] for i, (n, j) in enumerate(zip(names, keep))}}


HERE.mkdir(exist_ok=True)
path = HERE / "model.json"
import licencesort.model as M

got = [None] * len(R)
for a, b in GroupKFold(5).split(R, y, [r["family"] for r in R]):
    m = fit(a)
    M.model = lambda m=m: m
    for i in b:
        got[i] = M.chances(R[i]["text"])
    print("fold done", flush=True)
top = [max(p, key=p.get) for p in got]
share = np.array([sum(v for k, v in p.items() if broad(k) == broad(t)) for p, t in zip(got, top)])
right = np.array([broad(t) == broad(k) for t, k in zip(top, y)])
sure = next((float(t) for t in np.linspace(0.3, 0.99, 70) if right[share >= t].mean() >= 0.95), 0.99)
print("open families, held out by fold: kind", round(np.mean([t == k for t, k in zip(top, y)]), 4), "broad", round(right.mean(), 4), "sure from", round(sure, 2), "covers", round((share >= sure).mean(), 3))
path.write_text(json.dumps(fit(np.arange(len(R))) | {"sure_from": round(sure, 2), "licences": len(R)}, separators=(",", ":")) + "\n")
sk = array("I")
for r in everything:
    s = sorted(r["marks"])[:SKETCH]
    sk.extend(s + [0] * (SKETCH - len(s)))
(HERE / "known.bin").write_bytes(sk.tobytes())
(HERE / "known.json").write_text(json.dumps([{"key": r["key"], "name": r["name"], "kind": r["kind"]} for r in everything], ensure_ascii=False, separators=(",", ":")) + "\n")
print({p.name: p.stat().st_size for p in HERE.iterdir()}, Counter(y))
