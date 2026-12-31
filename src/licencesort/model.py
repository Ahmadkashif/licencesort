"""Say what kind a licence is, which sentences show it, and which known licence is closest. Plain Python, no outside packages."""
from __future__ import annotations

import json
import math
from array import array
from collections import Counter
from functools import lru_cache
from pathlib import Path

from .clues import FOUND, NAMES, clues, shown
from .text import sentences, shingles, terms, words

HERE = Path(__file__).parent / "data"
SKETCH = 64
BROAD = {"permissive": "open", "public domain": "open", "copyleft": "share back", "limited copyleft": "share back", "other agreement": "other"}
MEANS = {
    "open": "you may use, change and pass it on, with few duties",
    "share back": "you may use and change it, but if you pass it on you must share source or keep the same licence",
    "limits": "what you may do is limited, for example no business use, no changes, no passing on, or a payment",
    "other": "this is about contributions or patents, not a licence to use software",
}


def broad(kind: str) -> str:
    return BROAD.get(kind, "limits")


@lru_cache(1)
def model() -> dict:
    return json.loads((HERE / "model.json").read_text())


@lru_cache(1)
def known() -> tuple[list, array]:
    a = array("I")
    a.frombytes((HERE / "known.bin").read_bytes())
    return json.loads((HERE / "known.json").read_text()), a


def _parts(ws: list[str], text: str, m: dict):
    """Each term's and clue's own value before the weights."""
    count = Counter(terms(ws))
    t = {k: (1 + math.log(n)) * m["terms"][k][0] for k, n in count.items() if k in m["terms"]}
    size = math.sqrt(sum(v * v for v in t.values())) or 1.0
    # words outside the kept list still count toward the length, by the average the fit saw
    size = size / m["kept_length"]
    t = {k: v / size for k, v in t.items()}
    c = [(x - a) / s * m["clue_scale"] for x, a, s in zip([*clues(text), math.log(max(len(ws), 1)) / 3], m["clue_mean"], m["clue_sd"])]
    return t, c


def chances(text: str) -> dict[str, float]:
    m, ws = model(), words(text)
    t, c = _parts(ws, text, m)
    out = {}
    for i, k in enumerate(m["kinds"]):
        z = m["base"][i] + sum(v * m["terms"][w][1][i] for w, v in t.items()) + sum(v * w for v, w in zip(c, m["clue_weights"][i]))
        out[k] = 1 / (1 + math.exp(-z))
    total = sum(out.values())
    return {k: v / total for k, v in out.items()}


def nearest(text: str) -> tuple[dict, float]:
    """The known licence that shares most runs of five words, and roughly what share of all runs in both texts that is."""
    names, sk = known()
    mine = sorted(shingles(words(text)))[:SKETCH]
    best, at = -1.0, 0
    have = set(mine)
    for i in range(len(names)):
        other = [x for x in sk[i * SKETCH : (i + 1) * SKETCH] if x]
        if have.isdisjoint(other):
            continue
        both = sorted(have.union(other))[: min(SKETCH, max(len(mine), len(other)))]
        o = set(other)
        s = sum(x in have and x in o for x in both) / len(both)
        if s > best:
            best, at = s, i
    return names[at], max(best, 0.0)


def why(text: str, kind: str, top: int = 3) -> list[tuple[str, list[str]]]:
    """The sentences that push most toward this kind, each with the clues found in it."""
    m = model()
    i = m["kinds"].index(kind)
    group = [j for j, k in enumerate(m["kinds"]) if broad(k) == broad(kind)]
    rest = [j for j in range(len(m["kinds"])) if j not in group]
    push = lambda row: row[i] - sum(row[j] for j in rest) / max(1, len(rest))
    all_terms, _ = _parts(words(text), text, m)
    seen = Counter(terms(words(text)))
    out = []
    for n, s in enumerate(dict.fromkeys(sentences(text))):
        ts = terms(words(s))
        score = sum(all_terms[t] / seen[t] * push(m["terms"][t][1]) for t in ts if t in all_terms and seen[t])
        hit = [(push([w[j] for w in m["clue_weights"]]) * m["clue_scale"] / m["clue_sd"][j], c) for j, c in enumerate(NAMES) if FOUND[c].search(s)]
        score += sum(max(0.0, w) for w, _ in hit)
        out.append((score, n, s, [c for w, c in sorted(hit, reverse=True) if w > 0 and shown(c, s)][:3]))
    best = [x for x in sorted(out, key=lambda x: -x[0])[:top] if x[0] > 0]
    return [(s, c) for _, _, s, c in sorted(best, key=lambda x: x[1])]


def sort(text: str) -> dict:
    ws = words(text)
    if len(ws) < 20:
        raise ValueError("the text is too short: at least 20 words are needed")
    p = chances(text)
    order = sorted(p, key=lambda k: -p[k])
    kind = order[0]
    near, share = nearest(text)
    copy = share >= 0.8
    if copy:
        kind = near["kind"]
    sure = copy or sum(v for k, v in p.items() if broad(k) == broad(kind)) >= model()["sure_from"]
    return {"kind": kind, "broad": broad(kind), "means": MEANS[broad(kind)], "sure": sure, "chances": {k: round(p[k], 3) for k in order[:3]}, "why": why(text, kind), "nearest": near | {"shared": round(share, 2)}, "known": copy}
