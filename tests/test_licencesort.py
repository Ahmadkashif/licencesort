import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import pytest

from licencesort.cli import main
from licencesort.clues import FOUND, NAMES, shown
from licencesort.model import HERE, broad, chances, known, model, nearest, sort
from licencesort.text import sentences, words

ROOT = Path(__file__).parent.parent
EX = {x["title"]: x["text"] for x in json.loads((HERE / "example.json").read_text())["licences"]}


# 1. made-up licences land on the right side
@pytest.mark.parametrize("title,want", [("Pebble Tools Licence", "open"), ("Commons Workshop Licence", "share back"), ("Marsh Data Viewer Terms", "limits"), ("Lantern Research Licence", "limits")])
def test_made_up_licences(title, want):
    r = sort(EX[title])
    assert r["broad"] == want and not r["known"] and abs(sum(chances(EX[title]).values()) - 1) < 1e-9


def test_one_added_line_changes_the_kind():
    """The hard case: an open licence with a single line that forbids business use."""
    before = chances(EX["Pebble Tools Licence"])
    after = chances(EX["Pebble Tools Licence"] + "\n\nYou may not use the software for any commercial purpose. Only non-commercial use is allowed.")
    limits = lambda p: sum(v for k, v in p.items() if broad(k) == "limits")
    assert limits(after) > 2 * limits(before)
    assert after["non-commercial"] > 4 * before["non-commercial"]


# 2. every reason is a sentence of the text
def test_reasons_come_from_the_text():
    for text in EX.values():
        r = sort(text)
        assert r["why"] and all(s in " ".join(text.split()) for s, _ in r["why"]) and all(c in NAMES for _, cs in r["why"] for c in cs)


def test_shown_reasons_are_strict():
    mit = "to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge"
    assert FOUND["you may not change it"].search(mit) and not shown("you may not change it", mit)
    assert shown("you may not change it", "You may not modify the software.")
    assert not shown("no commercial use", "The software is licensed, not sold.")
    assert not shown("payment", "for any purpose and without paying a fee")


# 3. known licences are recognised, unknown ones are not
def test_near_copy_is_recognised():
    mit = """Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE."""
    r = sort("Copyright 2026 Someone\n\n" + mit)
    assert r["known"] and r["kind"] == "permissive" and r["nearest"]["shared"] > 0.8
    assert nearest(EX["Lantern Research Licence"])[1] < 0.2


def test_known_list_fits_together():
    names, sk = known()
    assert len(sk) == 64 * len(names) and {n["kind"] for n in names} == set(model()["kinds"])


# 4. command line and odd input
def test_command_line(tmp_path, capsys):
    assert main(["sort", str(ROOT / "examples/lantern.txt")]) == 0
    text = capsys.readouterr().out
    assert "LIMITS ON USE" in text and "not legal advice" in text
    assert main(["sort", str(ROOT / "examples/lantern.txt"), "--json"]) == 0 and json.loads(capsys.readouterr().out)["kind"] == "non-commercial"
    f = tmp_path / "x"
    for raw in (b"", b"All rights reserved.", bytes(range(256))):
        f.write_bytes(raw)
        assert main(["sort", str(f)]) == 2
    assert main(["sort", str(tmp_path / "none")]) == 2


def test_not_sure_is_said(capsys, tmp_path):
    f = tmp_path / "c.txt"
    f.write_text(EX["Commons Workshop Licence"])
    main(["sort", str(f)])
    assert "NOT SURE" in capsys.readouterr().out


def test_text_is_cut_well():
    assert sentences("# First line that\n# goes on here. Second sentence is here.\n\n 1. A list point here") == ["First line that goes on here.", "Second sentence is here.", "A list point here"]
    assert words("Non-commercial, see https://a.b/c") == ["noncommercial", "see"]


# 5. demo
def test_demo_page_is_self_contained(tmp_path, monkeypatch):
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: pytest.fail("network used"))
    out = tmp_path / "x/index.html"
    assert main(["demo", "--out", str(out)]) == 0
    page = out.read_text()
    assert "http" not in page and "<script" not in page and page.count("<mark>") == 12


# 6. published numbers and the split
def test_numbers_in_the_readme():
    s, readme = json.loads((HERE / "results.json").read_text())["score"], (ROOT / "README.md").read_text()
    for k in ("kind", "kind_nearest", "kind_common", "top_two", "broad", "broad_nearest", "broad_common", "broad_sure", "sure"):
        assert f"{100 * s[k]:.1f}%" in readme, k


@pytest.mark.skipif(not (ROOT / "data/pkg").exists(), reason="data not downloaded")
def test_no_owner_on_both_sides():
    sys.path.insert(0, str(ROOT / "scripts"))
    from load import NO_OWNER, licences
    side = {}
    for r in licences()[0]:
        if r["owner"] not in NO_OWNER:
            assert side.setdefault(r["owner"], r["side"]) == r["side"]


def test_no_outside_packages():
    code = "import sys, licencesort.cli; print([m for m in ('numpy','sklearn','scipy') if m in sys.modules])"
    assert subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout.strip() == "[]"
