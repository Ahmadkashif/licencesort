"""Read the licence texts and set families aside. A family is every licence from one owner, plus near copies from any owner."""
import hashlib
import re
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from licencesort.text import shingles, words

DATA = Path(__file__).parent.parent / "data"
KIND = {"Permissive": "permissive", "Public Domain": "public domain", "Copyleft": "copyleft", "Copyleft Limited": "limited copyleft", "Non-Commercial": "non-commercial", "Commercial": "commercial", "Proprietary Free": "proprietary free",
        "Free Restricted": "free with limits on use", "Source-available": "source-available", "CLA": "other agreement", "Patent License": "other agreement"}
NO_OWNER = {"unspecified", "unknown"}


@lru_cache(1)
def licences():
    out, skipped = [], Counter()
    for f in sorted(DATA.glob("pkg/*/src/licensedcode/data/licenses/*.LICENSE")):
        m = re.match(r"---\n(.*?)\n---\n?(.*)", f.read_text(encoding="utf8"), re.S)
        h = dict(re.findall(r"^(\w+): *(.*)$", m[1], re.M))
        ws = words(m[2])
        why = "withdrawn" if "is_deprecated" in h else "not English" if h.get("language", "en") != "en" else "under 20 words" if len(ws) < 20 else "no kind given" if h["category"] not in KIND or "is_generic" in h or "is_unknown" in h else None
        if why:
            skipped[why] += 1
            continue
        out.append({"key": h["key"], "name": h["name"].strip("'\""), "kind": KIND[h["category"]], "owner": h["owner"].strip("'\"").lower(), "exception": "is_exception" in h, "text": m[2].strip(), "words": ws, "marks": shingles(ws)})
    parent = list(range(len(out)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    first = {}
    for i, r in enumerate(out):
        if r["owner"] not in NO_OWNER:
            parent[root(i)] = root(first.setdefault(r["owner"], i))
    where = defaultdict(list)
    for i, r in enumerate(out):
        for s in r["marks"]:
            where[s].append(i)
    common = Counter()
    for ids in where.values():
        if len(ids) <= 400:
            for a in range(len(ids)):
                for b in range(a):
                    common[ids[b], ids[a]] += 1
    for (a, b), n in common.items():
        # a near copy: at least 60% of all the word runs in the two texts are shared
        if n / (len(out[a]["marks"]) + len(out[b]["marks"]) - n) >= 0.6:
            parent[root(a)] = root(b)
    for i, r in enumerate(out):
        r["family"] = root(i)
    size = Counter(r["family"] for r in out)
    names = {}
    for r in out:
        names.setdefault(r["family"], r["key"])
    for r in out:
        r["family"] = names[r["family"]]
        r["side"] = "final" if int(hashlib.sha256(r["family"].encode()).hexdigest(), 16) % 10 < 3 else "design"
    return out, skipped, size


if __name__ == "__main__":
    out, skipped, size = licences()
    print(len(out), dict(skipped), "families", len(size), "largest", size.most_common(6))
    print(Counter((r["side"], r["kind"]) for r in out))
