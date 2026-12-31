"""Score the 30% of families set aside, once. Writes data/results.json."""
import json
import random
import sys
from collections import Counter, defaultdict

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

sys.path[:0] = ["scripts"]
from licencesort.model import HERE, broad, chances, model
from licencesort.text import terms
from load import licences

everything = licences()[0]
D, F = ([r for r in everything if r["side"] == s] for s in ("design", "final"))
v = TfidfVectorizer(analyzer=lambda r: terms(r["words"]), sublinear_tf=True)
s = (v.fit_transform(D) @ v.transform(F).T).toarray()
common = Counter(r["kind"] for r in D).most_common(1)[0][0]
rows = []
for j, r in enumerate(F):
    p = chances(r["text"])
    k = max(p, key=p.get)
    share = sum(x for q, x in p.items() if broad(q) == broad(k))
    rows.append({"family": r["family"], "true": r["kind"], "ours": k, "second": sorted(p, key=p.get)[-2], "nearest": D[int(s[:, j].argmax())]["kind"], "sure": share >= model()["sure_from"], "add_on": r["exception"]})


def rate(rs):
    n, sure = len(rs), [r for r in rs if r["sure"]]
    f = lambda k: sum(r[k] == r["true"] for r in rs) / n
    g = lambda k, xs: sum(broad(r[k]) == broad(r["true"]) for r in xs) / len(xs)
    return {"kind": f("ours"), "top_two": sum(r["true"] in (r["ours"], r["second"]) for r in rs) / n, "kind_nearest": f("nearest"), "kind_common": sum(r["true"] == common for r in rs) / n, "broad": g("ours", rs), "broad_nearest": g("nearest", rs),
            "broad_common": sum(broad(r["true"]) == "limits" for r in rs) / n, "sure": len(sure) / n, "broad_sure": g("ours", sure)}


fam = defaultdict(list)
for r in rows:
    fam[r["family"]].append(r)
rnd = random.Random(1)
draws = [rate([r for f in rnd.choices(list(fam), k=len(fam)) for r in fam[f]]) for _ in range(1000)]
span = lambda f: [round(sorted(map(f, draws))[i], 4) for i in (25, 974)]
kinds = model()["kinds"]
out = {"licences": len(rows), "families": len(fam), "largest_family": max(map(len, fam.values())), "score": rate(rows), "ranges": {k: span(lambda d: d[k]) for k in draws[0]},
       "lead": {"kind": span(lambda d: d["kind"] - d["kind_nearest"]), "broad": span(lambda d: d["broad"] - d["broad_nearest"])}, "without_add_ons": rate([r for r in rows if not r["add_on"]]),
       "by_kind": {k: {"licences": sum(r["true"] == k for r in rows), "found": sum(r["true"] == k == r["ours"] for r in rows), "called": sum(r["ours"] == k for r in rows)} for k in kinds},
       "called_open": {w: [sum(r["ours"] in ("permissive", "public domain") and (w == "all" or r["sure"]) for r in rows), sum(r["ours"] in ("permissive", "public domain") and broad(r["true"]) == "limits" and (w == "all" or r["sure"]) for r in rows)] for w in ("all", "sure")},
       "broad_table": {b: dict(Counter(broad(r["ours"]) for r in rows if broad(r["true"]) == b)) for b in ("open", "share back", "limits", "other")}}
(HERE / "results.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
